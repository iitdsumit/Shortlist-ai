from app.services.skills_extractor import extract_skills

sample_text = """
Technical Skills:
Python, C++, SQL, Machine Learning,
Deep Learning, FastAPI, TensorFlow,
PyTorch, Scikit-learn, Pandas
"""

skills = extract_skills(sample_text)

print("Extracted Skills:")

for skill in skills:
    print(skill)