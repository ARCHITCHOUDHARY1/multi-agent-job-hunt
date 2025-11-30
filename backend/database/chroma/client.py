"""Chroma vector database client with TWO collections: 'personal' and 'jobs'."""
import chromadb
from chromadb.config import Settings as ChromaSettings
from typing import List, Dict, Any, Optional
from pathlib import Path
import logging

from backend.config import settings

logger = logging.getLogger(__name__)


class ChromaClient:
    """
    Manages Chroma vector database with two collections:
    - 'personal': User's resume, skills, learnings, projects, certificates
    - 'jobs': Scraped job descriptions and requirements
    """
    
    def __init__(self):
        """Initialize ChromaDB client and create collections."""
        self.client = chromadb.PersistentClient(
            path=settings.chroma_persist_directory,
            settings=ChromaSettings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Initialize collections
        self.personal_collection = self._get_or_create_collection("personal")
        self.jobs_collection = self._get_or_create_collection("jobs")
        
        logger.info("✅ Chroma initialized with 'personal' and 'jobs' collections")
    
    def _get_or_create_collection(self, name: str):
        """Get or create a collection."""
        try:
            collection = self.client.get_collection(name=name)
            logger.info(f"📂 Loaded existing collection: {name}")
        except:
            collection = self.client.create_collection(
                name=name,
                metadata={"hnsw:space": "cosine"}
            )
            logger.info(f"✨ Created new collection: {name}")
        return collection
    
    def add_to_personal(
        self, 
        documents: List[str], 
        metadatas: List[Dict[str, Any]], 
        ids: List[str]
    ) -> None:
        """
        Add documents to 'personal' collection.
        
        Args:
            documents: List of text chunks (resume sections, learnings, etc.)
            metadatas: List of metadata dicts (type, source, date, etc.)
            ids: Unique IDs for each document
        """
        self.personal_collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        logger.info(f"📝 Added {len(documents)} documents to 'personal' collection")
    
    def add_to_jobs(
        self, 
        documents: List[str], 
        metadatas: List[Dict[str, Any]], 
        ids: List[str]
    ) -> None:
        """
        Add job descriptions to 'jobs' collection.
        
        Args:
            documents: List of job description texts
            metadatas: List of metadata (title, company, url, posted_date, etc.)
            ids: Unique job IDs
        """
        self.jobs_collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        logger.info(f"💼 Added {len(documents)} jobs to 'jobs' collection")
    
    def query_personal(
        self, 
        query_text: str, 
        n_results: int = 5,
        where: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Query 'personal' collection for relevant context.
        
        Args:
            query_text: Search query
            n_results: Number of results to return
            where: Optional metadata filter
            
        Returns:
            Dict with 'documents', 'metadatas', 'distances', 'ids'
        """
        results = self.personal_collection.query(
            query_texts=[query_text],
            n_results=n_results,
            where=where
        )
        logger.info(f"🔍 Queried 'personal': {n_results} results")
        return results
    
    def query_jobs(
        self, 
        query_text: str, 
        n_results: int = 10,
        where: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Query 'jobs' collection for matching positions.
        
        Args:
            query_text: Search query (skills, preferences, etc.)
            n_results: Number of job results
            where: Optional metadata filter (e.g., location, posted_date)
            
        Returns:
            Dict with 'documents', 'metadatas', 'distances', 'ids'
        """
        results = self.jobs_collection.query(
            query_texts=[query_text],
            n_results=n_results,
            where=where
        )
        logger.info(f"💼 Queried 'jobs': {n_results} results")
        return results
    
    def get_personal_stats(self) -> Dict[str, int]:
        """Get count of documents in personal collection."""
        count = self.personal_collection.count()
        return {
            "personal_documents": count,
            "total_documents": count  # Alias for compatibility
        }
    
    def get_jobs_stats(self) -> Dict[str, int]:
        """Get count of jobs in jobs collection."""
        count = self.jobs_collection.count()
        return {"total_jobs": count}
    
    def reset_collection(self, collection_name: str) -> None:
        """⚠️ DANGER: Delete and recreate a collection."""
        self.client.delete_collection(name=collection_name)
        if collection_name == "personal":
            self.personal_collection = self._get_or_create_collection("personal")
        elif collection_name == "jobs":
            self.jobs_collection = self._get_or_create_collection("jobs")
        logger.warning(f"🗑️  Reset collection: {collection_name}")


# Global ChromaDB client instance
chroma_client = ChromaClient()
