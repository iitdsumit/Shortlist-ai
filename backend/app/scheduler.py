from apscheduler.schedulers.blocking import BlockingScheduler
from app.database import SessionLocal
from app.services.job_collector import collect_all_jobs


def run_job_collection():
    print("\nStarting automatic job collection...")

    db = SessionLocal()

    try:
        result = collect_all_jobs(db)
        print("Job collection completed!")
        print(result)

    except Exception as error:
        print("Job collection failed:", error)

    finally:
        db.close()


scheduler = BlockingScheduler(timezone="Asia/Kolkata")

scheduler.add_job(
    run_job_collection,
    trigger="interval",
    minutes=30,
    id="job_collection",
    max_instances=1,
    coalesce=True,
)


if __name__ == "__main__":
    print("ShortlistAI Job Scheduler Started")

    run_job_collection()

    print("Next collection will run after 30 minutes.")

    scheduler.start()
