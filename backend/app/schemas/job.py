from pydantic import BaseModel, HttpUrl
from typing import Optional, Literal
from datetime import date


class JobCreate(BaseModel):

    company_name: str

    job_title: str

    job_description: Optional[str] = None

    location: Optional[str] = None

    job_type: Optional[
        Literal["Internship", "Full-Time", "Contract"]
    ] = None

    min_cgpa: Optional[float] = None

    max_cgpa: Optional[float] = None

    experience_required: Optional[str] = None

    application_url: Optional[HttpUrl] = None

    application_deadline: Optional[date] = None

    source: Optional[str] = None


class JobResponse(BaseModel):

    job_id: int

    company_name: str

    job_title: str

    job_description: Optional[str] = None

    location: Optional[str] = None

    job_type: Optional[str] = None

    min_cgpa: Optional[float] = None

    max_cgpa: Optional[float] = None

    experience_required: Optional[str] = None

    application_url: Optional[str] = None

    application_deadline: Optional[date] = None

    source: Optional[str] = None

    class Config:
        from_attributes = True