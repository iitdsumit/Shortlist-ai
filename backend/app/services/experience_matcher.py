from datetime import date
import re
from app.services.job_requirement_extractor import extract_experience_requirements

YEAR_DAYS = 365.2425
MONTHS = {name.casefold(): number for number, names in enumerate((('jan','january'),('feb','february'),('mar','march'),('apr','april'),('may',),('jun','june'),('jul','july'),('aug','august'),('sep','sept','september'),('oct','october'),('nov','november'),('dec','december')), 1) for name in names}
SECTION = re.compile(r'(?im)^\s*(?:professional\s+experience|work\s+experience|employment\s+history|experience)\s*:?\s*$')
NEXT_SECTION = re.compile(r'(?im)^\s*(?:education|projects?|skills|certifications?|achievements|publications|references)\s*:?\s*$')
DATE_TOKEN = r'(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)[,.]?\s+\d{4}|\d{4}[-/]\d{1,2}|\d{1,2}[-/]\d{4}|\d{4}'
RANGE = re.compile(rf'(?P<start>{DATE_TOKEN})\s*(?:-|–|—|to|through)\s*(?P<end>{DATE_TOKEN}|present|current|now)', re.I)


def _date_value(value, as_of):
    value = value.strip().replace(',', '')
    if value.casefold() in {'present','current','now'}:
        return as_of
    month_match = re.match(r'([A-Za-z]+)\.?\s+(\d{4})$', value)
    if month_match:
        month = MONTHS.get(month_match.group(1).casefold()[:3])
        return date(int(month_match.group(2)), month, 1) if month else None
    if re.fullmatch(r'\d{4}[-/]\d{1,2}', value):
        year, month = re.split(r'[-/]', value)
        return date(int(year), int(month), 1) if 1 <= int(month) <= 12 else None
    if re.fullmatch(r'\d{1,2}[-/]\d{4}', value):
        month, year = re.split(r'[-/]', value)
        return date(int(year), int(month), 1) if 1 <= int(month) <= 12 else None
    if re.fullmatch(r'\d{4}', value):
        return date(int(value), 1, 1)
    return None


def _experience_section(text):
    sections = []
    for match in SECTION.finditer(text or ''):
        tail = text[match.end():]
        boundary = NEXT_SECTION.search(tail)
        sections.append(tail[:boundary.start()] if boundary else tail[:12000])
    return '\n'.join(sections)


def _resume_experience_years(student, as_of):
    intervals = []
    explicit_years = []
    for resume in getattr(student, 'resumes', None) or []:
        text = getattr(resume, 'extracted_text', '') or ''
        for value in re.findall(r'\b(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)\s+(?:of\s+)?(?:relevant\s+|professional\s+|industry\s+)?experience\b', text, re.I):
            explicit_years.append(float(value))
        section = _experience_section(text)
        for match in RANGE.finditer(section):
            start, end = _date_value(match.group('start'), as_of), _date_value(match.group('end'), as_of)
            if not start or not end or start > as_of or end < start:
                continue
            context = section[max(0, match.start()-100):min(len(section), match.end()+140)].casefold()
            weight = 0.5 if re.search(r'\b(intern(ship)?|part[- ]time)\b', context) else 1.0
            intervals.append((start, min(end, as_of), weight))
    dated_years = None
    if intervals:
        boundaries = sorted({point for start, end, _ in intervals for point in (start, end)})
        days = 0.0
        for left, right in zip(boundaries, boundaries[1:]):
            weight = max((factor for start, end, factor in intervals if start < right and end > left), default=0.0)
            days += max(0, (right-left).days) * weight
        dated_years = round(days / YEAR_DAYS, 2)
    if explicit_years and dated_years is not None:
        return max(dated_years, max(explicit_years))
    if explicit_years:
        return max(explicit_years)
    return dated_years


def _job_experience_requirement(job):
    description = getattr(job, 'job_description', '') or ''
    parsed = extract_experience_requirements(description)
    stored = getattr(job, 'experience_required', None)
    if stored:
        from_stored = extract_experience_requirements(f'{stored} experience')
        if from_stored['minimum_years'] is not None:
            return from_stored
    return parsed


def calculate_experience_fit(student, job, as_of=None):
    """Softly score experience requirements using evidence in uploaded resumes only."""
    as_of = as_of or date.today()
    requirement = _job_experience_requirement(job)
    years = _resume_experience_years(student, as_of)
    minimum, maximum = requirement['minimum_years'], requirement['maximum_years']
    if minimum is None or years is None:
        score, meets_minimum = 50.0, None
    elif minimum > 0:
        score = min(100.0, round(years / minimum * 100, 2))
        meets_minimum = years >= minimum
    else:
        score, meets_minimum = (100.0 if maximum is None or years <= maximum else 80.0), True
    return {
        'score': round(score, 2), 'student_years': years,
        'minimum_years': minimum, 'maximum_years': maximum,
        'meets_minimum': meets_minimum,
        'evidence_source': 'resume' if years is not None else None,
        'requirement': requirement['summary'],
    }
