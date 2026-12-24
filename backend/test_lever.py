from app.services.lever_service import fetch_lever_jobs

# company_slug = "netflix"
company_slug = "leverdemo"

try:
    jobs = fetch_lever_jobs(company_slug)

    print("Total jobs collected:", len(jobs))

    for job in jobs[:10]:
        print("\n-------------------------")
        print("Job:", job["job_title"])
        print("Location:", job["location"])
        print("Team:", job["team"])
        print("Description:", job["job_description"][:200])
        print("Apply:", job["application_url"])

except Exception as e:
    print("Error:", e)
