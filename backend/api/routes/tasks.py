from fastapi import APIRouter
from typing import List, Dict, Any, Optional
from pydantic import BaseModel

from backend.tasks.celery_app import celery_app, get_task_info
from backend.tasks.scraping_tasks import scrape_jobs, scrape_all_platforms, scrape_multiple_queries
from backend.tasks.parsing_tasks import parse_resume_task, parse_multiple_resumes
from backend.tasks.vectorization_tasks import vectorize_jobs_batch, vectorize_resume_batch

router = APIRouter(prefix="/tasks", tags=["Background Tasks"])


class TaskSubmitRequest(BaseModel):
    """Request model for task submission."""
    task_type: str
    params: Dict[str, Any]
    session_id: Optional[str] = None


class TaskStatusResponse(BaseModel):
    """Response model for task status."""
    task_id: str
    status: str
    ready: bool
    successful: Optional[bool] = None
    failed: Optional[bool] = None
    result: Optional[Any] = None
    error: Optional[str] = None
    progress: Optional[int] = None
    total: Optional[int] = None
    status_message: Optional[str] = None


@router.post("/scrape")
async def submit_scrape_task(query: str, location: str = "", max_results: int = 100, session_id: Optional[str] = None):
    """
    Submit a job scraping task to Celery.
    
    Returns task ID for tracking progress.
    """
    task = scrape_jobs.delay(
        query=query,
        location=location,
        max_results=max_results,
        session_id=session_id
    )
    
    return {
        "task_id": task.id,
        "status": "submitted",
        "message": f"Scraping job: {query}"
    }


@router.post("/scrape-multi-platform")
async def submit_multi_platform_scrape(
    query: str,
    location: str = "",
    platforms: List[str] = None,
    max_results_per_platform: int = 25,
    session_id: Optional[str] = None
):
    """Submit multi-platform scraping task."""
    task = scrape_all_platforms.delay(
        query=query,
        location=location,
        platforms=platforms,
        max_results_per_platform=max_results_per_platform,
        session_id=session_id
    )
    
    return {
        "task_id": task.id,
        "status": "submitted",
        "message": f"Scraping platforms: {platforms or ['all']}"
    }


@router.post("/scrape-multi-query")
async def submit_multi_query_scrape(
    queries: List[str],
    location: str = "",
    max_results_per_query: int = 50,
    session_id: Optional[str] = None
):
    """Submit multi-query scraping task."""
    task = scrape_multiple_queries.delay(
        queries=queries,
        location=location,
        max_results_per_query=max_results_per_query,
        session_id=session_id
    )
    
    return {
        "task_id": task.id,
        "status": "submitted",
        "message": f"Scraping {len(queries)} queries"
    }


@router.post("/parse-resume")
async def submit_parse_resume_task(file_path: str, session_id: Optional[str] = None):
    """Submit resume parsing task."""
    task = parse_resume_task.delay(
        file_path=file_path,
        session_id=session_id
    )
    
    return {
        "task_id": task.id,
        "status": "submitted",
        "message": f"Parsing resume: {file_path}"
    }


@router.post("/parse-resumes-batch")
async def submit_batch_parse_resumes(file_paths: List[str], session_id: Optional[str] = None):
    """Submit batch resume parsing task."""
    task = parse_multiple_resumes.delay(
        file_paths=file_paths,
        session_id=session_id
    )
    
    return {
        "task_id": task.id,
        "status": "submitted",
        "message": f"Parsing {len(file_paths)} resumes"
    }


@router.post("/vectorize-jobs")
async def submit_vectorize_jobs_task(jobs: List[Dict[str, Any]], session_id: Optional[str] = None):
    """Submit job vectorization task."""
    task = vectorize_jobs_batch.delay(
        jobs=jobs,
        session_id=session_id
    )
    
    return {
        "task_id": task.id,
        "status": "submitted",
        "message": f"Vectorizing {len(jobs)} jobs"
    }


@router.post("/vectorize-resume")
async def submit_vectorize_resume_task(
    resume_text: str,
    metadata: Dict[str, Any] = None,
    session_id: Optional[str] = None
):
    """Submit resume vectorization task."""
    task = vectorize_resume_batch.delay(
        resume_text=resume_text,
        metadata=metadata,
        session_id=session_id
    )
    
    return {
        "task_id": task.id,
        "status": "submitted",
        "message": "Vectorizing resume"
    }


@router.get("/{task_id}", response_model=TaskStatusResponse)
async def get_task_status(task_id: str):
    """
    Get status of a background task.
    
    Returns task status, progress, result, or error.
    """
    info = get_task_info(task_id)
    return TaskStatusResponse(**info)


@router.delete("/{task_id}")
async def cancel_task(task_id: str):
    """Cancel a running background task."""
    celery_app.control.revoke(task_id, terminate=True)
    
    return {
        "task_id": task_id,
        "status": "cancelled",
        "message": "Task cancellation requested"
    }


@router.get("/")
async def list_active_tasks():
    """List all active Celery tasks."""
    inspect = celery_app.control.inspect()
    
    active = inspect.active()
    scheduled = inspect.scheduled()
    reserved = inspect.reserved()
    
    return {
        "active": active or {},
        "scheduled": scheduled or {},
        "reserved": reserved or {},
    }


@router.post("/chain/scrape-and-vectorize")
async def submit_scrape_and_vectorize_chain(
    query: str,
    location: str = "",
    max_results: int = 100,
    session_id: Optional[str] = None
):
    """
    Chain scraping and vectorization tasks.
    
    First scrapes jobs, then automatically vectorizes them.
    """
    from celery import chain
    
    # Create task chain: scrape → vectorize
    task_chain = chain(
        scrape_jobs.s(query, location, max_results, session_id),
        vectorize_jobs_batch.s(session_id=session_id)
    )
    
    result = task_chain.apply_async()
    
    return {
        "task_id": result.id,
        "status": "submitted",
        "message": f"Chained task: Scrape '{query}' → Vectorize",
        "chain": ["scrape_jobs", "vectorize_jobs_batch"]
    }
