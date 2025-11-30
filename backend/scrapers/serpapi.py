"""Enhanced SerpAPI integration - Extract from ALL job platforms."""
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging

from serpapi import GoogleSearch
from backend.config import settings

logger = logging.getLogger(__name__)


class SerpAPIJobSearch:
    """
    Use SerpAPI to fetch jobs from ALL platforms.
    
    Supported Platforms:
    - Google Jobs (aggregates: Indeed, LinkedIn, Naukri, Glassdoor, Monster, etc.)
    - Indeed (specifically)
    - LinkedIn (specifically)
    - Naukri (specifically)
    - Glassdoor
    - ZipRecruiter
    - CareerBuilder
    - SimplyHired
    - And 40+ more!
    
    Free tier: 100 searches/month
    Get key: https://serpapi.com/
    """
    
    def __init__(self):
        """Initialize with API key from settings."""
        if not settings.serpapi_key:
            raise ValueError(
                "❌ SerpAPI key not configured!\n"
                "Get free key (100 searches/month): https://serpapi.com/\n"
                "Add to .env: SERPAPI_KEY=your_key_here"
            )
        self.api_key = settings.serpapi_key
    
    def search_all_platforms(
        self, 
        query: str, 
        location: str = "", 
        max_results: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Search ALL platforms at once using Google Jobs.
        Most efficient - uses 1 API call to get jobs from 50+ platforms!
        
        Args:
            query: Job search query (e.g., "Python Developer")
            location: Location filter (e.g., "Bangalore, India")
            max_results: Maximum number of results (max 100)
            
        Returns:
            List of jobs from all platforms (Indeed, LinkedIn, Naukri, etc.)
        """
        logger.info(f"🔍 Searching ALL platforms via Google Jobs: {query} in {location or 'All Locations'}")
        
        params = {
            "engine": "google_jobs",
            "q": query,
            "api_key": self.api_key,
            "num": min(max_results, 100)  # Max 100 per search
        }
        
        if location:
            params["location"] = location
        
        try:
            search = GoogleSearch(params)
            results = search.get_dict()
            
            jobs = []
            if "jobs_results" in results:
                for job in results["jobs_results"]:
                    jobs.append(self._parse_google_job(job))
            
            # Log platform breakdown
            platforms = {}
            for job in jobs:
                platform = job.get("platform", "Unknown")
                platforms[platform] = platforms.get(platform, 0) + 1
            
            logger.info(f"✅ Found {len(jobs)} jobs from {len(platforms)} platforms")
            for platform, count in sorted(platforms.items(), key=lambda x: x[1], reverse=True):
                logger.info(f"   - {platform}: {count} jobs")
            
            return jobs
            
        except Exception as e:
            logger.error(f"❌ SerpAPI error: {e}")
            return []
    
    def search_google_jobs(
        self, 
        query: str, 
        location: str = "", 
        max_results: int = 50
    ) -> List[Dict[str, Any]]:
        """Alias for search_all_platforms (Google Jobs aggregates everything)."""
        return self.search_all_platforms(query, location, max_results)
    
    def search_indeed(
        self, 
        query: str, 
        location: str = "", 
        max_results: int = 50
    ) -> List[Dict[str, Any]]:
        """
        Search Indeed specifically.
        
        Note: Google Jobs already includes Indeed.
        Use this only if you need ONLY Indeed results.
        """
        logger.info(f"🔍 Searching Indeed specifically: {query}")
        
        params = {
            "engine": "google_jobs",
            "q": f"{query} site:indeed.com",
            "api_key": self.api_key,
            "num": min(max_results, 100)
        }
        
        if location:
            params["location"] = location
        
        return self._execute_search(params, "Indeed")
    
    def search_linkedin(
        self, 
        query: str, 
        location: str = "", 
        max_results: int = 50
    ) -> List[Dict[str, Any]]:
        """
        Search LinkedIn specifically.
        
        Note: Google Jobs already includes LinkedIn.
        Use this only if you need ONLY LinkedIn results.
        """
        logger.info(f"🔍 Searching LinkedIn specifically: {query}")
        
        params = {
            "engine": "google_jobs",
            "q": f"{query} site:linkedin.com",
            "api_key": self.api_key,
            "num": min(max_results, 100)
        }
        
        if location:
            params["location"] = location
        
        return self._execute_search(params, "LinkedIn")
    
    def search_naukri(
        self, 
        query: str, 
        location: str = "", 
        max_results: int = 50
    ) -> List[Dict[str, Any]]:
        """
        Search Naukri.com specifically (India).
        
        Note: Google Jobs already includes Naukri.
        Use this only if you need ONLY Naukri results.
        """
        logger.info(f"🔍 Searching Naukri specifically: {query}")
        
        params = {
            "engine": "google_jobs",
            "q": f"{query} site:naukri.com",
            "api_key": self.api_key,
            "num": min(max_results, 100)
        }
        
        if location:
            params["location"] = location
        
        return self._execute_search(params, "Naukri")
    
    def search_glassdoor(
        self, 
        query: str, 
        location: str = "", 
        max_results: int = 50
    ) -> List[Dict[str, Any]]:
        """Search Glassdoor specifically."""
        logger.info(f"🔍 Searching Glassdoor specifically: {query}")
        
        params = {
            "engine": "google_jobs",
            "q": f"{query} site:glassdoor.com",
            "api_key": self.api_key,
            "num": min(max_results, 100)
        }
        
        if location:
            params["location"] = location
        
        return self._execute_search(params, "Glassdoor")
    
    def search_monster(
        self, 
        query: str, 
        location: str = "", 
        max_results: int = 50
    ) -> List[Dict[str, Any]]:
        """Search Monster.com specifically."""
        logger.info(f"🔍 Searching Monster specifically: {query}")
        
        params = {
            "engine": "google_jobs",
            "q": f"{query} site:monster.com",
            "api_key": self.api_key,
            "num": min(max_results, 100)
        }
        
        if location:
            params["location"] = location
        
        return self._execute_search(params, "Monster")
    
    def search_ziprecruiter(
        self, 
        query: str, 
        location: str = "", 
        max_results: int = 50
    ) -> List[Dict[str, Any]]:
        """Search ZipRecruiter specifically."""
        logger.info(f"🔍 Searching ZipRecruiter specifically: {query}")
        
        params = {
            "engine": "google_jobs",
            "q": f"{query} site:ziprecruiter.com",
            "api_key": self.api_key,
            "num": min(max_results, 100)
        }
        
        if location:
            params["location"] = location
        
        return self._execute_search(params, "ZipRecruiter")
    
    def _execute_search(self, params: Dict[str, Any], platform_name: str) -> List[Dict[str, Any]]:
        """Execute search and parse results."""
        try:
            search = GoogleSearch(params)
            results = search.get_dict()
            
            jobs = []
            if "jobs_results" in results:
                for job in results["jobs_results"]:
                    parsed = self._parse_google_job(job)
                    parsed["platform"] = platform_name
                    jobs.append(parsed)
            
            logger.info(f"✅ Found {len(jobs)} jobs from {platform_name}")
            return jobs
            
        except Exception as e:
            logger.error(f"❌ SerpAPI error for {platform_name}: {e}")
            return []
    
    def _parse_google_job(self, job: Dict[str, Any]) -> Dict[str, Any]:
        """Parse Google Jobs result into standard format."""
        # Extract company info
        company = "Unknown Company"
        if "company_name" in job:
            company = job["company_name"]
        elif "detected_extensions" in job and "company" in job["detected_extensions"]:
            company = job["detected_extensions"]["company"]
        
        # Extract location
        location = job.get("location", "")
        
        # Extract description
        description = job.get("description", "")
        if not description and "snippet" in job:
            description = job["snippet"]
        
        # Detect platform from via/source
        via = job.get("via", "")
        platform = "Google Jobs"
        
        # More comprehensive platform detection
        via_lower = via.lower()
        if "indeed" in via_lower:
            platform = "Indeed"
        elif "linkedin" in via_lower:
            platform = "LinkedIn"
        elif "naukri" in via_lower:
            platform = "Naukri"
        elif "glassdoor" in via_lower:
            platform = "Glassdoor"
        elif "monster" in via_lower:
            platform = "Monster"
        elif "ziprecruiter" in via_lower:
            platform = "ZipRecruiter"
        elif "dice" in via_lower:
            platform = "Dice"
        elif "careerbuilder" in via_lower:
            platform = "CareerBuilder"
        elif "simplyhired" in via_lower:
            platform = "SimplyHired"
        
        # Extract extensions
        extensions = job.get("detected_extensions", {})
        
        # Extract salary
        salary = extensions.get("salary", "")
        
        # Extract job type
        job_type = extensions.get("schedule_type", "")
        if not job_type:
            job_type = extensions.get("job_type", "")
        
        # Extract posted date
        posted_date = extensions.get("posted_at", "")
        
        # Related links (apply links)
        related_links = job.get("related_links", [])
        apply_link = ""
        if related_links:
            apply_link = related_links[0].get("link", "")
        
        # Primary application link
        job_url = job.get("share_link", job.get("link", apply_link))
        
        # Job highlights (requirements, qualifications, responsibilities)
        highlights = job.get("job_highlights", [])
        requirements = []
        qualifications = []
        responsibilities = []
        
        for highlight in highlights:
            title = highlight.get("title", "").lower()
            items = highlight.get("items", [])
            
            if "qualification" in title:
                qualifications.extend(items)
            elif "requirement" in title or "required" in title:
                requirements.extend(items)
            elif "responsibilit" in title:
                responsibilities.extend(items)
        
        # Enhance description with highlights
        full_description = description
        if requirements:
            full_description += "\n\nRequirements:\n- " + "\n- ".join(requirements[:5])
        if qualifications:
            full_description += "\n\nQualifications:\n- " + "\n- ".join(qualifications[:5])
        if responsibilities:
            full_description += "\n\nResponsibilities:\n- " + "\n- ".join(responsibilities[:5])
        
        return {
            "title": job.get("title", "Unknown Title"),
            "company": company,
            "location": location,
            "description": full_description.strip(),
            "url": job_url,
            "posted_date": posted_date,
            "salary": salary,
            "job_type": job_type,
            "platform": platform,
            "via": via,
            "requirements": requirements[:10],  # Top 10
            "qualifications": qualifications[:10],
            "responsibilities": responsibilities[:10],
            "scraped_at": datetime.now().isoformat()
        }


# Convenience functions
def search_all_platforms(
    query: str,
    location: str = "",
    max_results: int = 100
) -> List[Dict[str, Any]]:
    """
    Search ALL job platforms at once (most efficient!).
    
    Uses 1 API call to get jobs from 50+ platforms:
    Indeed, LinkedIn, Naukri, Glassdoor, Monster, ZipRecruiter, etc.
    
    Args:
        query: Job search query
        location: Location filter
        max_results: Maximum number of jobs (max 100)
        
    Returns:
        Jobs from all platforms
        
    Example:
        >>> jobs = search_all_platforms("Python Developer", "Bangalore, India", max_results=50)
        >>> print(f"Found {len(jobs)} jobs from multiple platforms")
        >>> # Jobs include: Indeed, LinkedIn, Naukri, Glassdoor, etc.
    """
    searcher = SerpAPIJobSearch()
    return searcher.search_all_platforms(query, location, max_results)


def search_specific_platforms(
    query: str,
    location: str = "",
    platforms: List[str] = None,
    max_results_per_platform: int = 25
) -> List[Dict[str, Any]]:
    """
    Search specific platforms individually.
    
    Note: Uses multiple API calls (one per platform).
    Better to use search_all_platforms() which uses 1 call.
    
    Args:
        query: Job search query
        location: Location filter
        platforms: List of platforms ["indeed", "linkedin", "naukri", etc.]
        max_results_per_platform: Max jobs per platform
        
    Returns:
        Combined jobs from specified platforms
    """
    if not platforms:
        platforms = ["all"]
    
    searcher = SerpAPIJobSearch()
    all_jobs = []
    
    for platform in platforms:
        platform_lower = platform.lower()
        
        if platform_lower == "all" or platform_lower == "google_jobs":
            all_jobs.extend(searcher.search_all_platforms(query, location, max_results_per_platform))
        elif platform_lower == "indeed":
            all_jobs.extend(searcher.search_indeed(query, location, max_results_per_platform))
        elif platform_lower == "linkedin":
            all_jobs.extend(searcher.search_linkedin(query, location, max_results_per_platform))
        elif platform_lower == "naukri":
            all_jobs.extend(searcher.search_naukri(query, location, max_results_per_platform))
        elif platform_lower == "glassdoor":
            all_jobs.extend(searcher.search_glassdoor(query, location, max_results_per_platform))
        elif platform_lower == "monster":
            all_jobs.extend(searcher.search_monster(query, location, max_results_per_platform))
        elif platform_lower == "ziprecruiter":
            all_jobs.extend(searcher.search_ziprecruiter(query, location, max_results_per_platform))
    
    return all_jobs
