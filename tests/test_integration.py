"""
INTEGRATION TEST - All Phases Working Together

This script validates the complete Multi-Agent Job Hunt System workflow:
Phase 1: Resume Analysis
Phase 2: Job Scraping
Phase 3: Job Matching
Phase 4: Learning Roadmap
Phase 5: Application Generation

Usage:
    python test_integration.py resume.pdf
"""
import sys
import logging
import json
from datetime import datetime
from pathlib import Path

# Add project root to path
current_dir = Path(__file__).resolve().parent
project_root = current_dir.parent
sys.path.append(str(project_root))

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Phase imports
from backend.database.chroma.resume_store import store_resume_in_chroma
from backend.agents.scraper import scrape_jobs
from backend.agents.matcher import match_jobs, analyze_gaps_and_plan
from backend.agents.improvement import generate_learning_roadmap, log_daily_progress
from backend.agents.application import create_application_package, review_and_approve, send_application
from backend.utils.helpers import get_stats

def print_header(title):
    """Print formatted header."""
    print("\n" + "="*80)
    print(f"{'  ' + title:^80}")
    print("="*80 + "\n")

def print_section(title):
    """Print formatted section."""
    print("\n" + "-"*80)
    print(f"  {title}")
    print("-"*80 + "\n")

def test_integration(resume_path=None):
    """Run complete integration test."""
    
    print_header("🚀 MULTI-AGENT JOB HUNT SYSTEM - INTEGRATION TEST")
    
    results = {
        "phase1": {"status": "pending"},
        "phase2": {"status": "pending"},
        "phase3": {"status": "pending"},
        "phase4": {"status": "pending"},
        "phase5": {"status": "pending"},
        "phase6": {"status": "pending"}
    }
    
    # ========================================
    # PHASE 1: RESUME ANALYSIS
    # ========================================
    print_header("📋 PHASE 1: RESUME ANALYSIS & RAG INGESTION")
    
    try:
        if not resume_path:
            # Check if resume exists
            if Path("resume.pdf").exists():
                resume_path = "resume.pdf"
            else:
                print("⚠️  No resume provided!")
                print("Usage: python test_integration.py path/to/resume.pdf")
                print("\nSkipping Phase 1, checking existing data...")
                
                stats = get_stats()
                if stats['personal_documents'] == 0:
                    print("❌ No resume data in database. Phase 1 required.")
                    results["phase1"]["status"] = "skipped"
                    results["phase1"]["error"] = "No resume provided"
                else:
                    print(f"✅ Found existing resume data: {stats['personal_documents']} documents")
                    results["phase1"]["status"] = "existing"
                    results["phase1"]["documents"] = stats['personal_documents']
        
        if resume_path:
            print(f"📄 Processing resume: {resume_path}")
            result = store_resume_in_chroma(resume_path)
            
            print(f"✅ Phase 1 Complete!")
            print(f"   Chunks stored: {result['chunks_stored']}")
            print(f"   Total docs: {result['stats']['total_documents']}")
            
            if result.get('resume_data'):
                resume_data = result['resume_data']
                if resume_data.get('skills'):
                    print(f"   Skills extracted: {len(resume_data['skills'])}")
                if resume_data.get('experience'):
                    print(f"   Experience entries: {len(resume_data['experience'])}")
            
            results["phase1"]["status"] = "success"
            results["phase1"]["chunks"] = result['chunks_stored']
            
    except Exception as e:
        print(f"❌ Phase 1 Failed: {e}")
        results["phase1"]["status"] = "failed"
        results["phase1"]["error"] = str(e)
        logger.exception("Phase 1 error")
    
    # ========================================
    # PHASE 2: JOB SCRAPING
    # ========================================
    print_header("💼 PHASE 2: JOB SCRAPING VIA SERPAPI")
    
    try:
        print("🔍 Searching for: 'Software Engineer' in 'USA'")
        print("   Using: SerpAPI (Google Jobs - all platforms)")
        print("   Max results: 10 jobs\n")
        
        result = scrape_jobs(
            query="Software Engineer",
            location="USA",
            platforms=["google_jobs"],
            max_results_per_platform=10
        )
        
        if result['total_jobs_scraped'] > 0:
            print(f"✅ Phase 2 Complete!")
            print(f"   Jobs scraped: {result['total_jobs_scraped']}")
            print(f"   Total in DB: {result['total_in_db']}")
            
            if result.get('platform_breakdown'):
                print(f"   Platform breakdown:")
                for platform, count in result['platform_breakdown'].items():
                    print(f"      - {platform}: {count} jobs")
            
            results["phase2"]["status"] = "success"
            results["phase2"]["jobs_scraped"] = result['total_jobs_scraped']
        else:
            print("⚠️  No jobs scraped (might be API quota)")
            print("   Using existing jobs from database...")
            
            stats = get_stats()
            if stats['total_jobs'] > 0:
                print(f"   Found {stats['total_jobs']} existing jobs")
                results["phase2"]["status"] = "existing"
                results["phase2"]["jobs"] = stats['total_jobs']
            else:
                print("⚠️  No jobs in database. Inserting DUMMY jobs for testing...")
                from backend.database.chroma.job_store import store_jobs_in_chroma
                dummy_jobs = [
                    {
                        "title": "Software Engineer",
                        "company": "Tech Corp",
                        "location": "Remote",
                        "description": "We are looking for a Software Engineer with Python and React skills.",
                        "platform": "dummy",
                        "url": "http://dummy.com/job1"
                    },
                    {
                        "title": "Backend Developer",
                        "company": "Startup Inc",
                        "location": "New York",
                        "description": "Backend role requiring Python, Django, and PostgreSQL.",
                        "platform": "dummy",
                        "url": "http://dummy.com/job2"
                    }
                ]
                store_jobs_in_chroma(dummy_jobs)
                print(f"   ✅ Inserted {len(dummy_jobs)} dummy jobs")
                results["phase2"]["status"] = "dummy_data"
                results["phase2"]["jobs"] = len(dummy_jobs)
        
    except Exception as e:
        print(f"❌ Phase 2 Failed: {e}")
        results["phase2"]["status"] = "failed"
        results["phase2"]["error"] = str(e)
        logger.exception("Phase 2 error")
    
    # Check if we have data to continue
    stats = get_stats()
    if stats['personal_documents'] == 0 or stats['total_jobs'] == 0:
        print_header("❌ CANNOT CONTINUE - MISSING DATA")
        print(f"Personal documents: {stats['personal_documents']}")
        print(f"Jobs in database: {stats['total_jobs']}")
        print("\nPlease ensure Phase 1 and Phase 2 complete successfully.")
        return results
    
    # ========================================
    # PHASE 3: JOB MATCHING
    # ========================================
    print_header("🎯 PHASE 3: JOB MATCHING & GAP ANALYSIS")
    
    try:
        print("🔍 Matching your profile to jobs...")
        print("   Query: 'Software Engineer'")
        print("   Minimum score: 50% (lowered for testing)")
        print("   Max jobs: 5\n")
        
        matches = match_jobs(
            query="Software Engineer",
            n_jobs=5,
            min_score=50  # Lower threshold for testing
        )
        
        if matches:
            print(f"✅ Phase 3 Complete!")
            print(f"   Matches found: {len(matches)}")
            
            print(f"\n   Top 3 matches:")
            for i, match in enumerate(matches[:3], 1):
                print(f"   {i}. {match['job_title']} at {match['job_company']}")
                print(f"      Score: {match['match_score']}%")
                print(f"      Matching skills: {', '.join(match['matching_skills'][:3])}")
                if match['missing_skills']:
                    print(f"      Missing: {', '.join(match['missing_skills'][:3])}")
            
            # Gap analysis
            print("\n📊 Performing gap analysis...")
            gap_result = analyze_gaps_and_plan(matches, "Software Engineer")
            
            if gap_result.get('common_gaps'):
                print(f"   Common gaps identified: {len(gap_result['common_gaps'])}")
                print(f"   Top gaps: {', '.join(gap_result['common_gaps'][:5])}")
            
            results["phase3"]["status"] = "success"
            results["phase3"]["matches"] = len(matches)
            results["phase3"]["top_match_score"] = matches[0]['match_score'] if matches else 0
            results["phase3"]["gaps"] = gap_result.get('common_gaps', [])
            
        else:
            print("⚠️  No matches found with score >= 50%")
            results["phase3"]["status"] = "partial"
            results["phase3"]["matches"] = 0
        
    except Exception as e:
        print(f"❌ Phase 3 Failed: {e}")
        results["phase3"]["status"] = "failed"
        results["phase3"]["error"] = str(e)
        logger.exception("Phase 3 error")
    
    # ========================================
    # PHASE 4: LEARNING ROADMAP
    # ========================================
    print_header("📚 PHASE 4: PERSONALIZED LEARNING ROADMAP")
    
    try:
        # Use gaps from Phase 3
        target_skills = results.get("phase3", {}).get("gaps", ["DSA", "System Design"])[:2]
        
        if not target_skills:
            target_skills = ["Data Structures", "Algorithms"]
        
        print(f"🗺️  Generating roadmap for: {', '.join(target_skills)}")
        print("   Duration: 30 days")
        print("   Experience level: Fresher\n")
        
        roadmap = generate_learning_roadmap(
            target_skills=target_skills,
            experience_level="Fresher",
            target_role="SDE",
            duration_days=30
        )
        
        print(f"✅ Phase 4 Complete!")
        print(f"   Roadmap: {roadmap.get('roadmap_title', 'Learning Plan')}")
        print(f"   Days: {roadmap.get('total_days', 30)}")
        print(f"   Daily hours: {roadmap.get('daily_hours', 2)}")
        
        if roadmap.get('days'):
            print(f"\n   Week 1 topics:")
            for day in roadmap['days'][:5]:
                print(f"      Day {day['day']}: {day['topic']}")
        
        # Log sample progress
        print("\n📝 Logging sample progress (Day 1)...")
        progress = log_daily_progress(
            day_number=1,
            topic="Integration Test - Learning Started",
            completed=True,
            notes="Started learning journey via integration test",
            time_spent=60
        )
        print(f"   ✅ Progress logged")
        
        results["phase4"]["status"] = "success"
        results["phase4"]["roadmap_days"] = roadmap.get('total_days', 30)
        results["phase4"]["skills"] = target_skills
        
    except Exception as e:
        print(f"❌ Phase 4 Failed: {e}")
        results["phase4"]["status"] = "failed"
        results["phase4"]["error"] = str(e)
        logger.exception("Phase 4 error")
    
    # ========================================
    # PHASE 5: APPLICATION GENERATION
    # ========================================
    print_header("📨 PHASE 5: APPLICATION GENERATION & SENDING")
    
    try:
        # Get a job from Phase 3 matches or database
        from backend.database.chroma.job_store import query_jobs
        jobs = query_jobs("software engineer", n_results=1)
        
        if not jobs:
            print("⚠️  No jobs available for application")
            results["phase5"]["status"] = "skipped"
            results["phase5"]["error"] = "No jobs available"
        else:
            job = jobs[0]
            
            print(f"📦 Creating application for:")
            print(f"   Job: {job.get('title', 'Unknown')}")
            print(f"   Company: {job.get('company', 'Unknown')}")
            print(f"   Platform: {job.get('platform', 'Unknown')}\n")
            
            print("   Generating:")
            print("      1. Cover letter (personalized)")
            print("      2. Optimized resume (ATS-friendly)")
            print("      3. Application email\n")
            
            package = create_application_package(
                job=job,
                candidate_name="Ansh Khurana",
                recipient_email="hr@company.com"
            )
            
            if package.get('status') != 'error':
                print(f"✅ Application package created!")
                print(f"   Cover letter: {len(package['cover_letter'])} chars")
                print(f"   Resume: {len(package['optimized_resume'])} chars")
                print(f"   Email: {len(package['email']['body'])} chars")
                
                # Auto-approve for integration test
                package['status'] = 'approved'
                package['approved_at'] = datetime.now().isoformat()
                
                # Send (simulated)
                print(f"\n📤 Sending application (simulated)...")
                send_result = send_application(package)
                
                if send_result.get('status') == 'sent':
                    print(f"   ✅ Application sent and tracked")
                    
                    results["phase5"]["status"] = "success"
                    results["phase5"]["job"] = job.get('title')
                    results["phase5"]["company"] = job.get('company')
                else:
                    print(f"   ⚠️  Send failed: {send_result.get('message')}")
                    results["phase5"]["status"] = "partial"
            else:
                print(f"❌ Package creation failed: {package.get('error')}")
                results["phase5"]["status"] = "failed"
                results["phase5"]["error"] = package.get('error')
        
    except Exception as e:
        print(f"❌ Phase 5 Failed: {e}")
        results["phase5"]["status"] = "failed"
        results["phase5"]["error"] = str(e)
        logger.exception("Phase 5 error")
    
    # ========================================
    # PHASE 6: INTERVIEW AGENT
    # ========================================
    print_header("🎯 PHASE 6: INTERVIEW AGENT & PREP")
    
    try:
        from backend.agents.interview import parse_email_for_interview, generate_interview_prep, MOCK_INTERVIEW_EMAIL
        
        print("📧 Testing with mock interview email...")
        
        # Parse mock interview email
        interview_details = parse_email_for_interview(MOCK_INTERVIEW_EMAIL)
        
        if interview_details.get('is_interview'):
            print(f"✅ Interview detected!")
            print(f"   Company: {interview_details.get('company', 'Unknown')}")
            print(f"   Position: {interview_details.get('position', 'Unknown')}")
            print(f"   Date: {interview_details.get('interview_date', 'TBD')}")
            print(f"   Type: {interview_details.get('interview_type', 'Unknown')}")
            
            # Generate prep materials
            print(f"\n📚 Generating interview prep materials...")
            prep = generate_interview_prep(interview_details)
            
            if prep.get('technical_prep'):
                topics = prep['technical_prep'].get('key_topics', [])
                print(f"   Topics to prepare: {len(topics)}")
                print(f"   Sample: {', '.join(topics[:3])}")
            
            if prep.get('questions_to_ask'):
                print(f"   Questions to ask: {len(prep['questions_to_ask'])}")
            
            print(f"\n✅ Phase 6 Complete!")
            results["phase6"]["status"] = "success"
            results["phase6"]["interview_detected"] = True
            results["phase6"]["prep_generated"] = True
        else:
            print("⚠️  Email not recognized as interview")
            results["phase6"]["status"] = "partial"
        
    except Exception as e:
        print(f"❌ Phase 6 Failed: {e}")
        results["phase6"]["status"] = "failed"
        results["phase6"]["error"] = str(e)
        logger.exception("Phase 6 error")
    
    # ========================================
    # FINAL SUMMARY
    # ========================================
    print_header("📊 INTEGRATION TEST SUMMARY")
    
    # Count successes
    success_count = sum(1 for phase in results.values() if phase['status'] in ['success', 'existing'])
    total_phases = 6
    
    print(f"Phases Completed: {success_count}/{total_phases}\n")
    
    for phase_num, (phase_name, result) in enumerate(results.items(), 1):
        status = result['status']
        status_icon = {
            'success': '✅',
            'existing': '✅',
            'partial': '⚠️',
            'failed': '❌',
            'skipped': '⏭️',
            'pending': '⏸️'
        }.get(status, '❓')
        
        print(f"{status_icon} Phase {phase_num} ({phase_name.upper()}): {status.upper()}")
        
        if status == 'failed' and 'error' in result:
            print(f"   Error: {result['error']}")
        elif status == 'success':
            if phase_name == 'phase1' and 'chunks' in result:
                print(f"   Stored: {result['chunks']} chunks")
            elif phase_name == 'phase2' and 'jobs_scraped' in result:
                print(f"   Scraped: {result['jobs_scraped']} jobs")
            elif phase_name == 'phase3' and 'matches' in result:
                print(f"   Matches: {result['matches']} (top score: {result.get('top_match_score', 0)}%)")
            elif phase_name == 'phase4' and 'roadmap_days' in result:
                print(f"   Roadmap: {result['roadmap_days']} days")
            elif phase_name == 'phase5' and 'job' in result:
                print(f"   Applied: {result['job']}")
            elif phase_name == 'phase6' and result.get('interview_detected'):
                print(f"   Interview prep: Generated")
    
    print()
    
    # Overall status
    if success_count == total_phases:
        print("🎉 ALL PHASES PASSED! System fully integrated and working!")
    elif success_count >= 4:
        print("✅ CORE PHASES WORKING! System is functional.")
    else:
        print("⚠️  SOME PHASES FAILED. Review errors above.")
    
    # Database stats
    print(f"\n📊 Final Database Stats:")
    final_stats = get_stats()
    print(f"   Personal documents: {final_stats['personal_documents']}")
    print(f"   Jobs in database: {final_stats['total_jobs']}")
    
    # Save results
    results_file = f"integration_test_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(results_file, 'w') as f:
        json.dump({
            "timestamp": datetime.now().isoformat(),
            "results": results,
            "final_stats": final_stats,
            "success_count": success_count,
            "total_phases": total_phases
        }, f, indent=2)
    
    print(f"\n💾 Results saved to: {results_file}")
    
    print_header("✨ INTEGRATION TEST COMPLETE")
    
    return results


if __name__ == "__main__":
    if "--help" in sys.argv or "-h" in sys.argv:
        print("\nIntegration Test - Multi-Agent Job Hunt System")
        print("\nUsage:")
        print("  python test_integration.py [resume.pdf]")
        print("\nThis tests all 5 phases in sequence:")
        print("  Phase 1: Resume Analysis")
        print("  Phase 2: Job Scraping")
        print("  Phase 3: Job Matching")
        print("  Phase 4: Learning Roadmap")
        print("  Phase 5: Application Generation")
        print("\nIf resume.pdf exists, it will be used automatically.\n")
        sys.exit(0)
    
    resume_path = sys.argv[1] if len(sys.argv) > 1 else None
    
    try:
        results = test_integration(resume_path)
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted by user")
    except Exception as e:
        print(f"\n❌ Critical error: {e}")
        import traceback
        traceback.print_exc()
