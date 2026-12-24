from app.services.job_requirement_extractor import extract_job_requirements

job_description = """
Software Engineer – ABC Technologies

Requirements:
- B.Tech in Computer Science.
- Minimum CGPA: 6.0
- Graduation year: 2027
- Strong knowledge of Python, C++ and SQL.
- Experience with Data Structures and Algorithms.
- Knowledge of FastAPI is preferred.

Employment Type: Full-Time
"""

result = extract_job_requirements(job_description)

print(result)
