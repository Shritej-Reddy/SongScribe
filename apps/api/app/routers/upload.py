from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from uuid import UUID, uuid4
import os
import boto3
from datetime import timedelta

from app.database import get_db
from app.models import Project, MediaAsset
from app.schemas import UploadRequest, UploadResponse, IngestURLRequest, IngestURLResponse
from app.routers.auth import get_current_user_id

router = APIRouter()

def get_s3_client():
    """Get S3 client (or MinIO for local dev)"""
    endpoint = os.getenv("S3_ENDPOINT")
    access_key = os.getenv("S3_ACCESS_KEY", "")
    secret_key = os.getenv("S3_SECRET_KEY", "")
    
    if endpoint:
        # MinIO or S3-compatible
        return boto3.client(
            's3',
            endpoint_url=endpoint,
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key
        )
    else:
        # AWS S3
        return boto3.client('s3')

@router.post("/projects/{project_id}/upload", response_model=UploadResponse)
async def get_upload_url(
    project_id: UUID,
    upload_req: UploadRequest,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    """Get presigned URL for direct upload"""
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
    
    # Create asset record
    asset_id = uuid4()
    bucket = os.getenv("S3_BUCKET", "songscribe-dev")
    key = f"projects/{project_id}/assets/{asset_id}/{upload_req.filename}"
    
    asset = MediaAsset(
        id=asset_id,
        project_id=project_id,
        type="input",
        kind="audio",
        url=key
    )
    db.add(asset)
    db.commit()
    
    # Generate presigned URL
    s3_client = get_s3_client()
    try:
        upload_url = s3_client.generate_presigned_url(
            'put_object',
            Params={'Bucket': bucket, 'Key': key, 'ContentType': upload_req.content_type},
            ExpiresIn=3600
        )
    except Exception as e:
        db.delete(asset)
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate upload URL: {str(e)}"
        )
    
    return UploadResponse(
        upload_url=upload_url,
        asset_id=asset_id,
        expires_in=3600
    )

@router.post("/projects/{project_id}/ingest-url", response_model=IngestURLResponse)
async def ingest_url(
    project_id: UUID,
    ingest_req: IngestURLRequest,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    """Ingest audio from a video URL"""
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
    
    # Create job for URL ingestion
    # TODO: Implement actual URL ingestion worker task
    from app.models import Job
    job = Job(
        project_id=project_id,
        status="queued",
        progress=0
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    
    # Enqueue URL ingestion task
    from worker.audio_tasks import ingest_url_task
    ingest_url_task.delay(str(job.id), ingest_req.url)
    
    return IngestURLResponse(
        job_id=job.id,
        status="queued"
    )
