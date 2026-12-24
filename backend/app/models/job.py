from sqlalchemy import Column, Integer, String, Text, DECIMAL
from sqlalchemy import Enum, Date, TIMESTAMP
from sqlalchemy.sql import func
from sqlalchemy import UniqueConstraint
from app.database import Base
from sqlalchemy import Boolean, TIMESTAMP
from sqlalchemy.sql import func


class Job(Base):

    __tablename__ = "jobs"

    job_id = Column(Integer, primary_key=True, autoincrement=True)

    company_name = Column(String(150), nullable=False)

    job_title = Column(String(200), nullable=False)

    job_description = Column(Text)

    location = Column(String(150))

    job_type = Column(Enum("Internship", "Full-Time", "Contract"))

    min_cgpa = Column(DECIMAL(3, 2))

    max_cgpa = Column(DECIMAL(3, 2))

    experience_required = Column(String(100))

    application_url = Column(String(1000))

    application_deadline = Column(Date)

    source = Column(String(100))

    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())

    external_job_id = Column(String(100), nullable=True)

    __table_args__ = (
        UniqueConstraint("source", "external_job_id", name="uq_job_source_external_id"),
    )
    is_active = Column(Boolean, default=True, nullable=False)

    first_seen_at = Column(TIMESTAMP, server_default=func.current_timestamp())

    last_seen_at = Column(
        TIMESTAMP,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
    )

    closed_at = Column(TIMESTAMP, nullable=True)
    eligible_branches = Column(Text, nullable=True)

    eligible_graduation_years = Column(Text, nullable=True)
