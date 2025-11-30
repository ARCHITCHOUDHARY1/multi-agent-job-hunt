from typing import List, Dict, Any, Optional
import logging
import json

from langchain_core.prompts import ChatPromptTemplate

from backend.database.chroma.client import chroma_client
from backend.database.chroma.job_store import query_jobs
from backend.database.chroma.resume_store import get_llm
from backend.config.settings import settings

logger = logging.getLogger(__name__)


# LLM Prompts for Matching
MATCHING_PROMPT = """You are an expert career counselor analyzing job-resume fit.

**Candidate Profile:**
{personal_context}

**Job Requirements:**
Title: {job_title}
Company: {job_company}
Location: {job_location}
Description: {job_description}

IMPORTANT: Return ONLY a valid JSON object with NO additional text or markdown formatting.

Analyze the match and return this exact JSON structure:
{{
  "match_score": 85,
  "matching_skills": ["Python", "Machine Learning"],
  "missing_skills": ["Docker", "Kubernetes"],
  "experience_match": true,
  "strengths": ["Strong Python skills", "Relevant experience"],
  "concerns": ["Limited DevOps experience"],
  "recommendation": "Strong Match"
}}

Rules:
- match_score: Integer from 0-100
- matching_skills: Array of strings (skills candidate HAS that match job)
- missing_skills: Array of strings (skills job REQUIRES that candidate LACKS)
- experience_match: Boolean (true/false)
- strengths: Array of 2-3 key strengths
- concerns: Array of 1-2 concerns (or empty if none)
- recommendation: One of: "Strong Match", "Good Match", "Possible Match", "Weak Match"

Return only the JSON object:"""


GAP_ANALYSIS_PROMPT = """You are a technical mentor creating a learning roadmap.

**Missing Skills for {role_type}:**
{missing_skills}

**Current Level:** {experience_level}

Create a focused 30-day learning plan. Return JSON with:
{{
"days": [
  {{
    "day": 1,
    "topic": "Topic name",
    "focus": "What to learn today",
    "resources": ["Free resource 1", "Free resource 2"],
    "practice": "Specific practice task",
    "mini_project": "Small project idea (if applicable)"
  }}
]
}}

**Use these FREE resources:**
- DSA: Striver's A2Z DSA Sheet, NeetCode 150, GeeksforGeeks
- Coding: LeetCode, HackerRank, CodeChef
- System Design: ByteByteGo (free content), Gaurav Sen YouTube
- Web Dev: freeCodeCamp, The Odin Project, MDN Web Docs
- ML/AI: Kaggle, fast.ai, Google ML Crash Course

Make it practical, achievable, and include daily coding practice.
Return ONLY valid JSON array of 30 days."""


def match_job_to_profile(job: Dict[str, Any]) -> Dict[str, Any]:
    """Match a single job to user's profile using RAG + LLM."""
    # Get personal context from RAG
    query = f"skills and experience relevant to {job['title']}"
    personal_results = chroma_client.query_personal(query, n_results=5)
    
    personal_context = "\n".join(personal_results['documents'][0]) if personal_results['documents'][0] else "No profile data"
    
    # Create prompt
    llm = get_llm()
    prompt = ChatPromptTemplate.from_template(MATCHING_PROMPT)
    chain = prompt | llm
    
    response = chain.invoke({
        "personal_context": personal_context,
        "job_title": job.get('title', 'Unknown'),
        "job_company": job.get('company', 'Unknown'),
        "job_location": job.get('location', ''),
        "job_description": job.get('description', '')[:1000]
    })
    
    try:
        content = response.content
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        match_data = json.loads(content)
        match_data['job_url'] = job.get('url', '')
        match_data['platform'] = job.get('platform', '')
        logger.info(f"✅ Matched {job['title']}: {match_data['match_score']}%")
        return match_data
        
    except json.JSONDecodeError as e:
        logger.error(f"LLM returned invalid JSON for matching: {e}")
        return {
            "match_score": 50,
            "matching_skills": [],
            "missing_skills": [],
            "recommendation": "Unable to analyze - JSON parsing error",
            "job_url": job.get('url', ''),
            "platform": job.get('platform', '')
        }


