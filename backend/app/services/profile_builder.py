from app.services.education_extractor import extract_education
from app.services.skills_extractor import extract_skills
from app.services.project_extractor import extract_projects
from app.services.resume_preprocessor import clean_resume_text


# def build_student_profile(resume_text):

#     cleaned_text = clean_resume_text(resume_text)

#     education = extract_education(cleaned_text)
#     skills = extract_skills(cleaned_text)
#     projects = extract_projects(resume_text)

#     profile = {"education": education, "skills": skills, "projects": projects}

#     return profile
def build_student_profile(resume_text):

    cleaned_text = clean_resume_text(resume_text)

    education = extract_education(cleaned_text)
    skills = extract_skills(cleaned_text)
    projects = extract_projects(resume_text)

    # print("EXTRACTED EDUCATION:", education)
    # print("EXTRACTED SKILLS:", skills)
    # print("EXTRACTED PROJECTS:", projects)

    profile = {
        "education": education,
        "skills": skills,
        "projects": projects
    }

    return profile