
from app.models.employee import Employee
from app.models.role import Role
from app.models.permission import Permission
from app.policies.zero_trust import evaluate_zero_trust


def test_zero_trust_allows_authorized_employee(db_session):
    employee = Employee(
        employee_id="ZT001",
        first_name="Alice",
        last_name="Johnson",
        email="alice.zt@example.com",
        department="IT",
        job_title="IAM Engineer"
    )

    role = Role(
        name="ZT Test Admin",
        description="Test administrator role"
    )

    permission = Permission(
        name="employee:view",
        description="Allows viewing employees"
    )

    role.permissions.append(permission)
    employee.roles.append(role)

    db_session.add(employee)
    db_session.commit()

    result = evaluate_zero_trust(
        employee=employee,
        required_permission="employee:view",
        device_trusted=True,
        risk_level="LOW"
    )

    assert result["decision"] == "ALLOW"


def test_zero_trust_denies_missing_permission(db_session):
    employee = Employee(
        employee_id="ZT002",
        first_name="Bob",
        last_name="Smith",
        email="bob.zt@example.com",
        department="IT",
        job_title="Developer"
    )

    db_session.add(employee)
    db_session.commit()

    result = evaluate_zero_trust(
        employee=employee,
        required_permission="admin:delete"
    )

    assert result["decision"] == "DENY"
    assert result["reason"] == "Required permission not found"


def test_zero_trust_denies_untrusted_device(db_session):
    employee = Employee(
        employee_id="ZT003",
        first_name="Charlie",
        last_name="Brown",
        email="charlie.zt@example.com",
        department="Security",
        job_title="Security Analyst"
    )

    role = Role(name="ZT Device Test Role")
    permission = Permission(name="security:view")

    role.permissions.append(permission)
    employee.roles.append(role)

    db_session.add(employee)
    db_session.commit()

    result = evaluate_zero_trust(
        employee=employee,
        required_permission="security:view",
        device_trusted=False,
        risk_level="LOW"
    )

    assert result["decision"] == "DENY"
    assert result["reason"] == "Device is not trusted"


def test_zero_trust_denies_high_risk_access(db_session):
    employee = Employee(
        employee_id="ZT004",
        first_name="David",
        last_name="Wilson",
        email="david.zt@example.com",
        department="IT",
        job_title="Manager"
    )

    role = Role(name="ZT Risk Test Role")
    permission = Permission(name="access:approve")

    role.permissions.append(permission)
    employee.roles.append(role)

    db_session.add(employee)
    db_session.commit()

    result = evaluate_zero_trust(
        employee=employee,
        required_permission="access:approve",
        device_trusted=True,
        risk_level="HIGH"
    )

    assert result["decision"] == "DENY"
    assert result["reason"] == "High-risk access attempt detected"


def test_zero_trust_denies_inactive_employee(db_session):
    employee = Employee(
        employee_id="ZT005",
        first_name="Emily",
        last_name="Davis",
        email="emily.zt@example.com",
        department="IT",
        job_title="Employee",
        is_active=False
    )

    db_session.add(employee)
    db_session.commit()

    result = evaluate_zero_trust(
        employee=employee,
        required_permission="employee:view"
    )

    assert result["decision"] == "DENY"
    assert result["reason"] == "Employee is inactive or does not exist"
