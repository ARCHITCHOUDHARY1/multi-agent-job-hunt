"""Updated scraper agent with ALL platform support via SerpAPI."""
from typing import List, Dict, Any
import logging
import json

from langchain_core.prompts import ChatPromptTemplate

from backend.scrapers.serpapi import (
    SerpAPIJobSearch, 
    search_all_platforms,
    search_specific_platforms
)
from backend.database.chroma.job_store import store_jobs_in_chroma
from backend.database.chroma.client import chroma_client
from backend.database.chroma.resume_store import get_llm

logger = logging.getLogger(__name__)

# LLM Prompt for Resume-Based Job Query Generation
RESUME_TO_QUERY_PROMPT = """You are a career expert who creates targeted job search queries based on a candidate's profile.

**Candidate Profile:**
{resume_data}

**Task:** Generate 3-5 highly specific job search queries that match this candidate's skills, experience level, and career goals.

IMPORTANT: Return ONLY a valid JSON object with NO markdown or extra text.

Return this exact format:
{{
  "primary_role": "Software Engineer",
  "experience_level": "Mid-Level",
  "key_skills": ["Python", "Machine Learning", "AWS"],
  "search_queries": [
    "Python Machine Learning Engineer",
    "Backend Developer Python AWS",
    "Data Engineer Python"
  ],
  "preferred_locations": ["Remote", "Bangalore", "San Francisco"],
  "job_titles": ["Software Engineer", "Backend Developer", "ML Engineer"]
}}

Rules:
- Queries should be specific to candidate's strongest skills
- Include experience level keywords (Junior/Mid/Senior)
- Focus on skills they HAVE, not skills to learn
- Maximum 5 search queries
- Include both broad and niche searches

Return only the JSON object:"""


def get_resume_based_queries(user_id: str = "default_user") -> Dict[str, Any]:
    """Extract intelligent job queries from user's resume."""
    logger.info(f"🧠 Analyzing resume to generate targeted job queries...")
    
    try:
        # Get resume data from personal collection
        query = "skills experience education career goals"
        resume_results = chroma_client.query_personal(query, n_results=10)
        
        if not resume_results['documents'][0]:
            logger.warning("No resume data found, using default query")
            return {
                "primary_role": "Software Engineer",
                "experience_level": "Entry Level",
                "key_skills": ["Python", "Java", "JavaScript"],
                "search_queries": ["Software Engineer", "Software Developer", "Full Stack Developer"],
                "preferred_locations": ["Remote"],
                "job_titles": ["Software Engineer", "Developer"]
            }
        
        resume_context = "\n".join(resume_results['documents'][0][:5])
        
        # Use LLM to generate targeted queries
        llm = get_llm()
        prompt = ChatPromptTemplate.from_template(RESUME_TO_QUERY_PROMPT)
        chain = prompt | llm
        
        response = chain.invoke({"resume_data": resume_context})
        
        content = response.content
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        query_data = json.loads(content)
        logger.info(f"✅ Generated {len(query_data.get('search_queries', []))} targeted job queries")
        logger.info(f"   Primary role: {query_data.get('primary_role')}")
        logger.info(f"   Key skills: {', '.join(query_data.get('key_skills', [])[:3])}")
        
        return query_data
        
    except Exception as e:
        logger.error(f"❌ Failed to generate resume-based queries: {e}")
        # Fallback to default
        return {
            "primary_role": "Software Engineer",
            "experience_level": "Entry Level",
            "key_skills": ["Python", "Java"],
            "search_queries": ["Software Engineer", "Software Developer"],
            "preferred_locations": ["Remote"],
            "job_titles": ["Software Engineer"]
        }


