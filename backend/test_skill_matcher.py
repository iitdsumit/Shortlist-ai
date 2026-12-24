from types import SimpleNamespace
from app.services.skill_matcher import calculate_skill_match

student = SimpleNamespace(
    skills=[
        SimpleNamespace(skill_name="Python"),
        SimpleNamespace(skill_name="SQL"),
        SimpleNamespace(skill_name="Machine Learning"),
        SimpleNamespace(skill_name="Pandas"),
    ]
)

required_skills = ["Python", "SQL", "Machine Learning", "Deep Learning", "Statistics"]

result = calculate_skill_match(student, required_skills)

print(result)
