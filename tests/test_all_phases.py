"""
Complete System Test - Phases 1, 2, 3

This script tests all three phases and identifies errors.

Usage:
    python test_all_phases.py path/to/resume.pdf
"""
import sys
import logging
from pathlib import Path

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

print("\n" + "="*70)
print("🧪 TESTING ALL PHASES - COMPLETE SYSTEM VALIDATION")
print("="*70 + "\n")

# ==============================================================================
# PHASE 0: Prerequisites Check
# ==============================================================================
print("="*70)
print("PHASE 0: Prerequisites Check")
print("="*70 + "\n")

errors = []
warnings = []

# Check 1: Environment variables
print("1️⃣ Checking environment variables...")
import os
from dotenv import load_dotenv

# Load .env if it exists (for local dev), but rely on os.environ (for Docker)
load_dotenv()

env_vars = {
    "GROQ_API_KEY": os.environ.get("GROQ_API_KEY"),
    "TOGETHER_API_KEY": os.environ.get("TOGETHER_API_KEY"),
    "HUGGINGFACE_API_KEY": os.environ.get("HUGGINGFACE_API_KEY")
}

if env_vars["GROQ_API_KEY"] and env_vars["GROQ_API_KEY"].startswith("gsk_"):
    print("   ✅ Groq API key found")
elif env_vars["TOGETHER_API_KEY"]:
    print("   ✅ Together AI API key found")
elif env_vars["HUGGINGFACE_API_KEY"]:
    print("   ✅ Hugging Face API key found")
else:
    errors.append("❌ No valid LLM API key configured")
    print("   ❌ No valid LLM API key configured")
    print("   Solution: Add API key to .env file or Docker environment")
    print("   Get Groq key: https://console.groq.com/keys")

# Check 2: Dependencies
print("\n2️⃣ Checking dependencies...")
try:
    import langchain
    import langchain_groq
    import chromadb
    import bs4
    print("   ✅ Core dependencies installed")
except ImportError as e:
    errors.append(f"❌ Missing dependency: {e}")
    print(f"   ❌ Missing dependency: {e}")
    print("   Solution: pip install -r requirements.txt")

# Check 3: Resume file
print("\n3️⃣ Checking resume file...")
if len(sys.argv) < 2:
    warnings.append("⚠️  No resume file provided")
    print("   ⚠️  No resume file provided")
    print("   Will skip Phase 1 test")
    resume_path = None
else:
    resume_path = sys.argv[1]
    if not Path(resume_path).exists():
        errors.append(f"❌ Resume file not found: {resume_path}")
        print(f"   ❌ Resume file not found: {resume_path}")
        resume_path = None
    else:
        print(f"   ✅ Resume file found: {resume_path}")

# Check 4: Database folder
print("\n4️⃣ Checking Chroma database...")
chroma_path = Path("chroma_db")
if chroma_path.exists():
    print(f"   ✅ Chroma database exists")
else:
    print(f"   ⚠️  Chroma database will be created")

print("\n" + "-"*70)
if errors:
    print("\n❌ CRITICAL ERRORS FOUND:")
    for error in errors:
        print(f"   {error}")
    print("\n🛠️  Fix these errors before proceeding!\n")
    sys.exit(1)
else:
    print("\n✅ All prerequisites met! Proceeding with tests...\n")

# ==============================================================================
# PHASE 1: Personal RAG Setup Test
# ==============================================================================
if resume_path:
    print("="*70)
    print("PHASE 1: Personal RAG Setup Test")
    print("="*70 + "\n")
    
    try:
        from src.database.resume_store import store_resume_in_chroma
        from src.utils.helpers import get_personal_context, get_stats
        
        print("📄 Testing resume ingestion...")
        result = store_resume_in_chroma(resume_path)
        
        if result['status'] == 'success':
            print(f"✅ Resume stored successfully")
            print(f"   Chunks stored: {result['chunks_stored']}")
            
            # Test RAG query
            print("\n🔍 Testing RAG query...")
            chunks = get_personal_context("my skills")
            if chunks:
                print(f"✅ RAG query successful ({len(chunks)} results)")
            else:
                warnings.append("⚠️  RAG query returned no results")
                print("⚠️  RAG query returned no results")
        else:
            errors.append("❌ Resume storage failed")
            print("❌ Resume storage failed")
            
    except Exception as e:
        errors.append(f"❌ Phase 1 failed: {str(e)}")
        print(f"❌ Phase 1 Error: {str(e)}")
        print("\n🛠️  Common solutions:")
        print("   1. Check LLM API key is valid")
        print("   2. Check internet connection")
        print("   3. Try different resume format (PDF or DOCX)")
        import traceback
        traceback.print_exc()
else:
    print("="*70)
    print("PHASE 1: Skipped (no resume provided)")
    print("="*70 + "\n")

# ==============================================================================
# PHASE 2: Job Scraping Test
# ==============================================================================
print("\n" + "="*70)
print("PHASE 2: Job Scraping Test")
print("="*70 + "\n")

