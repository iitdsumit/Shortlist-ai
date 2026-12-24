import os
import shutil
from pathlib import Path


class ResumeStorageError(RuntimeError):
    pass


def _backend():
    configured = os.getenv("RESUME_STORAGE_BACKEND")
    if configured:
        return configured.strip().lower()
    if os.getenv("ENVIRONMENT", "development").lower() == "production":
        return "s3"
    return "local"


def _s3_settings():
    bucket = os.getenv("RESUME_S3_BUCKET")
    if not bucket:
        raise ResumeStorageError("RESUME_S3_BUCKET must be set for cloud resume storage")
    try:
        import boto3
    except ImportError as error:
        raise ResumeStorageError("Install boto3 to use S3 resume storage") from error
    client = boto3.client("s3", region_name=os.getenv("AWS_REGION") or os.getenv("AWS_DEFAULT_REGION"))
    return client, bucket


def validate_resume_storage_config():
    if os.getenv("ENVIRONMENT", "development").lower() == "production":
        if _backend() != "s3":
            raise ResumeStorageError("Production requires RESUME_STORAGE_BACKEND=s3")
        _s3_settings()


def store_resume(local_file, student_id, stored_name):
    backend = _backend()
    if os.getenv("ENVIRONMENT", "development").lower() == "production" and backend != "s3":
        raise ResumeStorageError("Production requires RESUME_STORAGE_BACKEND=s3")
    if backend == "s3":
        client, bucket = _s3_settings()
        object_key = f"resumes/{student_id}/{stored_name}"
        extension = Path(stored_name).suffix.lower()
        content_type = "application/pdf" if extension == ".pdf" else "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        try:
            client.upload_file(local_file, bucket, object_key, ExtraArgs={"ContentType": content_type, "ServerSideEncryption": "AES256"})
        except Exception as error:
            raise ResumeStorageError("Could not store the resume in S3") from error
        return f"s3://{bucket}/{object_key}"

    if backend != "local":
        raise ResumeStorageError("RESUME_STORAGE_BACKEND must be 'local' or 's3'")
    upload_dir = Path(__file__).resolve().parents[2] / "uploads" / "resumes"
    upload_dir.mkdir(parents=True, exist_ok=True)
    destination = upload_dir / stored_name
    shutil.copyfile(local_file, destination)
    return str(destination.resolve())


def delete_resume(location, strict=False):
    if not location:
        return
    if location.startswith("s3://"):
        try:
            bucket, object_key = location[5:].split("/", 1)
            client, configured_bucket = _s3_settings()
            if bucket == configured_bucket:
                client.delete_object(Bucket=bucket, Key=object_key)
        except Exception as error:
            # Cleanup is best-effort; never hide the original database or upload error.
            if strict:
                raise ResumeStorageError("Resume record was removed, but S3 could not delete its file") from error
        return
    try:
        Path(location).unlink(missing_ok=True)
    except OSError as error:
        if strict:
            raise ResumeStorageError("Resume record was removed, but the stored file could not be deleted") from error
