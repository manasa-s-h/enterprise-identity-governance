
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import (
    verify_password,
    create_access_token
)
from app.models.employee import Employee
from app.schemas.auth import TokenResponse


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post("/login", response_model=TokenResponse)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    # Find employee using employee ID.
    employee = db.query(Employee).filter(
        Employee.employee_id == form_data.username
    ).first()

    # Verify employee exists and is active.
    if not employee or not employee.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid employee ID or password"
        )

    # Verify that a password has been configured.
    if not employee.password_hash:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Password has not been configured"
        )

    # Verify the submitted password.
    if not verify_password(
        form_data.password,
        employee.password_hash
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid employee ID or password"
        )

    # Generate JWT token.
    access_token = create_access_token(
        data={"sub": employee.employee_id}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }
