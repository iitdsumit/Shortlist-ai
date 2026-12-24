from app.services.ashby_service import fetch_ashby_jobs

company_name = "ashby"

try:

    jobs = fetch_ashby_jobs(company_name)

    print("Total jobs collected:", len(jobs))

    for job in jobs[:10]:

        print("\n-------------------------")
        print("Job:", job["job_title"])
        print("Location:", job["location"])
        print("Team:", job["team"])
        print("Description:", job["job_description"])
        print("Apply:", job["application_url"])

except Exception as e:

    print("Error:", e)
