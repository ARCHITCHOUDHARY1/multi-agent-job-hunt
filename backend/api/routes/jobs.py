from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import asyncio

from backend.agents.matcher import match_jobs, analyze_gaps_and_plan
from backend.agents.scraper import scrape_jobs, scrape_jobs_for_resume
from backend.api.response_models import success_response, error_response
from backend.api.cache import cached

router = APIRouter(prefix="/jobs", tags=["jobs"])

class JobMatchRequest(BaseModel):
    query: str = "software engineer"
    min_score: int = 60
    n_jobs: int = 5

class JobSearchRequest(BaseModel):
    query: str
    location: str = ""
    platforms: Optional[List[str]] = None
    max_results: int = 50

class ResumeJobSearchRequest(BaseModel):
    user_id: str = "default_user"
    platforms: Optional[List[str]] = None
    max_results_per_query: int = 20

@router.post("/search")
async def search_jobs(request: JobSearchRequest):
    """Search jobs with a generic query (non-resume specific)."""
    try:
        result = await asyncio.to_thread(
            scrape_jobs,
            query=request.query,
            location=request.location,
            platforms=request.platforms,
            max_results_per_platform=request.max_results
        )
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/search-smart")
async def search_jobs_smart(request: ResumeJobSearchRequest):
    """🎯 SMART: Search jobs based on user's resume profile (RECOMMENDED)."""
    try:
        result = await asyncio.to_thread(
            scrape_jobs_for_resume,
            user_id=request.user_id,
            platforms=request.platforms,
            max_results_per_query=request.max_results_per_query
        )
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/match")
@cached(ttl_seconds=180, key_prefix="job_match")  # Cache for 3 minutes
async def match_jobs_endpoint(request: JobMatchRequest):
    """Match jobs to user profile (async, cached)."""
    try:
        matches = await asyncio.to_thread(
            match_jobs,
            query=request.query,
            n_jobs=request.n_jobs,
            min_score=request.min_score
        )
        
        return success_response(
            {
                "total_matches": len(matches),
                "matches": matches
            },
            f"Found {len(matches)} matching jobs"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/top")
async def get_top_jobs():
    """Get top matched jobs (async)."""
    try:
        matches = await asyncio.to_thread(
            match_jobs, "software engineer", n_jobs=5, min_score=70
        )
        
        return {
            "success": True,
            "jobs": matches[:5]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/gaps")
async def analyze_skill_gaps(request: JobMatchRequest):
    """Analyze skill gaps from job matches (async)."""
    try:
        matches = await asyncio.to_thread(
            match_jobs, request.query, n_jobs=request.n_jobs, min_score=request.min_score
        )
        
        if not matches:
            return {"success": False, "message": "No matches found"}
        
        gaps = await asyncio.to_thread(
            analyze_gaps_and_plan, matches, request.query
        )
        
        return {
            "success": True,
            "gaps": gaps
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
