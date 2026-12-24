from types import SimpleNamespace
from app.services.overall_matcher import calculate_overall_match

student = SimpleNamespace(
    branch="Production and Industrial Engineering",
    cgpa=6.7,
    skills=[
        SimpleNamespace(skill_name="Python"),
        SimpleNamespace(skill_name="SQL"),
        SimpleNamespace(skill_name="Machine Learning"),
        SimpleNamespace(skill_name="Pandas"),
    ],
)

job = SimpleNamespace(job_description="""
    We need a Machine Learning Engineer.
    Required skills: Python, SQL, Machine Learning,
    Deep Learning, Statistics.
    """)

result = calculate_overall_match(student, job)

print(result)
