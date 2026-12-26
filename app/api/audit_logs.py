
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_permission
from app.models.employee import Employee
from app.models.audit_log import AuditLog
from app.schemas.audit_log import AuditLogResponse

router = APIRouter(
    prefix="/audit-logs",
    tags=["Audit Logging"]
)


@router.get("/", response_model=list[AuditLogResponse])
def get_audit_logs(
    db: Session = Depends(get_db),
    current_employee: Employee = Depends(
        require_permission("audit:view")
    )
):
    return db.query(AuditLog).order_by(
        AuditLog.created_at.desc()
    ).all()


@router.get(
    "/{employee_id}",
    response_model=list[AuditLogResponse]
)
def get_employee_audit_logs(
    employee_id: str,
    db: Session = Depends(get_db),
    current_employee: Employee = Depends(
        require_permission("audit:view")
    )
):
    return db.query(AuditLog).filter(
        AuditLog.actor_employee_id == employee_id
    ).order_by(
        AuditLog.created_at.desc()
    ).all()
