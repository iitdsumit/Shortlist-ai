import requests
from bs4 import BeautifulSoup


def fetch_lever_jobs(company_slug):

    url = f"https://api.lever.co/v0/postings/" f"{company_slug}?mode=json"

    headers = {"User-Agent": "ShortlistAI/1.0"}

    response = requests.get(url, headers=headers, timeout=30)

    # response.raise_for_status()
    if response.status_code == 404:
        print(f"No public Lever job board found for: {company_slug}")
        return []

    response.raise_for_status()

    data = response.json()

    jobs = []

    for job in data:

        description = BeautifulSoup(job.get("description", ""), "html.parser").get_text(
            " ", strip=True
        )

        categories = job.get("categories", {})

        jobs.append(
            {
                "external_job_id": job.get("id"),
                "job_title": job.get("text"),
                "location": categories.get("location"),
                "team": categories.get("team"),
                "commitment": categories.get("commitment"),
                "job_description": description,
                "application_url": job.get("hostedUrl"),
                "source": "Lever",
            }
        )

    return jobs
