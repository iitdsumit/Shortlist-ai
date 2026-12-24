from app.services.skills_extractor import extract_skills


def _normalize(values):
    return {str(value).strip().casefold(): str(value).strip() for value in (values or []) if str(value).strip()}


def calculate_skill_match(student, required_skills, preferred_skills=None):
    profile_skills = _normalize(getattr(skill, "skill_name", skill) for skill in (getattr(student, "skills", None) or []))
    project_skills = {}
    for project in getattr(student, "projects", None) or []:
        technology_text = " ".join(filter(None, [getattr(project, "technologies", "") or "", getattr(project, "description", "") or ""]))
        project_skills.update(_normalize(extract_skills(technology_text)))
    evidence_skills = {**profile_skills, **project_skills}
    required = _normalize(required_skills)
    preferred = _normalize(preferred_skills)

    matched = [evidence_skills[key] for key in required if key in evidence_skills]
    missing = [value for key, value in required.items() if key not in evidence_skills]
    preferred_matched = [evidence_skills[key] for key in preferred if key in evidence_skills]
    preferred_missing = [value for key, value in preferred.items() if key not in evidence_skills]
    matched_from_projects = [evidence_skills[key] for key in required if key in project_skills and key not in profile_skills]
    matched_from_profile = [evidence_skills[key] for key in required if key in profile_skills]
    project_keys = set(project_skills)
    matched_from_projects = [evidence_skills[key] for key in required if key in project_keys]

    return {
        "skill_score": round(len(matched) / len(required) * 100, 2) if required else 50.0,
        "preferred_skill_score": round(len(preferred_matched) / len(preferred) * 100, 2) if preferred else 50.0,
        "matched_skills": matched,
        "missing_skills": missing,
        "matched_from_profile": matched_from_profile,
        "matched_from_projects": matched_from_projects,
        "matched_preferred_skills": preferred_matched,
        "missing_preferred_skills": preferred_missing,
    }
