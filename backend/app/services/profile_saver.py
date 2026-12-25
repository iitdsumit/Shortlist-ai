# from app.models.student import Student
# from app.models.skill import Skill
# from app.models.project import Project
# from app.services.skills_extractor import extract_skills


# def save_student_profile(db, student_id, profile):

#     student = db.query(Student).filter(Student.student_id == student_id).first()

#     if not student:
#         raise ValueError("Student not found")

#     try:
#         # ==================================
#         # 1. UPDATE CGPA FROM RESUME
#         # ==================================

#         education = profile.get("education") or {}
#         extracted_cgpa = education.get("cgpa")

#         if extracted_cgpa is not None:
#             extracted_cgpa = float(extracted_cgpa)

#             if 0 <= extracted_cgpa <= 10:
#                 student.cgpa = extracted_cgpa
#             else:
#                 raise ValueError("Invalid CGPA extracted from resume")

#         # ==================================
#         # 2. SAVE EXTRACTED SKILLS
#         # ==================================

#         skills = profile.get("skills", [])

#         for skill_name in skills:

#             existing_skill = (
#                 db.query(Skill)
#                 .filter(Skill.student_id == student_id, Skill.skill_name == skill_name)
#                 .first()
#             )

#             if not existing_skill:

#                 new_skill = Skill(student_id=student_id, skill_name=skill_name)

#                 db.add(new_skill)

#         # ==================================
#         # 3. SAVE PROJECTS AND TECHNOLOGIES
#         # ==================================

#         projects = profile.get("projects", [])

#         for project_data in projects:

#             project_name = project_data.get("name")
#             description = project_data.get("description", "")

#             if not project_name:
#                 continue

#             # Check for duplicate project
#             existing_project = (
#                 db.query(Project)
#                 .filter(
#                     Project.student_id == student_id,
#                     Project.project_name == project_name,
#                 )
#                 .first()
#             )

#             if existing_project:
#                 continue

#             # Extract technologies from project description
#             technologies = extract_skills(description)

#             project = Project(
#                 student_id=student_id,
#                 project_name=project_name,
#                 description=description,
#                 technologies=", ".join(technologies),
#             )

#             db.add(project)

#         # ==================================
#         # 4. COMMIT DATABASE CHANGES
#         # ==================================

#         db.commit()

#         return {
#             "message": "Student profile saved successfully",
#             "student_id": student_id,
#             "updated_cgpa": student.cgpa,
#             "skills_saved": len(skills),
#             "projects_processed": len(projects),
#         }

#     except Exception:
#         db.rollback()
#         raise

from app.models.student import Student
from app.models.skill import Skill
from app.models.project import Project


def save_student_profile(db, student_id, profile):

    student = db.query(Student).filter(Student.student_id == student_id).first()

    if not student:
        raise ValueError("Student not found")

    try:

        # 1. UPDATE CGPA FROM RESUME

        education = profile.get("education") or {}
        extracted_cgpa = education.get("cgpa")

        if extracted_cgpa is not None:
            extracted_cgpa = float(extracted_cgpa)

            if 0 <= extracted_cgpa <= 10:
                student.cgpa = extracted_cgpa
            else:
                raise ValueError("Invalid CGPA extracted from resume")

        # 2. SAVE EXTRACTED SKILLS

        skills = profile.get("skills", [])

        for skill_name in skills:

            existing_skill = (
                db.query(Skill)
                .filter(Skill.student_id == student_id, Skill.skill_name == skill_name)
                .first()
            )

            if not existing_skill:
                db.add(Skill(student_id=student_id, skill_name=skill_name))

        # 3. SAVE PROJECTS

        projects = profile.get("projects", [])

        for project_data in projects:

            project_name = project_data.get("name")
            description = project_data.get("description", "")

            technologies = project_data.get("technologies", [])

            if not project_name:
                continue

            # Remove duplicate technologies
            technologies = list(dict.fromkeys(technologies))

            existing_project = (
                db.query(Project)
                .filter(
                    Project.student_id == student_id,
                    Project.project_name == project_name,
                )
                .first()
            )

            if existing_project:
                # Update existing project rather than duplicate it
                existing_project.description = description
                existing_project.technologies = ", ".join(technologies)

            else:
                project = Project(
                    student_id=student_id,
                    project_name=project_name,
                    description=description,
                    technologies=", ".join(technologies),
                )

                db.add(project)

        # 4. COMMIT

        db.commit()

        return {
            "message": "Student profile saved successfully",
            "student_id": student_id,
            "updated_cgpa": student.cgpa,
            "skills_saved": len(skills),
            "projects_processed": len(projects),
        }

    except Exception:
        db.rollback()
        raise
