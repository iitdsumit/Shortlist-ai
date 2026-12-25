from app.services.project_extractor import extract_projects

sample_text = """
ACADEMIC DETAILS
IIT Delhi

PROJECTS

ML-Based Prediction of Grinding Parameters :, Manufacturing, Machine Learning, Python 07/2026 – 11/2026
Engineered XGBoost regression models to accurately forecast normal and tangential grinding forces.
Conducted EDA and feature engineering.

Retrieval-Augmented Venture Intelligence Platform :, LLMs, Vector Databases 05/2025 – 06/2025
Built a RAG knowledge base over 5,000+ startups using Gemini embeddings and FAISS.

Intelligent NLP Ticket Routing Engine :, Python, PyTorch, Transformers, FastAPI 03/2026 – 04/2026
Engineered an NLP pipeline to classify 50K+ support tickets.

Wine & MNIST Model Evaluation :, Machine Learning, Classification, Python 11/2024 – 12/2024
Developed and evaluated five classifiers.

TECHNICAL SKILLS
Python, C++, SQL

EXTRA CURRICULAR ACTIVITIES
Organiser, House Day
"""

projects = extract_projects(sample_text)

print("\nTotal projects:", len(projects))

for index, project in enumerate(projects, 1):
    print(f"\nProject {index}")
    print("Name:", project["name"])
    print("Description:", project["description"])
    print("Technologies:", project["technologies"])
