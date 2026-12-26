
from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog


def create_audit_log(
    db: Session,
    actor_employee_id: str | None,
    action: str,
    resource: str,
    details: str | None,
    status: str
):
    audit_entry = AuditLog(
        actor_employee_id=actor_employee_id,
        action=action,
        resource=resource,
        details=details,
        status=status
    )

    db.add(audit_entry)
    db.commit()
    db.refresh(audit_entry)

    return audit_entry
