from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from pwdlib import PasswordHash

from app.database import get_db
from app.models.student import Student
from app.schemas.student import StudentCreate, StudentResponse
from app.dependencies.auth import get_current_student
router = APIRouter(prefix="/students", tags=["Students"])

password_hash = PasswordHash.recommended()

@router.get("/me", response_model=StudentResponse)
def get_my_profile(
    current_student: Student = Depends(get_current_student)
):
    return current_student

@router.post("/register", response_model=StudentResponse, status_code=201)
def register_student(student_data: StudentCreate, db: Session = Depends(get_db)):

    # 1. Check whether email already exists
    existing_student = (
        db.query(Student).filter(Student.email == student_data.email).first()
    )

    if existing_student:
        raise HTTPException(status_code=409, detail="Email already registered")

    # 2. Hash password
    hashed_password = password_hash.hash(student_data.password)

    # 3. Create student object
    new_student = Student(
        name=student_data.name,
        email=student_data.email,
        password_hash=hashed_password,
        cgpa=student_data.cgpa,
        branch=student_data.branch,
        college=student_data.college,
        graduation_year=student_data.graduation_year,
    )

    # 4. Save student in database
    try:
        db.add(new_student)
        db.commit()
        db.refresh(new_student)

    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Email already registered")

    return new_student
