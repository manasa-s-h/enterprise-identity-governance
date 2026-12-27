
import os

import jwt
from dotenv import load_dotenv
from jwt import PyJWKClient
from jwt.exceptions import InvalidTokenError, PyJWKClientError

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.employee import Employee


# Load environment variables.
load_dotenv()


# ============================================================
# Keycloak configuration
# ============================================================

KEYCLOAK_ISSUER = os.getenv("KEYCLOAK_ISSUER")
KEYCLOAK_CLIENT_ID = os.getenv("KEYCLOAK_CLIENT_ID")

if not KEYCLOAK_ISSUER or not KEYCLOAK_CLIENT_ID:
    raise RuntimeError(
        "KEYCLOAK_ISSUER and KEYCLOAK_CLIENT_ID must be configured."
    )

KEYCLOAK_JWKS_URL = (
    f"{KEYCLOAK_ISSUER}/protocol/openid-connect/certs"
)


# Retrieve Keycloak's public signing keys.
jwks_client = PyJWKClient(KEYCLOAK_JWKS_URL)


# Extract Bearer tokens from requests.
keycloak_oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/auth/login"
)


# ============================================================
# Keycloak employee authentication
# ============================================================

def get_current_keycloak_employee(
    token: str = Depends(keycloak_oauth2_scheme),
    db: Session = Depends(get_db)
) -> Employee:

    try:
        # Read the token header.
        header = jwt.get_unverified_header(token)

        # Only allow RS256-signed tokens.
        if header.get("alg") != "RS256":
            raise InvalidTokenError(
                "Unsupported token algorithm"
            )

        # Retrieve the public signing key from Keycloak.
        signing_key = jwks_client.get_signing_key_from_jwt(
            token
        )

        # Validate signature, issuer, expiration, and audience.
        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            issuer=KEYCLOAK_ISSUER,
            audience=KEYCLOAK_CLIENT_ID
        )

        # Confirm this is an access token.
        if payload.get("typ") != "Bearer":
            raise InvalidTokenError(
                "Not an access token"
            )

        # Confirm the authorized client.
        if payload.get("azp") != KEYCLOAK_CLIENT_ID:
            raise InvalidTokenError(
                "Unexpected authorized client"
            )

        # Read the employee ID from the Keycloak username.
        employee_id = payload.get("preferred_username")

        if not employee_id:
            raise InvalidTokenError(
                "Employee username is missing"
            )

    except (
        InvalidTokenError,
        PyJWKClientError,
        ValueError
    ) as exc:

        # Diagnostic logging: never print the actual token.
        print(
            "Keycloak token validation failed:",
            type(exc).__name__,
            str(exc)
        )

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired Keycloak token",
            headers={
                "WWW-Authenticate": "Bearer"
            }
        )

    # ========================================================
    # Map Keycloak user to the PostgreSQL employee
    # ========================================================

    employee = db.query(Employee).filter(
         func.lower(Employee.employee_id) == 
    employee_id.lower()
    ).first()

    if not employee or not employee.is_active:
        print(
            "Keycloak employee lookup failed:",
            employee_id
        )

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Employee not found or inactive",
            headers={
                "WWW-Authenticate": "Bearer"
            }
        )

    return employee
