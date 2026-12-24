from sqlalchemy import Column, Integer, String, ForeignKey, Enum
from sqlalchemy.orm import relationship

from app.database import Base


class Skill(Base):

    __tablename__ = "skills"

    skill_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    student_id = Column(
        Integer,
        ForeignKey("students.student_id", ondelete="CASCADE"),
        nullable=False
    )

    skill_name = Column(
        String(100),
        nullable=False
    )

    proficiency = Column(
        Enum(
            "Beginner",
            "Intermediate",
            "Advanced"
        )
    )

    student = relationship(
        "Student",
        back_populates="skills"
    )