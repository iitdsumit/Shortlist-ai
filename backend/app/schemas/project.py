from pydantic import BaseModel
from typing import Optional


class ProjectCreate(BaseModel):

    project_name: str

    description: Optional[str] = None

    technologies: Optional[str] = None

    project_url: Optional[str] = None


class ProjectResponse(BaseModel):

    project_id: int

    student_id: int

    project_name: str

    description: Optional[str] = None

    technologies: Optional[str] = None

    project_url: Optional[str] = None

    class Config:
        from_attributes = True
