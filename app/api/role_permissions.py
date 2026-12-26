
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_permission
from app.models.employee import Employee
from app.models.role import Role
from app.models.permission import Permission
from app.schemas.role_permission import RolePermissionAssign

router = APIRouter(
    prefix="/role-permissions",
    tags=["Role Permission Management"]
)


# Assign a permission to a role
@router.post("/assign")
def assign_permission_to_role(
    assignment: RolePermissionAssign,
    db: Session = Depends(get_db),
    current_employee: Employee = Depends(
        require_permission("permission:manage")
    )
):
    role = db.query(Role).filter(
        Role.id == assignment.role_id
    ).first()

    if not role:
        raise HTTPException(
            status_code=404,
            detail="Role not found"
        )

    permission = db.query(Permission).filter(
        Permission.id == assignment.permission_id
    ).first()

    if not permission:
        raise HTTPException(
            status_code=404,
            detail="Permission not found"
        )

    if permission in role.permissions:
        raise HTTPException(
            status_code=409,
            detail="Permission already assigned to this role"
        )

    role.permissions.append(permission)
    db.commit()

    return {
        "message": "Permission assigned to role successfully",
        "role": role.name,
        "permission": permission.name
    }


# Remove a permission from a role
@router.delete("/{role_id}/{permission_id}")
def remove_permission_from_role(
    role_id: int,
    permission_id: int,
    db: Session = Depends(get_db),
    current_employee: Employee = Depends(
        require_permission("permission:manage")
    )
):
    role = db.query(Role).filter(
        Role.id == role_id
    ).first()

    if not role:
        raise HTTPException(
            status_code=404,
            detail="Role not found"
        )

    permission = db.query(Permission).filter(
        Permission.id == permission_id
    ).first()

    if not permission:
        raise HTTPException(
            status_code=404,
            detail="Permission not found"
        )

    if permission not in role.permissions:
        raise HTTPException(
            status_code=404,
            detail="Permission is not assigned to this role"
        )

    role.permissions.remove(permission)
    db.commit()

    return {
        "message": "Permission removed from role successfully",
        "role": role.name,
        "permission": permission.name
    }


# Get all permissions assigned to a role
@router.get("/{role_id}")
def get_role_permissions(
    role_id: int,
    db: Session = Depends(get_db),
    current_employee: Employee = Depends(
        require_permission("permission:view")
    )
):
    role = db.query(Role).filter(
        Role.id == role_id
    ).first()

    if not role:
        raise HTTPException(
            status_code=404,
            detail="Role not found"
        )

    return {
        "role_id": role.id,
        "role_name": role.name,
        "permissions": [
            {
                "id": permission.id,
                "name": permission.name,
                "description": permission.description
            }
            for permission in role.permissions
        ]
    }
