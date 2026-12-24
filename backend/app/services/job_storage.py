from app.models.job import Job


def save_jobs(db, jobs):

    inserted = 0
    updated = 0

    for job_data in jobs:

        external_id = job_data.get("external_job_id")
        source = job_data.get("source")

        if not external_id or not source:
            continue

        existing_job = (
            db.query(Job)
            .filter(Job.source == source, Job.external_job_id == str(external_id))
            .first()
        )

        job_fields = {
            "company_name": job_data.get("company_name"),
            "job_title": job_data.get("job_title"),
            "job_description": job_data.get("job_description"),
            "location": job_data.get("location"),
            "job_type": job_data.get("job_type"),
            "min_cgpa": job_data.get("min_cgpa"),
            "max_cgpa": job_data.get("max_cgpa"),
            "experience_required": job_data.get("experience_required"),
            "application_url": job_data.get("application_url"),
            "application_deadline": job_data.get("application_deadline"),
            "eligible_branches": job_data.get("eligible_branches"),
            "eligible_graduation_years": job_data.get("eligible_graduation_years"),
        }

        if existing_job:

            for key, value in job_fields.items():
                if key == "application_url" and not value:
                    continue
                setattr(existing_job, key, value)

            updated += 1

        else:

            new_job = Job(external_job_id=str(external_id), source=source, **job_fields)

            db.add(new_job)
            inserted += 1

    try:
        db.commit()

    except Exception:
        db.rollback()
        raise

    return {
        "inserted": inserted,
        "updated": updated,
        "total_processed": inserted + updated,
    }
