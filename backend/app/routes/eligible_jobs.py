from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.job import Job
from app.models.student import Student
from app.dependencies.auth import get_current_student
from app.services.eligibility_engine import check_job_eligibility

router = APIRouter(prefix="/eligible-jobs", tags=["Eligible Jobs"])


@router.get("/")
def get_eligible_jobs(
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    jobs = db.query(Job).filter(Job.is_active == True).all()

    eligible_jobs = []

    for job in jobs:
        result = check_job_eligibility(current_student, job)

        if result["status"] == "Eligible":
            eligible_jobs.append(
                {
                    "job_id": job.job_id,
                    "company_name": job.company_name,
                    "job_title": job.job_title,
                    "location": job.location,
                    "job_type": job.job_type,
                    "application_url": job.application_url,
                    "eligibility": result["status"],
                }
            )

    return {"total_eligible_jobs": len(eligible_jobs), "jobs": eligible_jobs}
