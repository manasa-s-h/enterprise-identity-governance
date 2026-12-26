from datetime import datetime
from pydantic import BaseModel, ConfigDict


class AuditLogResponse(BaseModel):
    id: int
    actor_employee_id: str | None
    action: str
    resource: str
    details: str | None
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)