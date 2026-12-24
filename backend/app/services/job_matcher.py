from functools import lru_cache
import re

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

from app.services.experience_matcher import calculate_experience_fit

@lru_cache(maxsize=1)
def _model():
    return SentenceTransformer("all-MiniLM-L6-v2")


def _student_profile_text(student):
    parts = [
        f"Branch: {getattr(student, 'branch', '') or ''}",
        f"CGPA: {getattr(student, 'cgpa', '') or ''}",
        "Skills: " + ", ".join(getattr(skill, "skill_name", str(skill)) for skill in (getattr(student, "skills", None) or [])),
    ]
    for resume in getattr(student, "resumes", None) or []:
        parts.append(getattr(resume, "extracted_text", "") or "")
    return "\n".join(part for part in parts if part)


def _similarity(student_text, job_text):
    if not student_text.strip() or not job_text.strip():
        return 0.0
    embeddings = _model().encode([student_text, job_text])
    value = float(cosine_similarity([embeddings[0]], [embeddings[1]])[0][0])
    return round(max(0.0, min(value, 1.0)) * 100, 2)


def calculate_project_relevance(student, job, required_skills=None):
    job_text = "\n".join(filter(None, [getattr(job, "job_title", "") or "", getattr(job, "job_description", "") or ""]))
    required = {skill.casefold(): skill for skill in (required_skills or [])}
    projects = []
    project_inputs = []
    for project in getattr(student, "projects", None) or []:
        name = getattr(project, "project_name", "") or "Untitled project"
        description = getattr(project, "description", "") or ""
        technologies = getattr(project, "technologies", "") or ""
        project_text = "\n".join(filter(None, [name, description, technologies]))
        technology_text = technologies + " " + description
        matched_technologies = [skill for key, skill in required.items() if re.search(r"(?<!\w)" + re.escape(skill) + r"(?!\w)", technology_text, re.IGNORECASE)]
        project_inputs.append({
            "project_name": name,
            "project_text": project_text,
            "matched_required_skills": matched_technologies,
        })
    semantic_scores = []
    if project_inputs and job_text.strip():
        vectors = _model().encode([job_text] + [project["project_text"] for project in project_inputs])
        similarities = cosine_similarity(vectors[1:], [vectors[0]]).reshape(-1)
        semantic_scores = [round(max(0.0, min(float(score), 1.0)) * 100, 2) for score in similarities]
    for index, project in enumerate(project_inputs):
        semantic = semantic_scores[index] if semantic_scores else 0.0
        technology_score = len(project["matched_required_skills"]) / len(required) * 100 if required else semantic
        score = round(0.65 * semantic + 0.35 * technology_score, 2) if required else semantic
        projects.append({key: value for key, value in project.items() if key != "project_text"} | {"relevance_score": score})
    projects.sort(key=lambda project: project["relevance_score"], reverse=True)
    top_projects = projects[:3]
    project_score = round(sum(item["relevance_score"] for item in projects[:2]) / min(len(projects), 2), 2) if projects else 50.0
    return project_score, top_projects


def calculate_profile_relevance(student, job, required_skills=None):
    """Combine resume relevance and relevant project evidence for the posting."""
    job_text = getattr(job, "job_description", "") or ""
    resumes = [getattr(resume, "extracted_text", "") or "" for resume in (getattr(student, "resumes", None) or [])]
    resume_text = "\n".join(text for text in resumes if text)
    if not resume_text:
        resume_text = _student_profile_text(student)
    resume_score = _similarity(resume_text, job_text)
    project_score, projects = calculate_project_relevance(student, job, required_skills)
    if projects:
        overall = 0.5 * resume_score + 0.5 * project_score
    else:
        overall = resume_score
    return round(overall, 2), projects, project_score


def calculate_match_score(student, job):
    """Backward-compatible numeric resume/project relevance score."""
    return calculate_profile_relevance(student, job)[0]


def calculate_role_relevance(student, job):
    profile = _student_profile_text(student)
    title = getattr(job, "job_title", "") or ""
    role_score = _similarity(profile, title)
    experience_score = calculate_experience_fit(student, job)["score"]
    return round(0.60 * role_score + 0.40 * experience_score, 2)
