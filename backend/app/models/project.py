from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


class Project(Base):

    __tablename__ = "projects"

    project_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    student_id = Column(
        Integer,
        ForeignKey("students.student_id", ondelete="CASCADE"),
        nullable=False
    )

    project_name = Column(
        String(200),
        nullable=False
    )

    description = Column(Text)

    technologies = Column(Text)

    project_url = Column(String(500))

    student = relationship(
        "Student",
        back_populates="projects"
    )