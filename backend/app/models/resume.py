from sqlalchemy import Column, Integer, String, ForeignKey, TIMESTAMP
from sqlalchemy.dialects.mysql import LONGTEXT
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class Resume(Base):

    __tablename__ = "resumes"

    resume_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    student_id = Column(
        Integer,
        ForeignKey("students.student_id", ondelete="CASCADE"),
        nullable=False
    )

    file_name = Column(String(255))

    file_path = Column(String(500))

    extracted_text = Column(LONGTEXT)

    uploaded_at = Column(
        TIMESTAMP,
        server_default=func.current_timestamp()
    )

    student = relationship(
        "Student",
        back_populates="resumes"
    )