"""
Phase 5: Application Agent - Test Script

This script demonstrates:
1. Creating complete application package (resume + cover + email)
2. Human-in-the-loop review and approval
3. Sending application (simulated)
4. Tracking application history

Usage:
    python test_phase5.py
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

from src.agents.application_agent import (
    create_application_package,
    review_and_approve,
    send_application,
    get_application_history
)
from src.agents.matcher_agent import match_jobs
from src.utils.helpers import get_stats

def test_application_agent():
    """Test application agent with human-in-the-loop."""
    print("\n" + "="*70)
    print("📨 PHASE 5: APPLICATION AGENT - TEST")
    print("="*70 + "\n")
    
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
        print("   python test_phase2.py\n")
        return
    
    # Step 1: Get a job to apply for
    print("="*70)
    print("🔍 FINDING JOB TO APPLY FOR")
    print("="*70 + "\n")
    
    print("Fetching jobs from database...")
    
    try:
        # Get jobs (without matching to save API calls for testing)
        from src.database.job_store import query_jobs
        jobs = query_jobs("software engineer", n_results=1)
        
        if not jobs:
            print("❌ No jobs found in database")
            return
        
        job = jobs[0]
        print(f"✅ Selected job:")
        print(f"   Title: {job.get('title', 'Unknown')}")
        print(f"   Company: {job.get('company', 'Unknown')}")
        print(f"   Location: {job.get('location', 'Unknown')}")
        print(f"   Platform: {job.get('platform', 'Unknown')}\n")
        
    except Exception as e:
        print(f"❌ Error fetching jobs: {e}")
        return
    
    # Step 2: Create Application Package
    print("="*70)
    print("📦 CREATING APPLICATION PACKAGE")
    print("="*70 + "\n")
    
    candidate_name = "Ansh Khurana"  # From resume
    recipient_email = "hr@company.com"
    
    print(f"Candidate: {candidate_name}")
    print(f"Recipient: {recipient_email}\n")
    
    print("Generating application documents...")
    print("   1. Cover letter (LLM-generated, personalized)")
    print("   2. Optimized resume (ATS-friendly)")
    print("   3. Application email draft\n")
    
    print("This may take 30-60 seconds...\n")
    
    try:
        package = create_application_package(
            job=job,
            candidate_name=candidate_name,
            recipient_email=recipient_email
        )
        
        if package.get('status') == 'error':
            print(f"❌ Failed to create package: {package.get('error')}")
            return
        
        print(f"✅ Application package created!")
        print(f"   Status: {package['status']}")
        print(f"   Created at: {package['created_at']}\n")
        
        # Save package to file
        package_file = f"application_package_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(package_file, 'w') as f:
            json.dump(package, f, indent=2)
        
        print(f"💾 Package saved to: {package_file}\n")
        
    except Exception as e:
        print(f"❌ Error creating package: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # Step 3: Human Review and Approval
    print("="*70)
    print("👤 HUMAN-IN-THE-LOOP REVIEW")
    print("="*70 + "\n")
    
    try:
        approved_package = review_and_approve(package)
        
        if approved_package.get('status') == 'approved':
            print(f"✅ Application approved at: {approved_package['approved_at']}\n")
        else:
            print(f"❌ Application not approved\n")
            return
            
    except Exception as e:
        print(f"❌ Error during review: {e}")
        return
    
    # Step 4: Send Application
    print("="*70)
    print("📤 SENDING APPLICATION")
    print("="*70 + "\n")
    
    print("Note: This is a simulation. In production:")
    print("   - Would use SMTP to send actual email")
    print("   - Would attach PDF files")
    print("   - Would track delivery status\n")
    
    try:
        result = send_application(approved_package)
        
        if result.get('status') == 'sent':
            print(f"✅ Application sent successfully!")
            print(f"   Job: {result['job']}")
            print(f"   Company: {result['company']}")
            print(f"   Sent at: {result['sent_at']}")
            print(f"   📝 Recorded in personal RAG for tracking\n")
        else:
            print(f"❌ Failed to send: {result.get('message')}\n")
            
    except Exception as e:
        print(f"❌ Error sending application: {e}")
        return
    
    # Step 5: View Application History
    print("="*70)
    print("📊 APPLICATION HISTORY")  
    print("="*70 + "\n")
    
    try:
        history = get_application_history()
        
        print(f"Total applications sent: {len(history)}")
        
        if history:
            print("\nRecent applications:")
            for i, app in enumerate(history[:5], 1):
                record = app['record']
                timestamp = app.get('timestamp', 'Unknown')
                
                # Extract job title and company
                lines = record.split('\n')
                title_line = lines[0] if lines else "Unknown"
                
                print(f"\n{i}. {title_line}")
                if timestamp:
                    print(f"   Timestamp: {timestamp}")
        print()
        
    except Exception as e:
        print(f"❌ Error getting history: {e}")
    
    # Final Summary
    print("="*70)
    print("✅ PHASE 5 TEST COMPLETE")
    print("="*70)
    print("\n💡 What was demonstrated:")
    print("   ✅ Cover letter generation (personalized via RAG)")
    print("   ✅ Resume optimization (ATS-friendly)")
    print("   ✅ Email drafting")
    print("   ✅ Human review workflow")
    print("   ✅ Application sending (simulated)")
    print("   ✅ Application tracking in RAG")
    
    print("\n📝 Next steps in production:")
    print("   1. Configure SMTP for actual email sending")
    print("   2. Export resume/cover letter to PDF")
    print("   3. Add email templates")
    print("   4. Implement approval UI (Gradio in Phase 8)")
    print("   5. Track application responses\n")


if __name__ == "__main__":
    if "--help" in sys.argv or "-h" in sys.argv:
        print("\nUsage: python test_phase5.py")
        print("\nPrerequisites:")
        print("  - Phase 1 complete (resume in database)")
        print("  - Phase 2 complete (jobs in database)")
        print("\nFeatures:")
        print("  - Generate cover letter (RAG-powered)")
        print("  - Optimize resume for specific job (ATS-friendly)")
        print("  - Draft application email")
        print("  - Human-in-the-loop review")
        print("  - Send application (simulated)")
        print("  - Track application history\n")
        sys.exit(0)
    
    test_application_agent()
