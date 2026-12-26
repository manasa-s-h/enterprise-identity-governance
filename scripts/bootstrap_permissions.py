from app.core.database import SessionLocal
from app.models.employee import Employee
from app.models.permission import Permission
from app.models.role import Role


def main():
    db = SessionLocal()

    try:
        admin_role = db.query(Role).filter(
            Role.name == "Admin"
        ).first()

        if not admin_role:
            print("Admin role not found.")
            return

        permissions_to_create = [
            {
                "name": "permission:manage",
                "description": "Allows administrators to create and manage permissions"
            },
            {
                "name": "permission:view",
                "description": "Allows authorized users to view permissions"
            }
        ]

        for item in permissions_to_create:
            permission = db.query(Permission).filter(
                Permission.name == item["name"]
            ).first()

            if not permission:
                permission = Permission(**item)
                db.add(permission)
                db.flush()

            if permission not in admin_role.permissions:
                admin_role.permissions.append(permission)

        db.commit()

        print("Bootstrap completed successfully.")
        print("Both permissions are assigned to the Admin role.")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()