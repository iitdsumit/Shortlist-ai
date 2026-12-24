from app.database import SessionLocal
from app.services.job_collector import collect_all_jobs

db = SessionLocal()

try:

    result = collect_all_jobs(db)

    print("\nJOB COLLECTION SUMMARY")
    print(result)

finally:
    db.close()
