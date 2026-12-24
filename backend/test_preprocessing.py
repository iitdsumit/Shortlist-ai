from app.services.resume_preprocessor import clean_resume_text

sample_text = """
Rahul Sharma

B.Tech   IIT Delhi

Skills:
Python, C++, SQL

Machine Learning Project
"""

cleaned_text = clean_resume_text(sample_text)

print("Original Text:")
print(sample_text)

print("\nCleaned Text:")
print(cleaned_text)
