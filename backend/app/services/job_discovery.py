import logging
from urllib.parse import urlparse

from app.services.tavily_service import search_all_job_categories

logger = logging.getLogger(__name__)

# Supported job platforms
SUPPORTED_PLATFORMS = {
    "greenhouse.io": "Greenhouse",
    "lever.co": "Lever",
    "ashbyhq.com": "Ashby",
}

# Domains that are generally not direct job application platforms
EXCLUDED_DOMAINS = {
    "linkedin.com",
    "indeed.com",
    "glassdoor.com",
    "youtube.com",
    "facebook.com",
    "instagram.com",
    "reddit.com",
}


def identify_platform(url):
    """Identify whether a job URL belongs to Greenhouse, Lever or Ashby."""

    try:
        domain = urlparse(url).netloc.lower()
        domain = domain.removeprefix("www.")

        for platform_domain, platform_name in SUPPORTED_PLATFORMS.items():
            if domain == platform_domain or domain.endswith("." + platform_domain):
                return platform_name

    except Exception:
        logger.exception("Platform identification failed: %s", url)

    return None


def is_valid_job_url(url):
    """Reject invalid URLs and general social/search pages."""

    if not url:
        return False

    try:
        parsed = urlparse(url)

        if parsed.scheme not in ("http", "https"):
            return False

        domain = parsed.netloc.lower().removeprefix("www.")

        if any(
            domain == excluded or domain.endswith("." + excluded)
            for excluded in EXCLUDED_DOMAINS
        ):
            return False

        return True

    except Exception:
        return False


def discover_jobs():
    """
    Search all configured categories and collect potential job URLs.

    These are discovery leads, not yet verified vacancies.
    """

    search_results = search_all_job_categories()

    discovered_jobs = []
    seen_urls = set()

    for result in search_results:

        url = result.get("url")

        if not is_valid_job_url(url):
            continue

        normalized_url = url.rstrip("/").lower()

        if normalized_url in seen_urls:
            continue

        seen_urls.add(normalized_url)

        platform = identify_platform(url)

        discovered_jobs.append(
            {
                "title": result.get("title"),
                "url": url,
                "description": result.get("content"),
                "category": result.get("category"),
                "query": result.get("query"),
                "platform": platform,
                "score": result.get("score"),
                "published_date": result.get("published_date"),
            }
        )

    logger.info("Discovered %s unique potential job URLs", len(discovered_jobs))

    return discovered_jobs
