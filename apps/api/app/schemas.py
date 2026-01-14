from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from uuid import UUID

# Project schemas
class ProjectCreate(BaseModel):
    title: str

class ProjectResponse(BaseModel):
    id: UUID
    user_id: UUID
    title: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class ProjectDetail(ProjectResponse):
    tracks: Optional[List['TrackResponse']] = []
    assets: Optional[List['MediaAssetResponse']] = []
    jobs: Optional[List['JobResponse']] = []

# Job schemas
class JobResponse(BaseModel):
    id: UUID
    project_id: UUID
    status: str
    progress: int
    error: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class JobCreate(BaseModel):
    input_asset_id: UUID

# Media Asset schemas
class MediaAssetResponse(BaseModel):
    id: UUID
    project_id: UUID
    type: str
    kind: str
    url: str
    meta: dict = {}
    created_at: datetime
    
    class Config:
        from_attributes = True

# Track schemas
class TrackResponse(BaseModel):
    id: UUID
    project_id: UUID
    name: str
    confidence: Optional[float] = None
    stem_asset_id: Optional[UUID] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

# Upload schemas
class UploadRequest(BaseModel):
    filename: str
    content_type: str

class UploadResponse(BaseModel):
    upload_url: str
    asset_id: UUID
    expires_in: int

class IngestURLRequest(BaseModel):
    url: str

class IngestURLResponse(BaseModel):
    job_id: UUID
    status: str
