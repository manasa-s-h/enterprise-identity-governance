
import os
from datetime import datetime, timedelta, timezone

from dotenv import load_dotenv
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.auth_sessions import (
    get_auth_session,
    refresh_keycloak_session,
)
from app.models.employee import Employee


load_dotenv()


# ============================================================
# IdentityGuard JWT configuration
# ============================================================

SECRET_KEY = os.getenv("JWT_SECRET_KEY")

if not SECRET_KEY:
    raise RuntimeError("JWT_SECRET_KEY is not configured.")

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

BFF_SESSION_COOKIE = "identityguard_session"


# ============================================================
# Password hashing
# ============================================================

pwd_context = CryptContext(
    schemes=["pbkdf2_sha256"],
    deprecated="auto"
)


# ============================================================
# OAuth2 token extraction
# ============================================================

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/auth/login",
    auto_error=False
)


# ============================================================
# Password functions
# ============================================================

def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


# ============================================================
# IdentityGuard JWT creation
# ============================================================

def create_access_token(data: dict) -> str:
    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    to_encode.update({"exp": expire})

    return jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


# ============================================================
# IdentityGuard JWT validation
# ============================================================

def verify_access_token(token: str) -> dict | None:
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        if not payload.get("sub"):
            return None

        return payload

    except JWTError:
        return None


# ============================================================
# Current employee authentication
#
# Supports:
# 1. IdentityGuard JWT (HS256)
# 2. Existing Keycloak Bearer JWT (RS256)
# 3. Keycloak BFF HttpOnly session cookie
# ============================================================

async def get_current_employee(
    request: Request,
    token: str | None = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> Employee:

    # --------------------------------------------------------
    # 1. Existing Bearer-token authentication
    # --------------------------------------------------------

    if token:

        # Try existing IdentityGuard JWT.
        payload = verify_access_token(token)

        if payload:
            employee_id = payload.get("sub")

            employee = db.query(Employee).filter(
                Employee.employee_id == employee_id
            ).first()

            if not employee or not employee.is_active:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Employee not found or inactive",
                    headers={"WWW-Authenticate": "Bearer"}
                )

            return employee

        # If local JWT validation fails, try existing Keycloak JWT.
        from app.core.keycloak_security import (
            get_current_keycloak_employee
        )

        return get_current_keycloak_employee(
            token=token,
            db=db
        )

    # --------------------------------------------------------
    # 2. Keycloak BFF cookie authentication
    # --------------------------------------------------------

    raw_session_id = request.cookies.get(BFF_SESSION_COOKIE)

    if not raw_session_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required."
        )

    auth_session = get_auth_session(
        db=db,
        raw_session_id=raw_session_id
    )

    if not auth_session:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expired or invalid. Please sign in again."
        )

    employee = db.query(Employee).filter(
        Employee.id == auth_session.employee_id
    ).first()

    if not employee or not employee.is_active:
        db.delete(auth_session)
        db.commit()

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Employee not found or inactive."
        )

    # --------------------------------------------------------
    # 3. Automatically refresh Keycloak access token
    # --------------------------------------------------------

    token_expires_at = auth_session.token_expires_at

    # Handle databases returning naive datetime values.
    if token_expires_at.tzinfo is None:
        token_expires_at = token_expires_at.replace(
            tzinfo=timezone.utc
        )

    refresh_threshold = datetime.now(timezone.utc) + timedelta(
        seconds=60
    )

    if token_expires_at <= refresh_threshold:
        try:
            await refresh_keycloak_session(
                db=db,
                session=auth_session
            )

        except Exception:
            db.delete(auth_session)
            db.commit()

            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Session refresh failed. Please sign in again."
            )

    return employee


# ============================================================
# Role-Based Access Control (RBAC)
# ============================================================

def require_permission(permission_name: str):
    async def permission_checker(
        current_employee: Employee = Depends(get_current_employee)
    ):
        has_permission = any(
            permission.name == permission_name
            for role in current_employee.roles
            for permission in role.permissions
        )

        if not has_permission:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission required: {permission_name}"
            )

        return current_employee

    return permission_checker
