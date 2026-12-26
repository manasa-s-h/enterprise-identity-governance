
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class AccessReviewCreate(BaseModel):
    employee_id: str
    role_id: int


class AccessReviewDecision(BaseModel):
    decision: Literal["APPROVED", "REVOKED"]
    comments: str | None = Field(default=None, max_length=1000)


class AccessReviewResponse(BaseModel):
    id: int
    employee_id: str
    role_id: int
    reviewer_id: str
    decision: str
    comments: str | None
    created_at: datetime
    reviewed_at: datetime | None

    model_config = ConfigDict(from_attributes=True)
