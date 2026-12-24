import re

PROJECT_HEADINGS = [
    "projects",
    "academic projects",
    "personal projects",
    "technical projects",
]


def extract_projects(text):

    lines = [line.strip() for line in text.split("\n") if line.strip()]

    projects = []
    inside_projects = False
    current_project = None

    for line in lines:

        if any(
            re.fullmatch(heading, line, re.IGNORECASE) for heading in PROJECT_HEADINGS
        ):
            inside_projects = True
            continue

        if inside_projects and re.match(
            r"^(education|experience|skills|certifications|achievements)$",
            line,
            re.IGNORECASE,
        ):
            break

        if inside_projects:

            if len(line) < 100 and not line.endswith("."):
                if current_project:
                    projects.append(current_project)

                current_project = {"name": line, "description": ""}

            elif current_project:
                current_project["description"] += " " + line

    if current_project:
        projects.append(current_project)

    return projects
