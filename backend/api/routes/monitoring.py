from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any
import asyncio

from backend.monitoring.monitor import (
    get_health_report, diagnose_problem, auto_heal, save_solution, get_monitoring_agent
)

router = APIRouter(prefix="/monitoring", tags=["monitoring"])

class QueryRequest(BaseModel):
    query: str

class SolutionRequest(BaseModel):
    problem: str
    solution: str
    category: str = "general"

@router.get("/health")
async def get_monitoring_health():
    """Get comprehensive system health report (async)."""
    try:
        report = await asyncio.to_thread(get_health_report)
        return {
            "success": True,
            "report": report
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/diagnose")
async def diagnose_error(request: QueryRequest):
    """Diagnose a problem and get solution (async)."""
    try:
        diagnosis = await asyncio.to_thread(diagnose_problem, request.query)
        return {
            "success": True,
            "diagnosis": diagnosis
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/heal")
async def trigger_auto_heal():
    """Trigger auto-healing process (async)."""
    try:
        actions = await asyncio.to_thread(auto_heal)
        return {
            "success": True,
            "actions_taken": actions,
            "message": f"Applied {len(actions)} auto-healing actions"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/solution/add")
async def add_solution(request: SolutionRequest):
    """Add a new solution to knowledge base (async)."""
    try:
        await asyncio.to_thread(
            save_solution, 
            request.problem, 
            request.solution, 
            request.category
        )
        return {
            "success": True,
            "message": "Solution saved to knowledge base"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/solutions")
async def get_all_solutions():
    """Get all known solutions from knowledge base (async)."""
    try:
        agent = await asyncio.to_thread(get_monitoring_agent)
        return {
            "success": True,
            "solutions": agent.solutions,
            "count": len(agent.solutions)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
