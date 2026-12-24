from app.services.profile_builder import build_student_profile

sample_resume = """
Rahul Sharma

B.Tech in Mechanical Engineering
IIT Delhi
CGPA: 6.75
Graduation: 2027

SKILLS
Python, C++, SQL, Machine Learning, FastAPI

PROJECTS

Credit Card Fraud Detection
Developed a fraud detection model using Python and Random Forest.

SMS Spam Detection
Built an NLP classifier using TF-IDF.
"""

profile = build_student_profile(sample_resume)

import json

print(json.dumps(profile, indent=4))
