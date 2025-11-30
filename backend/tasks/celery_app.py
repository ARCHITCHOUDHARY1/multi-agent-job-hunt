"""Celery application for background task processing."""
from celery import Celery
from celery.signals import task_prerun, task_postrun, task_failure
from backend.config import settings
import logging

logger = logging.getLogger(__name__)

# Create Celery app
celery_app = Celery(
    "job_hunt_tasks",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=[
        "backend.tasks.scraping_tasks",
        "backend.tasks.parsing_tasks",
        "backend.tasks.vectorization_tasks",
    ]
)

# Celery configuration
celery_app.conf.update(
    # Result settings
    result_expires=3600,  # Results expire after 1 hour
    result_persistent=True,
    
    # Task settings
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    
    # Task routing
    task_routes={
        "backend.tasks.scraping_tasks.*": {"queue": "scraping"},
        "backend.tasks.parsing_tasks.*": {"queue": "parsing"},
        "backend.tasks.vectorization_tasks.*": {"queue": "vectorization"},
    },
    
    # Worker settings
    worker_prefetch_multiplier=4,
    worker_max_tasks_per_child=1000,
    
    # Rate limiting
    task_annotations={
        "backend.tasks.scraping_tasks.scrape_jobs": {"rate_limit": "10/m"},  # 10 per minute
        "backend.tasks.scraping_tasks.scrape_all_platforms": {"rate_limit": "5/m"},
    },
    
    # Monitoring
    task_track_started=True,
    task_send_sent_event=True,
)


# Task lifecycle signals
@task_prerun.connect
def task_prerun_handler(sender=None, task_id=None, task=None, args=None, kwargs=None, **extra):
    """Log when task starts."""
    logger.info(f"🚀 Task started: {task.name} (ID: {task_id})")


@task_postrun.connect
def task_postrun_handler(sender=None, task_id=None, task=None, args=None, kwargs=None, retval=None, state=None, **extra):
    """Log when task completes."""
    logger.info(f"✅ Task completed: {task.name} (ID: {task_id}, State: {state})")


@task_failure.connect
def task_failure_handler(sender=None, task_id=None, exception=None, args=None, kwargs=None, traceback=None, einfo=None, **extra):
    """Log when task fails."""
    logger.error(f"❌ Task failed: {sender.name} (ID: {task_id})")
    logger.error(f"   Error: {exception}")
    logger.error(f"   Traceback: {einfo}")


# Helper function to get task status
def get_task_info(task_id: str) -> dict:
    """
    Get detailed task information.
    
    Args:
        task_id: Celery task ID
        
    Returns:
        Dict with task status, result, progress, etc.
    """
    from celery.result import AsyncResult
    
    result = AsyncResult(task_id, app=celery_app)
    
    info = {
        "task_id": task_id,
        "status": result.state,
        "ready": result.ready(),
        "successful": result.successful() if result.ready() else None,
        "failed": result.failed() if result.ready() else None,
    }
    
    # Add result or error
    if result.ready():
        if result.successful():
            info["result"] = result.result
        elif result.failed():
            info["error"] = str(result.info)
    else:
        # Check for progress info
        if result.info and isinstance(result.info, dict):
            info["progress"] = result.info.get("current", 0)
            info["total"] = result.info.get("total", 100)
            info["status_message"] = result.info.get("status", "Processing...")
    
    return info


# Helper to update task progress
def update_task_progress(task, current: int, total: int, status: str = "Processing"):
    """
    Update task progress (used within task functions).
    
    Args:
        task: The Celery task instance (use self in task, can be None for local testing)
        current: Current progress value
        total: Total steps
        status: Status message
    """
    if task is None:
        # Local testing mode (no Celery)
        logger.info(f"Progress: {current}/{total} ({int((current/total)*100) if total > 0 else 0}%) - {status}")
        return
    
    task.update_state(
        state="PROGRESS",
        meta={
            "current": current,
            "total": total,
            "status": status,
            "percent": int((current / total) * 100) if total > 0 else 0
        }
    )
