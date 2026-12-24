import re
from urllib.parse import urlparse, unquote


def identify_job_platform(url):
    """Identify the job platform from its URL."""

    if not url:
        return None

    domain = urlparse(url).netloc.lower().removeprefix("www.")

    if domain.endswith("greenhouse.io"):
        return "Greenhouse"

    if domain == "jobs.lever.co" or domain.endswith(".lever.co"):
        return "Lever"

    if domain == "jobs.ashbyhq.com" or domain.endswith(".ashbyhq.com"):
        return "Ashby"

    return None


def extract_board_identifier(url):
    """
    Extract company board identifier from supported job URLs.

    Returns:
        {
            "platform": platform name,
            "company_slug": company board identifier
        }
    """

    if not url:
        return None

    parsed = urlparse(url)
    domain = parsed.netloc.lower().removeprefix("www.")
    path_parts = [unquote(part) for part in parsed.path.strip("/").split("/") if part]

    platform = identify_job_platform(url)

    if not platform or not path_parts:
        return None

    company_slug = None

    if platform == "Greenhouse":
        # Examples:
        # boards.greenhouse.io/company
        # boards.greenhouse.io/company/jobs/123
        # job-boards.greenhouse.io/company/jobs/123

        if len(path_parts) >= 1:
            company_slug = path_parts[0]

    elif platform == "Lever":
        # Example:
        # jobs.lever.co/company/posting-id

        if len(path_parts) >= 1:
            company_slug = path_parts[0]

    elif platform == "Ashby":
        # Example:
        # jobs.ashbyhq.com/company/job-id

        if len(path_parts) >= 1:
            company_slug = path_parts[0]

    if not company_slug:
        return None

    # Reject obvious non-board paths.
    if company_slug.lower() in {"jobs", "postings", "api"}:
        return None

    return {"platform": platform, "company_slug": company_slug}


def verify_discovered_job(job):
    """
    Perform initial structural validation of a discovered job URL.

    This does not establish whether the vacancy is still open.
    """

    url = job.get("url")

    if not url:
        return None

    board_info = extract_board_identifier(url)

    if not board_info:
        return None

    return {
        **job,
        "platform": board_info["platform"],
        "company_slug": board_info["company_slug"],
        "verification_status": "Needs API Verification",
    }
