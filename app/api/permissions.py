
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_permission
from app.models.employee import Employee
from app.models.permission import Permission
from app.schemas.permission import (
    PermissionCreate,
    PermissionResponse
)


router = APIRouter(
    prefix="/permissions",
    tags=["Permission Management"]
)


@router.post("/", response_model=PermissionResponse, status_code=201)
def create_permission(
    permission_data: PermissionCreate,
    db: Session = Depends(get_db),
    current_employee: Employee = Depends(
        require_permission("permission:manage")
    )
):
    existing_permission = db.query(Permission).filter(
        Permission.name == permission_data.name
    ).first()

    if existing_permission:
        raise HTTPException(
            status_code=409,
            detail="Permission already exists"
        )

    new_permission = Permission(
        name=permission_data.name,
        description=permission_data.description
    )

    db.add(new_permission)
    db.commit()
    db.refresh(new_permission)

    return new_permission


@router.get("/", response_model=list[PermissionResponse])
def get_permissions(
    db: Session = Depends(get_db),
    current_employee: Employee = Depends(
        require_permission("permission:view")
    )
):
    return db.query(Permission).all()


@router.get("/{permission_id}", response_model=PermissionResponse)
def get_permission(
    permission_id: int,
    db: Session = Depends(get_db),
    current_employee: Employee = Depends(
        require_permission("permission:view")
    )
):
    permission = db.query(Permission).filter(
        Permission.id == permission_id
    ).first()

    if not permission:
        raise HTTPException(
            status_code=404,
            detail="Permission not found"
        )

    return permission
