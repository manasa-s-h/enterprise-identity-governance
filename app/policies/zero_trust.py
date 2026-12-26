
from app.models.employee import Employee


def evaluate_zero_trust(
    employee: Employee,
    required_permission: str,
    device_trusted: bool = True,
    risk_level: str = "LOW"
):
    """
    Evaluate access using identity, permission,
    device trust, and risk level.
    """

    if not employee or not employee.is_active:
        return {
            "decision": "DENY",
            "reason": "Employee is inactive or does not exist"
        }

    has_permission = any(
        permission.name == required_permission
        for role in employee.roles
        for permission in role.permissions
    )

    if not has_permission:
        return {
            "decision": "DENY",
            "reason": "Required permission not found"
        }

    if not device_trusted:
        return {
            "decision": "DENY",
            "reason": "Device is not trusted"
        }

    if risk_level.upper() not in ["LOW", "MEDIUM", "HIGH"]:
        return {
            "decision": "DENY",
            "reason": "Invalid risk level"
        }

    if risk_level.upper() == "HIGH":
        return {
            "decision": "DENY",
            "reason": "High-risk access attempt detected"
        }

    return {
        "decision": "ALLOW",
        "reason": "Identity, permission, device, and risk checks passed"
    }
