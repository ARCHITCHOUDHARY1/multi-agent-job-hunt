"""Database Update Cron Job - Runs every 6 hours."""
import sys
import logging
from datetime import datetime
from pathlib import Path

# Setup path to include project root
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from backend.agents.scraper import scrape_jobs
from backend.database.chroma.job_store import store_jobs_in_chroma
from backend.utils.helpers import get_stats

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def update_job_database():
    """Update job database with fresh listings."""
    logger.info("="*60)
    logger.info("🔄 Starting scheduled database update")
    logger.info("="*60)
    
    try:
        # Get current stats
        stats_before = get_stats()
        jobs_before = stats_before.get('total_jobs', 0)
        
        logger.info(f"📊 Current database: {jobs_before} jobs")
        
        # Scrape fresh jobs
        queries = [
            "Software Engineer",
            "Python Developer",
            "Data Scientist",
            "Machine Learning Engineer",
            "Full Stack Developer"
        ]
        
        all_new_jobs = []
        
        for query in queries:
            logger.info(f"🔍 Scraping: {query}")
            
            try:
                jobs = scrape_jobs(
                    query=query,
                    location="USA",
                    num_results=10
                )
                
                if jobs:
                    all_new_jobs.extend(jobs)
                    logger.info(f"✅ Found {len(jobs)} jobs for '{query}'")
                else:
                    logger.warning(f"⚠️  No jobs found for '{query}'")
                    
            except Exception as e:
                logger.error(f"❌ Error scraping '{query}': {e}")
                continue
        
        # Store new jobs
        if all_new_jobs:
            logger.info(f"💾 Storing {len(all_new_jobs)} new jobs...")
            stored = store_jobs_in_chroma(all_new_jobs)
            logger.info(f"✅ Stored {stored} jobs")
        else:
            logger.warning("⚠️  No new jobs to store")
        
        # Get updated stats
        stats_after = get_stats()
        jobs_after = stats_after.get('total_jobs', 0)
        
        logger.info("="*60)
        logger.info("📊 Update Summary:")
        logger.info(f"   Before: {jobs_before} jobs")
        logger.info(f"   After:  {jobs_after} jobs")
        logger.info(f"   Added:  {jobs_after - jobs_before} jobs")
        logger.info("="*60)
        logger.info("✅ Database update completed successfully")
        
    except Exception as e:
        logger.error("="*60)
        logger.error(f"❌ Database update failed: {e}")
        logger.error("="*60)
        raise


if __name__ == "__main__":
    logger.info(f"🕐 Cron job started at {datetime.now()}")
    
    try:
        update_job_database()
        logger.info("👋 Job completed successfully\n")
        sys.exit(0)
    except Exception as e:
        logger.error(f"💥 Job failed: {e}\n")
        sys.exit(1)
