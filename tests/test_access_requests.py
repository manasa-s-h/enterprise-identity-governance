
import pytest
from fastapi import HTTPException

from app.core.security import get_current_employee
from app.models.employee import Employee
from app.models.role import Role
from app.models.permission import Permission


def authenticate_as(client, employee):
    def override_current_employee():
        return employee

    client.app.dependency_overrides[get_current_employee] = (
        override_current_employee
    )


def test_create_access_request(client, db_session):
    employee = Employee(
        employee_id="REQ001",
        first_name="Alice",
        last_name="Johnson",
        email="alice.req@example.com",
        department="IT",
        job_title="IAM Engineer",
        is_active=True
    )

    role = Role(
        name="Test Cloud Engineer",
        description="Test role"
    )

    db_session.add_all([employee, role])
    db_session.commit()

    authenticate_as(client, employee)

    response = client.post(
        "/access-requests/",
        json={
            "role_id": role.id,
            "justification": "I need cloud access for my project."
        }
    )

    assert response.status_code == 201
    assert response.json()["status"] == "PENDING"
    assert response.json()["employee_id"] == "REQ001"


def test_duplicate_pending_request_rejected(client, db_session):
    employee = Employee(
        employee_id="REQ002",
        first_name="Bob",
        last_name="Smith",
        email="bob.req@example.com",
        department="IT",
        job_title="Developer",
        is_active=True
    )

    role = Role(
        name="Test Database Admin",
        description="Database access"
    )

    db_session.add_all([employee, role])
    db_session.commit()

    authenticate_as(client, employee)

    request_data = {
        "role_id": role.id,
        "justification": "Database access required."
    }

    first_response = client.post(
        "/access-requests/",
        json=request_data
    )

    second_response = client.post(
        "/access-requests/",
        json=request_data
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_unauthorized_employee_cannot_approve_request(
    client,
    db_session
):
    employee = Employee(
        employee_id="REQ003",
        first_name="Charlie",
        last_name="Brown",
        email="charlie.req@example.com",
        department="IT",
        job_title="Developer",
        is_active=True
    )

    reviewer = Employee(
        employee_id="REQ004",
        first_name="David",
        last_name="Wilson",
        email="david.req@example.com",
        department="IT",
        job_title="Employee",
        is_active=True
    )

    role = Role(
        name="Test Security Admin",
        description="Security administration"
    )

    db_session.add_all([employee, reviewer, role])
    db_session.commit()

    authenticate_as(client, employee)

    request_response = client.post(
        "/access-requests/",
        json={
            "role_id": role.id,
            "justification": "Security access required."
        }
    )

    assert request_response.status_code == 201

    request_id = request_response.json()["id"]

    # Authenticate as the reviewer who has no approval permission.
    authenticate_as(client, reviewer)

    approval_response = client.post(
        f"/access-requests/{request_id}/review",
        json={
            "decision": "APPROVED"
        }
    )

    assert approval_response.status_code == 403
    assert "permission" in approval_response.json()["detail"].lower()


def test_manager_can_approve_access_request(client, db_session):
    employee = Employee(
        employee_id="REQ005",
        first_name="Emily",
        last_name="Davis",
        email="emily.req@example.com",
        department="Cloud",
        job_title="Cloud Engineer",
        is_active=True
    )

    manager = Employee(
        employee_id="REQ006",
        first_name="Michael",
        last_name="Brown",
        email="michael.req@example.com",
        department="IT",
        job_title="Manager",
        is_active=True
    )

    role = Role(
        name="Test DevOps Engineer",
        description="DevOps access"
    )

    permission = Permission(
        name="access:approve",
        description="Allows approval of access requests"
    )

    manager_role = Role(
        name="Test Approval Manager",
        description="Manager with approval permission"
    )

    manager_role.permissions.append(permission)
    manager.roles.append(manager_role)

    db_session.add_all([
        employee,
        manager,
        role,
        permission,
        manager_role
    ])

    db_session.commit()

    authenticate_as(client, employee)

    request_response = client.post(
        "/access-requests/",
        json={
            "role_id": role.id,
            "justification": "DevOps access required."
        }
    )

    assert request_response.status_code == 201

    request_id = request_response.json()["id"]

    authenticate_as(client, manager)

    approval_response = client.post(
        f"/access-requests/{request_id}/review",
        json={
            "decision": "APPROVED"
        }
    )

    assert approval_response.status_code == 200
    assert approval_response.json()["status"] == "APPROVED"
    assert approval_response.json()["reviewed_by"] == "REQ006"

    db_session.refresh(employee)

    assert role in employee.roles
