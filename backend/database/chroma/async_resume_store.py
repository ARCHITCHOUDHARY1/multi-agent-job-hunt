"""Async version of resume store operations."""
import asyncio
from typing import Dict, Any
from datetime import datetime
import uuid
import logging

from backend.database.chroma.async_client import async_chroma_client
from backend.utils.parsers import parse_resume
from backend.database.chroma.resume_store import analyze_resume_with_llm, get_llm

logger = logging.getLogger(__name__)


async def store_resume_in_chroma_async(file_path: str, user_id: str = "default_user") -> Dict[str, Any]:
    """Parse resume and store in Chroma 'personal' collection (async)."""
    logger.info(f"📄 [Async] Parsing resume: {file_path}")
    resume_text = await asyncio.to_thread(parse_resume, file_path)
    
    logger.info("🤖 [Async] Analyzing resume with LLM...")
    resume_data = await asyncio.to_thread(analyze_resume_with_llm, resume_text)
    
    documents = []
    metadatas = []
    ids = []
    
    timestamp = datetime.now().isoformat()
    
    documents.append(resume_text)
    metadatas.append({
        "type": "resume_full",
        "user_id": user_id,
        "source": file_path,
        "timestamp": timestamp
    })
    ids.append(f"{user_id}_resume_full_{uuid.uuid4().hex[:8]}")
    
    if resume_data.get("summary"):
        documents.append(resume_data["summary"])
        metadatas.append({
            "type": "summary",
            "user_id": user_id,
            "timestamp": timestamp
        })
        ids.append(f"{user_id}_summary_{uuid.uuid4().hex[:8]}")
    
    if resume_data.get("skills"):
        skills_text = "Skills: " + ", ".join(resume_data["skills"])
        documents.append(skills_text)
        metadatas.append({
            "type": "skills",
            "user_id": user_id,
            "timestamp": timestamp
        })
        ids.append(f"{user_id}_skills_{uuid.uuid4().hex[:8]}")
    
    for idx, exp in enumerate(resume_data.get("experience", [])):
        exp_text = f"Experience at {exp.get('company', 'Unknown')}: {exp.get('role', '')} - {exp.get('achievements', '')}"
        documents.append(exp_text)
        metadatas.append({
            "type": "experience",
            "user_id": user_id,
            "company": exp.get("company", ""),
            "timestamp": timestamp
        })
        ids.append(f"{user_id}_exp_{idx}_{uuid.uuid4().hex[:8]}")
    
    for idx, proj in enumerate(resume_data.get("projects", [])):
        proj_text = f"Project: {proj.get('name', '')} - {proj.get('description', '')}"
        documents.append(proj_text)
        metadatas.append({
            "type": "project",
            "user_id": user_id,
            "timestamp": timestamp
        })
        ids.append(f"{user_id}_project_{idx}_{uuid.uuid4().hex[:8]}")
    
    await async_chroma_client.add_to_personal(
        documents=documents,
        metadatas=metadatas,
        ids=ids
    )
    
    logger.info(f"✨ [Async] Stored {len(documents)} chunks in 'personal' collection")
    
    stats = await async_chroma_client.get_personal_stats()
    
    return {
        "status": "success",
        "chunks_stored": len(documents),
        "resume_data": resume_data,
        "stats": stats
    }


async def add_learning_to_personal_async(
    learning_text: str, 
    category: str = "interview_feedback", 
    user_id: str = "default_user"
) -> None:
    """Add a learning/note to personal collection (async)."""
    documents = [learning_text]
    metadatas = [{
        "type": "learning",
        "category": category,
        "user_id": user_id,
        "timestamp": datetime.now().isoformat()
    }]
    ids = [f"{user_id}_learning_{uuid.uuid4().hex}"]
    
    await async_chroma_client.add_to_personal(
        documents=documents,
        metadatas=metadatas,
        ids=ids
    )
    logger.info(f"📚 [Async] Added learning to 'personal' collection: {category}")
