
from getpass import getpass

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.employee import Employee
from app.models.role import Role
from app.models.permission import Permission


def main():
    db = SessionLocal()

    try:
        employee_id = "ADMIN001"
        email = "admin001@example.com"

        existing = db.query(Employee).filter(
            (Employee.employee_id == employee_id) |
            (Employee.email == email)
        ).first()

        if existing:
            print("Admin test account already exists.")
            return

        admin_role = db.query(Role).filter(
            Role.name == "Admin"
        ).first()

        if not admin_role:
            print("Admin role not found. Account not created.")
            return

        required_permissions = {
            "role:create",
            "role:view",
            "role:assign"
        }

        assigned_permissions = {
            permission.name
            for permission in admin_role.permissions
        }

        if not required_permissions.issubset(assigned_permissions):
            print("Admin role is missing required permissions.")
            return

        password = getpass("Enter password for ADMIN001: ")
        confirm = getpass("Confirm password: ")

        if len(password) < 12:
            print("Password must contain at least 12 characters.")
            return

        if password != confirm:
            print("Passwords do not match.")
            return

        admin = Employee(
            employee_id=employee_id,
            first_name="Platform",
            last_name="Administrator",
            email=email,
            password_hash=hash_password(password),
            department="IT",
            job_title="Platform Administrator",
            is_active=True
        )

        admin.roles.append(admin_role)

        db.add(admin)
        db.commit()

        print("Admin test account created successfully.")
        print("Employee ID: ADMIN001")
        print("Assigned role: Admin")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
