"""Celery tasks for resume parsing."""
from typing import List, Dict, Any, Optional
import logging
from pathlib import Path
from backend.tasks.celery_app import celery_app, update_task_progress
from backend.utils.parsers import parse_resume
from backend.api.websockets.manager import ws_manager

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, name="backend.tasks.parsing_tasks.parse_resume_task")
def parse_resume_task(
    self,
    file_path: str,
    session_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Parse resume file (PDF or DOCX) in background.
    
    Args:
        self: Celery task instance
        file_path: Path to resume file
        session_id: Optional WebSocket session ID
        
    Returns:
        Dict with parsed resume text and metadata
    """
    try:
        # Update progress: Starting
        update_task_progress(self, 1, 3, f"Starting resume parse: {Path(file_path).name}")
        if session_id:
            ws_manager.emit_agent_start_sync(
                session_id, "Resume Parser",
                f"Parsing {Path(file_path).name}"
            )
        
        logger.info(f"📄 Parsing resume: {file_path}")
        
        # Check file exists
        if not Path(file_path).exists():
            raise FileNotFoundError(f"Resume file not found: {file_path}")
        
        # Update progress: Extracting text
        update_task_progress(self, 2, 3, "Extracting text from resume...")
        if session_id:
            ws_manager.emit_progress_sync(
                session_id, "Resume Parser", "Extracting", 50,
                "Reading document content"
            )
        
        # Parse resume
        resume_text = parse_resume(file_path)
        
        # Extract metadata
        file_info = Path(file_path)
        metadata = {
            "filename": file_info.name,
            "file_type": file_info.suffix.lower(),
            "file_size": file_info.stat().st_size,
            "text_length": len(resume_text),
            "word_count": len(resume_text.split()),
        }
        
        # Update progress: Complete
        update_task_progress(self, 3, 3, "Resume parsed successfully")
        if session_id:
            ws_manager.emit_agent_complete_sync(
                session_id, "Resume Parser",
                f"✅ Parsed {metadata['word_count']} words from {metadata['filename']}"
            )
        
        result = {
            "resume_text": resume_text,
            "metadata": metadata,
            "file_path": file_path,
            "status": "success"
        }
        
        logger.info(f"✅ Parsed resume: {metadata['word_count']} words")
        return result
        
    except Exception as e:
        logger.error(f"❌ Resume parsing failed: {e}")
        if session_id:
            ws_manager.emit_error_sync(session_id, f"Resume parsing failed: {str(e)}")
        
        self.update_state(
            state="FAILURE",
            meta={"error": str(e), "file_path": file_path}
        )
        raise


@celery_app.task(bind=True, name="backend.tasks.parsing_tasks.parse_multiple_resumes")
def parse_multiple_resumes(
    self,
    file_paths: List[str],
    session_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Parse multiple resume files in background.
    
    Args:
        self: Celery task instance
        file_paths: List of resume file paths
        session_id: Optional WebSocket session ID
        
    Returns:
        Dict with all parsed resumes
    """
    try:
        logger.info(f"📄 Parsing {len(file_paths)} resumes")
        
        total_steps = len(file_paths) + 1
        results = []
        errors = []
        
        update_task_progress(self, 0, total_steps, "Starting batch resume parsing")
        if session_id:
            ws_manager.emit_agent_start_sync(
                session_id, "Batch Resume Parser",
                f"Parsing {len(file_paths)} resumes"
            )
        
        for i, file_path in enumerate(file_paths, 1):
            filename = Path(file_path).name
            
            update_task_progress(
                self, i, total_steps,
                f"Parsing {filename} ({i}/{len(file_paths)})"
            )
            if session_id:
                ws_manager.emit_progress_sync(
                    session_id, "Batch Resume Parser",
                    f"Resume {i}/{len(file_paths)}",
                    int((i / total_steps) * 100),
                    f"Processing {filename}"
                )
            
            try:
                # Parse this resume
                resume_text = parse_resume(file_path)
                
                results.append({
                    "file_path": file_path,
                    "filename": filename,
                    "resume_text": resume_text,
                    "word_count": len(resume_text.split()),
                    "status": "success"
                })
                
                logger.info(f"   ✅ {filename}: {len(resume_text.split())} words")
                
            except Exception as e:
                logger.error(f"   ❌ {filename}: {e}")
                errors.append({
                    "file_path": file_path,
                    "filename": filename,
                    "error": str(e)
                })
        
        # Complete
        update_task_progress(
            self, total_steps, total_steps,
            f"Completed! Parsed {len(results)}/{len(file_paths)} resumes"
        )
        if session_id:
            ws_manager.emit_agent_complete_sync(
                session_id, "Batch Resume Parser",
                f"✅ Parsed {len(results)} resumes ({len(errors)} errors)"
            )
        
        result = {
            "total_files": len(file_paths),
            "successful": len(results),
            "failed": len(errors),
            "resumes": results,
            "errors": errors,
            "status": "success"
        }
        
        return result
        
    except Exception as e:
        logger.error(f"❌ Batch resume parsing failed: {e}")
        if session_id:
            ws_manager.emit_error_sync(session_id, f"Batch parsing failed: {str(e)}")
        raise
