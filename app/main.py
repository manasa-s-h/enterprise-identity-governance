
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.database import Base, engine
from app.api.keycloak_auth import router as keycloak_auth_router

import os
from dotenv import load_dotenv
from starlette.middleware.sessions import SessionMiddleware

load_dotenv()

# Models
from app.models.employee import Employee
from app.models.role import Role
from app.models.permission import Permission
from app.models.audit_log import AuditLog
from app.models.access_request import AccessRequest
from app.models.access_review import AccessReview
from app.models.auth_session import AuthSession

# API routers
from app.api.employees import router as employee_router
from app.api.roles import router as role_router
from app.api.permissions import router as permission_router
from app.api.role_permissions import router as role_permission_router
from app.api.permission_checks import router as permission_check_router
from app.api.audit_logs import router as audit_log_router
from app.api.access_requests import router as access_request_router
from app.api.zero_trust import router as zero_trust_router
from app.api.access_reviews import router as access_review_router
from app.api.auth import router as auth_router


# Create database tables
Base.metadata.create_all(bind=engine)


# Initialize FastAPI
app = FastAPI(
    title="Enterprise Identity Governance & Zero Trust Platform",
    description="Enterprise identity lifecycle and access governance platform",
    version="1.0.0"
)

# Configure temporary OAuth session middleware
SESSION_SECRET_KEY = os.getenv("SESSION_SECRET_KEY")

if not SESSION_SECRET_KEY:
    raise RuntimeError("SESSION_SECRET_KEY is not configured.")

app.add_middleware(
    SessionMiddleware,
    secret_key=SESSION_SECRET_KEY,
    session_cookie="identityguard_oauth_state",
    max_age=600,
    same_site="lax",
    https_only=False,  # Local HTTP development only
)

# Configure CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register API routes
app.include_router(employee_router)
app.include_router(role_router)
app.include_router(permission_router)
app.include_router(role_permission_router)
app.include_router(permission_check_router)
app.include_router(audit_log_router)
app.include_router(access_request_router)
app.include_router(zero_trust_router)
app.include_router(access_review_router)
app.include_router(auth_router)
app.include_router(keycloak_auth_router)


@app.get("/")
def root():
    return {
        "message": "Enterprise Identity Governance Platform is running!",
        "status": "healthy"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "identity-governance-api"
    }
