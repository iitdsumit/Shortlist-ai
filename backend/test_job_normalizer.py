from app.services.job_normalizer import normalize_job

sample_job = {
    "external_job_id": "12345",
    "job_title": "Machine Learning Engineer",
    "location": "Bangalore",
    "job_description": "Experience with Python and Machine Learning.",
    "application_url": "https://example.com/apply",
}

result = normalize_job(
    job=sample_job, company_name="Example Company", source="Greenhouse"
)

print("Normalized Job:")
print(result)
