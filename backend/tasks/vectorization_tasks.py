"""Celery tasks for vectorization operations."""
from typing import List, Dict, Any, Optional
import logging
from backend.tasks.celery_app import celery_app, update_task_progress
from backend.database.chroma.async_job_store import store_jobs_in_chroma_async
from backend.database.chroma.async_resume_store import store_resume_in_chroma_async
from backend.api.websockets.manager import ws_manager
import asyncio

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, name="backend.tasks.vectorization_tasks.vectorize_jobs_batch")
def vectorize_jobs_batch(
    self,
    jobs: List[Dict[str, Any]],
    session_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Vectorize and store multiple jobs in ChromaDB.
    
    Args:
        self: Celery task instance
        jobs: List of job dictionaries
        session_id: Optional WebSocket session ID
        
    Returns:
        Dict with vectorization statistics
    """
    try:
        if not jobs:
            return {"status": "no_jobs", "stored": 0}
        
        logger.info(f"🔢 Vectorizing {len(jobs)} jobs")
        
        # Update progress: Starting
        update_task_progress(self, 1, 4, f"Starting vectorization of {len(jobs)} jobs")
        if session_id:
            ws_manager.emit_agent_start_sync(
                session_id, "Vectorization Agent",
                f"Vectorizing {len(jobs)} jobs"
            )
        
        # Update progress: Processing
        update_task_progress(self, 2, 4, "Creating embeddings...")
        if session_id:
            ws_manager.emit_progress_sync(
                session_id, "Vectorization Agent",
                "Embedding", 40,
                f"Generating embeddings for {len(jobs)} jobs"
            )
        
        # Run async operation in sync context
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(store_jobs_in_chroma_async(jobs))
        finally:
            loop.close()
        
        # Update progress: Storing
        update_task_progress(self, 3, 4, "Storing in ChromaDB...")
        if session_id:
            ws_manager.emit_progress_sync(
                session_id, "Vectorization Agent",
                "Storing", 75,
                f"Saving to vector database"
            )
        
        # Update progress: Complete
        update_task_progress(
            self, 4, 4,
            f"Vectorized {result['stored']} jobs"
        )
        if session_id:
            ws_manager.emit_agent_complete_sync(
                session_id, "Vectorization Agent",
                f"✅ Vectorized {result['stored']} jobs (Total: {result['total_jobs']})"
            )
        
        logger.info(f"✅ Vectorized {result['stored']} jobs")
        return result
        
    except Exception as e:
        logger.error(f"❌ Vectorization failed: {e}")
        if session_id:
            ws_manager.emit_error_sync(session_id, f"Vectorization failed: {str(e)}")
        
        self.update_state(
            state="FAILURE",
            meta={"error": str(e), "job_count": len(jobs)}
        )
        raise


@celery_app.task(bind=True, name="backend.tasks.vectorization_tasks.vectorize_resume_batch")
def vectorize_resume_batch(
    self,
    resume_text: str,
    metadata: Dict[str, Any] = None,
    session_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Vectorize and store resume in ChromaDB.
    
    Args:
        self: Celery task instance
        resume_text: Parsed resume text
        metadata: Resume metadata
        session_id: Optional WebSocket session ID
        
    Returns:
        Dict with vectorization statistics
    """
    try:
        logger.info(f"🔢 Vectorizing resume ({len(resume_text)} chars)")
        
        # Update progress: Starting
        update_task_progress(self, 1, 4, "Starting resume vectorization")
        if session_id:
            ws_manager.emit_agent_start_sync(
                session_id, "Resume Vectorization",
                "Vectorizing resume"
            )
        
        # Update progress: Processing
        update_task_progress(self, 2, 4, "Creating resume embeddings...")
        if session_id:
            ws_manager.emit_progress_sync(
                session_id, "Resume Vectorization",
                "Embedding", 50,
                "Generating semantic embeddings"
            )
        
        # Run async operation
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(
                store_resume_in_chroma_async(resume_text, metadata or {})
            )
        finally:
            loop.close()
        
        # Update progress: Complete
        update_task_progress(self, 4, 4, "Resume vectorized successfully")
        if session_id:
            ws_manager.emit_agent_complete_sync(
                session_id, "Resume Vectorization",
                f"✅ Resume vectorized ({result.get('chunks', 0)} chunks)"
            )
        
        logger.info(f"✅ Vectorized resume: {result.get('chunks', 0)} chunks")
        return result
        
    except Exception as e:
        logger.error(f"❌ Resume vectorization failed: {e}")
        if session_id:
            ws_manager.emit_error_sync(session_id, f"Vectorization failed: {str(e)}")
        raise


@celery_app.task(bind=True, name="backend.tasks.vectorization_tasks.batch_vectorize_jobs")
def batch_vectorize_jobs(
    self,
    job_batches: List[List[Dict[str, Any]]],
    session_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Vectorize multiple batches of jobs.
    
    Args:
        self: Celery task instance
        job_batches: List of job batches (each batch is a list of jobs)
        session_id: Optional WebSocket session ID
        
    Returns:
        Dict with total vectorization statistics
    """
    try:
        logger.info(f"🔢 Batch vectorizing {len(job_batches)} batches")
        
        total_steps = len(job_batches) + 1
        total_stored = 0
        batch_results = []
        
        update_task_progress(self, 0, total_steps, "Starting batch vectorization")
        if session_id:
            ws_manager.emit_agent_start_sync(
                session_id, "Batch Vectorization",
                f"Processing {len(job_batches)} job batches"
            )
        
        for i, jobs in enumerate(job_batches, 1):
            update_task_progress(
                self, i, total_steps,
                f"Vectorizing batch {i}/{len(job_batches)} ({len(jobs)} jobs)"
            )
            if session_id:
                ws_manager.emit_progress_sync(
                    session_id, "Batch Vectorization",
                    f"Batch {i}/{len(job_batches)}",
                    int((i / total_steps) * 100),
                    f"Processing {len(jobs)} jobs"
                )
            
            # Vectorize this batch
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                result = loop.run_until_complete(store_jobs_in_chroma_async(jobs))
                batch_results.append(result)
                total_stored += result.get('stored', 0)
            finally:
                loop.close()
            
            logger.info(f"   ✅ Batch {i}: {result.get('stored', 0)} jobs")
        
        # Complete
        update_task_progress(
            self, total_steps, total_steps,
            f"Completed! Vectorized {total_stored} total jobs"
        )
        if session_id:
            ws_manager.emit_agent_complete_sync(
                session_id, "Batch Vectorization",
                f"✅ Vectorized {total_stored} jobs across {len(job_batches)} batches"
            )
        
        result = {
            "total_batches": len(job_batches),
            "total_stored": total_stored,
            "batch_results": batch_results,
            "status": "success"
        }
        
        return result
        
    except Exception as e:
        logger.error(f"❌ Batch vectorization failed: {e}")
        if session_id:
            ws_manager.emit_error_sync(session_id, f"Batch vectorization failed: {str(e)}")
        raise
