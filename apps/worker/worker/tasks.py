from celery import Task
from worker.celery_app import celery_app
import time
from app.database import SessionLocal
from app.models import Job, MediaAsset
from uuid import UUID
from worker.audio_tasks import normalize_audio_task
from worker.separation_tasks import separate_stems_task
from worker.transcription_tasks import transcribe_stem_task

@celery_app.task(name="transcribe_project", bind=True)
def transcribe_project_task(self: Task, job_id: str, input_asset_id: str):
    """
    Main transcription pipeline task.
    Orchestrates: normalize -> separate -> transcribe -> export
    """
    db = SessionLocal()
    try:
        # Get job
        job = db.query(Job).filter(Job.id == UUID(job_id)).first()
        if not job:
            return {"error": "Job not found"}
        
        # Update status to running
        job.status = "running"
        job.progress = 0
        db.commit()
        
        # Step 1: Normalize audio
        normalize_result = normalize_audio_task(job_id, input_asset_id)
        if "error" in normalize_result:
            job.status = "failed"
            job.error = normalize_result["error"]
            db.commit()
            return normalize_result
        
        normalized_asset_id = normalize_result.get("normalized_asset_id")
        job.progress = 20
        db.commit()
        
        # Step 2: Separate stems
        separation_result = separate_stems_task(job_id, normalized_asset_id)
        if "error" in separation_result:
            job.status = "failed"
            job.error = separation_result["error"]
            db.commit()
            return separation_result
        
        job.progress = 60
        db.commit()
        
        # Step 3: Transcribe each stem
        from app.models import Track
        tracks = db.query(Track).filter(Track.project_id == job.project_id).all()
        
        for i, track in enumerate(tracks):
            if track.stem_asset_id:
                transcribe_result = transcribe_stem_task(
                    job_id,
                    str(track.id),
                    str(track.stem_asset_id)
                )
                if "error" in transcribe_result:
                    # Log error but continue with other tracks
                    print(f"Error transcribing track {track.id}: {transcribe_result['error']}")
            
            # Update progress
            progress = 60 + int((i + 1) / len(tracks) * 30) if tracks else 90
            job.progress = progress
            db.commit()
        
        # Step 4: Export is done as part of transcription
        job.progress = 100
        job.status = "done"
        db.commit()
        
        return {"status": "done", "progress": 100}
    except Exception as e:
        # Mark as failed
        if job:
            job.status = "failed"
            job.error = str(e)
            db.commit()
        return {"error": str(e)}
    finally:
        db.close()
