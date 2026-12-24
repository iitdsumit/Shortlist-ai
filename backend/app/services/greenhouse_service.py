import requests
from bs4 import BeautifulSoup


def fetch_greenhouse_jobs(board_token):

    url = (
        f"https://boards-api.greenhouse.io/"
        f"v1/boards/{board_token}/jobs"
    )

    params = {
        "content": "true"
    }

    headers = {
        "User-Agent": "ShortlistAI/1.0"
    }

    response = requests.get(
        url,
        params=params,
        headers=headers,
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    jobs = []

    for job in data.get("jobs", []):

        description_html = job.get("content", "")

        description = BeautifulSoup(
            description_html,
            "html.parser"
        ).get_text(" ", strip=True)

        job_data = {
            "external_job_id": job.get("id"),
            "job_title": job.get("title"),
            "location": job.get("location", {}).get("name"),
            "job_description": description,
            "application_url": job.get("absolute_url"),
            "source": "Greenhouse"
        }

        jobs.append(job_data)

    return jobs