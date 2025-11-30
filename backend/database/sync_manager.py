"""
Database Sync Manager - Synchronizes data between PostgreSQL, Redis, and ChromaDB
Ensures consistency across all database systems.
"""
import json
import hashlib
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database.postgres.connection import get_db
from backend.database.redis.client import cache_set, cache_get, cache_delete, cache_clear_pattern
from backend.database.postgres.models import Job, Resume, Application
from backend.database.chroma.async_client import async_chroma_client

logger = logging.getLogger(__name__)


class DatabaseSyncManager:
    """Manages synchronization between PostgreSQL, Redis, and ChromaDB."""
    
    # Cache TTL settings
    CACHE_TTL = {
        'job_detail': 600,        # 10 minutes
        'job_list': 300,          # 5 minutes
        'match_results': 600,     # 10 minutes
        'resume_data': 1800,      # 30 minutes
        'search_results': 300,    # 5 minutes
    }
    
    @staticmethod
    def generate_cache_key(prefix: str, **kwargs) -> str:
        """Generate consistent cache key."""
        sorted_kwargs = sorted(kwargs.items())
        key_parts = [prefix] + [f"{k}:{v}" for k, v in sorted_kwargs]
        key_string = "|".join(str(p) for p in key_parts)
        if len(key_string) > 200:
            key_hash = hashlib.md5(key_string.encode()).hexdigest()
            return f"{prefix}:{key_hash}"
        return key_string.replace(" ", "_")
    
    # ==================== Job Sync Methods ====================
    
    @staticmethod
    async def sync_job_create(
        db: AsyncSession,
        job_data: Dict[str, Any],
        chroma_id: Optional[str] = None
    ) -> Job:
        """Create job in PostgreSQL and sync with ChromaDB."""
        try:
            # 1. Create in PostgreSQL
            job = Job(
                job_id=job_data.get('job_id', f"job_{datetime.now().timestamp()}"),
                title=job_data['title'],
                company=job_data['company'],
                location=job_data.get('location'),
                job_type=job_data.get('job_type'),
                description=job_data.get('description'),
                requirements=job_data.get('requirements'),
                skills_required=job_data.get('skills_required', []),
                experience_level=job_data.get('experience_level'),
                salary_min=job_data.get('salary_min'),
                salary_max=job_data.get('salary_max'),
                salary_currency=job_data.get('salary_currency', 'USD'),
                posted_date=job_data.get('posted_date', datetime.now()),
                application_url=job_data.get('application_url'),
                source=job_data.get('source'),
                chroma_id=chroma_id
            )
            
            db.add(job)
            await db.flush()
            
            # 2. Store in ChromaDB if not already there
            if not chroma_id:
                job_text = f"{job.title} at {job.company}. {job.description or ''}"
                await async_chroma_client.add_to_jobs(
                    documents=[job_text],
                    metadatas=[{
                        'title': job.title,
                        'company': job.company,
                        'location': job.location,
                        'job_id': job.job_id
                    }],
                    ids=[job.job_id]
                )
                job.chroma_id = job.job_id
            
            await db.commit()
            
            # 3. Invalidate related caches
            await cache_clear_pattern("job_list:*")
            await cache_clear_pattern("search:*")
            
            logger.info(f"✅ Job synced: {job.job_id} ({job.title})")
            return job
            
        except Exception as e:
            await db.rollback()
            logger.error(f"❌ Job sync failed: {e}")
            raise
    
    @staticmethod
    async def sync_job_update(db: AsyncSession, job_id: str, updates: Dict[str, Any]) -> Job:
        """Update job across all databases."""
        try:
            result = await db.execute(select(Job).where(Job.job_id == job_id))
            job = result.scalar_one_or_none()
            
            if not job:
                raise ValueError(f"Job not found: {job_id}")
            
            for key, value in updates.items():
                if hasattr(job, key):
                    setattr(job, key, value)
            
            job.updated_at = datetime.now()
            await db.commit()
            
            # Clear caches
            await cache_delete(f"job_detail:{job_id}")
            await cache_clear_pattern("job_list:*")
            await cache_clear_pattern(f"match:*{job_id}*")
            
            logger.info(f"✅ Job updated: {job_id}")
            return job
            
        except Exception as e:
            await db.rollback()
            logger.error(f"❌ Job update failed: {e}")
            raise
    
    @staticmethod
    async def get_job_cached(db: AsyncSession, job_id: str) -> Optional[Dict[str, Any]]:
        """Get job with caching."""
        cache_key = f"job_detail:{job_id}"
        
        cached = await cache_get(cache_key)
        if cached:
            return json.loads(cached)
        
        result = await db.execute(select(Job).where(Job.job_id == job_id))
        job = result.scalar_one_or_none()
        
        if job:
            job_dict = {
                'job_id': job.job_id,
                'title': job.title,
                'company': job.company,
                'location': job.location,
                'description': job.description,
                'skills_required': job.skills_required,
                'salary_min': job.salary_min,
                'salary_max': job.salary_max,
                'posted_date': job.posted_date.isoformat() if job.posted_date else None
            }
            
            await cache_set(cache_key, json.dumps(job_dict), ttl=DatabaseSyncManager.CACHE_TTL['job_detail'])
            return job_dict
        
        return None
    
    # ==================== Resume Sync Methods ====================
    
    @staticmethod
    async def sync_resume_create(
        db: AsyncSession,
        resume_data: Dict[str, Any],
        chroma_id: Optional[str] = None
    ) -> Resume:
        """Create resume in PostgreSQL and sync with ChromaDB."""
        try:
            resume = Resume(
                resume_id=resume_data.get('resume_id', f"resume_{datetime.now().timestamp()}"),
                name=resume_data.get('name'),
                email=resume_data.get('email'),
                phone=resume_data.get('phone'),
                current_role=resume_data.get('current_role'),
                experience_years=resume_data.get('experience_years'),
                education=resume_data.get('education', []),
                skills=resume_data.get('skills', []),
                full_text=resume_data.get('full_text'),
                summary=resume_data.get('summary'),
                chroma_id=chroma_id
            )
            
            db.add(resume)
            await db.flush()
            
            if not chroma_id and resume.full_text:
                resume.chroma_id = resume.resume_id
            
            await db.commit()
            await cache_clear_pattern("resume:*")
            
            logger.info(f"✅ Resume synced: {resume.resume_id}")
            return resume
            
        except Exception as e:
            await db.rollback()
            logger.error(f"❌ Resume sync failed: {e}")
            raise
    
    # ==================== Application Sync Methods ====================
    
    @staticmethod
    async def sync_application_create(
        db: AsyncSession,
        job_id: str,
        resume_id: str,
        application_data: Dict[str, Any]
    ) -> Application:
        """Create application and update related entities."""
        try:
            job_result = await db.execute(select(Job).where(Job.job_id == job_id))
            job = job_result.scalar_one_or_none()
            
            resume_result = await db.execute(select(Resume).where(Resume.resume_id == resume_id))
            resume = resume_result.scalar_one_or_none()
            
            if not job or not resume:
                raise ValueError("Job or Resume not found")
            
            application = Application(
                application_id=application_data.get('application_id', f"app_{datetime.now().timestamp()}"),
                job_id=job.id,
                resume_id=resume.id,
                status=application_data.get('status', 'pending'),
                match_score=application_data.get('match_score'),
                cover_letter=application_data.get('cover_letter'),
                recipient_email=application_data.get('recipient_email'),
                subject_line=application_data.get('subject_line')
            )
            
            db.add(application)
            resume.total_applications += 1
            job.total_matches += 1
            
            await db.commit()
            
            await cache_clear_pattern(f"applications:*")
            await cache_delete(f"job_detail:{job_id}")
            
            logger.info(f"✅ Application synced: {application.application_id}")
            return application
            
        except Exception as e:
            await db.rollback()
            logger.error(f"❌ Application sync failed: {e}")
            raise
    
    # ==================== Search with Caching ====================
    
    @staticmethod
    async def search_jobs_cached(
        query: str,
        filters: Optional[Dict[str, Any]] = None,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Search jobs with multi-layer caching."""
        cache_key = DatabaseSyncManager.generate_cache_key(
            "search",
            query=query,
            filters=json.dumps(filters or {}),
            limit=limit
        )
        
        cached = await cache_get(cache_key)
        if cached:
            return json.loads(cached)
        
        # Semantic search in ChromaDB
        chroma_results = await async_chroma_client.query_jobs(query, n_results=limit * 2)
        
        # Cache results
        result_json = json.dumps(chroma_results)
        await cache_set(cache_key, result_json, ttl=DatabaseSyncManager.CACHE_TTL['search_results'])
        
        return chroma_results
    
    @staticmethod
    async def sync_bulk_jobs(db: AsyncSession, jobs_data: List[Dict[str, Any]]) -> int:
        """Bulk sync jobs for efficiency."""
        synced_count = 0
        try:
            for job_data in jobs_data:
                try:
                    await DatabaseSyncManager.sync_job_create(db, job_data)
                    synced_count += 1
                except Exception as e:
                    logger.error(f"Failed to sync job {job_data.get('job_id')}: {e}")
                    continue
            
            logger.info(f"✅ Bulk synced {synced_count}/{len(jobs_data)} jobs")
            return synced_count
        except Exception as e:
            logger.error(f"❌ Bulk sync failed: {e}")
            raise


# Singleton instance
sync_manager = DatabaseSyncManager()
