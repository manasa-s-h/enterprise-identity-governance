
from pydantic import BaseModel


class TokenResponse(BaseModel):
    access_token: str
    token_type: str


class LoginResponse(BaseModel):
    message: str
    access_token: str
    token_type: str
    employee_id: str