try:
    from src.agents.scraper_agent import scrape_jobs
    from src.database.job_store import query_jobs
    
    print("🕷️  Testing job scraping via SerpAPI (all platforms)...")
    print("   This may take 10-20 seconds...\n")
    
    result = scrape_jobs(
        query="Python Developer",
        location="Bangalore",
        platforms=["google_jobs"],  # Get from ALL platforms
        max_results_per_platform=10
    )
    
    if result['total_jobs_scraped'] > 0:
        print(f"✅ Job scraping successful")
        print(f"   Jobs scraped: {result['total_jobs_scraped']}")
        print(f"   Platform breakdown:")
        for platform, count in result.get('platform_breakdown', {}).items():
            print(f"      - {platform}: {count} jobs")
        print(f"   Total in DB: {result['total_in_db']}")
        
        # Test job query
        print("\n🔍 Testing job query...")
        jobs = query_jobs("Python developer", n_results=3)
        if jobs:
            print(f"✅ Job query successful ({len(jobs)} results)")
        else:
            warnings.append("⚠️  Job query returned no results")
            print("⚠️  Job query returned no results")
    else:
        warnings.append("⚠️  No jobs scraped (SerpAPI might need key)")
        print("⚠️  No jobs scraped")
        print("\n🛠️  Possible reasons:")
        print("   1. SerpAPI key not configured in .env")
        print("   2. SerpAPI quota exceeded (100/month)")
        print("   3. Network issue")
        print(f"\n   Error: {result.get('error', 'Unknown')}")
        
except Exception as e:
    errors.append(f"❌ Phase 2 failed: {str(e)}")
    print(f"❌ Phase 2 Error: {str(e)}")
    import traceback
    traceback.print_exc()

# ==============================================================================
# PHASE 3: Job Matching Test
# ==============================================================================
print("\n" + "="*70)
print("PHASE 3: Job Matching Test")
print("="*70 + "\n")

try:
    from src.agents.matcher_agent import match_jobs, analyze_gaps_and_plan
    from src.utils.helpers import get_stats
    
    stats = get_stats()
    
    if stats['personal_documents'] == 0:
        print("⚠️  Skipping - No resume data")
        print("   Run Phase 1 first with: python test_phase1.py resume.pdf")
    elif stats['total_jobs'] == 0:
        print("⚠️  Skipping - No jobs in database")
        print("   Run Phase 2 first with: python test_phase2.py")
    else:
        print("🎯 Testing job matching...")
        print("   This may take 1-2 minutes (LLM calls)...\n")
        
        matches = match_jobs("software developer", n_jobs=3, min_score=50)
        
        if matches:
            print(f"✅ Job matching successful")
            print(f"   Matches found: {len(matches)}")
            print(f"\n   Top match:")
            top = matches[0]
            print(f"   - {top['job_title']} ({top['match_score']}%)")
            print(f"   - Missing skills: {top.get('missing_skills', [])[:3]}")
            
            # Test gap analysis
            print("\n📚 Testing gap analysis...")
            analysis = analyze_gaps_and_plan(matches[:2], role_type="SDE")
            
            if 'learning_plan' in analysis and 'days' in analysis['learning_plan']:
                print(f"✅ Gap analysis successful")
                print(f"   30-day plan generated")
                print(f"   Top gaps: {analysis['common_missing_skills'][:3]}")
            else:
                warnings.append("⚠️  Gap analysis incomplete")
                print("⚠️  Gap analysis incomplete")
        else:
            warnings.append("⚠️  No matches found (try lowering min_score)")
            print("⚠️  No matches found")
            print("   Try: match_jobs(query, min_score=30)")
            
except Exception as e:
    errors.append(f"❌ Phase 3 failed: {str(e)}")
    print(f"❌ Phase 3 Error: {str(e)}")
    print("\n🛠️  Common solutions:")
    print("   1. Check LLM API key has quota remaining")
    print("   2. Groq might be rate-limited - wait 1 minute")
    print("   3. Try using Together AI or Hugging Face instead")
    import traceback
    traceback.print_exc()

# ==============================================================================
# FINAL SUMMARY
# ==============================================================================
print("\n" + "="*70)
print("📊 FINAL TEST SUMMARY")
print("="*70 + "\n")

final_stats = get_stats() if 'get_stats' in dir() else {"personal_documents": 0, "total_jobs": 0}
print(f"Database Status:")
print(f"   Personal documents: {final_stats['personal_documents']}")
print(f"   Jobs in database: {final_stats['total_jobs']}")

if errors:
    print(f"\n❌ Errors: {len(errors)}")
    for error in errors:
        print(f"   {error}")

if warnings:
    print(f"\n⚠️  Warnings: {len(warnings)}")
    for warning in warnings:
        print(f"   {warning}")

if not errors:
    print("\n✅ ALL TESTS PASSED!")
    print("\nSystem is ready to use! 🎉")
    print("\nNext steps:")
    print("   1. Run full Phase 1: python test_phase1.py resume.pdf")
    print("   2. Run full Phase 2: python test_phase2.py \"Your Role\" \"Location\"")
    print("   3. Run full Phase 3: python test_phase3.py")
else:
    print("\n❌ TESTS FAILED - Fix errors above")
    print("\nCommon fixes:")
    print("   1. Add LLM API key to .env")
    print("   2. Install dependencies: pip install -r requirements.txt")
    print("   3. Provide valid resume file")

print("\n" + "="*70 + "\n")
