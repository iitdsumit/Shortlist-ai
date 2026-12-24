from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional


class StudentCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    cgpa: float = Field(gt=0, le=10)

    branch: Optional[str] = None
    college: Optional[str] = None
    graduation_year: Optional[int] = None


class StudentResponse(BaseModel):
    student_id: int
    name: str
    email: EmailStr
    cgpa: float

    branch: Optional[str] = None
    college: Optional[str] = None
    graduation_year: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)