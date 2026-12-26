from sqlalchemy.orm import Session

from app.models.employee import Employee


def has_permission(
    db: Session,
    employee_id: str,
    permission_name: str
) -> bool:

    employee = db.query(Employee).filter(
        Employee.employee_id == employee_id
    ).first()

    if not employee or not employee.is_active:
        return False

    for role in employee.roles:
        for permission in role.permissions:
            if permission.name == permission_name:
                return True

    return False