def scrape_jobs_for_resume(
    user_id: str = "default_user",
    platforms: List[str] = None,
    max_results_per_query: int = 20
) -> Dict[str, Any]:
    """Extract jobs based on user's resume profile (SMART JOB SEARCH)."""
    logger.info("🎯 Starting RESUME-SPECIFIC job search...")
    
    # Get personalized queries from resume
    query_data = get_resume_based_queries(user_id)
    
    search_queries = query_data.get('search_queries', ['Software Engineer'])
    locations = query_data.get('preferred_locations', ['Remote'])[:2]
    
    if platforms is None:
        platforms = ["all"]
    
    all_jobs = []
    query_stats = {}
    
    # Search with each resume-based query
    for query in search_queries:
        for location in locations:
            logger.info(f"🔍 Searching: '{query}' in '{location}'")
            
            try:
                if "all" in platforms:
                    jobs = search_all_platforms(query, location, max_results_per_query)
                else:
                    jobs = search_specific_platforms(query, location, platforms, max_results_per_query)
                
                all_jobs.extend(jobs)
                query_stats[f"{query} - {location}"] = len(jobs)
                
            except Exception as e:
                logger.error(f"Search failed for '{query}': {e}")
                continue
    
    # Remove duplicates based on job URL
    seen_urls = set()
    unique_jobs = []
    for job in all_jobs:
        url = job.get('url', '')
        if url and url not in seen_urls:
            seen_urls.add(url)
            unique_jobs.append(job)
    
    logger.info(f"✅ Found {len(unique_jobs)} unique jobs (removed {len(all_jobs) - len(unique_jobs)} duplicates)")
    
    # Store in ChromaDB
    storage_result = store_jobs_in_chroma(unique_jobs)
    
    return {
        "status": "success",
        "resume_analysis": query_data,
        "total_jobs_scraped": len(unique_jobs),
        "query_breakdown": query_stats,
        "storage": storage_result,
        "message": f"Found {len(unique_jobs)} jobs matching your resume profile"
    }


def scrape_jobs(
    query: str,
    location: str = "",
    platforms: List[str] = None,
    max_results_per_platform: int = 50
) -> Dict[str, Any]:
    """Extract jobs from ALL platforms using SerpAPI (GENERIC SEARCH)."""
    if platforms is None:
        platforms = ["all"]
    
    platforms = [p.lower() for p in platforms]
    
    logger.info(f"🚀 Searching jobs via SerpAPI: '{query}' in '{location or 'All Locations'}'")
    logger.info(f"   Platforms: {', '.join(platforms)}")
    
    try:
        if "all" in platforms or "google_jobs" in platforms:
            logger.info("📍 Searching ALL platforms via Google Jobs...")
            all_jobs = search_all_platforms(query, location, max_results_per_platform)
            
            platform_stats = {}
            for job in all_jobs:
                platform = job.get("platform", "Unknown")
                platform_stats[platform] = platform_stats.get(platform, 0) + 1
        else:
            all_jobs = search_specific_platforms(
                query, 
                location, 
                platforms, 
                max_results_per_platform
            )
            
            platform_stats = {}
            for job in all_jobs:
                platform = job.get("platform", "Unknown")
                platform_stats[platform] = platform_stats.get(platform, 0) + 1
        
        logger.info(f"✅ Total jobs found: {len(all_jobs)}")
        
    except ValueError as e:
        logger.error(f"❌ Configuration error: {e}")
        return {
            "status": "error",
            "error": str(e),
            "total_jobs_scraped": 0,
            "message": "SerpAPI key not configured. Add SERPAPI_KEY to .env file."
        }
    except Exception as e:
        logger.error(f"❌ SerpAPI search failed: {e}")
        return {
            "status": "error",
            "error": str(e),
            "total_jobs_scraped": 0
        }
    
    logger.info(f"💾 Storing {len(all_jobs)} jobs in Chroma...")
    storage_result = store_jobs_in_chroma(all_jobs)
    
    return {
        "status": "success",
        "query": query,
        "location": location,
        "platforms_requested": platforms,
        "total_jobs_scraped": len(all_jobs),
        "platform_breakdown": platform_stats,
        "storage": storage_result,
        "total_in_db": storage_result.get('total_jobs', 0)
    }


def scrape_jobs_simple(query: str, location: str = "Bangalore, India") -> int:
    """Simple job extraction from ALL platforms."""
    result = scrape_jobs(query, location, platforms=["all"], max_results_per_platform=50)
    return result.get('total_jobs_scraped', 0)


def scrape_jobs_smart(user_id: str = "default_user") -> Dict[str, Any]:
    """Smart job search based on user's resume (RECOMMENDED)."""
    return scrape_jobs_for_resume(user_id=user_id, max_results_per_query=20)
