from app.services.project_extractor import extract_projects

sample_text = """
PROJECTS

Credit Card Fraud Detection
Developed an ML model using Python, Random Forest
and Logistic Regression to detect fraudulent transactions.

SMS Spam Detection
Built an NLP-based spam classifier using TF-IDF
and machine learning.

EDUCATION

B.Tech, IIT Delhi
"""

result = extract_projects(sample_text)

for project in result:
    print(project)
