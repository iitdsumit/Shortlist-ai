import re

PROJECT_HEADINGS = {
    "projects",
    "academic projects",
    "personal projects",
    "technical projects",
}

STOP_HEADINGS = {
    "education",
    "academic details",
    "scholastic achievements",
    "internship",
    "internships",
    "experience",
    "technical skills",
    "skills",
    "certifications",
    "achievements",
    "extra curricular activities",
    "extracurricular activities",
    "positions of responsibility",
}

DATE_PATTERN = re.compile(
    r"\b\d{1,2}/\d{4}\s*[-–—]\s*" r"(?:\d{1,2}/\d{4}|present)\b", re.IGNORECASE
)


def extract_project_details(line):

    line = re.sub(r"^[•●▪\-\s]+", "", line).strip()

    # Remove date
    line = DATE_PATTERN.sub("", line).strip()

    # Separate project name and technologies
    parts = line.split(":", 1)

    name = parts[0].strip(" :,|-")

    technologies = []

    if len(parts) > 1:
        technologies = [item.strip() for item in parts[1].split(",") if item.strip()]

    return name, technologies


def extract_projects(text):

    lines = [line.strip() for line in text.splitlines() if line.strip()]

    projects = []
    inside_projects = False
    current_project = None

    for line in lines:

        normalized = re.sub(r"[^a-z ]", "", line.lower()).strip()

        # Start project extraction
        if normalized in PROJECT_HEADINGS:
            inside_projects = True
            continue

        # Stop at the next resume section
        if inside_projects and normalized in STOP_HEADINGS:
            break

        if not inside_projects:
            continue

        # Ignore standalone date lines
        if DATE_PATTERN.fullmatch(line):
            continue

        cleaned_line = re.sub(r"^[•●▪\-\s]+", "", line).strip()

        # New project title
        if DATE_PATTERN.search(line):

            name, technologies = extract_project_details(cleaned_line)

            if name:

                if current_project:
                    projects.append(current_project)

                current_project = {
                    "name": name,
                    "description": "",
                    "technologies": technologies,
                }

            continue

        # Add description to current project
        if current_project:
            current_project["description"] += " " + cleaned_line

    if current_project:
        projects.append(current_project)

    # Remove empty projects
    projects = [
        project
        for project in projects
        if project["name"] and project["description"].strip()
    ]

    return projects
