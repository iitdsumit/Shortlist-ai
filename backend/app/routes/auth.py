from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.student import Student
from app.schemas.auth import LoginRequest, TokenResponse
from app.services.security import verify_password, create_access_token

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=TokenResponse)
def login(login_data: LoginRequest, db: Session = Depends(get_db)):

    student = db.query(Student).filter(Student.email == login_data.email).first()

    if not student:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    if not verify_password(login_data.password, student.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    access_token = create_access_token({"sub": str(student.student_id)})

    return {"access_token": access_token, "token_type": "bearer"}
