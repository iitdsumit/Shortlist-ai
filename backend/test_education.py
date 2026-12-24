from app.services.education_extractor import extract_education

sample_text = """
Rahul Sharma
B.Tech in Mechanical Engineering
Indian Institute of Technology Delhi

CGPA: 6.75

Graduation: 2027
"""

result = extract_education(sample_text)

print(result)
