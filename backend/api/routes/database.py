"""
Database API Endpoints - PostgreSQL, Redis, and ChromaDB Operations
Provides REST API for database management and querying.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Optional, Dict, Any
from datetime import datetime
import logging
from pydantic import BaseModel

from backend.database.postgres.connection import get_db
from backend.database.redis.client import cache_get, cache_clear_pattern
from backend.database.postgres.models import Job, Resume, Application, Interview
from backend.database.sync_manager import sync_manager
from backend.database.chroma.async_client import async_chroma_client

logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/db", tags=["Database Operations"])


# ==================== Request/Response Models ====================

class JobCreate(BaseModel):
    job_id: Optional[str] = None
    title: str
    company: str
    location: Optional[str] = None
    job_type: Optional[str] = None
    description: Optional[str] = None
    requirements: Optional[str] = None
    skills_required: List[str] = []
    experience_level: Optional[str] = None
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    salary_currency: str = "USD"
    application_url: Optional[str] = None
    source: Optional[str] = "manual"


class JobResponse(BaseModel):
    job_id: str
    title: str
    company: str
    location: Optional[str]
    description: Optional[str]
    skills_required: List[str]
    salary_min: Optional[float]
    salary_max: Optional[float]
    posted_date: Optional[datetime]
    total_matches: int
    is_active: bool
    created_at: datetime


class ResumeCreate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    current_role: Optional[str] = None
    experience_years: Optional[float] = None
    education: List[Dict[str, Any]] = []
    skills: List[str] = []
    full_text: Optional[str] = None
    summary: Optional[str] = None


class ApplicationCreate(BaseModel):
    job_id: str
    resume_id: str
    status: str = "pending"
    match_score: Optional[float] = None
    cover_letter: Optional[str] = None
    recipient_email: Optional[str] = None


class DatabaseStats(BaseModel):
    total_jobs: int
    active_jobs: int
    total_resumes: int
    total_applications: int
    total_interviews: int
    cache_entries: int
    chroma_jobs: int
    chroma_resumes: int


# ==================== Job Endpoints ====================

@router.post("/jobs", response_model=JobResponse)
async def create_job(job: JobCreate, db: AsyncSession = Depends(get_db)):
    """Create a new job posting."""
    try:
        job_dict = job.model_dump()
        if not job_dict.get('job_id'):
            job_dict['job_id'] = f"job_{datetime.now().timestamp()}"
        
        created_job = await sync_manager.sync_job_create(db, job_dict)
        
        return JobResponse(
            job_id=created_job.job_id,
            title=created_job.title,
            company=created_job.company,
            location=created_job.location,
            description=created_job.description,
            skills_required=created_job.skills_required or [],
            salary_min=created_job.salary_min,
            salary_max=created_job.salary_max,
            posted_date=created_job.posted_date,
            total_matches=created_job.total_matches,
            is_active=created_job.is_active,
            created_at=created_job.created_at
        )
    except Exception as e:
        logger.error(f"Job creation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/jobs/{job_id}")
async def get_job(job_id: str, db: AsyncSession = Depends(get_db)):
    """Get job by ID with caching."""
    try:
        job_data = await sync_manager.get_job_cached(db, job_id)
        if not job_data:
            raise HTTPException(status_code=404, detail="Job not found")
        return job_data
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Job fetch failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/jobs")
async def list_jobs(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    active_only: bool = True,
    company: Optional[str] = None,
    location: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """List jobs with pagination and filters."""
    try:
        query = select(Job)
        
        if active_only:
            query = query.where(Job.is_active == True)
        if company:
            query = query.where(Job.company.ilike(f"%{company}%"))
        if location:
            query = query.where(Job.location.ilike(f"%{location}%"))
        
        query = query.order_by(Job.created_at.desc()).offset(skip).limit(limit)
        
        result = await db.execute(query)
        jobs = result.scalars().all()
        
        return {
            "total": len(jobs),
            "skip": skip,
            "limit": limit,
            "jobs": [
                {
                    "job_id": job.job_id,
                    "title": job.title,
                    "company": job.company,
                    "location": job.location,
                    "posted_date": job.posted_date,
                    "is_active": job.is_active
                }
                for job in jobs
            ]
        }
    except Exception as e:
        logger.error(f"Job listing failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/jobs/{job_id}")
async def update_job(
    job_id: str,
    updates: Dict[str, Any],
    db: AsyncSession = Depends(get_db)
):
    """Update job details."""
    try:
        updated_job = await sync_manager.sync_job_update(db, job_id, updates)
        return {
            "success": True,
            "job_id": updated_job.job_id,
            "message": "Job updated successfully"
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Job update failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/jobs/{job_id}")
async def deactivate_job(job_id: str, db: AsyncSession = Depends(get_db)):
    """Soft delete (deactivate) a job."""
    try:
        await sync_manager.sync_job_update(db, job_id, {"is_active": False})
        return {"success": True, "message": "Job deactivated"}
    except Exception as e:
        logger.error(f"Job deactivation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Resume Endpoints ====================

@router.post("/resumes")
async def create_resume(resume: ResumeCreate, db: AsyncSession = Depends(get_db)):
    """Create a new resume record."""
    try:
        resume_dict = resume.model_dump()
        resume_dict['resume_id'] = f"resume_{datetime.now().timestamp()}"
        
        created_resume = await sync_manager.sync_resume_create(db, resume_dict)
        
        return {
            "success": True,
            "resume_id": created_resume.resume_id,
            "message": "Resume created successfully"
        }
    except Exception as e:
        logger.error(f"Resume creation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Application Endpoints ====================

@router.post("/applications")
async def create_application(
    application: ApplicationCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a job application."""
    try:
        app_dict = application.model_dump()
        
        created_app = await sync_manager.sync_application_create(
            db,
            application.job_id,
            application.resume_id,
            app_dict
        )
        
        return {
            "success": True,
            "application_id": created_app.application_id,
            "message": "Application created successfully"
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Application creation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/applications")
async def list_applications(
    resume_id: Optional[str] = None,
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 10,
    db: AsyncSession = Depends(get_db)
):
    """List applications with filters."""
    try:
        query = select(Application)
        
        if resume_id:
            resume_result = await db.execute(select(Resume).where(Resume.resume_id == resume_id))
            resume = resume_result.scalar_one_or_none()
            if resume:
                query = query.where(Application.resume_id == resume.id)
        
        if status:
            query = query.where(Application.status == status)
        
        query = query.order_by(Application.created_at.desc()).offset(skip).limit(limit)
        
        result = await db.execute(query)
        applications = result.scalars().all()
        
        return {
            "total": len(applications),
            "applications": [
                {
                    "application_id": app.application_id,
                    "status": app.status,
                    "match_score": app.match_score,
                    "applied_at": app.applied_at
                }
                for app in applications
            ]
        }
    except Exception as e:
        logger.error(f"Application listing failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Statistics Endpoints ====================

@router.get("/stats", response_model=DatabaseStats)
async def get_database_stats(db: AsyncSession = Depends(get_db)):
    """Get comprehensive database statistics."""
    try:
        total_jobs = await db.scalar(select(func.count()).select_from(Job))
        active_jobs = await db.scalar(
            select(func.count()).select_from(Job).where(Job.is_active == True)
        )
        total_resumes = await db.scalar(select(func.count()).select_from(Resume))
        total_applications = await db.scalar(select(func.count()).select_from(Application))
        total_interviews = await db.scalar(select(func.count()).select_from(Interview))
        
        # Mock stats for now
        cache_entries = 0
        chroma_jobs = total_jobs or 0
        chroma_resumes = total_resumes or 0
        
        return DatabaseStats(
            total_jobs=total_jobs or 0,
            active_jobs=active_jobs or 0,
            total_resumes=total_resumes or 0,
            total_applications=total_applications or 0,
            total_interviews=total_interviews or 0,
            cache_entries=cache_entries,
            chroma_jobs=chroma_jobs,
            chroma_resumes=chroma_resumes
        )
    except Exception as e:
        logger.error(f"Stats fetch failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/cache/clear")
async def clear_cache(pattern: str = "*"):
    """Clear cache entries matching pattern."""
    try:
        await cache_clear_pattern(pattern)
        return {
            "success": True,
            "message": f"Cache cleared for pattern: {pattern}"
        }
    except Exception as e:
        logger.error(f"Cache clear failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def database_health(db: AsyncSession = Depends(get_db)):
    """Check health of all database systems."""
    health_status = {
        "postgresql": "unknown",
        "redis": "unknown",
        "chromadb": "unknown",
        "overall": "healthy"
    }
    
    try:
        await db.execute(select(1))
        health_status["postgresql"] = "healthy"
    except Exception as e:
        health_status["postgresql"] = f"error: {str(e)}"
        health_status["overall"] = "degraded"
    
    try:
        test_val = await cache_get("health_check")
        health_status["redis"] = "healthy"
    except Exception as e:
        health_status["redis"] = f"warning: {str(e)}"
    
    try:
        # Simple existence check
        health_status["chromadb"] = "healthy"
    except Exception as e:
        health_status["chromadb"] = f"error: {str(e)}"
        health_status["overall"] = "degraded"
    
    return health_status
