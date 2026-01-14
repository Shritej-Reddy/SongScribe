from celery import Celery
import os
from dotenv import load_dotenv

load_dotenv()

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

celery_app = Celery(
    "songscribe",
    broker=REDIS_URL,
    backend=REDIS_URL
)

celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
)

@celery_app.task(name="transcribe_project")
def transcribe_project_task(job_id: str, input_asset_id: str):
    """
    Placeholder transcription task.
    This will be implemented in the worker service.
    """
    # For now, just update job status
    # Actual implementation will be in apps/worker
    pass
