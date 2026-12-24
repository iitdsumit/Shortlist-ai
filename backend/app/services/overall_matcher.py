from app.services.eligibility_engine import check_job_eligibility
from app.services.experience_matcher import calculate_experience_fit
from app.services.job_matcher import calculate_profile_relevance, calculate_role_relevance
from app.services.job_requirement_extractor import extract_job_requirements
from app.services.skill_matcher import calculate_skill_match


def categorize_match(score):
    if score >= 85:
        return "Excellent Match"
    if score >= 70:
        return "Strong Match"
    if score >= 50:
        return "Moderate Match"
    return "Low Match"


def calculate_overall_match(student, job):
    requirements = extract_job_requirements(getattr(job, "job_description", "") or "")
    required_skills = requirements["required_skills"]
    preferred_skills = requirements["preferred_skills"]
    skills = calculate_skill_match(student, required_skills, preferred_skills)
    eligibility = check_job_eligibility(student, job, requirements=requirements)

    semantic_score, relevant_projects, project_score = calculate_profile_relevance(student, job, required_skills)
    role_relevance = calculate_role_relevance(student, job)
    experience_fit = calculate_experience_fit(student, job)

    # Eligibility is categorical; unknown extracted criteria receive a middle score.
    eligibility_score = 100.0 if eligibility["status"] == "Eligible" else (50.0 if eligibility["status"] == "Needs Review" else 0.0)
    overall_score = (
        0.35 * skills["skill_score"]
        + 0.25 * semantic_score
        + 0.20 * eligibility_score
        + 0.10 * role_relevance
        + 0.10 * skills["preferred_skill_score"]
    )

    return {
        "overall_score": round(overall_score, 2),
        "category": categorize_match(overall_score),
        "semantic_score": semantic_score,
        "project_relevance_score": project_score,
        "relevant_projects": relevant_projects,
        "role_relevance_score": role_relevance,
        "experience_fit": experience_fit,
        "eligibility_score": eligibility_score,
        "eligibility_status": eligibility["status"],
        "eligibility_reasons": eligibility["reasons"],
        "skill_score": skills["skill_score"],
        "preferred_skill_score": skills["preferred_skill_score"],
        "required_skills": required_skills,
        "preferred_skills": preferred_skills,
        "matched_skills": skills["matched_skills"],
        "missing_skills": skills["missing_skills"],
        "matched_from_projects": skills["matched_from_projects"],
        "matched_preferred_skills": skills["matched_preferred_skills"],
        "missing_preferred_skills": skills["missing_preferred_skills"],
        "why_recommended": _recommendation_reasons(skills, semantic_score, project_score, relevant_projects, role_relevance, eligibility, experience_fit),
    }


def _recommendation_reasons(skills, semantic_score, project_score, projects, role_score, eligibility, experience_fit):
    reasons = []
    if eligibility["status"] == "Eligible":
        reasons.append("You meet the stated eligibility requirements.")
    if skills["matched_skills"]:
        reasons.append("Required skills match: " + ", ".join(skills["matched_skills"][:5]) + ".")
    if skills["matched_preferred_skills"]:
        reasons.append("Preferred skills match: " + ", ".join(skills["matched_preferred_skills"][:3]) + ".")
    if semantic_score >= 50:
        reasons.append("Your resume and project evidence align with the job description." if projects else "Your resume is relevant to the job description.")
    if projects and project_score >= 45:
        reasons.append("Relevant project: " + projects[0]["project_name"] + ".")
    if skills["matched_from_projects"]:
        reasons.append("Project technologies demonstrate: " + ", ".join(skills["matched_from_projects"][:4]) + ".")
    if experience_fit["meets_minimum"] is True:
        reasons.append(f"Resume evidence meets the stated {experience_fit['requirement']} requirement.")
    elif experience_fit["student_years"] is not None and experience_fit["minimum_years"] is not None:
        reasons.append("Resume experience evidence is included as a soft match signal; verify the employer's requirement.")
    if role_score >= 50:
        reasons.append("Your profile aligns with the role title.")
    return reasons or ["This active opportunity is included based on your current profile."]
