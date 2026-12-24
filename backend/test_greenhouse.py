from app.services.greenhouse_service import fetch_greenhouse_jobs

# Airbnb's Greenhouse board token
board_token = "airbnb"

try:

    jobs = fetch_greenhouse_jobs(board_token)

    print("Total jobs collected:", len(jobs))

    for job in jobs[:10]:

        print("\n-------------------------")

        print("Job:", job["job_title"])
        print("Location:", job["location"])
        print("Description:", job["job_description"][:200])
        print("Apply:", job["application_url"])

except Exception as e:

    print("Error:", e)