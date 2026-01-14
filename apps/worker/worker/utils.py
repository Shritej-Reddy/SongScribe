"""Utility functions for worker tasks"""
import time
from functools import wraps
from celery import Task

def retry_on_failure(max_retries=3, backoff_factor=2):
    """Decorator for retrying failed tasks"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            retries = 0
            while retries < max_retries:
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    retries += 1
                    if retries >= max_retries:
                        raise
                    wait_time = backoff_factor ** retries
                    time.sleep(wait_time)
            return None
        return wrapper
    return decorator

def update_job_progress(db, job, progress: int, status: str = None):
    """Helper to update job progress"""
    job.progress = progress
    if status:
        job.status = status
    db.commit()

def handle_task_error(db, job, error: Exception):
    """Helper to handle task errors"""
    if job:
        job.status = "failed"
        job.error = str(error)
        db.commit()
