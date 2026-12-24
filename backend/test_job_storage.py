from app.database import SessionLocal
from app.services.job_storage import save_jobs

sample_jobs = [
    {
        "external_job_id": "GH12345",
        "company_name": "ABC Technologies",
        "job_title": "Software Engineer",
        "job_description": "Python, C++, SQL and Data Structures.",
        "location": "Bangalore",
        "job_type": "Full-Time",
        "min_cgpa": 6.0,
        "max_cgpa": None,
        "experience_required": "Fresher",
        "application_url": "https://example.com/apply",
        "application_deadline": None,
        "source": "Greenhouse",
    },
    {
        "external_job_id": "LV12345",
        "company_name": "XYZ Technologies",
        "job_title": "Machine Learning Engineer",
        "job_description": "Python, Machine Learning and Deep Learning.",
        "location": "Remote",
        "job_type": "Full-Time",
        "min_cgpa": None,
        "max_cgpa": None,
        "experience_required": "0-1 years",
        "application_url": "https://example.com/jobs",
        "application_deadline": None,
        "source": "Lever",
    },
]

db = SessionLocal()

try:
    result = save_jobs(db, sample_jobs)
    print(result)

finally:
    db.close()
