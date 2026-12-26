
from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Table,
    func
)

from app.core.database import Base


employee_roles = Table(
    "employee_roles",
    Base.metadata,

    Column(
        "employee_id",
        Integer,
        ForeignKey("employees.id"),
        primary_key=True
    ),

    Column(
        "role_id",
        Integer,
        ForeignKey("roles.id"),
        primary_key=True
    ),

    Column(
        "assignment_source",
        String(30),
        nullable=False,
        server_default="MANUAL"
    ),

    Column(
        "assigned_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )
)
