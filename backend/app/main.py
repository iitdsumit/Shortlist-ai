import os

from fastapi import FastAPI
from app.routes import students
from app.routes import auth
from app.routes import resumes
from app.routes import eligible_jobs
from app.routes import recommendations
from app.routes import applications
from fastapi.middleware.cors import CORSMiddleware
from app.services.resume_storage import validate_resume_storage_config

validate_resume_storage_config()

app = FastAPI(
    title="ShortlistAI",
    description="AI-powered job discovery platform",
    version="1.0.0",
)

cors_origins = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://127.0.0.1:5500,http://localhost:5500",
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(applications.router)
app.include_router(recommendations.router)
app.include_router(eligible_jobs.router)
app.include_router(students.router)
app.include_router(auth.router)
app.include_router(resumes.router)

@app.get("/")
def home():
    return {"message": "Welcome to ShortlistAI"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
