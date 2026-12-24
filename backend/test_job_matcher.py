from types import SimpleNamespace
from app.services.job_matcher import calculate_match_score

student = SimpleNamespace(branch="Production and Industrial Engineering", cgpa=6.7)

job = SimpleNamespace(job_description="""
    We are looking for a Machine Learning Engineer.
    Required skills: Python, Machine Learning,
    SQL, Deep Learning and Statistics.
    """)

score = calculate_match_score(student, job)

print("Job Match Score:", score)
