"""
Phase 4: Self-Improvement Agent - Test Script

This script demonstrates:
1. Generating personalized learning roadmaps from skill gaps
2. Logging daily progress
3. Tracking learning statistics
4. Getting next steps recommendations

Usage:
    python test_phase4.py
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

from src.agents.improvement_agent import (
    generate_learning_roadmap,
    log_daily_progress,
    get_learning_stats,
    get_next_steps
)
from src.utils.helpers import get_stats

def test_improvement_agent():
    """Test self-improvement agent features."""
    print("\n" + "="*70)
    print("📚 PHASE 4: SELF-IMPROVEMENT AGENT - TEST")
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
    
    # Step 1: Generate Learning Roadmap
    print("="*70)
    print("🗺️  GENERATING PERSONALIZED LEARNING ROADMAP")
    print("="*70 + "\n")
    
    target_skills = ["Data Structures & Algorithms", "System Design"]
    if len(sys.argv) > 1:
        target_skills = sys.argv[1].split(",")
    
    print(f"Target Skills: {', '.join(target_skills)}")
    print(f"Experience Level: Fresher")
    print(f"Target Role: SDE")
    print(f"Duration: 30 days\n")
    
    print("Generating roadmap... (this may take 20-30 seconds)\n")
    
    try:
        roadmap = generate_learning_roadmap(
            target_skills=target_skills,
            experience_level="Fresher",
            target_role="SDE",
            duration_days=30
        )
        
        print(f"✅ Generated Roadmap: {roadmap.get('roadmap_title', 'Learning Plan')}")
        print(f"   Total Days: {roadmap.get('total_days', 30)}")
        print(f"   Daily Hours: {roadmap.get('daily_hours', 2)}")
        print(f"   Difficulty: {roadmap.get('difficulty', 'Intermediate')}\n")
        
        # Show first week
        if 'days' in roadmap and roadmap['days']:
            print("="*70)
            print("📅 WEEK  1 PREVIEW")
            print("="*70 + "\n")
            
            for day_plan in roadmap['days'][:7]:
                day_num = day_plan.get('day', 0)
                topic = day_plan.get('topic', 'Unknown')
                focus = day_plan.get('focus', '')
                time = day_plan.get('time_estimate', '2 hours')
                
                print(f"Day {day_num}: {topic}")
                print(f"   Focus: {focus}")
                print(f"   Time: {time}")
                
                if day_plan.get('practice'):
                    practice_items = day_plan['practice']
                    if isinstance(practice_items, list):
                        print(f"   Practice: {', '.join(practice_items[:2])}")
                    else:
                        print(f"   Practice: {practice_items}")
                
                if day_plan.get('checkpoint'):
                    print(f"   ✓ Checkpoint: {day_plan['checkpoint']}")
                print()
            
            print(f"... (showing 7 of {roadmap.get('total_days', 30)} days)\n")
        
        # Show milestones
        if roadmap.get('milestones'):
            print("="*70)
            print("🎯 MILESTONES")
            print("="*70 + "\n")
            
            for milestone in roadmap['milestones']:
                week = milestone.get('week', 0)
                goal = milestone.get('goal', '')
                assessment = milestone.get('assessment', '')
                print(f"Week {week}: {goal}")
                print(f"   Assessment: {assessment}\n")
        
        # Show resources
        if roadmap.get('resources_summary'):
            resources = roadmap['resources_summary']
            print("="*70)
            print("📚 RESOURCES")
            print("="*70 + "\n")
            
            if resources.get('primary'):
                print(f"Primary: {', '.join(resources['primary'])}")
            if resources.get('practice'):
                print(f"Practice: {', '.join(resources['practice'])}")
            if resources.get('system_design'):
                print(f"System Design: {', '.join(resources['system_design'])}")
            print()
        
        # Save to file
        roadmap_file = f"learning_roadmap_{datetime.now().strftime('%Y%m%d')}.json"
        with open(roadmap_file, 'w') as f:
            json.dump(roadmap, f, indent=2)
        
        print(f"💾 Full roadmap saved to: {roadmap_file}")
        print(f"   View with: python -m json.tool {roadmap_file}\n")
        
    except Exception as e:
        print(f"❌ Failed to generate roadmap: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # Step 2: Log Sample Progress
    print("="*70)
    print("📝 LOGGING SAMPLE DAILY PROGRESS")
    print("="*70 + "\n")
    
    try:
        progress = log_daily_progress(
            day_number=1,
            topic="Arrays & Hashing Basics",
            completed=True,
            notes="Solved Two Sum and Contains Duplicate. Understanding hash maps better now.",
            problems_solved=["LeetCode #1 Two Sum", "LeetCode #217 Contains Duplicate"],
            time_spent=120  # 2 hours
        )
        
        print(f"✅ Logged progress for Day {progress['day']}")
        print(f"   Topic: {progress['topic']}")
        print(f"   Status: {'Completed ✅' if progress['completed'] else 'In Progress ⏳'}")
        print(f"   Time Spent: {progress['time_spent_minutes']} minutes")
        print(f"   Problems Solved: {len(progress['problems_solved'])}")
        if progress['notes']:
            print(f"   Notes: {progress['notes'][:100]}...")
        print()
        
    except Exception as e:
        print(f"❌ Failed to log progress: {e}")
    
    # Step 3: Get Learning Stats
    print("="*70)
    print("📊 LEARNING STATISTICS")
    print("="*70 + "\n")
    
    try:
        stats = get_learning_stats()
        
        print(f"Total Days Completed: {stats['total_days_completed']}")
        print(f"Total Time Invested: {stats['total_time_spent_hours']} hours")
        print(f"Active Roadmaps: {stats['active_roadmaps']}")
        
        if stats['recent_progress']:
            print(f"\nRecent Progress:")
            for i, progress_note in enumerate(stats['recent_progress'][:3], 1):
                preview = progress_note[:80] + "..." if len(progress_note) > 80 else progress_note
                print(f"   {i}. {preview}")
        print()
        
    except Exception as e:
        print(f"❌ Failed to get stats: {e}")
    
    # Step 4: Get Next Steps
    print("="*70)
    print("🎯 NEXT STEPS RECOMMENDATION")
    print("="*70 + "\n")
    
    try:
        next_steps = get_next_steps()
        
        if next_steps.get('current_day'):
            print(f"Current Day: {next_steps['current_day']}")
            print(f"Days Completed: {next_steps['days_completed']}")
            print(f"Time Invested: {next_steps['total_time_invested']}")
            print(f"\nNext Action: {next_steps['next_action']}")
            print(f"💪 {next_steps['motivation']}")
        else:
            print(f"💡 {next_steps['message']}")
            if next_steps.get('suggestions'):
                print("\nSuggestions:")
                for suggestion in next_steps['suggestions']:
                    print(f"   • {suggestion}")
        print()
        
    except Exception as e:
        print(f"❌ Failed to get next steps: {e}")
    
    # Final Summary
    print("="*70)
    print("✅ PHASE 4 TEST COMPLETE")
    print("="*70)
    print("\n💡 Next Steps:")
    print("   1. Follow the 30-day roadmap")
    print("   2. Log daily progress with log_daily_progress()")
    print("   3. Track stats with get_learning_stats()")
    print("   4. Update resume after completing milestones")
    print("   5. Re-run Phase 3 matching to see improved scores!\n")


if __name__ == "__main__":
    if "--help" in sys.argv or "-h" in sys.argv:
        print("\nUsage: python test_phase4.py [skills]")
        print("\nExamples:")
        print("  python test_phase4.py")
        print("  python test_phase4.py \"DSA,System Design\"")
        print("  python test_phase4.py \"Machine Learning,Deep Learning\"")
        print("\nDefault: Data Structures & Algorithms, System Design\n")
        sys.exit(0)
    
    test_improvement_agent()
