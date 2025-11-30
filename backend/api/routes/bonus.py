from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any
import asyncio

from backend.agents.bonus import (
    generate_mock_interview_questions,
    evaluate_mock_answer,
    get_salary_negotiation_guide
)

router = APIRouter(tags=["bonus"])

class MockInterviewRequest(BaseModel):
    position: str = "Software Engineer"
    interview_type: str = "technical"
    num_questions: int = 5

class AnswerEvaluationRequest(BaseModel):
    question: str
    answer: str
    expected_topics: List[str] = []

class SalaryRequest(BaseModel):
    position: str
    company: str
    years_experience: int
    location: str = "India"

@router.post("/mock/questions")
async def generate_mock_questions(request: MockInterviewRequest):
    """Generate mock interview questions (async)."""
    try:
        questions = await asyncio.to_thread(
            generate_mock_interview_questions,
            position=request.position,
            interview_type=request.interview_type,
            num_questions=request.num_questions
        )
        
        return {
            "success": True,
            "questions": questions
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/mock/evaluate")
async def evaluate_answer(request: AnswerEvaluationRequest):
    """Evaluate mock interview answer (async)."""
    try:
        feedback = await asyncio.to_thread(
            evaluate_mock_answer,
            question=request.question,
            answer=request.answer,
            expected_topics=request.expected_topics
        )
        
        return {
            "success": True,
            "feedback": feedback
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/salary/guide")
async def salary_guide(request: SalaryRequest):
    """Get salary negotiation guidance (async)."""
    try:
        guide = await asyncio.to_thread(
            get_salary_negotiation_guide,
            position=request.position,
            company=request.company,
            years_experience=request.years_experience,
            location=request.location
        )
        
        return {
            "success": True,
            "guide": guide
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
