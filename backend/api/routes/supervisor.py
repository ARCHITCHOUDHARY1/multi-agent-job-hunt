from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any
import asyncio

from backend.supervisor.supervisor import process_query

router = APIRouter(tags=["supervisor"])

class QueryRequest(BaseModel):
    query: str

@router.post("/query")
async def process_natural_query(request: QueryRequest):
    """Process natural language query through supervisor (async)."""
    try:
        result = await asyncio.to_thread(process_query, request.query)
        
        return {
            "success": result.get("success", False),
            "route": result.get("route"),
            "result": result.get("result"),
            "error": result.get("error")
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
