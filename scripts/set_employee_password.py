
from getpass import getpass

from app.core.database import SessionLocal
from app.core.security import hash_password

# Import all related models so SQLAlchemy can configure relationships.
from app.models.employee import Employee
from app.models.role import Role
from app.models.permission import Permission


def main():
    db = SessionLocal()

    try:
        employee_id = input("Enter employee ID: ").strip()

        employee = db.query(Employee).filter(
            Employee.employee_id == employee_id
        ).first()

        if not employee:
            print("Employee not found.")
            return

        if not employee.is_active:
            print("Cannot set a password for an inactive employee.")
            return

        password = getpass("Enter new password: ")
        confirm_password = getpass("Confirm password: ")

        if len(password) < 12:
            print("Password must contain at least 12 characters.")
            return

        if password != confirm_password:
            print("Passwords do not match.")
            return

        employee.password_hash = hash_password(password)

        db.commit()

        print(
            f"Password configured for {employee.employee_id}."
        )

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
