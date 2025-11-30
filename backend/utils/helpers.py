"""Helper utilities for testing and development."""
from typing import List, Dict, Any, Optional
import logging

from backend.database.chroma.client import chroma_client

logger = logging.getLogger(__name__)


def get_personal_context(query: str, n_results: int = 5) -> List[str]:
    """Convenient helper to query personal RAG data."""
    results = chroma_client.query_personal(query, n_results=n_results)
    
    if results['documents'] and results['documents'][0]:
        documents = results['documents'][0]
        
        if results.get('distances') and results['distances'][0]:
            for idx, (doc, dist) in enumerate(zip(documents, results['distances'][0])):
                relevance = (1 - dist) * 100
                logger.info(f"Result {idx+1}: {relevance:.1f}% relevant")
        
        return documents
    else:
        logger.warning(f"No results found for query: {query}")
        return []


def get_personal_context_with_metadata(
    query: str, 
    n_results: int = 5,
    metadata_filter: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """Query personal data with full metadata."""
    return chroma_client.query_personal(
        query_text=query,
        n_results=n_results,
        where=metadata_filter
    )


def add_note(note: str, category: str = "general") -> None:
    """Quick way to add a note/learning to personal collection."""
    from backend.database.chroma.resume_store import add_learning_to_personal
    add_learning_to_personal(note, category=category)
    logger.info(f"✅ Note added to personal collection: {category}")


def search_jobs(query: str, n_results: int = 10, location_filter: str = None) -> List[Dict[str, Any]]:
    """Search jobs collection."""
    from backend.database.chroma.job_store import query_jobs
    return query_jobs(query, n_results=n_results, location_filter=location_filter)


def get_stats() -> Dict[str, int]:
    """Get collection statistics."""
    personal_stats = chroma_client.get_personal_stats()
    jobs_stats = chroma_client.get_jobs_stats()
    
    return {
        **personal_stats,
        **jobs_stats
    }


def quick_match(query: str = "software developer", min_score: int = 70) -> List[Dict[str, Any]]:
    """Quick job matching."""
    from backend.agents.matcher import match_jobs
    return match_jobs(query, n_jobs=5, min_score=min_score)


def test_rag_ingestion():
    """Quick test to verify RAG is working."""
    print("\n" + "="*60)
    print("🔍 Testing RAG Ingestion")
    print("="*60 + "\n")
    
    stats = get_stats()
    print(f"📊 Personal documents: {stats['personal_documents']}")
    print(f"💼 Jobs in database: {stats['total_jobs']}\n")
    
    if stats['personal_documents'] == 0:
        print("⚠️  No personal data ingested yet.")
        print("Run: python test_phase1.py path/to/resume.pdf\n")
        return
    
    test_queries = [
        "my DSA skills",
        "Python experience",
        "latest projects"
    ]
    
    for query in test_queries:
        print(f"Query: '{query}'")
        chunks = get_personal_context(query, n_results=2)
        
        if chunks:
            print(f"✅ Found {len(chunks)} results")
            print(f"   Preview: {chunks[0][:100]}...\n")
        else:
            print(f"❌ No results\n")
    
    print("="*60 + "\n")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    test_rag_ingestion()
