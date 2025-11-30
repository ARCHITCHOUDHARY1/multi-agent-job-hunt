"""
Phase 1: Personal RAG Setup - Test Script

This script demonstrates:
1. Parsing a resume (PDF/DOCX)
2. Analyzing it with LLM
3. Storing in Chroma 'personal' collection
4. Querying the personal data

Usage:
    python test_phase1.py path/to/your/resume.pdf
"""
import sys
import logging
from pathlib import Path

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

from src.database.resume_store import store_resume_in_chroma, add_learning_to_personal
from src.database.chroma_client import chroma_client


def test_resume_ingestion(resume_path: str):
    """Test resume parsing and storage."""
    print("\n" + "="*60)
    print("📋 PHASE 1: PERSONAL RAG SETUP - TEST")
    print("="*60 + "\n")
    
    # Step 1: Store resume
    print(f"📄 Processing resume: {resume_path}\n")
    result = store_resume_in_chroma(resume_path)
    
    print(f"\n✅ Status: {result['status']}")
    print(f"📊 Chunks stored: {result['chunks_stored']}")
    print(f"📈 Total personal docs: {result['stats']['personal_documents']}\n")
    
    # Step 2: Display extracted data
    resume_data = result['resume_data']
    print("📝 Extracted Resume Data:")
    print("-" * 60)
    
    if resume_data.get('summary'):
        print(f"\n💡 Summary:\n{resume_data['summary']}\n")
    
    if resume_data.get('skills'):
        print(f"🛠️  Skills ({len(resume_data['skills'])}):")
        for skill in resume_data['skills'][:10]:  # Show first 10
            print(f"   • {skill}")
        if len(resume_data['skills']) > 10:
            print(f"   ... and {len(resume_data['skills']) - 10} more")
        print()
    
    if resume_data.get('experience'):
        print(f"💼 Experience ({len(resume_data['experience'])} roles):")
        for exp in resume_data['experience'][:3]:  # Show first 3
            print(f"   • {exp.get('role', 'N/A')} at {exp.get('company', 'N/A')}")
        if len(resume_data['experience']) > 3:
            print(f"   ... and {len(resume_data['experience']) - 3} more")
        print()
    
    # Step 3: Test querying personal data
    print("\n" + "="*60)
    print("🔍 TESTING RAG QUERIES")
    print("="*60 + "\n")
    
    test_queries = [
        "What are my technical skills?",
        "What is my work experience?",
        "Tell me about my projects"
    ]
    
    for query in test_queries:
        print(f"Query: '{query}'")
        results = chroma_client.query_personal(query, n_results=3)
        
        if results['documents'] and results['documents'][0]:
            print(f"📄 Top result:")
            doc = results['documents'][0][0]
            print(f"   {doc[:200]}..." if len(doc) > 200 else f"   {doc}")
            print(f"   📊 Relevance: {1 - results['distances'][0][0]:.2%}\n")
        else:
            print("   ⚠️  No results found\n")
    
    # Step 4: Add a sample learning
    print("="*60)
    print("📚 ADDING SAMPLE LEARNING")
    print("="*60 + "\n")
    
    learning = "Learned about system design in interview - focus on scalability and trade-offs"
    add_learning_to_personal(learning, category="interview_feedback")
    print(f"✅ Added: {learning}\n")
    
    # Query the learning
    results = chroma_client.query_personal("interview learnings", n_results=1)
    if results['documents'] and results['documents'][0]:
        print(f"🔍 Retrieved learning: {results['documents'][0][0]}\n")
    
    # Final stats
    stats = chroma_client.get_personal_stats()
    print("="*60)
    print(f"📊 FINAL STATS: {stats['personal_documents']} documents in 'personal' collection")
    print("="*60 + "\n")
    
    print("✨ Phase 1 test completed successfully!\n")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_phase1.py <path_to_resume.pdf>")
        print("\nExample:")
        print("  python test_phase1.py data/my_resume.pdf")
        sys.exit(1)
    
    resume_path = sys.argv[1]
    
    if not Path(resume_path).exists():
        print(f"❌ Error: File not found: {resume_path}")
        sys.exit(1)
    
    test_resume_ingestion(resume_path)
