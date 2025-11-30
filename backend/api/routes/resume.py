from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from typing import Dict, Any
from pathlib import Path
import shutil
import logging
import asyncio

from backend.security.auth import get_current_active_user
from backend.database.chroma.async_resume_store import store_resume_in_chroma_async
from backend.security.file_validator import validate_and_save_upload

router = APIRouter(prefix="/resume", tags=["resume"])
logger = logging.getLogger(__name__)

UPLOAD_DIR = Path("data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

@router.post("/upload")
async def upload_resume(
    file: UploadFile = File(...),
    # current_user: User = Depends(get_current_active_user) # Temporarily disabled for testing
) -> Dict[str, Any]:
    """
    Upload and process a resume file.
    
    Validates the file, saves it securely, and triggers async processing.
    """
    try:
        # Validate and save file
        success, message, file_path = await validate_and_save_upload(file, UPLOAD_DIR)
        
        if not success:
            raise HTTPException(status_code=400, detail=message)
            
        # Trigger async processing (in background)
        # In a real app, this would be a Celery task
        asyncio.create_task(process_resume_background(str(file_path)))
        
        return {
            "filename": file.filename,
            "status": "uploaded",
            "message": "Resume uploaded successfully. Processing started."
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Upload failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


async def process_resume_background(file_path: str):
    """Background task to process resume."""
    try:
        logger.info(f"Processing resume: {file_path}")
        # This would call the actual parsing and storage logic
        # For now, we'll just simulate it or call the store function if available
        from backend.utils.parsers import parse_resume
        
        resume_text = await asyncio.to_thread(parse_resume, file_path)
        await store_resume_in_chroma_async(resume_text, {"source": file_path})
        
        # Clear stats cache after successful upload
        from backend.api.cache import clear_cache
        clear_cache("stats")
        
        logger.info(f"✅ Resume processed: {file_path}")
    except Exception as e:
        logger.error(f"❌ Resume processing failed: {e}")
