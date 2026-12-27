
import os
import httpx
from dotenv import load_dotenv
import hashlib
import secrets
load_dotenv()
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.core.token_encryption import encrypt_token, decrypt_token
from app.models.auth_session import AuthSession

SESSION_DURATION_HOURS = 8


def hash_session_id(session_id: str) -> str:
    """Hash the raw session ID before storing it."""
    return hashlib.sha256(session_id.encode()).hexdigest()


def create_auth_session(
    db: Session,
    employee_id: int,
    token_data: dict,
) -> tuple[str, AuthSession]:
    """Create a server-side session and return its raw cookie ID."""

    raw_session_id = secrets.token_urlsafe(32)

    now = datetime.now(timezone.utc)

    expires_in = int(token_data.get("expires_in", 300))

    session = AuthSession(
        session_id_hash=hash_session_id(raw_session_id),
        employee_id=employee_id,
        access_token_encrypted=encrypt_token(token_data["access_token"]),
        refresh_token_encrypted=(
            encrypt_token(token_data["refresh_token"])
            if token_data.get("refresh_token")
            else None
        ),
        id_token_encrypted=(
            encrypt_token(token_data["id_token"])
            if token_data.get("id_token")
            else None
        ),
        token_expires_at=now + timedelta(seconds=expires_in),
        created_at=now,
        expires_at=now + timedelta(hours=SESSION_DURATION_HOURS),
    )

    db.add(session)
    db.commit()
    db.refresh(session)

    return raw_session_id, session


def get_auth_session(
    db: Session,
    raw_session_id: str,
) -> AuthSession | None:
    """Find a valid server-side session using its cookie ID."""

    session_hash = hash_session_id(raw_session_id)

    session = (
        db.query(AuthSession)
        .filter(AuthSession.session_id_hash == session_hash)
        .first()
    )

    if not session:
        return None

    now = datetime.now(timezone.utc)

    expires_at = session.expires_at

    # Handle databases that return a naive datetime.
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if expires_at <= now:
        db.delete(session)
        db.commit()
        return None

    return session


def delete_auth_session(
    db: Session,
    raw_session_id: str,
) -> bool:
    """Delete a session when the user logs out."""

    session = get_auth_session(db, raw_session_id)

    if not session:
        return False

    db.delete(session)
    db.commit()

    return True

def get_session_tokens(session: AuthSession) -> dict:
    """Decrypt tokens from a valid server-side session."""

    return {
        "access_token": decrypt_token(
            session.access_token_encrypted
        ),
        "refresh_token": (
            decrypt_token(session.refresh_token_encrypted)
            if session.refresh_token_encrypted
            else None
        ),
        "id_token": (
            decrypt_token(session.id_token_encrypted)
            if session.id_token_encrypted
            else None
        ),
    }


async def refresh_keycloak_session(
    db: Session,
    session: AuthSession,
) -> AuthSession:
    """Refresh Keycloak tokens and update the stored session."""

    tokens = get_session_tokens(session)
    refresh_token = tokens.get("refresh_token")

    if not refresh_token:
        raise ValueError("No refresh token is available for this session.")

    issuer = os.getenv("KEYCLOAK_ISSUER")
    client_id = os.getenv("KEYCLOAK_BFF_CLIENT_ID")
    client_secret = os.getenv("KEYCLOAK_BFF_CLIENT_SECRET")

    if not issuer or not client_id or not client_secret:
        raise RuntimeError("Keycloak BFF configuration is incomplete.")

    token_url = (
        f"{issuer}/protocol/openid-connect/token"
    )

    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.post(
            token_url,
            data={
                "grant_type": "refresh_token",
                "client_id": client_id,
                "client_secret": client_secret,
                "refresh_token": refresh_token,
            },
            headers={
                "Content-Type": "application/x-www-form-urlencoded"
            },
        )

    if response.status_code != 200:
        raise ValueError(
            "Keycloak session refresh failed. Please sign in again."
        )

    new_tokens = response.json()


    if not isinstance(new_tokens, dict) or not new_tokens.get("access_token"):
        raise ValueError(
              "Keycloak returned an invalid token response. Please sign in again."
        )

    now = datetime.now(timezone.utc)

    session.access_token_encrypted = encrypt_token(
        new_tokens["access_token"]
    )

    if new_tokens.get("refresh_token"):
        session.refresh_token_encrypted = encrypt_token(
            new_tokens["refresh_token"]
        )

    if new_tokens.get("id_token"):
        session.id_token_encrypted = encrypt_token(
            new_tokens["id_token"]
        )

    session.token_expires_at = now + timedelta(
        seconds=int(new_tokens.get("expires_in", 300))
    )

    db.commit()
    db.refresh(session)

    return session
