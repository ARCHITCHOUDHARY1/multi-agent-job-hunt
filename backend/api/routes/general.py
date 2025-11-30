from fastapi import APIRouter, HTTPException
import asyncio

from backend.utils.helpers import get_stats
from backend.database.chroma.async_client import async_chroma_client
from backend.agents.improvement import get_learning_stats
from backend.agents.interview import get_interview_stats
from backend.api.cache import cached
from backend.api.response_models import success_response, error_response

router = APIRouter(tags=["general"])

@router.get("/")
async def root():
    """Root endpoint - API information."""
    return {
        "message": "Multi-Agent Job Hunt System API (Async)",
        "version": "2.5.0",
        "status": "operational",
        "docs": "/docs",
        "phases": 9,
        "async_enabled": True,
        "security_enabled": True
    }

@router.get("/health")
async def health_check():
    """Health check endpoint (async)."""
    try:
        stats = await asyncio.to_thread(get_stats)
        return {
            "status": "healthy",
            "database": "operational",
            "stats": stats,
            "async_mode": True
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stats")
@cached(ttl_seconds=30, key_prefix="stats")  # Cache for 30 seconds
async def get_system_stats():
    """Get system statistics (async, cached)."""
    try:
        stats, learning_stats, interview_stats = await asyncio.gather(
            asyncio.to_thread(get_stats),
            asyncio.to_thread(get_learning_stats),
            asyncio.to_thread(get_interview_stats)
        )
        
        data = {
            "database": stats,
            "learning": {
                "days_completed": learning_stats.get("total_days_completed", 0),
                "time_invested": learning_stats.get("total_time_spent_hours", 0)
            },
            "interviews": {
                "total": interview_stats.get("total_interviews", 0),
                "success_rate": interview_stats.get("success_rate", 0)
            }
        }
        
        return success_response(data, "Stats retrieved successfully")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/data/clear")
async def clear_user_data():
    """Clear all user personal data from the database (async)."""
    try:
        collections_to_clear = ["personal", "jobs"]
        cleared_count = 0
        
        for collection_name in collections_to_clear:
            try:
                await async_chroma_client.reset_collection(collection_name)
                cleared_count += 1
            except Exception:
                pass
        
        return {
            "success": True,
            "message": "Cleared personal and job data from database",
            "cleared_count": cleared_count
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
