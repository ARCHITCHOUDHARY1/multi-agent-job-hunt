"""
Phase 7: Bonus Agents - Test Script

This script demonstrates:
1. ATS Resume Optimization
2. Mock Interview Question Generation
3. Mock Interview Answer Evaluation  
4. Salary Negotiation Guidance

Usage:
    python test_phase7.py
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

from src.agents.bonus_agents import (
    optimize_resume_for_ats,
    generate_mock_interview_questions,
    evaluate_mock_answer,
    get_salary_negotiation_guide,
    conduct_mock_interview_session
)
from src.utils.helpers import get_stats

SAMPLE_RESUME = """
John Doe
Software Engineer

Experience:
- Software Engineer at TechCorp (2020-2023)
- Worked on web applications using Python and React
- Improved system performance

Education:
- B.Tech in Computer Science (2016-2020)

Skills: Python, JavaScript, React, SQL
"""

SAMPLE_JD = """
Senior Software Engineer - TechCorp Inc.

Requirements:
- 3+ years of Python development experience
- Strong expertise in distributed systems and microservices architecture
- Experience with Docker, Kubernetes, and cloud platforms (AWS/GCP)
- Proficiency in system design and scalability
- Built high-performance applications serving millions of users
- Strong problem-solving and algorithmic skills

