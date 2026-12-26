
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_employee, require_permission
from app.models.access_review import AccessReview
from app.models.employee import Employee
from app.models.role import Role
from app.schemas.access_review import (
    AccessReviewCreate,
    AccessReviewDecision,
    AccessReviewResponse
)
from app.services.audit_service import create_audit_log

router = APIRouter(
    prefix="/access-reviews",
    tags=["Access Reviews"]
)


@router.post(
    "/",
    response_model=AccessReviewResponse,
    status_code=201
)
def create_access_review(
    review_data: AccessReviewCreate,
    db: Session = Depends(get_db),
    reviewer: Employee = Depends(
        require_permission("access:review")
    )
):
    employee = db.query(Employee).filter(
        Employee.employee_id == review_data.employee_id
    ).first()

    if not employee:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    if not employee.is_active:
        raise HTTPException(
            status_code=400,
            detail="Cannot review access for an inactive employee"
        )

    if reviewer.employee_id == employee.employee_id:
        raise HTTPException(
            status_code=403,
            detail="Employees cannot review their own access"
        )

    role = db.query(Role).filter(
        Role.id == review_data.role_id
    ).first()

    if not role:
        raise HTTPException(
            status_code=404,
            detail="Role not found"
        )

    if role not in employee.roles:
        raise HTTPException(
            status_code=400,
            detail="Employee does not currently have this role"
        )

    existing_review = db.query(AccessReview).filter(
        AccessReview.employee_id == employee.employee_id,
        AccessReview.role_id == role.id,
        AccessReview.reviewer_id == reviewer.employee_id,
        AccessReview.decision == "PENDING"
    ).first()

    if existing_review:
        raise HTTPException(
            status_code=409,
            detail="A pending review already exists"
        )

    new_review = AccessReview(
        employee_id=employee.employee_id,
        role_id=role.id,
        reviewer_id=reviewer.employee_id
    )

    db.add(new_review)
    db.commit()
    db.refresh(new_review)

    create_audit_log(
        db=db,
        actor_employee_id=reviewer.employee_id,
        action="ACCESS_REVIEW_CREATED",
        resource=f"access_review:{new_review.id}",
        details=(
            f"Created access review for employee "
            f"{employee.employee_id}, role {role.name}"
        ),
        status="SUCCESS"
    )

    return new_review


@router.get(
    "/",
    response_model=list[AccessReviewResponse]
)
def get_access_reviews(
    db: Session = Depends(get_db),
    current_employee: Employee = Depends(
        require_permission("access:review")
    )
):
    return db.query(AccessReview).filter(
        AccessReview.reviewer_id == current_employee.employee_id
    ).order_by(
        AccessReview.created_at.desc()
    ).all()


@router.post(
    "/{review_id}/decision",
    response_model=AccessReviewResponse
)
def decide_access_review(
    review_id: int,
    decision_data: AccessReviewDecision,
    db: Session = Depends(get_db),
    reviewer: Employee = Depends(
        require_permission("access:review")
    )
):
    review = db.query(AccessReview).filter(
        AccessReview.id == review_id
    ).first()

    if not review:
        raise HTTPException(
            status_code=404,
            detail="Access review not found"
        )

    if review.reviewer_id != reviewer.employee_id:
        raise HTTPException(
            status_code=403,
            detail="You are not the assigned reviewer for this access review"
        )

    if review.decision != "PENDING":
        raise HTTPException(
            status_code=400,
            detail="This access review has already been completed"
        )

    if decision_data.decision not in ["APPROVED", "REVOKED"]:
        raise HTTPException(
            status_code=400,
            detail="Decision must be APPROVED or REVOKED"
        )

    employee = db.query(Employee).filter(
        Employee.employee_id == review.employee_id
    ).first()

    role = db.query(Role).filter(
        Role.id == review.role_id
    ).first()

    if not employee or not role:
        raise HTTPException(
            status_code=404,
            detail="Employee or role not found"
        )

    if not employee.is_active:
        raise HTTPException(
            status_code=400,
            detail="Cannot review access for an inactive employee"
        )

    if decision_data.decision == "REVOKED":
        if role in employee.roles:
            employee.roles.remove(role)

    review.decision = decision_data.decision
    review.comments = decision_data.comments
    review.reviewed_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(review)

    create_audit_log(
        db=db,
        actor_employee_id=reviewer.employee_id,
        action=f"ACCESS_REVIEW_{decision_data.decision}",
        resource=f"access_review:{review.id}",
        details=(
            f"Reviewer {reviewer.employee_id} "
            f"{decision_data.decision.lower()} "
            f"role {role.name} for employee {employee.employee_id}. "
            f"Comments: {decision_data.comments or 'None'}"
        ),
        status="SUCCESS"
    )

    return review
