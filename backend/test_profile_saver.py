from app.database import SessionLocal
from app.services.profile_saver import save_student_profile

profile = {
    "education": {"degree": "B.Tech", "cgpa": 6.75, "graduation_year": 2027},
    "skills": ["Python", "C++", "SQL", "Machine Learning"],
    "projects": [
        {
            "name": "Credit Card Fraud Detection",
            "description": "Built a fraud detection model using Python.",
        },
        {
            "name": "SMS Spam Detection",
            "description": "Built an NLP-based spam classifier.",
        },
    ],
}

db = SessionLocal()

try:
    result = save_student_profile(db=db, student_id=2, profile=profile)

    print(result)

finally:
    db.close()
