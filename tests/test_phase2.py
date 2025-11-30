"""
Phase 2: Job Scraping - Test Script

This script demonstrates:
1. Scraping jobs from Indeed and Naukri
2. Storing in Chroma 'jobs' collection
3. Querying jobs with similarity search

Usage:
    python test_phase2.py "Python Developer" "Bangalore"
    python test_phase2.py "SDE" "Remote"
"""
import sys
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

from src.agents.scraper_agent import scrape_jobs
from src.database.job_store import query_jobs
from src.utils.helpers import get_stats

def test_job_scraping(query: str, location: str = ""):
    """Test job scraping and storage."""
    print("\n" + "="*60)
    print("💼 PHASE 2: JOB SCRAPING - TEST")
    print("="*60 + "\n")
    
    # Initial stats
    initial_stats = get_stats()
    print(f"📊 Initial Stats:")
    print(f"   Jobs in database: {initial_stats['total_jobs']}\n")
    
    # Step 1: Scrape jobs
    print(f"🔍 Searching jobs via SerpAPI for: '{query}' in '{location or 'All Locations'}'")
    print("-" * 60 + "\n")
    
    result = scrape_jobs(
        query=query,
        location=location,
        platforms=["google_jobs"],  # Google Jobs aggregates all platforms
        max_results_per_platform=25
    )
    
    print(f"\n✅ Job Search Complete!")
    print(f"   Status: {result['status']}")
    print(f"   Total jobs found: {result['total_jobs_scraped']}")
    print(f"   Platform: Google Jobs (via SerpAPI)")
    print(f"   Total in database: {result['total_in_db']}\n")
    
    if result['total_jobs_scraped'] == 0:
        print("⚠️  No jobs found. This might be due to:")
        print("   - SerpAPI key not configured")
        print("   - API quota exceeded (100/month free tier)")
        print("   - No jobs match your query")
        print("\nCheck:")
        print("   1. SERPAPI_KEY in .env file")
        print("   2. API usage at https://serpapi.com/dashboard\n")
        return
    
    # Step 2: Test querying
    print("="*60)
    print("🔍 TESTING JOB QUERIES")
    print("="*60 + "\n")
    
    test_queries = [
        f"{query} in {location}" if location else query,
        "Python developer",
        "SDE roles"
    ]
    
    for test_query in test_queries:
        print(f"Query: '{test_query}'")
        jobs = query_jobs(test_query, n_results=5)
        
        if jobs:
            print(f"✅ Found {len(jobs)} matching jobs\n")
            print("   Top 3 results:")
            for idx, job in enumerate(jobs[:3], 1):
                print(f"   {idx}. {job.get('title', 'N/A')} at {job.get('company', 'N/A')}")
                print(f"      Location: {job.get('location', 'N/A')}")
                print(f"      Platform: {job.get('platform', 'N/A')}")
                print(f"      Relevance: {job.get('relevance_score', 0):.2%}")
                print()
        else:
            print("   ❌ No matching jobs found\n")
    
    # Step 3: Test location filtering
    if location:
        print("="*60)
        print(f"🌍 TESTING LOCATION FILTER: {location}")
        print("="*60 + "\n")
        
        filtered_jobs = query_jobs("software developer", n_results=10, location_filter=location)
        print(f"Found {len(filtered_jobs)} jobs in {location}\n")
        
        if filtered_jobs:
            for idx, job in enumerate(filtered_jobs[:3], 1):
                print(f"{idx}. {job.get('title')} - {job.get('location')}")
            print()
    
    # Final stats
    final_stats = get_stats()
    print("="*60)
    print(f"📊 FINAL STATS")
    print("="*60)
    print(f"   Jobs added this session: {result['total_jobs_scraped']}")
    print(f"   Total jobs in database: {final_stats['total_jobs']}")
    print(f"   Personal documents: {final_stats['personal_documents']}")
    print("="*60 + "\n")
    
    print("✨ Phase 2 test completed successfully!\n")
    print("💡 Try querying jobs:")
    print("   from src.database.job_store import query_jobs")
    print("   jobs = query_jobs('SDE roles in Bangalore', n_results=20)")
    print("   for job in jobs[:5]:")
    print("       print(job['title'], '-', job['company'])\n")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("\nUsage: python test_phase2.py <query> [location]")
        print("\nExamples:")
        print("  python test_phase2.py \"Python Developer\" \"Bangalore\"")
        print("  python test_phase2.py \"SDE\" \"Remote\"")
        print("  python test_phase2.py \"Data Scientist\"")
        print()
        
        # Use default values for testing
        print("Using default: 'Python Developer' in 'Bangalore'\n")
        test_job_scraping("Python Developer", "Bangalore")
    else:
        query = sys.argv[1]
        location = sys.argv[2] if len(sys.argv) > 2 else ""
        test_job_scraping(query, location)
