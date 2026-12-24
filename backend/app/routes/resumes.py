import os
import tempfile
import uuid

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth import get_current_student
from app.models.resume import Resume
from app.models.student import Student
from app.services.resume_parser import extract_resume_text
from app.services.resume_storage import ResumeStorageError, delete_resume, store_resume
from sqlalchemy import desc

router = APIRouter(prefix="/resumes", tags=["Resumes"])
MAX_RESUME_SIZE = 5 * 1024 * 1024


@router.get("/")
def list_my_resumes(
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    resumes = (
        db.query(Resume)
        .filter(Resume.student_id == current_student.student_id)
        .order_by(desc(Resume.uploaded_at))
        .all()
    )
    return [
        {
            "resume_id": resume.resume_id,
            "file_name": resume.file_name,
            "uploaded_at": resume.uploaded_at,
        }
        for resume in resumes
    ]


@router.delete("/{resume_id}")
def delete_my_resume(
    resume_id: int,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    resume = (
        db.query(Resume)
        .filter(
            Resume.resume_id == resume_id,
            Resume.student_id == current_student.student_id,
        )
        .first()
    )
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    stored_path = resume.file_path
    db.delete(resume)
    db.commit()
    try:
        delete_resume(stored_path, strict=True)
    except ResumeStorageError as error:
        raise HTTPException(status_code=502, detail=str(error)) from error
    return {"message": "Resume deleted successfully", "resume_id": resume_id}


@router.post("/upload")
def upload_resume(
    file: UploadFile = File(...),
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    original_name = os.path.basename(file.filename or "")
    extension = os.path.splitext(original_name)[1].lower()
    if extension not in {".pdf", ".docx"}:
        raise HTTPException(status_code=400, detail="Only PDF and DOCX files are allowed")

    stored_name = f"{uuid.uuid4().hex}{extension}"
    temporary_path = None
    stored_path = None
    total_size = 0
    try:
        with tempfile.NamedTemporaryFile(prefix="shortlist-resume-", suffix=extension, delete=False) as buffer:
            temporary_path = buffer.name
            while True:
                chunk = file.file.read(1024 * 1024)
                if not chunk:
                    break
                total_size += len(chunk)
                if total_size > MAX_RESUME_SIZE:
                    raise HTTPException(status_code=413, detail="Resume must be smaller than 5 MB")
                buffer.write(chunk)

        extracted_text = extract_resume_text(temporary_path)
        if not extracted_text.strip():
            raise HTTPException(status_code=400, detail="Could not extract text from resume")

        stored_path = store_resume(temporary_path, current_student.student_id, stored_name)
        new_resume = Resume(
            student_id=current_student.student_id,
            file_name=original_name,
            file_path=stored_path,
            extracted_text=extracted_text,
        )
        db.add(new_resume)
        db.commit()
        db.refresh(new_resume)
        return {
            "message": "Resume uploaded successfully",
            "resume_id": new_resume.resume_id,
            "file_name": new_resume.file_name,
            "student_id": new_resume.student_id,
            "text_extracted": True,
        }
    except HTTPException:
        db.rollback()
        delete_resume(stored_path)
        raise
    except ResumeStorageError as error:
        db.rollback()
        raise HTTPException(status_code=503, detail=str(error)) from error
    except Exception as error:
        db.rollback()
        delete_resume(stored_path)
        raise HTTPException(status_code=500, detail="Resume upload failed") from error
    finally:
        if temporary_path and os.path.exists(temporary_path):
            os.remove(temporary_path)
        file.file.close()
