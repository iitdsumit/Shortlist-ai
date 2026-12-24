from app.models.student import Student
from app.models.skill import Skill
from app.models.project import Project


def save_student_profile(db, student_id, profile):

    student = db.query(Student).filter(Student.student_id == student_id).first()

    if not student:
        raise ValueError("Student not found")

    try:
        # 1. Save extracted CGPA only if it is not conflicting
        extracted_cgpa = profile["education"].get("cgpa")

        if extracted_cgpa is not None:
            if abs(float(student.cgpa) - extracted_cgpa) > 0.01:
                raise ValueError(
                    "Resume CGPA differs from registered CGPA. "
                    "Student confirmation is required."
                )

        # 2. Save skills
        for skill_name in profile["skills"]:

            existing_skill = (
                db.query(Skill)
                .filter(Skill.student_id == student_id, Skill.skill_name == skill_name)
                .first()
            )

            if not existing_skill:
                new_skill = Skill(student_id=student_id, skill_name=skill_name)

                db.add(new_skill)

        # 3. Save projects
        for project_data in profile["projects"]:

            project = Project(
                student_id=student_id,
                project_name=project_data["name"],
                description=project_data["description"],
            )

            db.add(project)

        db.commit()

        return {
            "message": "Student profile saved successfully",
            "student_id": student_id,
        }

    except Exception:
        db.rollback()
        raise