Responsibilities:
- Design and implement scalable backend systems
- Lead technical initiatives and mentor junior engineers
- Collaborate with cross-functional teams
- Optimize application performance and reduce latency by 50%
"""

def test_bonus_agents():
    """Test all bonus agents."""
    print("\n" + "="*70)
    print("🎁 PHASE 7: BONUS AGENTS - TEST")
    print("="*70 + "\n")
    
    # Check prerequisites
    stats = get_stats()
    print(f"📊 Database Stats:")
    print(f"   Personal documents: {stats['personal_documents']}")
    print(f"   Jobs in database: {stats['total_jobs']}\n")
    
    # ========================================
    # Part 1: Resume Optimization
    # ========================================
    print("="*70)
    print("📝 PART 1: ATS RESUME OPTIMIZATION")
    print("="*70 + "\n")
    
    print("Original Resume (sample):")
    print("-" * 70)
    print(SAMPLE_RESUME[:200] + "...")
    print("-" * 70 + "\n")
    
    print("Target Job Description:")
    print("-" * 70)
    print(SAMPLE_JD[:200] + "...")
    print("-" * 70 + "\n")
    
    print("Optimizing resume for ATS...")
    print("(This may take 15-30 seconds)\n")
    
    try:
        optimized = optimize_resume_for_ats(SAMPLE_RESUME, SAMPLE_JD)
        
        print("✅ Resume Optimized!")
        print("\nOptimized Resume (first 500 chars):")
        print("=" * 70)
        print(optimized[:500] + "...")
        print("=" * 70 + "\n")
        
        print(f"Original length: {len(SAMPLE_RESUME)} chars")
        print(f"Optimized length: {len(optimized)} chars")
        print(f"Stored in RAG for future use\n")
        
        # Save to file
        with open("optimized_resume.md", 'w') as f:
            f.write(optimized)
        print("💾 Full resume saved to: optimized_resume.md\n")
        
    except Exception as e:
        print(f"❌ Error: {e}\n")
        import traceback
        traceback.print_exc()
    
    # ========================================
    # Part 2: Mock Interview
    # ========================================
    print("="*70)
    print("🎯 PART 2: MOCK INTERVIEW QUESTIONS")
    print("="*70 + "\n")
    
    print("Generating mock interview questions...")
    print("Position: Software Engineer")
    print("Type: Technical")
    print("Count: 5 questions\n")
    
    try:
        questions = generate_mock_interview_questions(
            position="Software Engineer",
            interview_type="technical",
            num_questions=5
        )
        
        print(f"✅ Generated {len(questions)} questions!\n")
        
        for i, q in enumerate(questions, 1):
            print(f"Question {i}:")
            print(f"   Q: {q['question']}")
            print(f"   Type: {q.get('type', 'N/A')}")
            print(f"   Difficulty: {q.get('difficulty', 'N/A')}")
            if q.get('hints'):
                print(f"   Hints: {', '.join(q['hints'][:2])}")
            print()
        
        # Test answer evaluation
        if questions:
            print("="*70)
            print("📊 PART 3: ANSWER EVALUATION")
            print("="*70 + "\n")
            
            test_question = questions[0]['question']
            test_answer = """
            I would approach this problem by first understanding the requirements.
            Then I would think about the data structures needed. I might use a hash map
            for O(1) lookup time. The algorithm would iterate through the data once,
            making it O(n) time complexity. I've implemented similar solutions before
            in my previous projects.
            """
            
            print(f"Question: {test_question}\n")
            print(f"Sample Answer: {test_answer[:150]}...\n")
            print("Evaluating answer...\n")
            
            feedback = evaluate_mock_answer(
                question=test_question,
                answer=test_answer,
                expected_topics=questions[0].get('expected_topics', [])
            )
            
            print(f"✅ Evaluation Complete!\n")
            print(f"Score: {feedback.get('score', 'N/A')}/100")
            
            if feedback.get('strengths'):
                print(f"\nStrengths:")
                for s in feedback['strengths'][:3]:
                    print(f"   ✓ {s}")
            
            if feedback.get('improvements'):
                print(f"\nAreas to Improve:")
                for i in feedback['improvements'][:3]:
                    print(f"   → {i}")
            
            if feedback.get('detailed_feedback'):
                print(f"\nDetailed Feedback:")
                print(f"   {feedback['detailed_feedback'][:200]}...")
            print()
        
    except Exception as e:
        print(f"❌ Error: {e}\n")
        import traceback
        traceback.print_exc()
    
    # ========================================
    # Part 4: Salary Negotiation
    # ========================================
    print("="*70)
    print("💰 PART 4: SALARY NEGOTIATION GUIDE")
    print("="*70 + "\n")
    
    print("Generating salary negotiation guidance...")
    print("Position: Software Engineer")
    print("Company: TechCorp")
    print("Experience: 3 years")
    print("Location: India\n")
    
    try:
        guide = get_salary_negotiation_guide(
            position="Software Engineer",
            company="TechCorp",
            years_experience=3,
            location="India"
        )
        
        print("✅ Salary Guide Generated!\n")
        
        # Salary Range
        if guide.get('salary_range'):
            salary = guide['salary_range']
            print("💵 Recommended Salary Range:")
            print(f"   Minimum: ₹{salary.get('minimum', 0):,}")
            print(f"   Target:  ₹{salary.get('target', 0):,}")
            print(f"   Maximum: ₹{salary.get('maximum', 0):,}")
            print(f"   ({salary.get('minimum', 0)/100000:.1f}-{salary.get('maximum', 0)/100000:.1f} LPA)\n")
        
        # Market Data
        if guide.get('market_data'):
            market = guide['market_data']
            print("📊 Market Data:")
            print(f"   Industry Average: {market.get('industry_average', 'N/A')}")
            print(f"   50th Percentile: ₹{market.get('percentile_50', 0):,}")
            print(f"   75th Percentile: ₹{market.get('percentile_75', 0):,}\n")
        
        # Negotiation Script
        if guide.get('negotiation_script'):
            print("💬 Opening Script:")
            print(f"   \"{guide['negotiation_script'][:150]}...\"\n")
        
        # Talking Points
        if guide.get('talking_points'):
            print("🎯 Your Talking Points:")
            for i, point in enumerate(guide['talking_points'][:3], 1):
                print(f"   {i}. {point}")
            print()
        
        # Tactics
        if guide.get('tactics'):
            print("📋 Negotiation Tactics:")
            for i, tactic in enumerate(guide['tactics'][:3], 1):
                print(f"   {i}. {tactic}")
            print()
        
        # Sample Responses
        if guide.get('sample_responses'):
            responses = guide['sample_responses']
            print("💡 Sample Responses:")
            if responses.get('low_offer'):
                print(f"   Low Offer: \"{responses['low_offer'][:80]}...\"")
            if responses.get('counter_offer'):
                print(f"   Counter: \"{responses['counter_offer'][:80]}...\"")
            print()
        
        # Save guide
        guide_file = f"salary_guide_{datetime.now().strftime('%Y%m%d')}.json"
        with open(guide_file, 'w') as f:
            json.dump(guide, f, indent=2)
        print(f"💾 Full guide saved to: {guide_file}\n")
        
    except Exception as e:
        print(f"❌ Error: {e}\n")
        import traceback
        traceback.print_exc()
    
    # ========================================
    # Part 5: Mock Interview Session
    # ========================================
    print("="*70)
    print("🎤 PART 5: MOCK INTERVIEW SESSION")
    print("="*70 + "\n")
    
    print("Creating complete mock interview session...\n")
    
    try:
        session = conduct_mock_interview_session(
            position="Senior Software Engineer",
            num_questions=3,
            interview_type="technical"
        )
        
        print(f"✅ Mock Interview Session Created!")
        print(f"   Position: {session['position']}")
        print(f"   Type: {session['interview_type']}")
        print(f"   Questions: {session['total_questions']}")
        print(f"   Status: {session['status']}\n")
        
        print("Ready for practice! Questions available in session object.\n")
        
    except Exception as e:
        print(f"❌ Error: {e}\n")
    
    # Final Summary
    print("="*70)
    print("✅ PHASE 7 TEST COMPLETE")
    print("="*70)
    print("\n💡 What was demonstrated:")
    print("   ✅ ATS Resume Optimization")
    print("   ✅ Mock Interview Question Generation")
    print("   ✅ Answer Evaluation with Feedback")
    print("   ✅ Salary Negotiation Guidance")
    print("   ✅ Complete Mock Interview Session")
    
    print("\n📝 Next steps:")
    print("   1. Use optimized resume for applications")
    print("   2. Practice with mock interview questions")
    print("   3. Use salary guide for negotiations")
    print("   4. Add Gradio UI for interactive mock interviews")
    print("   5. Add voice support for realistic practice\n")


if __name__ == "__main__":
    if "--help" in sys.argv or "-h" in sys.argv:
        print("\nUsage: python test_phase7.py")
        print("\nFeatures:")
        print("  - ATS Resume Optimization")
        print("  - Mock Interview Questions")
        print("  - Answer Evaluation")
        print("  - Salary Negotiation Guide\n")
        sys.exit(0)
    
    test_bonus_agents()
