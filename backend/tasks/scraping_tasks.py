"""Celery tasks for web scraping jobs."""
from typing import List, Dict, Any, Optional
import logging
from backend.tasks.celery_app import celery_app, update_task_progress
from backend.scrapers.serpapi import search_all_platforms, search_specific_platforms
from backend.api.websockets.manager import ws_manager

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, name="backend.tasks.scraping_tasks.scrape_jobs")
def scrape_jobs(
    self,
    query: str,
    location: str = "",
    max_results: int = 100,
    session_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Scrape jobs from all platforms using SerpAPI.
    
    Args:
        self: Celery task instance (auto-bound)
        query: Job search query (e.g., "Python Developer")
        location: Location filter (e.g., "Bangalore, India")
        max_results: Maximum number of results
        session_id: Optional WebSocket session ID for real-time updates
        
    Returns:
        Dict with jobs list and metadata
    """
    try:
        # Update progress: Starting
        update_task_progress(self, 1, 4, f"Starting job search: {query}")
        if session_id:
            ws_manager.emit_progress_sync(
                session_id, "Scraper", "Initializing", 10,
                f"Searching for {query} jobs"
            )
        
        logger.info(f"🔍 Scraping jobs: {query} in {location or 'All Locations'}")
        
        # Update progress: Calling SerpAPI
        update_task_progress(self, 2, 4, "Calling SerpAPI...")
        if session_id:
            ws_manager.emit_progress_sync(
                session_id, "Scraper", "Searching", 50,
                "Fetching jobs from multiple platforms"
            )
        
        # Scrape jobs
        jobs = search_all_platforms(query, location, max_results)
        
        # Update progress: Processing results
        update_task_progress(self, 3, 4, f"Processing {len(jobs)} jobs...")
        if session_id:
            ws_manager.emit_progress_sync(
                session_id, "Scraper", "Processing", 75,
                f"Found {len(jobs)} jobs from {len(set(j.get('platform', 'Unknown') for j in jobs))} platforms"
            )
        
        # Prepare result
        result = {
            "query": query,
            "location": location,
            "total_jobs": len(jobs),
            "jobs": jobs,
            "platforms": list(set(j.get("platform", "Unknown") for j in jobs)),
            "status": "success"
        }
        
        # Update progress: Complete
        update_task_progress(self, 4, 4, f"Completed! Found {len(jobs)} jobs")
        if session_id:
            ws_manager.emit_agent_complete_sync(
                session_id, "Scraper",
                f"✅ Found {len(jobs)} jobs from {len(result['platforms'])} platforms"
            )
        
        logger.info(f"✅ Scraped {len(jobs)} jobs successfully")
        return result
        
    except Exception as e:
        logger.error(f"❌ Scraping failed: {e}")
        if session_id:
            ws_manager.emit_error_sync(session_id, f"Scraping failed: {str(e)}")
        
        # Update task state to FAILURE with error info
        self.update_state(
            state="FAILURE",
            meta={"error": str(e), "query": query}
        )
        raise


@celery_app.task(bind=True, name="backend.tasks.scraping_tasks.scrape_all_platforms")
def scrape_all_platforms(
    self,
    query: str,
    location: str = "",
    platforms: List[str] = None,
    max_results_per_platform: int = 25,
    session_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Scrape jobs from specific platforms.
    
    Args:
        self: Celery task instance
        query: Job search query
        location: Location filter
        platforms: List of platforms to search (e.g., ["indeed", "linkedin"])
        max_results_per_platform: Max results per platform
        session_id: Optional WebSocket session ID
        
    Returns:
        Dict with jobs grouped by platform
    """
    try:
        if not platforms:
            platforms = ["all"]
        
        logger.info(f"🔍 Scraping platforms: {platforms} for {query}")
        
        # Update progress
        total_steps = len(platforms) + 1
        current_step = 0
        
        update_task_progress(self, current_step, total_steps, "Starting multi-platform search")
        if session_id:
            ws_manager.emit_agent_start_sync(session_id, "Multi-Platform Scraper", query)
        
        # Scrape each platform
        all_jobs = []
        platform_breakdown = {}
        
        for i, platform in enumerate(platforms, 1):
            update_task_progress(
                self, i, total_steps,
                f"Scraping {platform}..."
            )
            if session_id:
                ws_manager.emit_progress_sync(
                    session_id, "Multi-Platform Scraper",
                    f"Searching {platform}",
                    int((i / total_steps) * 100),
                    f"Platform {i}/{len(platforms)}"
                )
            
            # Scrape platform
            jobs = search_specific_platforms(
                query, location, [platform], max_results_per_platform
            )
            
            all_jobs.extend(jobs)
            platform_breakdown[platform] = len(jobs)
            
            logger.info(f"   ✅ {platform}: {len(jobs)} jobs")
        
        # Final processing
        update_task_progress(
            self, total_steps, total_steps,
            f"Completed! Found {len(all_jobs)} total jobs"
        )
        if session_id:
            ws_manager.emit_agent_complete_sync(
                session_id, "Multi-Platform Scraper",
                f"✅ Scraped {len(all_jobs)} jobs from {len(platforms)} platforms"
            )
        
        result = {
            "query": query,
            "location": location,
            "platforms_searched": platforms,
            "total_jobs": len(all_jobs),
            "jobs": all_jobs,
            "platform_breakdown": platform_breakdown,
            "status": "success"
        }
        
        return result
        
    except Exception as e:
        logger.error(f"❌ Multi-platform scraping failed: {e}")
        if session_id:
            ws_manager.emit_error_sync(session_id, f"Multi-platform scraping failed: {str(e)}")
        raise


@celery_app.task(bind=True, name="backend.tasks.scraping_tasks.scrape_multiple_queries")
def scrape_multiple_queries(
    self,
    queries: List[str],
    location: str = "",
    max_results_per_query: int = 50,
    session_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Scrape jobs for multiple queries in parallel.
    
    Args:
        self: Celery task instance
        queries: List of job queries
        location: Location filter
        max_results_per_query: Max results per query
        session_id: Optional WebSocket session ID
        
    Returns:
        Dict with all jobs organized by query
    """
    try:
        logger.info(f"🔍 Scraping {len(queries)} queries")
        
        total_steps = len(queries) + 1
        all_results = {}
        all_jobs = []
        
        update_task_progress(self, 0, total_steps, "Starting multi-query search")
        if session_id:
            ws_manager.emit_agent_start_sync(
                session_id, "Multi-Query Scraper",
                f"Searching {len(queries)} job queries"
            )
        
        for i, query in enumerate(queries, 1):
            update_task_progress(
                self, i, total_steps,
                f"Searching: {query}"
            )
            if session_id:
                ws_manager.emit_progress_sync(
                    session_id, "Multi-Query Scraper",
                    f"Query {i}/{len(queries)}: {query}",
                    int((i / total_steps) * 100),
                    f"Processing {query}"
                )
            
            # Scrape this query
            jobs = search_all_platforms(query, location, max_results_per_query)
            all_results[query] = jobs
            all_jobs.extend(jobs)
            
            logger.info(f"   ✅ {query}: {len(jobs)} jobs")
        
        # Complete
        update_task_progress(
            self, total_steps, total_steps,
            f"Completed! Found {len(all_jobs)} total jobs"
        )
        if session_id:
            ws_manager.emit_agent_complete_sync(
                session_id, "Multi-Query Scraper",
                f"✅ Scraped {len(all_jobs)} jobs across {len(queries)} queries"
            )
        
        result = {
            "queries": queries,
            "location": location,
            "total_jobs": len(all_jobs),
            "jobs": all_jobs,
            "jobs_by_query": {q: len(jobs) for q, jobs in all_results.items()},
            "results": all_results,
            "status": "success"
        }
        
        return result
        
    except Exception as e:
        logger.error(f"❌ Multi-query scraping failed: {e}")
        if session_id:
            ws_manager.emit_error_sync(session_id, f"Multi-query scraping failed: {str(e)}")
        raise
