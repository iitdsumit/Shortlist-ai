from sqlalchemy import Column, Integer, String, DECIMAL, TIMESTAMP
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class Student(Base):

    __tablename__ = "students"

    # Primary Key
    student_id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    name = Column(
        String(100),
        nullable=False
    )

    email = Column(
        String(150),
        unique=True,
        nullable=False
    )

    password_hash = Column(
        String(255),
        nullable=False
    )

    cgpa = Column(
        DECIMAL(3, 2),
        nullable=False
    )

    branch = Column(String(100))

    college = Column(String(150))

    graduation_year = Column(Integer)

    created_at = Column(
        TIMESTAMP,
        server_default=func.current_timestamp()
    )

    # Relationships
    skills = relationship(
        "Skill",
        back_populates="student",
        cascade="all, delete-orphan"
    )

    projects = relationship(
        "Project",
        back_populates="student",
        cascade="all, delete-orphan"
    )

    resumes = relationship(
        "Resume",
        back_populates="student",
        cascade="all, delete-orphan"
    )

    applications = relationship(
        "Application",
        back_populates="student"
    )

