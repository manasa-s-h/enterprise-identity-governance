
from app.models.employee import Employee
from app.models.role import Role
from app.models.permission import Permission
from app.models.access_review import AccessReview
from app.core.security import get_current_employee


def setup_test_admin(client, db_session, permissions):
    admin = Employee(
        employee_id="TESTADMIN",
        first_name="Test",
        last_name="Admin",
        email="testadmin@example.com",
        department="IT",
        job_title="Administrator",
        is_active=True,
    )

    admin_role = Role(
        name="Test Admin",
        description="Test administrator role",
    )

    employee_role = Role(
        name="Employee",
        description="Default employee role",
    )

    db_session.add_all([admin, admin_role, employee_role])
    db_session.flush()

    for permission_name in permissions:
        permission = db_session.query(Permission).filter(
            Permission.name == permission_name
        ).first()

        if not permission:
            permission = Permission(
                name=permission_name,
                description=f"{permission_name} permission",
            )
            db_session.add(permission)

        admin_role.permissions.append(permission)

    admin.roles.append(admin_role)
    db_session.commit()

    client.app.dependency_overrides[get_current_employee] = lambda: admin

    return admin


def create_active_manager(db_session, employee_id="TESTMANAGER"):
    manager = Employee(
        employee_id=employee_id,
        first_name="Test",
        last_name="Manager",
        email=f"{employee_id.lower()}@example.com",
        department="IT",
        job_title="Manager",
        is_active=True,
    )

    db_session.add(manager)
    db_session.commit()

    return manager


def create_employee_through_api(
    client,
    employee_id,
    email,
    manager_id,
):
    return client.post(
        "/employees/",
        json={
            "employee_id": employee_id,
            "first_name": "Test",
            "last_name": "Employee",
            "email": email,
            "department": "IT",
            "job_title": "Engineer",
            "manager_id": manager_id,
        },
    )


def test_create_employee(client, db_session):
    setup_test_admin(client, db_session, ["employee:create"])

    response = client.post(
        "/employees/",
        json={
            "employee_id": "EMP100",
            "first_name": "John",
            "last_name": "Doe",
            "email": "john.doe@example.com",
            "department": "Engineering",
            "job_title": "Software Engineer",
        },
    )

    assert response.status_code == 201
    assert response.json()["employee_id"] == "EMP100"


