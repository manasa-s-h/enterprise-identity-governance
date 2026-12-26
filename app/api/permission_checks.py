
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_employee
from app.models.employee import Employee
from app.services.permission_service import has_permission

router = APIRouter(
    prefix="/permission-checks",
    tags=["Permission Enforcement"]
)


@router.get("/{permission_name}")
def check_employee_permission(
    permission_name: str,
    db: Session = Depends(get_db),
    current_employee: Employee = Depends(get_current_employee)
):
    allowed = has_permission(
        db,
        current_employee.employee_id,
        permission_name
    )

    return {
        "employee_id": current_employee.employee_id,
        "permission": permission_name,
        "allowed": allowed,
        "message": (
            "Access granted"
            if allowed
            else "Access denied"
        )
    }
