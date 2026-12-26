
from pydantic import BaseModel, EmailStr, ConfigDict


class EmployeeCreate(BaseModel):
    employee_id: str
    first_name: str
    last_name: str
    email: EmailStr
    department: str
    job_title: str
    manager_id: int | None = None


class EmployeeResponse(BaseModel):
    id: int
    employee_id: str
    first_name: str
    last_name: str
    email: EmailStr
    department: str
    job_title: str
    is_active: bool
    manager_id: int | None = None

    model_config = ConfigDict(from_attributes=True)


class EmployeeUpdate(BaseModel):
    department: str
    job_title: str


class DirectReportResponse(BaseModel):
    id: int
    employee_id: str
    first_name: str
    last_name: str
    department: str
    job_title: str
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
