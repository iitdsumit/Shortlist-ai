from pydantic import BaseModel
from typing import Optional, Literal


class SkillCreate(BaseModel):

    skill_name: str

    proficiency: Optional[Literal["Beginner", "Intermediate", "Advanced"]] = None


class SkillResponse(BaseModel):

    skill_id: int

    student_id: int

    skill_name: str

    proficiency: Optional[str] = None

    class Config:
        from_attributes = True
