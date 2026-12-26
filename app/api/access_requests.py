
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import insert
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_employee, require_permission
from app.models.access_request import AccessRequest
from app.models.employee import Employee
from app.models.role import Role
from app.models.employee_role import employee_roles
from app.schemas.access_request import (
    AccessRequestCreate,
    AccessRequestReview,
    AccessRequestResponse
)
from app.services.audit_service import create_audit_log

router = APIRouter(
    prefix="/access-requests",
    tags=["Access Requests"]
)


@router.post(
    "/",
    response_model=AccessRequestResponse,
    status_code=201
)
def create_access_request(
    request_data: AccessRequestCreate,
    db: Session = Depends(get_db),
    current_employee: Employee = Depends(get_current_employee)
):
    employee = db.query(Employee).filter(
        Employee.employee_id == current_employee.employee_id
    ).first()

    if not employee or not employee.is_active:
        raise HTTPException(
            status_code=400,
            detail="Active employee account required"
        )

    role = db.query(Role).filter(
        Role.id == request_data.role_id
    ).first()

    if not role:
        raise HTTPException(
            status_code=404,
            detail="Role not found"
        )

    if role in employee.roles:
        raise HTTPException(
            status_code=409,
            detail="Employee already has this role"
        )

    existing_request = db.query(AccessRequest).filter(
        AccessRequest.employee_id == employee.employee_id,
        AccessRequest.role_id == request_data.role_id,
        AccessRequest.status == "PENDING"
    ).first()

    if existing_request:
        raise HTTPException(
            status_code=409,
            detail="A pending request already exists for this role"
        )

    new_request = AccessRequest(
        employee_id=employee.employee_id,
        role_id=request_data.role_id,
        justification=request_data.justification
    )

    db.add(new_request)
    db.commit()
    db.refresh(new_request)

    create_audit_log(
        db=db,
        actor_employee_id=current_employee.employee_id,
        action="ACCESS_REQUEST_CREATED",
        resource=f"access_request:{new_request.id}",
        details=(
            f"Requested role '{role.name}'. "
            f"Justification: {request_data.justification}"
        ),
        status="SUCCESS"
    )

    return new_request


@router.get(
    "/",
    response_model=list[AccessRequestResponse]
)
def get_access_requests(
    db: Session = Depends(get_db),
    current_employee: Employee = Depends(
        require_permission("access:approve")
    )
):
    return db.query(AccessRequest).order_by(
        AccessRequest.created_at.desc()
    ).all()


@router.post(
    "/{request_id}/review",
    response_model=AccessRequestResponse
)
def review_access_request(
    request_id: int,
    review_data: AccessRequestReview,
    db: Session = Depends(get_db),
    reviewer: Employee = Depends(
        require_permission("access:approve")
    )
):
    if not reviewer.is_active:
        raise HTTPException(
            status_code=403,
            detail="Inactive employees cannot review access requests"
        )

    access_request = db.query(AccessRequest).filter(
        AccessRequest.id == request_id
    ).first()

    if not access_request:
        raise HTTPException(
            status_code=404,
            detail="Access request not found"
        )

    if access_request.status != "PENDING":
        raise HTTPException(
            status_code=400,
            detail="This request has already been reviewed"
        )

    if reviewer.employee_id == access_request.employee_id:
        raise HTTPException(
            status_code=403,
            detail="Employees cannot approve their own access requests"
        )

    role = db.query(Role).filter(
        Role.id == access_request.role_id
    ).first()

    if not role:
        raise HTTPException(
            status_code=404,
            detail="Requested role not found"
        )

    employee = db.query(Employee).filter(
        Employee.employee_id == access_request.employee_id
    ).first()

    if not employee or not employee.is_active:
        raise HTTPException(
            status_code=400,
            detail="Requested employee is missing or inactive"
        )

    if review_data.decision == "APPROVED":
        if role not in employee.roles:
            db.execute(
                insert(employee_roles).values(
                    employee_id=employee.id,
                    role_id=role.id,
                    assignment_source="APPROVED_REQUEST"
                )
            )

            db.expire(employee, ["roles"])

    access_request.status = review_data.decision
    access_request.reviewed_by = reviewer.employee_id
    access_request.reviewed_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(access_request)

    create_audit_log(
        db=db,
        actor_employee_id=reviewer.employee_id,
        action=f"ACCESS_REQUEST_{review_data.decision}",
        resource=f"access_request:{access_request.id}",
        details=(
            f"Reviewer {reviewer.employee_id} "
            f"{review_data.decision.lower()} "
            f"role request {role.name} "
            f"for employee {employee.employee_id}"
        ),
        status="SUCCESS"
    )

    return access_request
