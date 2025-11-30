from fastapi import APIRouter, HTTPException
import asyncio

from backend.agents.application import get_application_history

router = APIRouter(prefix="/applications", tags=["applications"])

@router.get("/history")
async def application_history():
    """Get application history (async)."""
    try:
        history = await asyncio.to_thread(get_application_history)
        return {
            "success": True,
            "total": len(history),
            "applications": history
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
