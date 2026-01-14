from celery import Task
from worker.celery_app import celery_app
import os
import boto3
import subprocess
import tempfile
from app.database import SessionLocal
from app.models import Job, MediaAsset
from uuid import UUID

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

@celery_app.task(name="normalize_audio", bind=True)
def normalize_audio_task(self: Task, job_id: str, input_asset_id: str):
    """
    Normalize audio file using ffmpeg.
    Converts to WAV format, 44.1kHz, mono/stereo.
    """
    db = SessionLocal()
    s3_client = get_s3_client()
    bucket = os.getenv("S3_BUCKET", "songscribe-dev")
    
    try:
        # Get input asset
        input_asset = db.query(MediaAsset).filter(MediaAsset.id == UUID(input_asset_id)).first()
        if not input_asset:
            return {"error": "Input asset not found"}
        
        # Get job
        job = db.query(Job).filter(Job.id == UUID(job_id)).first()
        if not job:
            return {"error": "Job not found"}
        
        job.status = "running"
        job.progress = 5
        db.commit()
        
        # Download input file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.tmp') as tmp_input:
            input_path = tmp_input.name
            s3_client.download_fileobj(bucket, input_asset.url, tmp_input)
        
        # Normalize with ffmpeg
        output_path = input_path.replace('.tmp', '_normalized.wav')
        ffmpeg_cmd = [
            'ffmpeg', '-i', input_path,
            '-ar', '44100',  # Sample rate
            '-ac', '2',      # Stereo
            '-y',            # Overwrite output
            output_path
        ]
        
        subprocess.run(ffmpeg_cmd, check=True, capture_output=True)
        
        # Upload normalized file
        normalized_key = f"{input_asset.url.rsplit('/', 1)[0]}/normalized.wav"
        with open(output_path, 'rb') as f:
            s3_client.upload_fileobj(f, bucket, normalized_key)
        
        # Create normalized asset
        normalized_asset = MediaAsset(
            project_id=input_asset.project_id,
            type="input",
            kind="audio",
            url=normalized_key,
            meta={"normalized": True, "sample_rate": 44100, "channels": 2}
        )
        db.add(normalized_asset)
        db.commit()
        db.refresh(normalized_asset)
        
        # Cleanup
        os.unlink(input_path)
        os.unlink(output_path)
        
        job.progress = 20
        db.commit()
        
        return {
            "status": "done",
            "normalized_asset_id": str(normalized_asset.id)
        }
    except Exception as e:
        if job:
            job.status = "failed"
            job.error = str(e)
            db.commit()
        return {"error": str(e)}
    finally:
        db.close()

@celery_app.task(name="ingest_url", bind=True)
def ingest_url_task(self: Task, job_id: str, url: str):
    """
    Extract audio from video URL (YouTube, etc.)
    Placeholder - will use yt-dlp in production
    """
    db = SessionLocal()
    s3_client = get_s3_client()
    bucket = os.getenv("S3_BUCKET", "songscribe-dev")
    
    try:
        job = db.query(Job).filter(Job.id == UUID(job_id)).first()
        if not job:
            return {"error": "Job not found"}
        
        job.status = "running"
        job.progress = 10
        db.commit()
        
        # Extract audio using yt-dlp
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as tmp_output:
            output_path = tmp_output.name
        
        yt_dlp_cmd = [
            'yt-dlp',
            '-x',  # Extract audio
            '--audio-format', 'wav',
            '--audio-quality', '0',  # Best quality
            '-o', output_path,
            url
        ]
        
        subprocess.run(yt_dlp_cmd, check=True, capture_output=True)
        
        job.progress = 40
        db.commit()
        
        # Upload extracted audio
        project = job.project
        asset_key = f"projects/{project.id}/assets/{job.id}/extracted.wav"
        
        with open(output_path, 'rb') as f:
            s3_client.upload_fileobj(f, bucket, asset_key)
        
        # Create asset record
        extracted_asset = MediaAsset(
            project_id=project.id,
            type="input",
            kind="audio",
            url=asset_key,
            meta={"source": "url", "url": url}
        )
        db.add(extracted_asset)
        db.commit()
        db.refresh(extracted_asset)
        
        # Cleanup
        os.unlink(output_path)
        
        job.progress = 100
        job.status = "done"
        db.commit()
        
        return {
            "status": "done",
            "asset_id": str(extracted_asset.id)
        }
    except Exception as e:
        if job:
            job.status = "failed"
            job.error = str(e)
            db.commit()
        return {"error": str(e)}
    finally:
        db.close()
