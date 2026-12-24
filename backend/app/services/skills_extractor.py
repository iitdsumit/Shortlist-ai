import re

SKILL_DATABASE = [
    "Python",
    "C++",
    "Java",
    "JavaScript",
    "SQL",
    "MySQL",
    "PostgreSQL",
    "MongoDB",
    "FastAPI",
    "Django",
    "Flask",
    "HTML",
    "CSS",
    "React",
    "Node.js",
    "Machine Learning",
    "Deep Learning",
    "Natural Language Processing",
    "Computer Vision",
    "Data Science",
    "Data Analysis",
    "Statistics",
    "TensorFlow",
    "PyTorch",
    "Scikit-learn",
    "Pandas",
    "NumPy",
    "Matplotlib",
    "XGBoost",
    "LangChain",
    "FAISS",
    "Git",
    "Docker",
    "AWS",
    "Azure",
    "Linux",
    "Excel",
    "Power BI",
    "Tableau",
    "C",
    "R",
    "MATLAB",
    "Gurobi"
]


def extract_skills(text):

    extracted_skills = []

    for skill in SKILL_DATABASE:

        pattern = r'(?<!\w)' + re.escape(skill) + r'(?!\w)'

        if re.search(pattern, text, re.IGNORECASE):
            extracted_skills.append(skill)

    return extracted_skills