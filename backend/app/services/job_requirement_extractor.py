import json
import re

from app.services.skills_extractor import SKILL_DATABASE


def _find_skills(text):
    found = []
    for skill in SKILL_DATABASE:
        if re.search(
            r"(?<!\w)" + re.escape(skill) + r"(?!\w)", text or "", re.IGNORECASE
        ):
            found.append(skill)
    return found


def extract_required_skills(text):
    """Extract skills mentioned in a posting, retaining the legacy helper API."""
    return _find_skills(text)


def _section_skills(text, heading_pattern):
    # Restrict section extraction to nearby lines and stop at the next heading.
    heading = re.search(heading_pattern, text, re.IGNORECASE)
    if not heading:
        return []
    tail = text[heading.end() :]
    next_heading = re.search(
        r"\n\s*(?:preferred|desired|nice to have|bonus|qualifications|education|experience|responsibilities|what you(?:'ll| will) do|about us|employment type)\s*:?\s*(?:\n|$)",
        tail,
        re.IGNORECASE,
    )
    return _find_skills(tail[: next_heading.start()] if next_heading else tail[:1200])


def extract_required_and_preferred_skills(text):
    text = text or ""
    required_pattern = (
        r"(?:required|mandatory|must[- ]have|minimum)\s+(?:skills|qualifications)?\s*:?"
    )
    general_pattern = r"(?:requirements|qualifications)\s*:"
    required_heading = re.search(required_pattern, text, re.IGNORECASE)
    general_heading = re.search(general_pattern, text, re.IGNORECASE)
    required = _section_skills(text, required_pattern)
    preferred = _section_skills(
        text,
        r"(?:preferred|desired|nice to have|bonus)\s+(?:skills|qualifications)?\s*:?",
    )
    for sentence in re.split(r"(?<=[.;])\s+|\n", text):
        if re.search(
            r"\b(?:preferred|desired|nice to have|bonus|optional)\b",
            sentence,
            re.IGNORECASE,
        ):
            for skill in _find_skills(sentence):
                if skill not in preferred:
                    preferred.append(skill)
    mandatory_mentions = []
    for sentence in re.split(r"(?<=[.;])\s+|\n", text):
        if re.search(
            r"\b(?:must|required|mandatory|essential)\b", sentence, re.IGNORECASE
        ):
            mandatory_mentions.extend(_find_skills(sentence))
    if required_heading:
        required = list(dict.fromkeys(required + mandatory_mentions))
    elif mandatory_mentions:
        required = list(dict.fromkeys(mandatory_mentions))
    elif general_heading:
        required = _section_skills(text, general_pattern)
    else:
        required = _find_skills(text)

    mandatory_keys = {skill.casefold() for skill in mandatory_mentions}
    preferred_keys = {skill.casefold() for skill in preferred}
    if not mandatory_keys:
        required = [
            skill for skill in required if skill.casefold() not in preferred_keys
        ]
    preferred = [skill for skill in preferred if skill.casefold() not in mandatory_keys]
    return required, preferred


