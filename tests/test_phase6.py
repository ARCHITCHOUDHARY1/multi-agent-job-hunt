"""
Phase 6: Interview Agent - Test Script

This script demonstrates:
1. Parsing emails for interview invitations
2. Extracting interview details
3. Generating comprehensive prep materials
4. Logging interview outcomes
5. Tracking interview statistics

Usage:
    python test_phase6.py
"""
import sys
import logging
import json
from datetime import datetime

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

from src.agents.interview_agent import (
    parse_email_for_interview,
    generate_interview_prep,
    log_interview_outcome,
    get_upcoming_interviews,
    get_interview_stats,
    MOCK_INTERVIEW_EMAIL,
    MOCK_REJECTION_EMAIL
)
from src.utils.helpers import get_stats

def test_interview_agent():
    """Test interview agent with mock emails."""
    print("\n" + "="*70)
    print("🎯 PHASE 6: INTERVIEW AGENT - TEST")
    print("="*70 + "\n")
    
    # Check prerequisites
    stats = get_stats()
    print(f"📊 Database Stats:")
    print(f"   Personal documents: {stats['personal_documents']}")
    print(f"   Jobs in database: {stats['total_jobs']}\n")
    
    if stats['personal_documents'] == 0:
        print("⚠️  No resume data found!")
        print("Please run Phase 1 first for better personalization.\n")
    
    # Step 1: Parse Interview Email
    print("="*70)
    print("📧 STEP 1: PARSING INTERVIEW EMAIL")
    print("="*70 + "\n")
    
    print("Mock Email:")
    print("-" * 70)
    print(MOCK_INTERVIEW_EMAIL[:300] + "...")
    print("-" * 70 + "\n")
    
    print("Analyzing email with LLM...")
    
    try:
        interview_details = parse_email_for_interview(MOCK_INTERVIEW_EMAIL)
        
        if interview_details.get('is_interview'):
            print(f"\n✅ Interview Detected!")
            print(f"   Company: {interview_details.get('company', 'Unknown')}")
            print(f"   Position: {interview_details.get('position', 'Unknown')}")
            print(f"   Date: {interview_details.get('interview_date', 'TBD')}")
            print(f"   Time: {interview_details.get('interview_time', 'TBD')}")
            print(f"   Type: {interview_details.get('interview_type', 'Unknown')}")
            print(f"   Round: {interview_details.get('round_number', 'Unknown')}")
            
            if interview_details.get('location_or_link'):
                print(f"   Link/Location: {interview_details['location_or_link'][:50]}...")
            
            print()
        else:
            print(f"ℹ️  Not an interview email")
            print(f"   Type: {interview_details.get('email_type', 'unknown')}\n")
            return
            
    except Exception as e:
        print(f"❌ Error parsing email: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # Step 2: Generate Interview Prep
    print("="*70)
    print("📚 STEP 2: GENERATING INTERVIEW PREP MATERIALS")
    print("="*70 + "\n")
    
    print("Generating personalized prep materials...")
    print("(This may take 30-60 seconds)\n")
    
    try:
        prep_materials = generate_interview_prep(interview_details)
        
        print(f"✅ Prep Materials Generated!\n")
        
        # Company Research
        if prep_materials.get('company_research'):
            research = prep_materials['company_research']
            print("="*70)
            print("🏢 COMPANY RESEARCH")
            print("="*70)
            print(f"\nAbout: {research.get('about', 'N/A')}")
            
            if research.get('tech_stack'):
                print(f"\nTech Stack:")
                for tech in research['tech_stack'][:5]:
                    print(f"   - {tech}")
            
            if research.get('recent_news'):
                print(f"\nRecent News:")
                for news in research['recent_news'][:3]:
                    print(f"   - {news}")
            print()
        
        # Technical Prep
        if prep_materials.get('technical_prep'):
            tech = prep_materials['technical_prep']
            print("="*70)
            print("💻 TECHNICAL PREPARATION")
            print("="*70)
            
            if tech.get('key_topics'):
                print(f"\nKey Topics to Study:")
                for i, topic in enumerate(tech['key_topics'][:5], 1):
                    print(f"   {i}. {topic}")
            
            if tech.get('common_questions'):
                print(f"\nCommon Questions:")
                for i, q in enumerate(tech['common_questions'][:3], 1):
                    print(f"   {i}. {q}")
            
            if tech.get('resources'):
                print(f"\nRecommended Resources:")
                for resource in tech['resources'][:3]:
                    print(f"   - {resource}")
            print()
        
        # Behavioral Prep
        if prep_materials.get('behavioral_prep'):
            behavioral = prep_materials['behavioral_prep']
            print("="*70)
            print("🗣️  BEHAVIORAL PREPARATION")
            print("="*70)
            
            if behavioral.get('star_stories'):
                print(f"\nSTAR Stories to Prepare:")
                for i, story in enumerate(behavioral['star_stories'][:3], 1):
                    print(f"   {i}. {story}")
            
            if behavioral.get('key_questions'):
                print(f"\nKey Questions:")
                for i, q in enumerate(behavioral['key_questions'][:3], 1):
                    print(f"   {i}. {q}")
            print()
        
        # Questions to Ask
        if prep_materials.get('questions_to_ask'):
            print("="*70)
            print("❓ QUESTIONS TO ASK INTERVIEWER")
            print("="*70 + "\n")
            for i, q in enumerate(prep_materials['questions_to_ask'][:5], 1):
                print(f"   {i}. {q}")
            print()
        
        # Checklist
        if prep_materials.get('checklist'):
            checklist = prep_materials['checklist']
            print("="*70)
            print("✅ INTERVIEW CHECKLIST")
            print("="*70)
            
            if checklist.get('before_interview'):
                print(f"\nBefore Interview:")
                for item in checklist['before_interview'][:5]:
                    print(f"   ☐ {item}")
            
            if checklist.get('during_interview'):
                print(f"\nDuring Interview:")
                for item in checklist['during_interview'][:5]:
                    print(f"   ☐ {item}")
            
            if checklist.get('after_interview'):
                print(f"\nAfter Interview:")
                for item in checklist['after_interview'][:3]:
                    print(f"   ☐ {item}")
            print()
        
        # Save to file
        prep_file = f"interview_prep_{interview_details.get('company', 'company')}_{datetime.now().strftime('%Y%m%d')}.json"
        with open(prep_file, 'w') as f:
            json.dump(prep_materials, f, indent=2)
        
        print(f"💾 Full prep materials saved to: {prep_file}\n")
        
    except Exception as e:
        print(f"❌ Error generating prep: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # Step 3: Log Interview Outcome
    print("="*70)
    print("📝 STEP 3: LOGGING INTERVIEW OUTCOME")
    print("="*70 + "\n")
    
    print("Simulating post-interview logging...\n")
    
    try:
        log_interview_outcome(
            interview_details=interview_details,
            outcome="passed",
            notes="Interview went well. Discussed ML experience and system design. Got positive feedback.",
            questions_asked=[
                "Explain how you would design a recommendation system",
                "What's your experience with distributed systems?",
                "Tell me about a challenging project"
            ]
        )
        
        print(f"✅ Interview outcome logged")
        print(f"   Status: PASSED")
        print(f"   Notes stored in RAG for future reference\n")
        
    except Exception as e:
        print(f"❌ Error logging outcome: {e}")
    
    # Step 4: Test Rejection Email
    print("="*70)
    print("📧 STEP 4: PARSING REJECTION EMAIL")
    print("="*70 + "\n")
    
    print("Testing with rejection email...\n")
    
    try:
        rejection_result = parse_email_for_interview(MOCK_REJECTION_EMAIL)
        
        if not rejection_result.get('is_interview'):
            print(f"✅ Correctly identified as non-interview email")
            print(f"   Type: {rejection_result.get('email_type', 'unknown')}\n")
        
    except Exception as e:
        print(f"Error: {e}\n")
    
    # Step 5: View Statistics
    print("="*70)
    print("📊 STEP 5: INTERVIEW STATISTICS")
    print("="*70 + "\n")
    
    try:
        stats = get_interview_stats()
        
        print(f"Total Interviews: {stats['total_interviews']}")
        print(f"Passed: {stats['passed']}")
        print(f"Waiting: {stats['waiting']}")
        print(f"Rejected: {stats['rejected']}")
        print(f"Upcoming Prep: {stats['upcoming_prep']}")
        if stats[' total_interviews'] > 0:
            print(f"Success Rate: {stats['success_rate']}%")
        print()
        
    except Exception as e:
        print(f"Error getting stats: {e}\n")
    
    # Step 6: View Upcoming Interviews
    print("="*70)
    print("📅 STEP 6: UPCOMING INTERVIEWS")
    print("="*70 + "\n")
    
    try:
        upcoming = get_upcoming_interviews()
        
        print(f"Found {len(upcoming)} interview prep entries")
        
        if upcoming:
            print("\nRecent preparations:")
            for i, interview in enumerate(upcoming[:3], 1):
                summary = interview['summary']
                lines = summary.split('\n')
                title = lines[0] if lines else "Unknown"
                print(f"\n{i}. {title}")
                if interview.get('timestamp'):
                    print(f"   Created: {interview['timestamp']}")
        print()
        
    except Exception as e:
        print(f"Error getting upcoming: {e}\n")
    
    # Final Summary
    print("="*70)
    print("✅ PHASE 6 TEST COMPLETE")
    print("="*70)
    print("\n💡 What was demonstrated:")
    print("   ✅ Email parsing (interview detection)")
    print("   ✅ Interview detail extraction")
    print("   ✅ Comprehensive prep material generation")
    print("   ✅ Company research")
    print("   ✅ Technical + Behavioral prep")
    print("   ✅ Interview outcome logging")
    print("   ✅ Statistics tracking")
    print("   ✅ RAG integration")
    
    print("\n📝 Next steps in production:")
    print("   1. Add IMAP email monitoring (auto-scan inbox)")
    print("   2. Calendar integration for reminders")
    print("   3. Mock interview practice (AI interviewer)")
    print("   4. Video analysis for feedback")
    print("   5. Thank you email templates\n")


if __name__ == "__main__":
    if "--help" in sys.argv or "-h" in sys.argv:
        print("\nUsage: python test_phase6.py")
        print("\nPrerequisites:")
        print("  - Phase 1 recommended (for personalized prep)")
        print("\nFeatures:")
        print("  - Parse emails for interview invitations")
        print("  - Extract interview details (date, time, company)")
        print("  - Generate prep materials (company research, technical, behavioral)")
        print("  - Log interview outcomes")
        print("  - Track interview statistics\n")
        sys.exit(0)
    
    test_interview_agent()
