from types import SimpleNamespace
from app.services.eligibility_engine import check_job_eligibility

student = SimpleNamespace(
    cgpa=5.5, branch="Production and Industrial Engineering", graduation_year=2027
)

job = SimpleNamespace(
    min_cgpa=6.0,
    max_cgpa=10.0,
    eligible_branches='["Production and Industrial Engineering", "Mechanical"]',
    eligible_graduation_years="[2027, 2028]",
)

result = check_job_eligibility(student, job)

print(result)
