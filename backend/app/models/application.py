from sqlalchemy import Column, Integer, ForeignKey, Enum, TIMESTAMP, Boolean, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class Application(Base):

    __tablename__ = "applications"

    application_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    student_id = Column(
        Integer,
        ForeignKey("students.student_id", ondelete="CASCADE"),
        nullable=False
    )

    job_id = Column(
        Integer,
        ForeignKey("jobs.job_id", ondelete="CASCADE"),
        nullable=False
    )

    application_status = Column(
        Enum(
            "Saved",
            "Applied",
            "Interview",
            "Rejected",
            "Selected"
        ),
        default="Saved"
    )

    applied_at = Column(
        TIMESTAMP,
        server_default=func.current_timestamp()
    )

    interview_call_received = Column(Boolean, default=False, nullable=False, server_default="0")

    submitted_at = Column(TIMESTAMP, nullable=True)

    interview_call_received_at = Column(TIMESTAMP, nullable=True)

    outcome_updated_at = Column(TIMESTAMP, nullable=True)

    outcome_notes = Column(Text, nullable=True)

    student = relationship(
        "Student",
        back_populates="applications"
    )

    job = relationship("Job")