def test_duplicate_employee_rejected(client, db_session):
    setup_test_admin(client, db_session, ["employee:create"])

    payload = {
        "employee_id": "EMP101",
        "first_name": "John",
        "last_name": "Doe",
        "email": "john101@example.com",
        "department": "Engineering",
        "job_title": "Software Engineer",
    }

    first_response = client.post("/employees/", json=payload)
    second_response = client.post("/employees/", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_deactivate_employee(client, db_session):
    setup_test_admin(
        client,
        db_session,
        ["employee:create", "employee:deactivate"],
    )

    create_response = client.post(
        "/employees/",
        json={
            "employee_id": "EMP102",
            "first_name": "Jane",
            "last_name": "Doe",
            "email": "jane102@example.com",
            "department": "Engineering",
            "job_title": "Engineer",
        },
    )

    assert create_response.status_code == 201

    response = client.patch("/employees/EMP102/deactivate")

    assert response.status_code == 200
    assert response.json()["employee_id"] == "EMP102"

    employee = db_session.query(Employee).filter(
        Employee.employee_id == "EMP102"
    ).first()

    assert employee.is_active is False


def test_deactivate_employee_revokes_roles(client, db_session):
    setup_test_admin(
        client,
        db_session,
        ["employee:create", "employee:deactivate"],
    )

    create_response = client.post(
        "/employees/",
        json={
            "employee_id": "EMP103",
            "first_name": "Alex",
            "last_name": "Smith",
            "email": "alex103@example.com",
            "department": "Engineering",
            "job_title": "Engineer",
        },
    )

    assert create_response.status_code == 201

    employee = db_session.query(Employee).filter(
        Employee.employee_id == "EMP103"
    ).first()

    assert len(employee.roles) > 0

    response = client.patch("/employees/EMP103/deactivate")

    assert response.status_code == 200

    db_session.refresh(employee)

    assert employee.is_active is False
    assert len(employee.roles) == 0


def test_move_employee_creates_pending_access_review(client, db_session):
    setup_test_admin(
        client,
        db_session,
        ["employee:create", "employee:update"],
    )

    manager = create_active_manager(db_session)

    create_response = create_employee_through_api(
        client,
        "EMP104",
        "emp104@example.com",
        manager.id,
    )

    assert create_response.status_code == 201

    response = client.patch(
        "/employees/EMP104/move",
        json={
            "department": "Cloud Security",
            "job_title": "IAM Engineer",
        },
    )

    assert response.status_code == 200
    assert response.json()["reviews_created"] == 1

    review = db_session.query(AccessReview).filter(
        AccessReview.employee_id == "EMP104"
    ).first()

    assert review is not None
    assert review.decision == "PENDING"
    assert review.reviewer_id == manager.employee_id


def test_move_employee_preserves_existing_roles(client, db_session):
    setup_test_admin(
        client,
        db_session,
        ["employee:create", "employee:update"],
    )

    manager = create_active_manager(db_session)

    create_response = create_employee_through_api(
        client,
        "EMP105",
        "emp105@example.com",
        manager.id,
    )

    assert create_response.status_code == 201

    employee = db_session.query(Employee).filter(
        Employee.employee_id == "EMP105"
    ).first()

    original_role_ids = {role.id for role in employee.roles}

    response = client.patch(
        "/employees/EMP105/move",
        json={
            "department": "Cloud Security",
            "job_title": "Security Engineer",
        },
    )

    assert response.status_code == 200

    db_session.refresh(employee)

    updated_role_ids = {role.id for role in employee.roles}

    assert updated_role_ids == original_role_ids


def test_move_employee_prevents_duplicate_pending_reviews(
    client,
    db_session,
):
    setup_test_admin(
        client,
        db_session,
        ["employee:create", "employee:update"],
    )

    manager = create_active_manager(db_session)

    create_response = create_employee_through_api(
        client,
        "EMP106",
        "emp106@example.com",
        manager.id,
    )

    assert create_response.status_code == 201

    first_response = client.patch(
        "/employees/EMP106/move",
        json={
            "department": "Cloud Security",
            "job_title": "IAM Engineer",
        },
    )

    assert first_response.status_code == 200

    second_response = client.patch(
        "/employees/EMP106/move",
        json={
            "department": "Engineering",
            "job_title": "Senior Engineer",
        },
    )

    assert second_response.status_code == 200
    assert second_response.json()["reviews_created"] == 0


def test_move_inactive_employee_rejected(client, db_session):
    setup_test_admin(
        client,
        db_session,
        ["employee:create", "employee:update", "employee:deactivate"],
    )

    create_response = client.post(
        "/employees/",
        json={
            "employee_id": "EMP107",
            "first_name": "Inactive",
            "last_name": "Employee",
            "email": "inactive107@example.com",
            "department": "IT",
            "job_title": "Engineer",
        },
    )

    assert create_response.status_code == 201

    deactivate_response = client.patch(
        "/employees/EMP107/deactivate"
    )

    assert deactivate_response.status_code == 200

    response = client.patch(
        "/employees/EMP107/move",
        json={
            "department": "Engineering",
            "job_title": "Senior Engineer",
        },
    )

    assert response.status_code == 400


def test_move_employee_unchanged_details_rejected(client, db_session):
    setup_test_admin(
        client,
        db_session,
        ["employee:create", "employee:update"],
    )

    manager = create_active_manager(db_session)

    create_response = create_employee_through_api(
        client,
        "EMP108",
        "emp108@example.com",
        manager.id,
    )

    assert create_response.status_code == 201

    response = client.patch(
        "/employees/EMP108/move",
        json={
            "department": "IT",
            "job_title": "Engineer",
        },
    )

    assert response.status_code == 400


def test_move_employee_without_roles(client, db_session):
    setup_test_admin(
        client,
        db_session,
        ["employee:create", "employee:update"],
    )

    manager = create_active_manager(db_session)

    response = client.post(
        "/employees/",
        json={
            "employee_id": "EMP109",
            "first_name": "No",
            "last_name": "Role",
            "email": "norole109@example.com",
            "department": "IT",
            "job_title": "Engineer",
            "manager_id": manager.id,
        },
    )

    assert response.status_code == 201

    employee = db_session.query(Employee).filter(
        Employee.employee_id == "EMP109"
    ).first()

    employee.roles.clear()
    db_session.commit()

    move_response = client.patch(
        "/employees/EMP109/move",
        json={
            "department": "Engineering",
            "job_title": "Engineer II",
        },
    )

    assert move_response.status_code == 200
    assert move_response.json()["reviews_created"] == 0


def test_create_employee_with_nonexistent_manager_rejected(
    client,
    db_session,
):
    setup_test_admin(client, db_session, ["employee:create"])

    response = client.post(
        "/employees/",
        json={
            "employee_id": "EMP110",
            "first_name": "Test",
            "last_name": "Employee",
            "email": "emp110@example.com",
            "department": "IT",
            "job_title": "Engineer",
            "manager_id": 99999,
        },
    )

    assert response.status_code == 404


def test_create_employee_with_inactive_manager_rejected(
    client,
    db_session,
):
    setup_test_admin(
        client,
        db_session,
        ["employee:create", "employee:deactivate"],
    )

    manager = create_active_manager(db_session, "INACTIVEMANAGER")

    manager.is_active = False
    db_session.commit()

    response = client.post(
        "/employees/",
        json={
            "employee_id": "EMP111",
            "first_name": "Test",
            "last_name": "Employee",
            "email": "emp111@example.com",
            "department": "IT",
            "job_title": "Engineer",
            "manager_id": manager.id,
        },
    )

    assert response.status_code == 400


def test_reassign_employee_manager_successfully(client, db_session):
    setup_test_admin(
        client,
        db_session,
        ["employee:create", "employee:update"],
    )

    old_manager = create_active_manager(db_session, "OLDMANAGER")
    new_manager = create_active_manager(db_session, "NEWMANAGER")

    create_response = create_employee_through_api(
        client,
        "EMP112",
        "emp112@example.com",
        old_manager.id,
    )

    assert create_response.status_code == 201

    response = client.patch(
        "/employees/EMP112/manager",
        params={"manager_id": new_manager.id},
    )

    assert response.status_code == 200

    employee = db_session.query(Employee).filter(
        Employee.employee_id == "EMP112"
    ).first()

    assert employee.manager_id == new_manager.id


def test_reassign_employee_to_nonexistent_manager_rejected(
    client,
    db_session,
):
    setup_test_admin(
        client,
        db_session,
        ["employee:create", "employee:update"],
    )

    manager = create_active_manager(db_session, "MANAGER113")

    create_employee_through_api(
        client,
        "EMP113",
        "emp113@example.com",
        manager.id,
    )

    response = client.patch(
        "/employees/EMP113/manager",
        params={"manager_id": 99999},
    )

    assert response.status_code == 404


def test_reassign_employee_to_inactive_manager_rejected(
    client,
    db_session,
):
    setup_test_admin(
        client,
        db_session,
        ["employee:create", "employee:update"],
    )

    old_manager = create_active_manager(db_session, "OLDMANAGER114")
    new_manager = create_active_manager(db_session, "NEWMANAGER114")

    create_employee_through_api(
        client,
        "EMP114",
        "emp114@example.com",
        old_manager.id,
    )

    new_manager.is_active = False
    db_session.commit()

    response = client.patch(
        "/employees/EMP114/manager",
        params={"manager_id": new_manager.id},
    )

    assert response.status_code == 400


def test_employee_cannot_be_own_manager(client, db_session):
    setup_test_admin(
        client,
        db_session,
        ["employee:create", "employee:update"],
    )

    manager = create_active_manager(db_session, "MANAGER115")

    create_employee_through_api(
        client,
        "EMP115",
        "emp115@example.com",
        manager.id,
    )

    employee = db_session.query(Employee).filter(
        Employee.employee_id == "EMP115"
    ).first()

    response = client.patch(
        "/employees/EMP115/manager",
        params={"manager_id": employee.id},
    )

    assert response.status_code == 400


def test_reassign_employee_to_same_manager_rejected(client, db_session):
    setup_test_admin(
        client,
        db_session,
        ["employee:create", "employee:update"],
    )

    manager = create_active_manager(db_session, "MANAGER116")

    create_employee_through_api(
        client,
        "EMP116",
        "emp116@example.com",
        manager.id,
    )

    response = client.patch(
        "/employees/EMP116/manager",
        params={"manager_id": manager.id},
    )

    assert response.status_code == 400


def test_direct_circular_manager_assignment_rejected(
    client,
    db_session,
):
    setup_test_admin(
        client,
        db_session,
        ["employee:create", "employee:update"],
    )

    manager = create_active_manager(db_session, "MANAGER117")

    create_employee_through_api(
        client,
        "EMP117",
        "emp117@example.com",
        manager.id,
    )

    employee = db_session.query(Employee).filter(
        Employee.employee_id == "EMP117"
    ).first()

    response = client.patch(
        "/employees/MANAGER117/manager",
        params={"manager_id": employee.id},
    )

    assert response.status_code == 400


def test_indirect_circular_manager_assignment_rejected(
    client,
    db_session,
):
    setup_test_admin(
        client,
        db_session,
        ["employee:create", "employee:update"],
    )

    manager_a = create_active_manager(db_session, "MANAGERA118")

    create_employee_through_api(
        client,
        "EMP118",
        "emp118@example.com",
        manager_a.id,
    )

    employee_b = db_session.query(Employee).filter(
        Employee.employee_id == "EMP118"
    ).first()

    create_response = client.post(
        "/employees/",
        json={
            "employee_id": "EMP119",
            "first_name": "Test",
            "last_name": "Employee",
            "email": "emp119@example.com",
            "department": "IT",
            "job_title": "Engineer",
            "manager_id": employee_b.id,
        },
    )

    assert create_response.status_code == 201

    employee_c = db_session.query(Employee).filter(
        Employee.employee_id == "EMP119"
    ).first()

    response = client.patch(
        "/employees/MANAGERA118/manager",
        params={"manager_id": employee_c.id},
    )

    assert response.status_code == 400


def test_deactivate_manager_with_active_direct_reports_rejected(
    client,
    db_session,
):
    setup_test_admin(
        client,
        db_session,
        ["employee:create", "employee:deactivate"],
    )

    manager = create_active_manager(db_session, "MANAGER120")

    create_employee_through_api(
        client,
        "EMP120",
        "emp120@example.com",
        manager.id,
    )

    response = client.patch(
        "/employees/MANAGER120/deactivate"
    )

    assert response.status_code == 400
    assert "active direct reports" in response.json()["detail"]


def test_deactivate_manager_after_reassigning_direct_reports(
    client,
    db_session,
):
    setup_test_admin(
        client,
        db_session,
        ["employee:create", "employee:update", "employee:deactivate"],
    )

    old_manager = create_active_manager(db_session, "OLDMANAGER121")
    new_manager = create_active_manager(db_session, "NEWMANAGER121")

    create_employee_through_api(
        client,
        "EMP121",
        "emp121@example.com",
        old_manager.id,
    )

    reassign_response = client.patch(
        "/employees/EMP121/manager",
        params={"manager_id": new_manager.id},
    )

    assert reassign_response.status_code == 200

    response = client.patch(
        "/employees/OLDMANAGER121/deactivate"
    )

    assert response.status_code == 200

    db_session.refresh(old_manager)

    assert old_manager.is_active is False


def test_get_employee_direct_reports(client, db_session):
    setup_test_admin(
        client,
        db_session,
        ["employee:create", "employee:view"],
    )

    manager = create_active_manager(db_session, "MANAGER122")

    first_report = create_employee_through_api(
        client,
        "EMP122",
        "emp122@example.com",
        manager.id,
    )

    second_report = create_employee_through_api(
        client,
        "EMP123",
        "emp123@example.com",
        manager.id,
    )

    assert first_report.status_code == 201
    assert second_report.status_code == 201

    response = client.get(
        "/employees/MANAGER122/direct-reports"
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 2

    employee_ids = {employee["employee_id"] for employee in data}

    assert employee_ids == {"EMP122", "EMP123"}

    for employee in data:
        assert employee["is_active"] is True
        assert employee["department"] == "IT"


def test_get_employee_direct_reports_returns_empty_list(
    client,
    db_session,
):
    setup_test_admin(
        client,
        db_session,
        ["employee:create", "employee:view"],
    )

    create_active_manager(db_session, "MANAGER124")

    response = client.get(
        "/employees/MANAGER124/direct-reports"
    )

    assert response.status_code == 200
    assert response.json() == []


def test_get_employee_direct_reports_employee_not_found(
    client,
    db_session,
):
    setup_test_admin(
        client,
        db_session,
        ["employee:view"],
    )

    response = client.get(
        "/employees/DOESNOTEXIST/direct-reports"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Employee not found"
