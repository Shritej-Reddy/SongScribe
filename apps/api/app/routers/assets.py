from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from uuid import UUID
import os
import boto3
from datetime import timedelta

from app.database import get_db
from app.models import MediaAsset, Project
from app.routers.auth import get_current_user_id

router = APIRouter()

def get_s3_client():
    """Get S3 client"""
    endpoint = os.getenv("S3_ENDPOINT")
    access_key = os.getenv("S3_ACCESS_KEY", "")
    secret_key = os.getenv("S3_SECRET_KEY", "")
    
    if endpoint:
        return boto3.client(
            's3',
            endpoint_url=endpoint,
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key
        )
    else:
        return boto3.client('s3')

@router.get("/assets/{asset_id}/download")
async def get_download_url(
    asset_id: UUID,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    """Get presigned download URL for an asset"""
    asset = db.query(MediaAsset).filter(MediaAsset.id == asset_id).first()
    
    if not asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found"
        )
    
    # Verify project belongs to user
    project = db.query(Project).filter(
        Project.id == asset.project_id,
        Project.user_id == UUID(user_id)
    ).first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    # Generate presigned URL
    s3_client = get_s3_client()
    bucket = os.getenv("S3_BUCKET", "songscribe-dev")
    
    try:
        download_url = s3_client.generate_presigned_url(
            'get_object',
            Params={'Bucket': bucket, 'Key': asset.url},
            ExpiresIn=3600
        )
        
        return {
            "download_url": download_url,
            "expires_in": 3600
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate download URL: {str(e)}"
        )