def match_jobs(query: str = "software developer", n_jobs: int = 5, min_score: int = 70, user_id: str = "default_user") -> List[Dict[str, Any]]:
    """Find and match top jobs from database based on user's resume."""
    logger.info(f"🔍 Matching jobs for: {query}")
    
    # Get user's skills from resume to refine search
    personal_results = chroma_client.query_personal("skills experience", n_results=3)
    user_skills = " ".join(personal_results['documents'][0]) if personal_results['documents'][0] else ""
    
    # Enhance query with user context
    enhanced_query = f"{query} {user_skills}".strip()
    
    jobs = query_jobs(enhanced_query, n_results=n_jobs * 2)
    
    if not jobs:
        logger.warning("No jobs found in database")
        return []
    
    matches = []
    for job in jobs[:n_jobs * 2]:  # Process more jobs to get enough high matches
        try:
            match = match_job_to_profile(job)
            match['job_title'] = job.get('title')
            match['job_company'] = job.get('company')
            match['job_location'] = job.get('location')
            
            if match['match_score'] >= min_score:
                matches.append(match)
                
                # Stop if we have enough matches
                if len(matches) >= n_jobs:
                    break
        except Exception as e:
            logger.error(f"Failed to match job: {e}")
            continue
    
    matches.sort(key=lambda x: x['match_score'], reverse=True)
    
    logger.info(f"✅ Found {len(matches)} matches >= {min_score}%")
    return matches[:n_jobs]  # Return top N


def generate_learning_plan(
    missing_skills: List[str],
    role_type: str = "SDE",
    experience_level: str = "Fresher"
) -> Dict[str, Any]:
    """Generate 30-day learning roadmap based on skill gaps."""
    logger.info(f"📚 Generating learning plan for {role_type} ({experience_level})")
    
    llm = get_llm()
    prompt = ChatPromptTemplate.from_template(GAP_ANALYSIS_PROMPT)
    chain = prompt | llm
    
    response = chain.invoke({
        "missing_skills": ", ".join(missing_skills),
        "role_type": role_type,
        "experience_level": experience_level
    })
    
    try:
        plan = json.loads(response.content)
        logger.info(f"✅ Generated 30-day plan")
        return plan
    except json.JSONDecodeError:
        logger.error("LLM returned invalid JSON for learning plan")
        return {
            "days": [
                {
                    "day": i,
                    "topic": missing_skills[i % len(missing_skills)] if missing_skills else "Practice",
                    "focus": "Study and practice",
                    "resources": ["Striver DSA Sheet", "LeetCode"],
                    "practice": "Solve 3 problems",
                    "mini_project": "" if i < 20 else "Build mini project"
                }
                for i in range(1, 31)
            ]
        }


def analyze_gaps_and_plan(matches: List[Dict[str, Any]], role_type: str = "SDE") -> Dict[str, Any]:
    """Analyze skill gaps from top matches and create learning plan."""
    if not matches:
        return {"error": "No matches to analyze"}
    
    all_missing = []
    for match in matches[:3]:
        all_missing.extend(match.get('missing_skills', []))
    
    from collections import Counter
    skill_counts = Counter(all_missing)
    top_missing = [skill for skill, _ in skill_counts.most_common(10)]
    
    logger.info(f"📊 Top missing skills: {top_missing}")
    
    plan = generate_learning_plan(top_missing, role_type=role_type)
    
    return {
        "top_matches": len(matches),
        "avg_match_score": sum(m['match_score'] for m in matches) / len(matches),
        "common_missing_skills": top_missing,
        "skill_frequency": dict(skill_counts.most_common()),
        "learning_plan": plan
    }
