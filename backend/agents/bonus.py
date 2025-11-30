"""Bonus Agents - Resume Optimizer, Mock Interview, Salary Negotiator."""
from typing import List, Dict, Any, Optional
import logging
import json
from datetime import datetime
import random

from langchain_core.prompts import ChatPromptTemplate

from backend.database.chroma.client import chroma_client
from backend.database.chroma.resume_store import get_llm, add_learning_to_personal
from backend.config.settings import settings

logger = logging.getLogger(__name__)


# Resume Optimizer Prompt
RESUME_OPTIMIZER_PROMPT = """You are an expert resume writer and ATS optimization specialist.

**Current Resume:**
{current_resume}

**Target Job Description:**
{job_description}

**Optimization Goals:**
1. Make resume ATS-friendly (keyword optimization)
2. Quantify achievements with metrics
3. Use strong action verbs
4. Highlight relevant experience
5. Remove irrelevant information
6. Improve formatting for readability
7. Ensure keywords from JD are naturally integrated

Return ONLY the optimized resume in clean Markdown format.
Start directly with the name, no additional text or code blocks.

Optimized Resume:"""


# Mock Interview Question Generator
MOCK_INTERVIEW_PROMPT = """You are an experienced technical interviewer conducting a {interview_type} interview.

**Candidate Profile:**
{personal_context}

**Position:** {position}
**Company:** {company}
**Interview Round:** {round_number}

Generate {num_questions} interview questions that are:
- Appropriate for the candidate's level
- Relevant to the position
- Mix of easy, medium, and hard difficulty
- Realistic for actual interviews

Return ONLY valid JSON:
{{
  "questions": [
    {{
      "question": "Question text",
      "type": "technical/behavioral/system-design",
      "difficulty": "easy/medium/hard",
      "hints": ["Hint 1", "Hint 2"],
      "expected_topics": ["Topic 1", "Topic 2"]
    }}
  ]
}}

Return only JSON:"""


# Mock Interview Feedback Prompt
INTERVIEW_FEEDBACK_PROMPT = """You are an expert interview coach providing feedback.

**Question:** {question}

**Candidate's Answer:**
{answer}

**Expected Topics:** {expected_topics}

Provide constructive feedback on the answer.

Return ONLY valid JSON:
{{
  "score": 85,
  "strengths": ["Point 1", "Point 2"],
  "improvements": ["Point 1", "Point 2"],
  "missing_topics": ["Topic 1"],
  "follow_up_question": "Optional follow-up question",
  "detailed_feedback": "Detailed explanation"
}}

Return only JSON:"""


# Salary Negotiation Prompt
SALARY_NEGOTIATION_PROMPT = """You are a salary negotiation expert helping a candidate.

**Candidate Profile:**
{personal_context}

**Position:** {position}
**Company:** {company}
**Experience:** {years_experience} years
**Location:** {location}

Based on market research and industry standards, provide salary negotiation guidance.

Return ONLY valid JSON:
{{
  "salary_range": {{
    "minimum": 1500000,
    "target": 2000000,
    "maximum": 2500000,
    "currency": "INR"
  }},
  "market_data": {{
    "industry_average": "18-22 LPA",
    "company_range": "15-25 LPA",
    "percentile_50": 2000000,
    "percentile_75": 2300000
  }},
  "negotiation_script": "Opening statement for negotiation",
  "talking_points": [
    "Your unique value proposition 1",
    "Your unique value proposition 2"
  ],
  "red_flags": ["Watch out for X", "Be careful of Y"],
  "tactics": [
    "Tactic 1: Anchor high",
    "Tactic 2: Use data"
  ],
  "sample_responses": {{
    "low_offer": "Response to low offer",
    "fair_offer": "Response to fair offer",
    "counter_offer": "How to counter"
  }}
}}

Return only JSON:"""


