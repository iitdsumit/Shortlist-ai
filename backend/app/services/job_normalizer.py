from app.services.job_requirement_extractor import extract_job_requirements
from bs4 import BeautifulSoup


def normalize_job(job, company_name, source):
    raw_description = job.get("job_description") or ""

    description = (
        BeautifulSoup(raw_description, "html.parser").get_text(" ", strip=True) or ""
    )

    requirements = extract_job_requirements(description)

    raw_type = (
        (
            job.get("employment_type")
            or job.get("commitment")
            or requirements.get("job_type")
            or ""
        )
        or requirements.get("job_type")
        or ""
    )

    text = f"{raw_type} {description}".lower()

    # Full-time opportunities
    if any(
        term in text
        for term in ["full-time", "full time", "fulltime", "permanent position"]
    ):
        job_type = "Full-Time"

    # Internship with PPO opportunity
    elif any(term in text for term in ["internship", "intern"]) and any(
        term in text
        for term in [
            "ppo",
            "pre-placement offer",
            "pre placement offer",
            "return offer",
            "conversion to full-time",
            "convert to full-time",
        ]
    ):
        job_type = "Internship + PPO"

    else:
        return None

    return {
        "company_name": company_name,
        "job_title": job.get("job_title"),
        "job_description": description,
        "location": job.get("location"),
        "job_type": job_type,
        "min_cgpa": None,
        "max_cgpa": None,
        "experience_required": requirements.get("experience_required"),
        "application_url": job.get("application_url"),
        "application_deadline": None,
        "source": source,
        "external_job_id": job.get("external_job_id"),
        "eligible_branches": None,
        "eligible_graduation_years": None,
    }
