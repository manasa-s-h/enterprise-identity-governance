
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse, RedirectResponse
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.keycloak_oauth import oauth
from app.core.auth_sessions import (
    create_auth_session,
    delete_auth_session,
    get_auth_session,
)
from app.models.employee import Employee


router = APIRouter(
    prefix="/auth/keycloak",
    tags=["Keycloak Authentication"]
)


@router.get("/login")
async def keycloak_login(request: Request):
    """Redirect the user to Keycloak for authentication."""

    redirect_uri = request.url_for("keycloak_callback")

    return await oauth.keycloak.authorize_redirect(
        request,
        redirect_uri
    )


@router.get("/callback", name="keycloak_callback")
async def keycloak_callback(
    request: Request,
    db: Session = Depends(get_db)
):
    """Handle Keycloak authentication and create a server-side session."""

    try:
        token = await oauth.keycloak.authorize_access_token(request)

        userinfo = token.get("userinfo")

        if not userinfo:
            userinfo = await oauth.keycloak.userinfo(token=token)

        employee_id = userinfo.get("preferred_username")

        if not employee_id:
            raise HTTPException(
                status_code=401,
                detail="Employee identity not found in Keycloak."
            )

        employee = db.query(Employee).filter(
            func.lower(Employee.employee_id) == employee_id.lower()
        ).first()

        if not employee or not employee.is_active:
            raise HTTPException(
                status_code=403,
                detail="Employee is not authorized to access IdentityGuard."
            )

        raw_session_id, session = create_auth_session(
            db=db,
            employee_id=employee.id,
            token_data=token
        )

        response = RedirectResponse(
            url="http://localhost:5173",
            status_code=303
        )

        response.set_cookie(
            key="identityguard_session",
            value=raw_session_id,
            httponly=True,
            secure=False,
            samesite="lax",
            max_age=8 * 60 * 60,
            path="/"
        )

        return response

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Keycloak authentication failed. Please sign in again."
        )


@router.post("/logout")
def keycloak_logout(
    request: Request,
    db: Session = Depends(get_db)
):
    """Delete the server-side session and clear the browser cookie."""

    raw_session_id = request.cookies.get("identityguard_session")

    if raw_session_id:
        delete_auth_session(
            db=db,
            raw_session_id=raw_session_id
        )

    response = JSONResponse(
        content={"message": "IdentityGuard session logged out successfully."}
    )

    response.delete_cookie(
        key="identityguard_session",
        path="/",
        httponly=True,
        secure=False,
        samesite="lax"
    )

    return response
@router.get("/session")
def check_keycloak_session(
    request: Request,
    db: Session = Depends(get_db)
):
    """Check whether the browser has a valid BFF session."""

    raw_session_id = request.cookies.get("identityguard_session")

    if not raw_session_id:
        raise HTTPException(
            status_code=401,
            detail="No active session."
        )

    auth_session = get_auth_session(
        db=db,
        raw_session_id=raw_session_id
    )

    if not auth_session:
        raise HTTPException(
            status_code=401,
            detail="Session expired or invalid."
        )

    employee = db.query(Employee).filter(
        Employee.id == auth_session.employee_id
    ).first()

    if not employee or not employee.is_active:
        delete_auth_session(
            db=db,
            raw_session_id=raw_session_id
        )
        raise HTTPException(
            status_code=401,
            detail="Employee not found or inactive."
        )

    return {
        "authenticated": True,
        "employee_id": employee.employee_id
    }