from pydantic import BaseModel
from typing import Literal, Optional
from datetime import datetime


class ApplicationCreate(BaseModel):

    job_id: int


class ApplicationStatusUpdate(BaseModel):

    application_status: Literal[
        "Saved",
        "Applied",
        "Interview",
        "Rejected",
        "Selected"
    ]


class ApplicationResponse(BaseModel):

    application_id: int

    student_id: int

    job_id: int

    application_status: str

    applied_at: Optional[datetime] = None

    class Config:
        from_attributes = True