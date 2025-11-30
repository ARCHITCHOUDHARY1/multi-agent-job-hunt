"""Interview Agent - Monitor emails, extract interviews, generate prep resources."""
from typing import List, Dict, Any, Optional
import logging
import json
from datetime import datetime
import re

from langchain_core.prompts import ChatPromptTemplate

from backend.database.chroma.client import chroma_client
from backend.database.chroma.resume_store import get_llm, add_learning_to_personal
from backend.config.settings import settings

logger = logging.getLogger(__name__)


MOCK_INTERVIEW_EMAIL = """
Subject: Interview Invitation - Software Engineer at TechCorp

Dear Candidate,

We are pleased to invite you for a technical interview for the Software Engineer position at TechCorp.
The interview will be held on 2025-11-25 at 10:00 AM EST via Zoom.
You will be meeting with John Smith, Senior Engineering Manager.

The interview will focus on Data Structures, Algorithms, and System Design.
Please have your development environment ready.

Best regards,
HR Team
TechCorp
"""


# Email Analysis Prompt
EMAIL_ANALYSIS_PROMPT = """You are an AI assistant that analyzes emails to extract interview information.

**Email Content:**
{email_body}

**Task:** Extract interview details from this email.

IMPORTANT: Return ONLY a valid JSON object with NO additional text or markdown.

If this is an interview invitation, return:
{{
  "is_interview": true,
  "company": "Company Name",
  "position": "Job Title",
  "interview_date": "2025-11-25",
  "interview_time": "10:00 AM",
  "interview_type": "Technical/Behavioral/Phone/Video/In-person",
  "interviewer_name": "Name",
  "interviewer_email": "email@company.com",
  "location_or_link": "Meeting link or address",
  "additional_info": "Any special instructions",
  "round_number": 1
}}

If NOT an interview email, return:
{{
  "is_interview": false,
  "email_type": "job_rejection/application_confirmation/general"
}}

Return only the JSON:"""


# Interview Prep Prompt
INTERVIEW_PREP_PROMPT = """You are an expert interview coach preparing a candidate for a technical interview.

**Candidate Profile:**
{personal_context}

**Interview Details:**
Company: {company}
Position: {position}
Interview Type: {interview_type}
Round: {round_number}

Generate comprehensive interview preparation materials.

Return ONLY valid JSON with this structure:
{{
  "company_research": {{
    "about": "Brief company overview",
    "recent_news": ["News item 1", "News item 2"],
    "culture": "Company culture insights",
    "tech_stack": ["Technology 1", "Technology 2"]
  }},
  "technical_prep": {{
    "key_topics": ["Topic 1", "Topic 2", "Topic 3"],
    "common_questions": ["Question 1", "Question 2"],
    "practice_problems": ["Problem 1", "Problem 2"],
    "resources": ["Resource 1", "Resource 2"]
  }},
  "behavioral_prep": {{
    "star_stories": ["Story idea 1", "Story idea 2"],
    "key_questions": ["Tell me about yourself", "Why this company?"],
    "talking_points": ["Point 1 from your experience", "Point 2"]
  }},
  "questions_to_ask": [
    "What does a typical day look like?",
    "How does the team collaborate?",
    "What are the growth opportunities?"
  ],
  "checklist": {{
    "before_interview": ["Test tech setup", "Review resume"],
    "during_interview": ["Take notes", "Ask questions"],
    "after_interview": ["Send thank you email", "Follow up"]
  }}
}}

Return only JSON:"""


def parse_email_for_interview(email_body: str, email_subject: str = "") -> Dict[str, Any]:
    """Parse email to extract interview details."""
    logger.info("📧 Analyzing email for interview information")
    
    try:
        llm = get_llm()
        prompt = ChatPromptTemplate.from_template(EMAIL_ANALYSIS_PROMPT)
        chain = prompt | llm
        
        full_email = f"Subject: {email_subject}\n\n{email_body}" if email_subject else email_body
        
        response = chain.invoke({"email_body": full_email[:2000]})
        
        content = response.content
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        result = json.loads(content)
        
        if result.get('is_interview'):
            logger.info(f"✅ Interview detected: {result.get('company')} - {result.get('position')}")
        else:
            logger.info(f"ℹ️  Not an interview email: {result.get('email_type', 'unknown')}")
        
        return result
        
    except json.JSONDecodeError as e:
        logger.error(f"❌ Failed to parse email analysis: {e}")
        return {"is_interview": False, "error": "parsing_failed"}
    except Exception as e:
        logger.error(f"❌ Email analysis failed: {e}")
        return {"is_interview": False, "error": str(e)}


def generate_interview_prep(
    interview_details: Dict[str, Any],
    user_id: str = "default_user"
) -> Dict[str, Any]:
    """Generate comprehensive interview preparation materials."""
    logger.info(f"📚 Generating interview prep for: {interview_details.get('position')} at {interview_details.get('company')}")
    
    query = f"my skills and experience relevant to {interview_details.get('position', 'software engineer')}"
    personal_results = chroma_client.query_personal(query, n_results=5)
    personal_context = "\n".join(personal_results['documents'][0]) if personal_results['documents'][0] else "No profile data"
    
    try:
        llm = get_llm()
        prompt = ChatPromptTemplate.from_template(INTERVIEW_PREP_PROMPT)
        chain = prompt | llm
        
        response = chain.invoke({
            "personal_context": personal_context[:1500],
            "company": interview_details.get('company', 'Unknown Company'),
            "position": interview_details.get('position', 'Unknown Position'),
            "interview_type": interview_details.get('interview_type', 'General'),
            "round_number": interview_details.get('round_number', 1)
        })
        
        content = response.content
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        prep_materials = json.loads(content)
        
        prep_materials['interview_details'] = interview_details
        prep_materials['generated_at'] = datetime.now().isoformat()
        
        logger.info(f"✅ Generated prep materials with {len(prep_materials.get('technical_prep', {}).get('key_topics', []))} topics")
        
        store_interview_prep(interview_details, prep_materials, user_id)
        
        return prep_materials
        
    except json.JSONDecodeError as e:
        logger.error(f"❌ Failed to parse prep materials: {e}")
        return create_fallback_prep(interview_details)
    except Exception as e:
        logger.error(f"❌ Prep generation failed: {e}")
        return create_fallback_prep(interview_details)


