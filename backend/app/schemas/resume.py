from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ResumeResponse(BaseModel):

    resume_id: int

    student_id: int

    file_name: Optional[str] = None

    uploaded_at: Optional[datetime] = None

    class Config:
        from_attributes = True