def optimize_resume_for_ats(
    current_resume: str,
    job_description: str,
    user_id: str = "default_user"
) -> str:
    """Optimize resume for ATS and specific job."""
    logger.info("📝 Optimizing resume for ATS")
    
    try:
        llm = get_llm()
        prompt = ChatPromptTemplate.from_template(RESUME_OPTIMIZER_PROMPT)
        chain = prompt | llm
        
        response = chain.invoke({
            "current_resume": current_resume[:3000],
            "job_description": job_description[:1000]
        })
        
        optimized = response.content.strip()
        
        if "```markdown" in optimized:
            optimized = optimized.split("```markdown")[1].split("```")[0].strip()
        elif "```" in optimized:
            optimized = optimized.split("```")[1].split("```")[0].strip()
        
        logger.info(f"✅ Resume optimized ({len(optimized)} chars)")
        
        add_learning_to_personal(
            f"Optimized Resume (ATS) - {datetime.now().strftime('%Y-%m-%d')}\n\n{optimized[:500]}...",
            category="resume_optimization",
            user_id=user_id
        )
        
        return optimized
        
    except Exception as e:
        logger.error(f"❌ Resume optimization failed: {e}")
        return current_resume


def generate_mock_interview_questions(
    position: str = "Software Engineer",
    company: str = "Tech Company",
    interview_type: str = "technical",
    round_number: int = 1,
    num_questions: int = 5,
    user_id: str = "default_user"
) -> List[Dict[str, Any]]:
    """Generate mock interview questions."""
    logger.info(f"🎯 Generating {num_questions} {interview_type} interview questions")
    
    query = f"my skills and experience relevant to {position}"
    personal_results = chroma_client.query_personal(query, n_results=3)
    personal_context = "\n".join(personal_results['documents'][0]) if personal_results['documents'][0] else "No profile data"
    
    try:
        llm = get_llm()
        prompt = ChatPromptTemplate.from_template(MOCK_INTERVIEW_PROMPT)
        chain = prompt | llm
        
        response = chain.invoke({
            "personal_context": personal_context[:1000],
            "position": position,
            "company": company,
            "interview_type": interview_type,
            "round_number": round_number,
            "num_questions": num_questions
        })
        
        content = response.content
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        result = json.loads(content)
        questions = result.get('questions', [])
        
        logger.info(f"✅ Generated {len(questions)} questions")
        
        return questions
        
    except Exception as e:
        logger.error(f"❌ Question generation failed: {e}")
        return create_fallback_questions(interview_type, num_questions)


def create_fallback_questions(interview_type: str, num_questions: int) -> List[Dict[str, Any]]:
    """Create fallback questions if LLM fails."""
    
    technical_questions = [
        "Explain the difference between process and thread",
        "What is the time complexity of binary search?",
        "How does a hash table work?",
        "Explain virtual memory",
        "What are design patterns? Name a few."
    ]
    
    behavioral_questions = [
        "Tell me about yourself",
        "Describe a challenging project you worked on",
        "How do you handle conflicts in a team?",
        "What are your strengths and weaknesses?",
        "Why do you want to work here?"
    ]
    
    system_design_questions = [
        "Design a URL shortener service",
        "Design a chat application",
        "Design a file storage system like Dropbox",
        "Design a rate limiter",
        "Design a notification system"
    ]
    
    question_pool = {
        "technical": technical_questions,
        "behavioral": behavioral_questions,
        "system-design": system_design_questions
    }.get(interview_type, technical_questions)
    
    selected = random.sample(question_pool, min(num_questions, len(question_pool)))
    
    return [
        {
            "question": q,
            "type": interview_type,
            "difficulty": "medium",
            "hints": ["Think about the fundamentals"],
            "expected_topics": ["General knowledge"]
        }
        for q in selected
    ]


def evaluate_mock_answer(
    question: str,
    answer: str,
    expected_topics: List[str]
) -> Dict[str, Any]:
    """Evaluate candidate's answer to mock interview question."""
    logger.info("📊 Evaluating mock interview answer")
    
    try:
        llm = get_llm()
        prompt = ChatPromptTemplate.from_template(INTERVIEW_FEEDBACK_PROMPT)
        chain = prompt | llm
        
        response = chain.invoke({
            "question": question,
            "answer": answer[:1000],
            "expected_topics": ", ".join(expected_topics)
        })
        
        content = response.content
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        feedback = json.loads(content)
        
        logger.info(f"✅ Evaluation complete (score: {feedback.get('score', 0)})")
        
        return feedback
        
    except Exception as e:
        logger.error(f"❌ Evaluation failed: {e}")
        return {
            "score": 70,
            "strengths": ["Attempted the question"],
            "improvements": ["Provide more detail"],
            "missing_topics": [],
            "detailed_feedback": "Unable to provide detailed feedback"
        }


