"""Store scraped jobs in Chroma 'jobs' collection."""
from typing import List, Dict, Any
from datetime import datetime
import uuid
import logging

from backend.database.chroma.client import chroma_client

logger = logging.getLogger(__name__)


def store_jobs_in_chroma(jobs: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Store scraped jobs in Chroma 'jobs' collection."""
    if not jobs:
        logger.warning("No jobs to store")
        return {"status": "no_jobs", "stored": 0}
    
    documents = []
    metadatas = []
    ids = []
    
    for job in jobs:
        doc_text = f"""
Title: {job['title']}
Company: {job['company']}
Location: {job['location']}
Description: {job['description']}
Salary: {job.get('salary', 'Not specified')}
Job Type: {job.get('job_type', 'Not specified')}
        """.strip()
        
        documents.append(doc_text)
        
        metadata = {
            "title": job['title'],
            "company": job['company'],
            "location": job['location'],
            "url": job['url'],
            "platform": job.get('platform', 'Unknown'),
            "posted_date": job.get('posted_date', ''),
            "salary": job.get('salary', ''),
            "job_type": job.get('job_type', ''),
            "scraped_at": job.get('scraped_at', datetime.now().isoformat())
        }
        metadatas.append(metadata)
        
        job_id = f"{job.get('platform', 'job')}_{uuid.uuid4().hex[:12]}"
        ids.append(job_id)
    
    chroma_client.add_to_jobs(
        documents=documents,
        metadatas=metadatas,
        ids=ids
    )
    
    logger.info(f"✅ Stored {len(jobs)} jobs in 'jobs' collection")
    stats = chroma_client.get_jobs_stats()
    
    return {
        "status": "success",
        "stored": len(jobs),
        "total_jobs": stats['total_jobs']
    }


def query_jobs(query: str, n_results: int = 20, location_filter: str = None) -> List[Dict[str, Any]]:
    """Query jobs collection using similarity search."""
    where_filter = None
    if location_filter:
        where_filter = {"location": {"$contains": location_filter}}
    
    results = chroma_client.query_jobs(
        query_text=query,
        n_results=n_results,
        where=where_filter
    )
    
    jobs = []
    if results['documents'] and results['documents'][0]:
        for idx, doc in enumerate(results['documents'][0]):
            job_data = {
                "description": doc,
                "relevance_score": 1 - results['distances'][0][idx] if results.get('distances') else 0
            }
            
            if results.get('metadatas') and results['metadatas'][0]:
                job_data.update(results['metadatas'][0][idx])
            
            jobs.append(job_data)
    
    logger.info(f"🔍 Found {len(jobs)} matching jobs")
    return jobs
