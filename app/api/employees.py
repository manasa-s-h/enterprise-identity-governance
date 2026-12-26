
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import insert
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_permission
from app.models.employee import Employee
from app.models.role import Role
from app.models.employee_role import employee_roles
from app.models.access_review import AccessReview
from app.schemas.employee import (
    EmployeeCreate,
    EmployeeResponse,
    EmployeeUpdate,
    DirectReportResponse
)
from app.services.audit_service import create_audit_log


router = APIRouter(
    prefix="/employees",
    tags=["Employees"]
)


EMPLOYEE_ROLE_NAME = "Employee"


def assign_baseline_employee_role(
    employee: Employee,
    db: Session,
    actor_employee_id: str
):
    """
    Automatically assign the standard Employee role.
    Record the assignment source as JML.
    Never automatically grant privileged roles.
    """

    employee_role = db.query(Role).filter(
        Role.name == EMPLOYEE_ROLE_NAME
    ).first()

    if not employee_role:
        raise HTTPException(
            status_code=500,
            detail="Default Employee role does not exist"
        )

    if employee_role not in employee.roles:
        db.execute(
            insert(employee_roles).values(
                employee_id=employee.id,
                role_id=employee_role.id,
                assignment_source="JML"
            )
        )

        db.expire(employee, ["roles"])

        create_audit_log(
            db=db,
            actor_employee_id=actor_employee_id,
            action="JML_BASELINE_ROLE_ASSIGNED",
            resource=employee.employee_id,
            details=(
                f"Automatically assigned baseline role: "
                f"{EMPLOYEE_ROLE_NAME}; "
                "Assignment source: JML"
            ),
            status="SUCCESS"
        )


@router.post("/", response_model=EmployeeResponse, status_code=201)
def create_employee(
    employee_data: EmployeeCreate,
    db: Session = Depends(get_db),
    current_employee: Employee = Depends(
        require_permission("employee:create")
    )
):
    existing_employee = db.query(Employee).filter(
        (Employee.employee_id == employee_data.employee_id) |
        (Employee.email == employee_data.email)
    ).first()

    if existing_employee:
        raise HTTPException(
            status_code=409,
            detail="Employee ID or email already exists"
        )

    manager = None

    if employee_data.manager_id is not None:
        manager = db.query(Employee).filter(
            Employee.id == employee_data.manager_id
        ).first()

        if not manager:
            raise HTTPException(
                status_code=404,
                detail="Assigned manager not found"
            )

        if not manager.is_active:
            raise HTTPException(
                status_code=400,
                detail="Cannot assign an inactive manager"
            )

        if manager.employee_id == employee_data.employee_id:
            raise HTTPException(
                status_code=400,
                detail="Employee cannot be their own manager"
            )

    new_employee = Employee(
        employee_id=employee_data.employee_id,
        first_name=employee_data.first_name,
        last_name=employee_data.last_name,
        email=employee_data.email,
        department=employee_data.department,
        job_title=employee_data.job_title,
        manager_id=employee_data.manager_id
    )

    db.add(new_employee)
    db.flush()

    assign_baseline_employee_role(
        employee=new_employee,
        db=db,
        actor_employee_id=current_employee.employee_id
    )

    db.commit()
    db.refresh(new_employee)

    create_audit_log(
        db=db,
        actor_employee_id=current_employee.employee_id,
        action="EMPLOYEE_CREATED",
        resource=new_employee.employee_id,
        details=(
            "New employee created and baseline access provisioned; "
            f"Manager: {manager.employee_id if manager else 'Not assigned'}"
        ),
        status="SUCCESS"
    )

    return new_employee


@router.get("/", response_model=list[EmployeeResponse])
def get_employees(
    db: Session = Depends(get_db),
    current_employee: Employee = Depends(
        require_permission("employee:view")
    )
):
    return db.query(Employee).all()


@router.get("/{employee_id}", response_model=EmployeeResponse)
def get_employee(
    employee_id: str,
    db: Session = Depends(get_db),
    current_employee: Employee = Depends(
        require_permission("employee:view")
    )
):
    employee = db.query(Employee).filter(
        Employee.employee_id == employee_id
    ).first()

    if not employee:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    return employee


# ORGANIZATIONAL HIERARCHY:
# Retrieve all direct reports for an employee.

@router.get(
    "/{employee_id}/direct-reports",
    response_model=list[DirectReportResponse]
)
def get_employee_direct_reports(
    employee_id: str,
    db: Session = Depends(get_db),
    current_employee: Employee = Depends(
        require_permission("employee:view")
    )
):
    employee = db.query(Employee).filter(
        Employee.employee_id == employee_id
    ).first()

    if not employee:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    direct_reports = db.query(Employee).filter(
        Employee.manager_id == employee.id
    ).all()

    return direct_reports


