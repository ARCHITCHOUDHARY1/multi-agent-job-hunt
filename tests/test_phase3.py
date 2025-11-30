"""
Phase 3: Job Matcher - Test Script

This script demonstrates:
1. Matching jobs to your resume with RAG
2. Scoring matches (0-100)
3. Gap analysis identifying missing skills
4. 30-day learning plan generation

Usage:
    python test_phase3.py
"""
import sys
import logging
import json

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

from src.agents.matcher_agent import match_jobs, analyze_gaps_and_plan
from src.utils.helpers import get_stats

def test_job_matching():
    """Test job matching and gap analysis."""
    print("\n" + "="*60)
    print("🎯 PHASE 3: JOB MATCHER - TEST")
    print("="*60 + "\n")
    
    # Check prerequisites
    stats = get_stats()
    print(f"📊 Database Stats:")
    print(f"   Personal documents: {stats['personal_documents']}")
    print(f"   Jobs in database: {stats['total_jobs']}\n")
    
    if stats['personal_documents'] == 0:
        print("⚠️  No resume data found!")
        print("Please run Phase 1 first:")
        print("   python test_phase1.py path/to/resume.pdf\n")
        return
    
    if stats['total_jobs'] == 0:
        print("⚠️  No jobs in database!")
        print("Please run Phase 2 first:")
        print("   python test_phase2.py \"Python Developer\" \"Bangalore\"\n")
        return
    
    # Step 1: Match jobs
    print("="*60)
    print("🔍 MATCHING JOBS TO YOUR PROFILE")
    print("="*60 + "\n")
    
    query = sys.argv[1] if len(sys.argv) > 1 else "software developer"
    print(f"Search query: '{query}'")
    print(f"Minimum score: 70%\n")
    print("Analyzing jobs... (this may take 30-60 seconds)\n")
    
    try:
        matches = match_jobs(query, n_jobs=5, min_score=70)
        
        if not matches:
            print("❌ No matches found with score >= 70%")
            print("\nTry:")
            print("  1. Lower min_score: match_jobs(query, min_score=50)")
            print("  2. Add more jobs: Run phase 2 with different queries")
            print("  3. Update your resume: Run phase 1 again\n")
            return
        
        print(f"✅ Found {len(matches)} matches with score >= 70%\n")
        print("="*60)
        print("📊 TOP MATCHES")
        print("="*60 + "\n")
        
        for idx, match in enumerate(matches, 1):
            print(f"{idx}. {match['job_title']} at {match['job_company']}")
            print(f"   Location: {match['job_location']}")
            print(f"   Match Score: {match['match_score']}% ⭐")
            print(f"   Recommendation: {match.get('recommendation', 'N/A')}")
            
            if match.get('matching_skills'):
                print(f"   ✅ Your Strengths: {', '.join(match['matching_skills'][:3])}")
            
            if match.get('missing_skills'):
                print(f"   ⚠️  Skills to Learn: {', '.join(match['missing_skills'][:3])}")
            
            if match.get('job_url'):
                print(f"   🔗 Apply: {match['job_url']}")
            
            print()
        
        # Step 2: Gap Analysis
        print("="*60)
        print("📚 GAP ANALYSIS & LEARNING PLAN")
        print("="*60 + "\n")
        
        role_type = sys.argv[2] if len(sys.argv) > 2 else "SDE"
        print(f"Generating plan for: {role_type}")
        print("Analyzing skill gaps from top matches...\n")
        
        gap_analysis = analyze_gaps_and_plan(matches, role_type=role_type)
        
        print(f"📊 Analysis Summary:")
        print(f"   Top Matches Analyzed: {gap_analysis['top_matches']}")
        print(f"   Average Match Score: {gap_analysis['avg_match_score']:.1f}%\n")
        
        print(f"🎯 Most Common Missing Skills:")
        for skill in gap_analysis['common_missing_skills'][:5]:
            freq = gap_analysis['skill_frequency'].get(skill, 0)
            print(f"   • {skill} (mentioned in {freq} jobs)")
        print()
        
        # Step 3: Display Learning Plan
        plan = gap_analysis['learning_plan']
        
        if 'days' in plan:
            print("="*60)
            print("📅 30-DAY LEARNING ROADMAP")
            print("="*60 + "\n")
            
            # Show first 7 days
            print("Week 1 Preview:\n")
            for day_plan in plan['days'][:7]:
                print(f"Day {day_plan['day']}: {day_plan['topic']}")
                print(f"   Focus: {day_plan.get('focus', 'Study')}")
                if day_plan.get('resources'):
                    print(f"   Resources: {', '.join(day_plan['resources'][:2])}")
                if day_plan.get('practice'):
                    print(f"   Practice: {day_plan['practice']}")
                print()
            
            print(f"... (25 more days in full plan)\n")
            
            # Save full plan to file
            plan_file = "learning_plan_30days.json"
            with open(plan_file, 'w') as f:
                json.dump(gap_analysis, f, indent=2)
            
            print(f"💾 Full plan saved to: {plan_file}")
            print(f"   View with: python -m json.tool {plan_file}\n")
        
        # Final summary
        print("="*60)
        print("✅ MATCHING COMPLETE")
        print("="*60)
        print(f"   Matches >= 70%: {len(matches)}")
        print(f"   Skills to focus on: {len(gap_analysis['common_missing_skills'])}")
        print(f"   Learning plan: 30 days")
        print("="*60 + "\n")
        
        print("💡 Next Steps:")
        print("   1. Review matches and apply to top jobs")
        print("   2. Follow 30-day learning plan")
        print("   3. Update resume after completing plan")
        print("   4. Re-run matching to see improved scores!\n")
        
    except Exception as e:
        print(f"❌ Error during matching: {e}")
        import traceback
        traceback.print_exc()
        print("\nThis might be due to:")
        print("  - LLM API issues (check your API key)")
        print("  - Network connectivity")
        print("  - Invalid data in database\n")


if __name__ == "__main__":
    if "--help" in sys.argv or "-h" in sys.argv:
        print("\nUsage: python test_phase3.py [query] [role_type]")
        print("\nExamples:")
        print("  python test_phase3.py")
        print("  python test_phase3.py \"Python developer\" \"SDE\"")
        print("  python test_phase3.py \"Machine Learning\" \"ML Engineer\"")
        print("\nDefaults: query='software developer', role_type='SDE'\n")
        sys.exit(0)
    
    test_job_matching()
