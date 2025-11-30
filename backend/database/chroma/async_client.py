"""Async wrapper for Chroma vector database client."""
import asyncio
from typing import List, Dict, Any, Optional
import logging

from backend.database.chroma.client import chroma_client

logger = logging.getLogger(__name__)


class AsyncChromaClient:
    """
    Async wrapper for ChromaDB operations.
    Uses asyncio.to_thread to run blocking operations in thread pool.
    """
    
    def __init__(self):
        """Initialize with existing sync client."""
        self.sync_client = chroma_client
    
    async def add_to_personal(
        self, 
        documents: List[str], 
        metadatas: List[Dict[str, Any]], 
        ids: List[str]
    ) -> None:
        """
        Add documents to 'personal' collection (async).
        
        Args:
            documents: List of text chunks
            metadatas: List of metadata dicts
            ids: Unique IDs for each document
        """
        await asyncio.to_thread(
            self.sync_client.add_to_personal,
            documents,
            metadatas,
            ids
        )
        logger.info(f"📝 [Async] Added {len(documents)} documents to 'personal' collection")
    
    async def add_to_jobs(
        self, 
        documents: List[str], 
        metadatas: List[Dict[str, Any]], 
        ids: List[str]
    ) -> None:
        """
        Add job descriptions to 'jobs' collection (async).
        
        Args:
            documents: List of job description texts
            metadatas: List of metadata
            ids: Unique job IDs
        """
        await asyncio.to_thread(
            self.sync_client.add_to_jobs,
            documents,
            metadatas,
            ids
        )
        logger.info(f"💼 [Async] Added {len(documents)} jobs to 'jobs' collection")
    
    async def query_personal(
        self, 
        query_text: str, 
        n_results: int = 5,
        where: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Query 'personal' collection for relevant context (async).
        
        Args:
            query_text: Search query
            n_results: Number of results to return
            where: Optional metadata filter
            
        Returns:
            Dict with 'documents', 'metadatas', 'distances', 'ids'
        """
        results = await asyncio.to_thread(
            self.sync_client.query_personal,
            query_text,
            n_results,
            where
        )
        logger.info(f"🔍 [Async] Queried 'personal': {n_results} results")
        return results
    
    async def query_jobs(
        self, 
        query_text: str, 
        n_results: int = 10,
        where: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Query 'jobs' collection for matching positions (async).
        
        Args:
            query_text: Search query
            n_results: Number of job results
            where: Optional metadata filter
            
        Returns:
            Dict with 'documents', 'metadatas', 'distances', 'ids'
        """
        results = await asyncio.to_thread(
            self.sync_client.query_jobs,
            query_text,
            n_results,
            where
        )
        logger.info(f"💼 [Async] Queried 'jobs': {n_results} results")
        return results
    
    async def get_personal_stats(self) -> Dict[str, int]:
        """Get count of documents in personal collection (async)."""
        stats = await asyncio.to_thread(
            self.sync_client.get_personal_stats
        )
        return stats
    
    async def get_jobs_stats(self) -> Dict[str, int]:
        """Get count of jobs in jobs collection (async)."""
        stats = await asyncio.to_thread(
            self.sync_client.get_jobs_stats
        )
        return stats
    
    async def reset_collection(self, collection_name: str) -> None:
        """⚠️ DANGER: Delete and recreate a collection (async)."""
        await asyncio.to_thread(
            self.sync_client.reset_collection,
            collection_name
        )
        logger.warning(f"🗑️  [Async] Reset collection: {collection_name}")


# Global async ChromaDB client instance
async_chroma_client = AsyncChromaClient()
