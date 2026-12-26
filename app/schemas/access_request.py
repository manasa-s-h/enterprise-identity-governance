
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict


class AccessRequestCreate(BaseModel):
    role_id: int
    justification: str


class AccessRequestReview(BaseModel):
    decision: Literal["APPROVED", "REJECTED"]


class AccessRequestResponse(BaseModel):
    id: int
    employee_id: str
    role_id: int
    justification: str
    status: str
    reviewed_by: str | None
    created_at: datetime
    reviewed_at: datetime | None

    model_config = ConfigDict(from_attributes=True)
