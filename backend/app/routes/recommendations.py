from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth import get_current_student
from app.models.application import Application
from app.models.job import Job
from app.models.student import Student
from app.services.overall_matcher import calculate_overall_match

router = APIRouter(prefix="/recommendations", tags=["AI Job Recommendations"])


@router.get("/")
def get_recommendations(
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    jobs = db.query(Job).filter(
        Job.is_active.is_(True),
        Job.job_type == "Full-Time",
    ).all()
    applications = db.query(Application).filter(Application.student_id == current_student.student_id).all()
    app_by_job = {app.job_id: app for app in applications}
    eligible = []
    needs_review = []

    for job in jobs:
        match = calculate_overall_match(current_student, job)
        if match["eligibility_status"] == "Not Eligible":
            continue
        application = app_by_job.get(job.job_id)
        recommendation = {
            "job_id": job.job_id,
            "company_name": job.company_name,
            "job_title": job.job_title,
            "location": job.location,
            "job_type": job.job_type,
            "application_url": job.application_url,
            "match_score": match["overall_score"],
            "category": match["category"],
            "eligibility": match["eligibility_status"],
            "eligibility_reasons": match["eligibility_reasons"],
            "matched_skills": match["matched_skills"],
            "missing_skills": match["missing_skills"],
            "matched_from_projects": match["matched_from_projects"],
            "matched_preferred_skills": match["matched_preferred_skills"],
            "missing_preferred_skills": match["missing_preferred_skills"],
            "relevant_projects": match["relevant_projects"],
            "experience_fit": match["experience_fit"],
            "why_recommended": match["why_recommended"],
            "application_id": application.application_id if application else None,
            "application_status": application.application_status if application else None,
            "interview_call_received": application.interview_call_received if application else False,
        }
        (eligible if match["eligibility_status"] == "Eligible" else needs_review).append(recommendation)

    sort_key = lambda item: item["match_score"]
    eligible.sort(key=sort_key, reverse=True)
    needs_review.sort(key=sort_key, reverse=True)
    return {
        "total_recommendations": len(eligible),
        "total_eligible_jobs": len(eligible),
        "needs_review_count": len(needs_review),
        "excellent_matches": sum(item["category"] == "Excellent Match" for item in eligible),
        "strong_matches": sum(item["category"] == "Strong Match" for item in eligible),
        "saved_jobs": sum(app.application_status == "Saved" for app in applications),
        "recommendations": eligible,
        "eligible_recommendations": eligible,
        "needs_review_recommendations": needs_review,
    }