def get_salary_negotiation_guide(
    position: str,
    company: str,
    years_experience: int,
    location: str = "India",
    user_id: str = "default_user"
) -> Dict[str, Any]:
    """Get personalized salary negotiation guidance."""
    logger.info(f"💰 Generating salary negotiation guide for {position}")
    
    query = "my experience and skills"
    personal_results = chroma_client.query_personal(query, n_results=3)
    personal_context = "\n".join(personal_results['documents'][0]) if personal_results['documents'][0] else "No profile data"
    
    try:
        llm = get_llm()
        prompt = ChatPromptTemplate.from_template(SALARY_NEGOTIATION_PROMPT)
        chain = prompt | llm
        
        response = chain.invoke({
            "personal_context": personal_context[:800],
            "position": position,
            "company": company,
            "years_experience": years_experience,
            "location": location
        })
        
        content = response.content
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        guide = json.loads(content)
        
        logger.info(f"✅ Generated salary guide")
        
        add_learning_to_personal(
            f"Salary Negotiation Guide - {position} at {company}\n"
            f"Range: {guide.get('salary_range', {}).get('target', 'N/A')}\n"
            f"Generated: {datetime.now().strftime('%Y-%m-%d')}",
            category="salary_negotiation",
            user_id=user_id
        )
        
        return guide
        
    except Exception as e:
        logger.error(f"❌ Salary guide generation failed: {e}")
        return create_fallback_salary_guide(position, years_experience)


def create_fallback_salary_guide(position: str, years_experience: int) -> Dict[str, Any]:
    """Create fallback salary guide if LLM fails."""
    
    base_salary = {
        0: 500000,
        1: 800000,
        2: 1200000,
        3: 1800000,
        4: 2500000,
        5: 3500000
    }.get(min(years_experience, 5), 500000 + (years_experience * 500000))
    
    return {
        "salary_range": {
            "minimum": int(base_salary * 0.8),
            "target": base_salary,
            "maximum": int(base_salary * 1.3),
            "currency": "INR"
        },
        "market_data": {
            "industry_average": f"{base_salary/100000:.0f}-{base_salary*1.2/100000:.0f} LPA",
            "company_range": "Varies by company",
            "percentile_50": base_salary,
            "percentile_75": int(base_salary * 1.15)
        },
        "negotiation_script": f"Based on my {years_experience} years of experience and market research, I'm looking for a competitive package.",
        "talking_points": [
            "Highlight your unique skills",
            "Mention your achievements",
            "Reference market data"
        ],
        "red_flags": [
            "Avoid sharing current salary early",
            "Don't accept first offer immediately"
        ],
        "tactics": [
            "Let them make the first offer",
            "Counter with data",
            "Negotiate total package, not just base"
        ],
        "sample_responses": {
            "low_offer": "Thank you for the offer. Based on my research and experience, I was expecting something closer to X.",
            "fair_offer": "This is in my expected range. Can we discuss other benefits?",
            "counter_offer": "I appreciate the offer of X. Based on my skills and market rates, I'd be comfortable at Y."
        }
    }


def conduct_mock_interview_session(
    position: str = "Software Engineer",
    num_questions: int = 5,
    interview_type: str = "technical"
) -> Dict[str, Any]:
    """Conduct a complete mock interview session (text-based)."""
    logger.info(f"🎤 Starting mock interview: {interview_type}")
    
    questions = generate_mock_interview_questions(
        position=position,
        interview_type=interview_type,
        num_questions=num_questions
    )
    
    session = {
        "position": position,
        "interview_type": interview_type,
        "total_questions": len(questions),
        "questions": questions,
        "started_at": datetime.now().isoformat(),
        "status": "ready"
    }
    
    logger.info(f"✅ Mock interview session created with {len(questions)} questions")
    
    return session
