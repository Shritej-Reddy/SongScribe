from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from uuid import UUID

from app.database import get_db
from app.models import Job, Project
from app.schemas import JobResponse, JobCreate
from app.routers.auth import get_current_user_id
# Import will be done dynamically to avoid circular imports

router = APIRouter()

@router.post("/projects/{project_id}/transcribe", response_model=JobResponse)
async def create_transcription_job(
    project_id: UUID,
    job_data: JobCreate,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    """Enqueue a transcription job"""
    # Verify project belongs to user
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == UUID(user_id)
    ).first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    # Create job
    job = Job(
        project_id=project_id,
        status="queued",
        progress=0
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    
    # Enqueue Celery task
    # Note: In production, import from worker package
    # For now, task will be picked up by worker
    from celery import Celery
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    celery_app = Celery("songscribe", broker=REDIS_URL, backend=REDIS_URL)
    celery_app.send_task("transcribe_project", args=[str(job.id), str(job_data.input_asset_id)])
    
    return job

@router.get("/{job_id}", response_model=JobResponse)
async def get_job(
    job_id: UUID,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    """Get job status"""
    job = db.query(Job).filter(Job.id == job_id).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    # Verify project belongs to user
    if job.project.user_id != UUID(user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    return job
