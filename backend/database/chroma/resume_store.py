"""Store resume and personal data in Chroma 'personal' collection."""
import asyncio
from typing import Dict, Any, List
from datetime import datetime
import uuid
import json
import logging

from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEndpoint
from langchain_core.prompts import ChatPromptTemplate

from backend.database.chroma.async_client import async_chroma_client
from backend.utils.parsers import parse_resume
from backend.config.settings import settings

logger = logging.getLogger(__name__)


# LLM Prompt for Resume Analysis
RESUME_ANALYSIS_PROMPT = """You are an expert resume analyzer. Extract structured information from the resume text below.

Resume Text:
{resume_text}

IMPORTANT: Return ONLY a valid JSON object with NO additional text, explanations, or markdown formatting.

Extract these fields:
- skills: Array of technical and soft skills (strings)
- experience: Array of work experiences with company, role, duration, achievements
- education: Array of degrees with institution, degree, year  
- projects: Array of projects with description
- certifications: Array of certificates and credentials
- summary: Brief professional summary (2-3 sentences as a string)

Example format (return similar JSON):
{{
  "skills": ["Python", "Machine Learning", "TensorFlow"],
  "experience": [{{"company": "Google", "role": "SDE", "duration": "2020-2022", "achievements": ["Built search feature"]}}],
  "education": [{{"institution": "Stanford", "degree": "MS CS", "year": "2024"}}],
  "projects": [{{"name": "Project X", "description": "Built ML model"}}],
  "certifications": ["AWS Certified"],
  "summary": "Experienced software engineer..."
}}

Return only the JSON object, nothing else:"""


def get_llm():
    """
    Get FREE LLM instance with fallback.
    Priority: Groq > Hugging Face
    """
    # Try Groq first (RECOMMENDED - very fast)
    if settings.groq_api_key:
        logger.info("🚀 Using Groq (Llama-3.3-70B) - FREE & Fast")
        return ChatGroq(
            api_key=settings.groq_api_key,
            model="llama-3.3-70b-versatile",
            temperature=0
        )
    
    # Fallback to Hugging Face
    elif settings.huggingface_api_key:
        logger.info("🤗 Using Hugging Face (Mistral-7B) - FREE")
        return HuggingFaceEndpoint(
            huggingfacehub_api_token=settings.huggingface_api_key,
            repo_id="mistralai/Mistral-7B-Instruct-v0.2",
            temperature=0
        )
    
    else:
        raise ValueError(
            "❌ No FREE LLM API key configured!\n"
            "Add ONE of these to your .env file:\n"
            "  - GROQ_API_KEY (Recommended)\n"
            "  - HUGGINGFACE_API_KEY"
        )


def analyze_resume_with_llm(resume_text: str) -> Dict[str, Any]:
    """Analyze resume using LLM and extract structured data."""
    llm = get_llm()
    prompt = ChatPromptTemplate.from_template(RESUME_ANALYSIS_PROMPT)
    chain = prompt | llm
    
    try:
        logger.info("🤖 Analyzing resume with LLM...")
        response = chain.invoke({"resume_text": resume_text})
        
        content = response.content
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        resume_data = json.loads(content)
        logger.info("✅ Successfully parsed resume data")
        return resume_data
        
    except Exception as e:
        logger.error(f"❌ LLM Analysis failed (using raw text): {e}")
        return {
            "skills": [],
            "experience": [],
            "education": [],
            "projects": [],
            "certifications": [],
            "summary": resume_text[:500] if resume_text else "No summary available"
        }


async def store_resume(file_path: str, user_id: str = "default_user") -> Dict[str, Any]:
    """
    Parse resume and store in Chroma 'personal' collection (async).
    """
    # Step 1: Parse resume text (I/O bound - run in thread)
    logger.info(f"📄 [Async] Parsing resume: {file_path}")
    resume_text = await asyncio.to_thread(parse_resume, file_path)
    
    # Step 2: Analyze with LLM (I/O bound - run in thread)
    logger.info("🤖 [Async] Analyzing resume with LLM...")
    resume_data = await asyncio.to_thread(analyze_resume_with_llm, resume_text)
    
    # Step 3: Create chunks for Chroma storage
    documents = []
    metadatas = []
    ids = []
    
    timestamp = datetime.now().isoformat()
    
    # Store full resume
    documents.append(resume_text)
    metadatas.append({
        "type": "resume_full",
        "user_id": user_id,
        "source": file_path,
        "timestamp": timestamp
    })
    ids.append(f"{user_id}_resume_full_{uuid.uuid4().hex[:8]}")
    
    # Store summary
    if resume_data.get("summary"):
        documents.append(resume_data["summary"])
        metadatas.append({
            "type": "summary",
            "user_id": user_id,
            "timestamp": timestamp
        })
        ids.append(f"{user_id}_summary_{uuid.uuid4().hex[:8]}")
    
    # Store skills
    if resume_data.get("skills"):
        skills_text = "Skills: " + ", ".join(resume_data["skills"])
        documents.append(skills_text)
        metadatas.append({
            "type": "skills",
            "user_id": user_id,
            "timestamp": timestamp
        })
        ids.append(f"{user_id}_skills_{uuid.uuid4().hex[:8]}")
    
    # Store each experience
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
    
    # Store each project
    for idx, proj in enumerate(resume_data.get("projects", [])):
        proj_text = f"Project: {proj.get('name', '')} - {proj.get('description', '')}"
        documents.append(proj_text)
        metadatas.append({
            "type": "project",
            "user_id": user_id,
            "timestamp": timestamp
        })
        ids.append(f"{user_id}_project_{idx}_{uuid.uuid4().hex[:8]}")
    
    # Step 4: Add to Chroma (async)
    await async_chroma_client.add_to_personal(
        documents=documents,
        metadatas=metadatas,
        ids=ids
    )
    
    logger.info(f"✨ [Async] Stored {len(documents)} chunks in 'personal' collection")
    
    # Get stats (async)
    stats = await async_chroma_client.get_personal_stats()
    
    return {
        "status": "success",
        "chunks_stored": len(documents),
        "resume_data": resume_data,
        "stats": stats
    }


async def add_learning(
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


def add_learning_to_personal(
    learning_text: str, 
    category: str = "interview_feedback", 
    user_id: str = "default_user"
) -> None:
    """Add a learning/note to personal collection (sync wrapper)."""
    asyncio.run(add_learning(learning_text, category, user_id))


def store_resume_in_chroma(file_path: str, user_id: str = "default_user") -> Dict[str, Any]:
    """Sync wrapper for store_resume (for backward compatibility)."""
    return asyncio.run(store_resume(file_path, user_id))
