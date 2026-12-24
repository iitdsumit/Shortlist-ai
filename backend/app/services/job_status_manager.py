from datetime import datetime, timezone
from app.models.job import Job


def update_job_status(db, source, company_name, active_job_ids):

    jobs = db.query(Job).filter(
        Job.source == source,
        Job.company_name == company_name
    ).all()

    active_ids = {str(job_id) for job_id in active_job_ids}

    closed_count = 0
    active_count = 0

    for job in jobs:

        if str(job.external_job_id) in active_ids:
            job.is_active = True
            job.closed_at = None
            job.last_seen_at = datetime.now(timezone.utc)
            active_count += 1

        else:
            if job.is_active:
                job.is_active = False
                job.closed_at = datetime.now(timezone.utc)
                closed_count += 1

    db.commit()

    return {
        "active_jobs": active_count,
        "closed_jobs": closed_count
    }