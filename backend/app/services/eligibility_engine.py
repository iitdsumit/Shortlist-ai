import json

from app.services.job_requirement_extractor import extract_job_requirements

EXTERNAL_JOB_SOURCES = {"greenhouse", "lever", "ashby"}


def _stored_json_list(value):
    if not value:
        return []
    try:
        result = json.loads(value)
        return result if isinstance(result, list) else []
    except (TypeError, ValueError):
        return []


def check_job_eligibility(student, job, requirements=None):
    requirements = requirements or extract_job_requirements(getattr(job, "job_description", "") or "")
    external = str(getattr(job, "source", "") or "").casefold() in EXTERNAL_JOB_SOURCES
    reasons = []
    status = "Eligible"
    needs_review = False

    # Eligibility scraped from prose is advisory: natural language extraction can
    # confuse job context with a hard application rule. Only explicitly entered
    # requirements on manually managed jobs may exclude a student.
    min_cgpa = None if external else getattr(job, "min_cgpa", None)
    max_cgpa = None if external else getattr(job, "max_cgpa", None)
    branches = [] if external else _stored_json_list(getattr(job, "eligible_branches", None))
    years = [] if external else _stored_json_list(getattr(job, "eligible_graduation_years", None))

    if min_cgpa is not None:
        if getattr(student, "cgpa", None) is None:
            needs_review = True
            reasons.append("CGPA is missing from your profile")
        elif float(student.cgpa) < float(min_cgpa):
            status = "Not Eligible"
            reasons.append("CGPA is below the explicitly entered minimum")

    if max_cgpa is not None and getattr(student, "cgpa", None) is not None and float(student.cgpa) > float(max_cgpa):
        status = "Not Eligible"
        reasons.append("CGPA is above the explicitly entered maximum")

    if branches and "*" not in branches:
        student_branch = getattr(student, "branch", None)
        if not student_branch:
            needs_review = True
            reasons.append("Branch is missing from your profile")
        elif not any(branch.casefold() in student_branch.casefold() or student_branch.casefold() in branch.casefold() for branch in branches):
            status = "Not Eligible"
            reasons.append("Branch does not match the explicitly entered eligible branches")

    if years:
        graduation_year = getattr(student, "graduation_year", None)
        if graduation_year is None:
            needs_review = True
            reasons.append("Graduation year is missing from your profile")
        elif int(graduation_year) not in [int(year) for year in years]:
            status = "Not Eligible"
            reasons.append("Graduation year is outside the explicitly entered eligible years")

    if external:
        inferred = []
        if requirements.get("min_cgpa") is not None:
            inferred.append("CGPA requirement needs confirmation")
        if requirements.get("eligible_branches"):
            inferred.append("eligible branches need confirmation")
        if requirements.get("eligible_graduation_years"):
            inferred.append("graduation years need confirmation")
        if inferred:
            needs_review = True
            reasons.extend(inferred)

    if status == "Eligible" and needs_review:
        status = "Needs Review"
    return {"status": status, "reasons": reasons}
