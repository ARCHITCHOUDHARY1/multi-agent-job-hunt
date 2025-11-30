from fastapi import APIRouter, HTTPException
import asyncio

from backend.agents.interview import get_interview_stats

router = APIRouter(prefix="/interviews", tags=["interviews"])

@router.get("/stats")
async def interview_statistics():
    """Get interview statistics (async)."""
    try:
        stats = await asyncio.to_thread(get_interview_stats)
        return {
            "success": True,
            "stats": stats
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
