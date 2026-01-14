from celery import Task
from worker.celery_app import celery_app
import os
import boto3
import tempfile
from app.database import SessionLocal
from app.models import Job, MediaAsset, Track
from uuid import UUID
import torch
from demucs.pretrained import get_model
from demucs.audio import AudioFile, save_audio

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

@celery_app.task(name="separate_stems", bind=True)
def separate_stems_task(self: Task, job_id: str, normalized_asset_id: str):
    """
    Separate audio into stems using Demucs.
    Creates stems: vocals, drums, bass, other
    """
    db = SessionLocal()
    s3_client = get_s3_client()
    bucket = os.getenv("S3_BUCKET", "songscribe-dev")
    
    try:
        # Get normalized asset
        normalized_asset = db.query(MediaAsset).filter(
            MediaAsset.id == UUID(normalized_asset_id)
        ).first()
        if not normalized_asset:
            return {"error": "Normalized asset not found"}
        
        # Get job
        job = db.query(Job).filter(Job.id == UUID(job_id)).first()
        if not job:
            return {"error": "Job not found"}
        
        job.status = "running"
        job.progress = 20
        db.commit()
        
        # Download normalized audio
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as tmp_input:
            input_path = tmp_input.name
            s3_client.download_fileobj(bucket, normalized_asset.url, tmp_input)
        
        job.progress = 25
        db.commit()
        
        # Load Demucs model
        model_name = "htdemucs"
        device = "cuda" if torch.cuda.is_available() else "cpu"
        model = get_model(model_name)
        model.to(device)
        model.eval()
        
        job.progress = 30
        db.commit()
        
        # Load audio
        wav = AudioFile(input_path).read(streams=0, samplerate=model.samplerate, channels=model.audio_channels)
        wav = torch.from_numpy(wav).float()
        if wav.dim() == 1:
            wav = wav[None]
        ref = wav.mean(0)
        wav = (wav - ref.mean()) / ref.std()
        wav = wav[None].to(device)
        
        job.progress = 40
        db.commit()
        
        # Separate
        with torch.no_grad():
            sources = model(wav)
            sources = sources * ref.std() + ref.mean()
        
        job.progress = 60
        db.commit()
        
        # Save stems and upload
        stem_names = ["vocals", "drums", "bass", "other"]
        stem_assets = []
        
        for i, stem_name in enumerate(stem_names):
            # Save stem to temp file
            stem_path = input_path.replace('.wav', f'_{stem_name}.wav')
            save_audio(sources[0, i].cpu(), stem_path, samplerate=model.samplerate)
            
            # Upload to S3
            stem_key = f"{normalized_asset.url.rsplit('/', 1)[0]}/stem_{stem_name}.wav"
            with open(stem_path, 'rb') as f:
                s3_client.upload_fileobj(f, bucket, stem_key)
            
            # Create media asset
            stem_asset = MediaAsset(
                project_id=normalized_asset.project_id,
                type="stem",
                kind="audio",
                url=stem_key,
                meta={"stem": stem_name, "model": model_name}
            )
            db.add(stem_asset)
            db.commit()
            db.refresh(stem_asset)
            stem_assets.append(stem_asset)
            
            # Create track
            track = Track(
                project_id=normalized_asset.project_id,
                name=stem_name,
                confidence=0.9,  # Placeholder
                stem_asset_id=stem_asset.id
            )
            db.add(track)
            db.commit()
            
            # Cleanup temp file
            os.unlink(stem_path)
        
        # Cleanup
        os.unlink(input_path)
        
        job.progress = 80
        db.commit()
        
        return {
            "status": "done",
            "stems": [str(asset.id) for asset in stem_assets]
        }
    except Exception as e:
        if job:
            job.status = "failed"
            job.error = str(e)
            db.commit()
        return {"error": str(e)}
    finally:
        db.close()