@router.patch("/{employee_id}/move")
def move_employee(
    employee_id: str,
    employee_data: EmployeeUpdate,
    db: Session = Depends(get_db),
    current_employee: Employee = Depends(
        require_permission("employee:update")
    )
):
    employee = db.query(Employee).filter(
        Employee.employee_id == employee_id
    ).first()

    if not employee:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    if not employee.is_active:
        raise HTTPException(
            status_code=400,
            detail="Cannot move an inactive employee"
        )

    manager = employee.manager

    if not manager:
        raise HTTPException(
            status_code=400,
            detail="Cannot move employee without an assigned manager"
        )

    if not manager.is_active:
        raise HTTPException(
            status_code=400,
            detail="Cannot move employee because their manager is inactive"
        )

    old_department = employee.department
    old_job_title = employee.job_title

    if (
        old_department == employee_data.department
        and old_job_title == employee_data.job_title
    ):
        raise HTTPException(
            status_code=400,
            detail="Employee department and job title are unchanged"
        )

    employee.department = employee_data.department
    employee.job_title = employee_data.job_title

    created_reviews = []

    for role in employee.roles:
        existing_review = db.query(AccessReview).filter(
            AccessReview.employee_id == employee.employee_id,
            AccessReview.role_id == role.id,
            AccessReview.reviewer_id == manager.employee_id,
            AccessReview.decision == "PENDING"
        ).first()

        if existing_review:
            continue

        new_review = AccessReview(
            employee_id=employee.employee_id,
            role_id=role.id,
            reviewer_id=manager.employee_id,
            decision="PENDING"
        )

        db.add(new_review)
        created_reviews.append(role.name)

    db.commit()
    db.refresh(employee)

    create_audit_log(
        db=db,
        actor_employee_id=current_employee.employee_id,
        action="EMPLOYEE_MOVED",
        resource=employee.employee_id,
        details=(
            f"Department: {old_department} -> {employee.department}; "
            f"Job title: {old_job_title} -> {employee.job_title}; "
            f"Existing roles preserved. "
            f"Access reviews assigned to manager {manager.employee_id}. "
            f"Pending reviews created for: "
            f"{', '.join(created_reviews) if created_reviews else 'No new reviews'}"
        ),
        status="SUCCESS"
    )

    return {
        "message": (
            "Employee moved successfully. "
            "Existing roles were preserved pending manager access review."
        ),
        "employee_id": employee.employee_id,
        "department": employee.department,
        "job_title": employee.job_title,
        "reviews_created": len(created_reviews),
        "roles_under_review": created_reviews,
        "reviewer_id": manager.employee_id
    }


@router.patch(
    "/{employee_id}/manager",
    response_model=EmployeeResponse
)
def reassign_employee_manager(
    employee_id: str,
    manager_id: int,
    db: Session = Depends(get_db),
    current_employee: Employee = Depends(
        require_permission("employee:update")
    )
):
    employee = db.query(Employee).filter(
        Employee.employee_id == employee_id
    ).first()

    if not employee:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    if not employee.is_active:
        raise HTTPException(
            status_code=400,
            detail="Cannot reassign manager for an inactive employee"
        )

    new_manager = db.query(Employee).filter(
        Employee.id == manager_id
    ).first()

    if not new_manager:
        raise HTTPException(
            status_code=404,
            detail="Assigned manager not found"
        )

    if not new_manager.is_active:
        raise HTTPException(
            status_code=400,
            detail="Cannot assign an inactive manager"
        )

    if employee.id == new_manager.id:
        raise HTTPException(
            status_code=400,
            detail="Employee cannot be their own manager"
        )

    # Prevent circular reporting relationships.
    current_manager = new_manager

    while current_manager is not None:
        if current_manager.id == employee.id:
            raise HTTPException(
                status_code=400,
                detail="Circular manager assignment is not allowed"
            )

        current_manager = current_manager.manager

    old_manager_id = (
        employee.manager.employee_id
        if employee.manager
        else "Not assigned"
    )

    if employee.manager_id == new_manager.id:
        raise HTTPException(
            status_code=400,
            detail="Employee already has this manager"
        )

    employee.manager_id = new_manager.id

    db.commit()
    db.refresh(employee)

    create_audit_log(
        db=db,
        actor_employee_id=current_employee.employee_id,
        action="EMPLOYEE_MANAGER_REASSIGNED",
        resource=employee.employee_id,
        details=(
            f"Manager changed from {old_manager_id} "
            f"to {new_manager.employee_id}"
        ),
        status="SUCCESS"
    )

    return employee


@router.patch("/{employee_id}/deactivate")
def deactivate_employee(
    employee_id: str,
    db: Session = Depends(get_db),
    current_employee: Employee = Depends(
        require_permission("employee:deactivate")
    )
):
    employee = db.query(Employee).filter(
        Employee.employee_id == employee_id
    ).first()

    if not employee:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    if not employee.is_active:
        raise HTTPException(
            status_code=400,
            detail="Employee is already inactive"
        )

    # Prevent deactivation when active direct reports exist.
    active_reports = db.query(Employee).filter(
        Employee.manager_id == employee.id,
        Employee.is_active.is_(True)
    ).all()

    if active_reports:
        report_ids = [
            report.employee_id for report in active_reports
        ]

        raise HTTPException(
            status_code=400,
            detail=(
                "Cannot deactivate this employee because they have "
                "active direct reports. Reassign these employees first: "
                + ", ".join(report_ids)
            )
        )

    removed_roles = [role.name for role in employee.roles]

    employee.is_active = False
    employee.roles.clear()

    db.commit()

    create_audit_log(
        db=db,
        actor_employee_id=current_employee.employee_id,
        action="EMPLOYEE_DEACTIVATED",
        resource=employee.employee_id,
        details=(
            "Employee deactivated. Revoked roles: "
            + ", ".join(removed_roles)
        ),
        status="SUCCESS"
    )

    return {
        "message": "Employee deactivated successfully",
        "employee_id": employee.employee_id,
        "revoked_roles": removed_roles
    }
