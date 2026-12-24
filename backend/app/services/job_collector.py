import re
import logging

from app.services.greenhouse_service import fetch_greenhouse_jobs
from app.services.lever_service import fetch_lever_jobs
from app.services.ashby_service import fetch_ashby_jobs

from app.services.job_discovery import discover_jobs
from app.services.job_verification import verify_discovered_job

from app.services.job_normalizer import normalize_job
from app.services.job_storage import save_jobs
from app.services.job_status_manager import update_job_status

logger = logging.getLogger(__name__)


# Existing configured companies
COMPANIES = [
    {"company_name": "Airbnb", "source": "Greenhouse", "board_token": "airbnb"},
    {"company_name": "Anthropic", "source": "Greenhouse", "board_token": "anthropic"},
    {"company_name": "Kalshi", "source": "Greenhouse", "board_token": "kalshi"},
]


RELEVANT_TITLE = re.compile(
    r"software|developer|machine[- ]learning|\bml\b|data scientist|"
    r"data science|data analyst|data engineer|quantitative|\bquant\b|"
    r"\bai engineer\b|applied scientist|research engineer|"
    r"backend|frontend|full[- ]stack|platform engineer|"
    r"infrastructure engineer|site reliability|\bsre\b|intern",
    re.IGNORECASE,
)


def is_relevant_opening(job):
    return bool(RELEVANT_TITLE.search(job.get("job_title") or ""))


def fetch_platform_jobs(platform, company_slug):

    if platform == "Greenhouse":
        return fetch_greenhouse_jobs(company_slug)

    if platform == "Lever":
        return fetch_lever_jobs(company_slug)

    if platform == "Ashby":
        return fetch_ashby_jobs(company_slug)

    return []


def collect_all_jobs(db):

    all_jobs = []
    successful_companies = []

    discovered_boards = {}

    # --------------------------------
    # STEP 1: Existing configured boards
    # --------------------------------

    for company in COMPANIES:

        company_name = company["company_name"]
        source = company["source"]
        board_token = company["board_token"]

        try:
            jobs = fetch_platform_jobs(source, board_token)

            successful_companies.append(
                {"company_name": company_name, "source": source, "active_job_ids": []}
            )

            for job in jobs:

                if not is_relevant_opening(job):
                    continue

                normalized = normalize_job(
                    job=job, company_name=company_name, source=source
                )

                if normalized:
                    all_jobs.append(normalized)
                    successful_companies[-1]["active_job_ids"].append(
                        str(normalized["external_job_id"])
                    )

        except Exception:
            logger.exception("Failed to collect jobs from %s", company_name)

    # --------------------------------
    # STEP 2: Discover worldwide boards
    # --------------------------------

    try:
        discovered_jobs = discover_jobs()

        for discovered in discovered_jobs:

            verified = verify_discovered_job(discovered)

            if not verified:
                continue

            platform = verified["platform"]
            company_slug = verified["company_slug"]

            board_key = (platform, company_slug.lower())

            if board_key in discovered_boards:
                continue

            discovered_boards[board_key] = verified

    except Exception:
        logger.exception("Worldwide job discovery failed")

    # --------------------------------
    # STEP 3: Fetch discovered company boards
    # --------------------------------

    for (platform, company_slug), details in discovered_boards.items():

        company_name = company_slug.replace("-", " ").replace("_", " ").title()

        try:
            jobs = fetch_platform_jobs(platform, company_slug)

            successful_companies.append(
                {"company_name": company_name, "source": platform, "active_job_ids": []}
            )

            for job in jobs:

                if not is_relevant_opening(job):
                    continue

                normalized = normalize_job(
                    job=job, company_name=company_name, source=platform
                )

                if normalized:
                    all_jobs.append(normalized)

                    if normalized.get("external_job_id"):
                        successful_companies[-1]["active_job_ids"].append(
                            str(normalized["external_job_id"])
                        )

        except Exception:
            logger.exception("Failed to fetch discovered board: %s", company_slug)

    # --------------------------------
    # STEP 4: Save jobs to MySQL
    # --------------------------------

    database_result = save_jobs(db, all_jobs)

    # --------------------------------
    # STEP 5: Update job statuses
    # --------------------------------

    status_results = []

    for company in successful_companies:

        result = update_job_status(
            db=db,
            source=company["source"],
            company_name=company["company_name"],
            active_job_ids=company["active_job_ids"],
        )

        status_results.append({"company": company["company_name"], **result})

    return {
        "companies_processed": len(successful_companies),
        "discovered_boards": len(discovered_boards),
        "jobs_collected": len(all_jobs),
        "database_result": database_result,
        "status_updates": status_results,
    }
