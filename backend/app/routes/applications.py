from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.application import Application
from app.models.job import Job
from app.models.student import Student
from app.dependencies.auth import get_current_student

router = APIRouter(prefix="/applications", tags=["Applications"])


# Save a job
@router.post("/save/{job_id}")
def save_job(
    job_id: int,
    db: Session = Depends(get_db),
    student: Student = Depends(get_current_student),
):
    job = db.query(Job).filter(Job.job_id == job_id, Job.is_active == True).first()

    if not job:
        raise HTTPException(status_code=404, detail="Active job not found")

    existing = (
        db.query(Application)
        .filter(
            Application.student_id == student.student_id, Application.job_id == job_id
        )
        .first()
    )

    if existing:
        return {"message": "Job already saved or tracked"}

    application = Application(
        student_id=student.student_id, job_id=job_id, application_status="Saved"
    )

    db.add(application)
    db.commit()

    return {"message": "Job saved successfully"}


# Update application status
@router.put("/{application_id}/status")
def update_application_status(
    application_id: int,
    status: str,
    outcome_note: str | None = None,
    db: Session = Depends(get_db),
    student: Student = Depends(get_current_student),
):
    allowed_statuses = ["Saved", "Applied", "Interview", "Rejected", "Selected"]

    if status not in allowed_statuses:
        raise HTTPException(status_code=400, detail="Invalid status")

    application = (
        db.query(Application)
        .filter(
            Application.application_id == application_id,
            Application.student_id == student.student_id,
        )
        .first()
    )

    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    now = datetime.now(timezone.utc)
    application.application_status = status
    if status == "Applied" and application.submitted_at is None:
        application.submitted_at = now
    if status == "Interview":
        application.interview_call_received = True
        application.interview_call_received_at = application.interview_call_received_at or now
    if status in {"Rejected", "Selected"}:
        application.outcome_updated_at = now
    if outcome_note is not None:
        if len(outcome_note) > 2000:
            raise HTTPException(status_code=422, detail="Outcome note must be 2000 characters or fewer")
        application.outcome_notes = outcome_note.strip() or None
        application.outcome_updated_at = now
    db.commit()

    return {"message": "Application status updated successfully"}


@router.put("/{application_id}/interview-call")
def update_interview_call(
    application_id: int,
    received: bool,
    db: Session = Depends(get_db),
    student: Student = Depends(get_current_student),
):
    application = (
        db.query(Application)
        .filter(Application.application_id == application_id, Application.student_id == student.student_id)
        .first()
    )
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    application.interview_call_received = received
    application.interview_call_received_at = datetime.now(timezone.utc) if received else None
    db.commit()
    return {"message": "Interview call record updated", "interview_call_received": received}


# View all applications
@router.get("/")
def get_my_applications(
    db: Session = Depends(get_db), student: Student = Depends(get_current_student)
):
    applications = (
        db.query(Application).filter(Application.student_id == student.student_id).all()
    )

    return [
        {
            "application_id": app.application_id,
            "job_id": app.job_id,
            "company": app.job.company_name,
            "job_title": app.job.job_title,
            "status": app.application_status,
            "applied_at": app.applied_at,
            "interview_call_received": app.interview_call_received,
            "submitted_at": app.submitted_at,
            "interview_call_received_at": app.interview_call_received_at,
            "outcome_updated_at": app.outcome_updated_at,
            "outcome_notes": app.outcome_notes,
        }
        for app in applications
    ]
