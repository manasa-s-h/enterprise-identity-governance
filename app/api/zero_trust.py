
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_employee
from app.models.employee import Employee
from app.policies.zero_trust import evaluate_zero_trust
from app.services.audit_service import create_audit_log

router = APIRouter(
    prefix="/zero-trust",
    tags=["Zero Trust Security"]
)


@router.get("/evaluate/{required_permission}")
def evaluate_employee_access(
    required_permission: str,
    device_trusted: bool = True,
    risk_level: str = "LOW",
    db: Session = Depends(get_db),
    current_employee: Employee = Depends(get_current_employee)
):
    employee = db.query(Employee).filter(
        Employee.employee_id == current_employee.employee_id
    ).first()

    result = evaluate_zero_trust(
        employee=employee,
        required_permission=required_permission,
        device_trusted=device_trusted,
        risk_level=risk_level
    )

    create_audit_log(
        db=db,
        actor_employee_id=current_employee.employee_id,
        action=f"ZERO_TRUST_{result['decision']}",
        resource=f"permission:{required_permission}",
        details=(
            f"{result['reason']}; "
            f"device_trusted={device_trusted}; "
            f"risk_level={risk_level.upper()}"
        ),
        status=result["decision"]
    )

    return {
        "employee_id": employee.employee_id,
        "employee_name": (
            f"{employee.first_name} {employee.last_name}"
        ),
        "required_permission": required_permission,
        "device_trusted": device_trusted,
        "risk_level": risk_level.upper(),
        "decision": result["decision"],
        "reason": result["reason"]
    }
