import requests


def fetch_ashby_jobs(company_name):

    url = f"https://api.ashbyhq.com/posting-api/" f"job-board/{company_name}"

    headers = {"User-Agent": "ShortlistAI/1.0"}

    response = requests.get(url, headers=headers, timeout=30)

    if response.status_code == 404:
        print(f"No Ashby job board found: {company_name}")
        return []

    response.raise_for_status()

    data = response.json()

    jobs = []

    for job in data.get("jobs", []):

        jobs.append(
            {
                "external_job_id": job.get("id"),
                "job_title": job.get("title"),
                "location": job.get("location"),
                "team": job.get("team"),
                "employment_type": job.get("employmentType"),
                "job_description": job.get("descriptionPlain"),
                "application_url": job.get("jobUrl"),
                "source": "Ashby",
            }
        )

    return jobs
