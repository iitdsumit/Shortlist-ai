import re


def extract_cgpa(text):

    patterns = [
        r"CGPA\s*[:\-]?\s*(\d+(?:\.\d+)?)",
        r"GPA\s*[:\-]?\s*(\d+(?:\.\d+)?)",
        r"Grade Point Average\s*[:\-]?\s*(\d+(?:\.\d+)?)",
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            value = float(match.group(1))

            if 0 < value <= 10:
                return value

    return None


def extract_graduation_year(text):

    pattern = r"\b(202[0-9]|203[0-5])\b"

    match = re.search(pattern, text)

    if match:
        return int(match.group(1))

    return None


def extract_degree(text):

    degrees = ["B.Tech", "B.E.", "M.Tech", "M.E.", "BCA", "MCA", "B.Sc", "M.Sc", "MBA"]

    for degree in degrees:

        if re.search(re.escape(degree), text, re.IGNORECASE):
            return degree

    return None


def extract_education(text):

    return {
        "degree": extract_degree(text),
        "cgpa": extract_cgpa(text),
        "graduation_year": extract_graduation_year(text),
    }