def extract_min_cgpa(text):
    patterns = [
        r"(?:minimum|min\.?|at least)\s*(?:required\s*)?(?:CGPA|GPA)\s*(?:of|:|>=|above)?\s*(\d+(?:\.\d+)?)",
        r"(?:CGPA|GPA)\s*(?:of|:|>=|above|minimum|min\.?|at least)\s*(\d+(?:\.\d+)?)",
        r"(\d+(?:\.\d+)?)\s*(?:or above|minimum)\s*(?:CGPA|GPA)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text or "", re.IGNORECASE)
        if match and 0 <= float(match.group(1)) <= 10:
            return float(match.group(1))
    return None


def extract_graduation_years(text):
    text = text or ""
    matches = re.findall(
        r"(?:graduation|graduate|batch|passing\s+out|class\s+of)[^\d]{0,35}((?:20\d{2})(?:\s*(?:,|/|and|or|&)\s*20\d{2})*)",
        text,
        re.IGNORECASE,
    )
    years = [int(year) for group in matches for year in re.findall(r"20\d{2}", group)]
    return sorted({year for year in years if 2020 <= year <= 2040})


def extract_eligible_branches(text):
    text = text or ""
    branch_names = [
        "Computer Science",
        "Computer Science and Engineering",
        "Information Technology",
        "Electronics and Communication",
        "Electrical Engineering",
        "Mechanical Engineering",
        "Civil Engineering",
        "Chemical Engineering",
        "Production and Industrial Engineering",
        "Industrial Engineering",
        "Engineering",
        "all branches",
        "any branch",
    ]
    cue = re.search(
        r"(?:eligible|branches?|disciplines?|degrees?)\s*(?:are|:|include|accepted)?\s*([^\n.;]{0,260})|(?:only\s+)?(?:candidates|students|graduates)\s+from\s+([^\n.;]{0,260})",
        text,
        re.IGNORECASE,
    )
    if not cue:
        return []
    segment = cue.group(1) or cue.group(2) or ""
    if re.search(
        r"\b(all|any)\s+(?:engineering\s+)?branches\b", segment, re.IGNORECASE
    ):
        return ["*"]
    branches = [
        name
        for name in branch_names
        if name.casefold() in segment.casefold()
        and name.casefold() not in {"engineering"}
    ]
    # Include common abbreviations only when they occur in a branch eligibility clause.
    for abbreviation, name in [
        ("CSE", "Computer Science and Engineering"),
        ("IT", "Information Technology"),
        ("ECE", "Electronics and Communication"),
        ("EEE", "Electrical Engineering"),
    ]:
        if (
            re.search(r"(?<!\w)" + abbreviation + r"(?!\w)", segment, re.IGNORECASE)
            and name not in branches
        ):
            branches.append(name)
    return branches


def extract_experience_requirements(text):
    text = text or ""
    range_match = re.search(
        r"(?P<min>\d+(?:\.\d+)?)\s*(?:-|–|—|to)\s*(?P<max>\d+(?:\.\d+)?)\s*(?:years?|yrs?)\s*(?:of\s+)?(?:(?:relevant|professional|industry|commercial)\s+)?(?:work\s+)?experience",
        text,
        re.IGNORECASE,
    )
    if range_match:
        minimum = float(range_match.group("min"))
        maximum = float(range_match.group("max"))
        return {
            "minimum_years": minimum,
            "maximum_years": maximum,
            "entry_level": minimum == 0,
            "explicit_years": True,
            "summary": f"{minimum:g}-{maximum:g} years",
        }

    minimum_patterns = [
        r"(?:at least|minimum|min\.?|more than|over)\s*(?:of\s+)?(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)\s*(?:of\s+)?(?:(?:relevant|professional|industry|commercial)\s+)?(?:work\s+)?experience",
        r"(\d+(?:\.\d+)?)\s*\+\s*(?:years?|yrs?)\s*(?:of\s+)?(?:(?:relevant|professional|industry|commercial)\s+)?(?:work\s+)?experience",
        r"experience\s*(?:required|of|:|\-|—)?\s*(\d+(?:\.\d+)?)\s*\+\s*(?:years?|yrs?)",
    ]
    for pattern in minimum_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            minimum = float(match.group(1))
            return {
                "minimum_years": minimum,
                "maximum_years": None,
                "entry_level": minimum == 0,
                "explicit_years": True,
                "summary": f"{minimum:g}+ years",
            }

    exact_patterns = [
        r"(?:at least|minimum|min\.?)\s*(\d+(?:\.\d+)?)\s*(?:years?|yrs?)\s*(?:of\s+)?(?:(?:relevant|professional|industry|commercial)\s+)?(?:work\s+)?experience",
        r"(\d+(?:\.\d+)?)\s*(?:years?|yrs?)[' ]*(?:of\s+)?(?:(?:relevant|professional|industry|commercial)\s+)?(?:work\s+)?experience",
    ]
    for pattern in exact_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            years = float(match.group(1))
            return {
                "minimum_years": years,
                "maximum_years": years,
                "entry_level": years == 0,
                "explicit_years": True,
                "summary": f"{years:g} years",
            }

    entry_level = bool(
        re.search(
            r"\b(?:freshers?|no (?:prior )?experience|entry[- ]level|0\s*years?)\b",
            text,
            re.IGNORECASE,
        )
    )
    return {
        "minimum_years": 0.0 if entry_level else None,
        "maximum_years": 0.0 if entry_level else None,
        "entry_level": entry_level,
        "explicit_years": entry_level,
        "summary": "Entry level" if entry_level else None,
    }


def extract_experience(text):
    """Return a concise display value for a clearly stated experience range."""
    return extract_experience_requirements(text)["summary"]


def extract_job_type(text):
    text = text or ""
    if re.search(r"\bintern(?:ship)?\b", text, re.IGNORECASE):
        return "Internship"
    if re.search(r"\bfull[- ]?time\b", text, re.IGNORECASE):
        return "Full-Time"
    if re.search(r"\bcontract\b", text, re.IGNORECASE):
        return "Contract"
    return None


def extract_job_requirements(text):
    text = text or ""
    required, preferred = extract_required_and_preferred_skills(text)
    return {
        "required_skills": required,
        "preferred_skills": preferred,
        "min_cgpa": extract_min_cgpa(text),
        "eligible_branches": extract_eligible_branches(text),
        "eligible_graduation_years": extract_graduation_years(text),
        "experience_required": extract_experience(text),
        "experience_requirement": extract_experience_requirements(text),
        "job_type": extract_job_type(text),
    }


def requirements_json(value):
    return json.dumps(value, ensure_ascii=False) if value else None
