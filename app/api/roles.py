
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_permission
from app.models.role import Role
from app.models.employee import Employee
from app.schemas.role import RoleCreate, RoleResponse
from app.services.audit_service import create_audit_log


router = APIRouter(
    prefix="/roles",
    tags=["Role Management"]
)


@router.post("/", response_model=RoleResponse, status_code=201)
def create_role(
    role_data: RoleCreate,
    db: Session = Depends(get_db),
    current_employee: Employee = Depends(
        require_permission("role:create")
    )
):
    existing_role = db.query(Role).filter(
        Role.name == role_data.name
    ).first()

    if existing_role:
        raise HTTPException(
            status_code=409,
            detail="Role already exists"
        )

    new_role = Role(**role_data.model_dump())

    db.add(new_role)
    db.commit()
    db.refresh(new_role)

    create_audit_log(
        db=db,
        actor_employee_id=current_employee.employee_id,
        action="ROLE_CREATED",
        resource=f"role:{new_role.id}",
        details=f"Role '{new_role.name}' created",
        status="SUCCESS"
    )

    return new_role


@router.get("/", response_model=list[RoleResponse])
def get_roles(
    db: Session = Depends(get_db),
    current_employee: Employee = Depends(
        require_permission("role:view")
    )
):
    return db.query(Role).all()


@router.get("/{role_id}", response_model=RoleResponse)
def get_role(
    role_id: int,
    db: Session = Depends(get_db),
    current_employee: Employee = Depends(
        require_permission("role:view")
    )
):
    role = db.query(Role).filter(
        Role.id == role_id
    ).first()

    if not role:
        raise HTTPException(
            status_code=404,
            detail="Role not found"
        )

    return role


@router.post("/assign/{employee_id}/{role_id}")
def assign_role(
    employee_id: str,
    role_id: int,
    db: Session = Depends(get_db),
    current_employee: Employee = Depends(
        require_permission("role:assign")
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
            detail="Cannot assign a role to an inactive employee"
        )

    role = db.query(Role).filter(
        Role.id == role_id
    ).first()

    if not role:
        raise HTTPException(
            status_code=404,
            detail="Role not found"
        )

    if role in employee.roles:
        raise HTTPException(
            status_code=409,
            detail="Role already assigned to employee"
        )

    employee.roles.append(role)

    db.commit()

    create_audit_log(
        db=db,
        actor_employee_id=current_employee.employee_id,
        action="ROLE_ASSIGNED",
        resource=f"employee:{employee.employee_id}",
        details=(
            f"Role '{role.name}' assigned to employee "
            f"{employee.first_name} {employee.last_name}"
        ),
        status="SUCCESS"
    )

    return {
        "message": "Role assigned successfully",
        "employee_id": employee_id,
        "role": role.name
    }


@router.delete("/assign/{employee_id}/{role_id}")
def remove_role(
    employee_id: str,
    role_id: int,
    db: Session = Depends(get_db),
    current_employee: Employee = Depends(
        require_permission("role:assign")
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

    role = db.query(Role).filter(
        Role.id == role_id
    ).first()

    if not role:
        raise HTTPException(
            status_code=404,
            detail="Role not found"
        )

    if role not in employee.roles:
        raise HTTPException(
            status_code=409,
            detail="Role is not assigned to this employee"
        )

    employee.roles.remove(role)

    db.commit()

    create_audit_log(
        db=db,
        actor_employee_id=current_employee.employee_id,
        action="ROLE_REMOVED",
        resource=f"employee:{employee.employee_id}",
        details=(
            f"Role '{role.name}' removed from employee "
            f"{employee.first_name} {employee.last_name}"
        ),
        status="SUCCESS"
    )

    return {
        "message": "Role removed successfully",
        "employee_id": employee_id,
        "role": role.name
    }


@router.get("/employee/{employee_id}")
def get_employee_roles(
    employee_id: str,
    db: Session = Depends(get_db),
    current_employee: Employee = Depends(
        require_permission("role:view")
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

    return {
        "employee_id": employee.employee_id,
        "employee_name": (
            f"{employee.first_name} {employee.last_name}"
        ),
        "roles": [
            {
                "id": role.id,
                "name": role.name,
                "description": role.description
            }
            for role in employee.roles
        ]
    }
