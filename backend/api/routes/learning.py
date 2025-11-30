from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any
import asyncio

from backend.agents.improvement import generate_learning_roadmap, get_learning_stats

router = APIRouter(prefix="/learning", tags=["learning"])

class RoadmapRequest(BaseModel):
    skills: List[str]
    experience_level: str = "Fresher"
    duration_days: int = 30

@router.post("/roadmap")
async def create_roadmap(request: RoadmapRequest):
    """Generate learning roadmap (async)."""
    try:
        roadmap = await asyncio.to_thread(
            generate_learning_roadmap,
            target_skills=request.skills,
            experience_level=request.experience_level,
            duration_days=request.duration_days
        )
        
        return {
            "success": True,
            "roadmap": roadmap
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stats")
async def learning_statistics():
    """Get learning statistics (async)."""
    try:
        stats = await asyncio.to_thread(get_learning_stats)
        return {
            "success": True,
            "stats": stats
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