def create_fallback_prep(interview_details: Dict[str, Any]) -> Dict[str, Any]:
    """Create basic prep materials if LLM fails."""
    logger.warning("Creating fallback prep materials")
    
    company = interview_details.get('company', 'Company')
    
    return {
        "company_research": {
            "about": f"Research {company} online",
            "recent_news": ["Check company website", "Read recent news articles"],
            "culture": "Research company culture on Glassdoor",
            "tech_stack": ["Research tech stack on StackShare"]
        },
        "technical_prep": {
            "key_topics": ["Data Structures", "Algorithms", "System Design"],
            "common_questions": ["Behavioral questions", "Technical questions"],
            "practice_problems": ["LeetCode problems", "HackerRank challenges"],
            "resources": ["GeeksforGeeks", "InterviewBit"]
        },
        "behavioral_prep": {
            "star_stories": ["Prepare STAR format stories"],
            "key_questions": ["Tell me about yourself", "Why this company?"],
            "talking_points": ["Your key achievements", "Relevant experience"]
        },
        "questions_to_ask": [
            "What does a typical day look like?",
            "How does the team collaborate?",
            "What are the next steps?"
        ],
        "checklist": {
            "before_interview": ["Test tech setup", "Review resume", "Practice coding"],
            "during_interview": ["Take notes", "Ask questions", "Be enthusiastic"],
            "after_interview": ["Send thank you email", "Note down questions asked"]
        },
        "interview_details": interview_details,
        "generated_at": datetime.now().isoformat()
    }


def store_interview_prep(
    interview_details: Dict[str, Any],
    prep_materials: Dict[str, Any],
    user_id: str = "default_user"
) -> None:
    """Store interview prep materials in RAG."""
    summary = f"""Interview Preparation - {interview_details.get('company')} - {interview_details.get('position')}
Date: {interview_details.get('interview_date', 'TBD')}
Time: {interview_details.get('interview_time', 'TBD')}
Type: {interview_details.get('interview_type', 'General')}
Round: {interview_details.get('round_number', 1)}

Key Topics to Prepare:
{', '.join(prep_materials.get('technical_prep', {}).get('key_topics', [])[:5])}

Questions to Ask:
{', '.join(prep_materials.get('questions_to_ask', [])[:3])}

Generated: {datetime.now().strftime('%Y-%m-%d')}
"""
    
    add_learning_to_personal(
        summary,
        category="interview_prep",
        user_id=user_id
    )
    
    logger.info(f"💾 Stored interview prep in RAG")


def log_interview_outcome(
    interview_details: Dict[str, Any],
    outcome: str,
    notes: str = "",
    questions_asked: List[str] = None,
    user_id: str = "default_user"
) -> None:
    """Log interview outcome and notes."""
    if questions_asked is None:
        questions_asked = []
    
    outcome_text = f"""Interview Outcome - {interview_details.get('company')} - {interview_details.get('position')}
Date: {interview_details.get('interview_date', 'TBD')}
Outcome: {outcome.upper()}

Notes: {notes}

Questions Asked:
{chr(10).join(f"- {q}" for q in questions_asked) if questions_asked else "Not recorded"}

Logged: {datetime.now().strftime('%Y-%m-%d %H:%M')}
"""
    
    add_learning_to_personal(
        outcome_text,
        category="interview_outcome",
        user_id=user_id
    )
    
    logger.info(f"✅ Logged interview outcome: {outcome}")


def get_upcoming_interviews(user_id: str = "default_user") -> List[Dict[str, Any]]:
    """Get list of upcoming interviews from RAG."""
    results = chroma_client.query_personal(
        "interview preparation upcoming",
        n_results=10
    )
    
    interviews = []
    if results['documents'][0]:
        for doc, metadata in zip(results['documents'][0], results['metadatas'][0]):
            if metadata.get('category') == 'interview_prep':
                interviews.append({
                    "summary": doc,
                    "timestamp": metadata.get('timestamp'),
                    "category": metadata.get('category')
                })
    
    logger.info(f"📅 Found {len(interviews)} interview preps")
    return interviews


def get_interview_stats(user_id: str = "default_user") -> Dict[str, Any]:
    """Get interview statistics."""
    prep_results = chroma_client.query_personal("interview preparation", n_results=50)
    outcome_results = chroma_client.query_personal("interview outcome", n_results=50)
    
    total_interviews = 0
    passed = 0
    waiting = 0
    rejected = 0
    
    if outcome_results['documents'][0]:
        for doc in outcome_results['documents'][0]:
            if "Interview Outcome" in doc:
                total_interviews += 1
                if "PASSED" in doc:
                    passed += 1
                elif "WAITING" in doc:
                    waiting += 1
                elif "REJECTED" in doc:
                    rejected += 1
    
    upcoming = len(prep_results['documents'][0]) if prep_results['documents'][0] else 0
    
    return {
        "total_interviews": total_interviews,
        "passed": passed,
        "waiting": waiting,
        "rejected": rejected,
        "upcoming_prep": upcoming,
        "success_rate": round((passed / total_interviews * 100) if total_interviews > 0 else 0, 1)
    }
