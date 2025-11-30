from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Dict, Any
import uuid
import time
import logging
import asyncio

from backend.api.websockets.manager import ws_manager
from backend.supervisor.supervisor import process_query
from backend.agents.matcher import match_jobs
from backend.agents.improvement import generate_learning_roadmap
from backend.agents.application import create_application_package
from backend.agents.interview import generate_interview_prep

router = APIRouter(tags=["websockets"])
logger = logging.getLogger(__name__)

@router.websocket("/ws/stream")
async def websocket_stream(websocket: WebSocket):
    """WebSocket endpoint for real-time streaming updates."""
    await websocket.accept()
    
    session_id = str(uuid.uuid4())
    ws_manager.active_connections.append(websocket)
    ws_manager.session_data[session_id] = {
        "websocket": websocket,
        "connected_at": time.time()
    }
    
    logger.info(f"✅ WebSocket connected. Session: {session_id}")
    
    try:
        await websocket.send_json({
            "type": "connection",
            "status": "connected",
            "message": "Connected to Multi-Agent Job Hunt System",
            "session_id": session_id,
            "timestamp": time.time()
        })
    except Exception as e:
        logger.error(f"Failed to send welcome: {e}")
    
    try:
        while True:
            data = await websocket.receive_json()
            action = data.get("action")
            payload = data.get("data", {})
            
            logger.info(f"📥 WebSocket action: {action} | Session: {session_id}")
            
            if action == "query":
                await handle_query_stream(session_id, payload)
            elif action == "match":
                await handle_match_stream(session_id, payload)
            elif action == "roadmap":
                await handle_roadmap_stream(session_id, payload)
            elif action == "application":
                await handle_application_stream(session_id, payload)
            elif action == "interview":
                await handle_interview_stream(session_id, payload)
            else:
                await ws_manager.emit_error(session_id, f"Unknown action: {action}")
    
    except WebSocketDisconnect:
        logger.info(f"🔌 WebSocket disconnected: {session_id}")
        ws_manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"❌ WebSocket error: {e}")
        await ws_manager.emit_error(session_id, str(e))
        ws_manager.disconnect(websocket)


async def handle_query_stream(session_id: str, data: Dict[str, Any]):
    """Handle general query with streaming updates."""
    query = data.get("query", "")
    
    try:
        await ws_manager.emit_agent_start(session_id, "Supervisor", query)
        await ws_manager.emit_progress(
            session_id, "Supervisor", "Initializing", 10,
            "Analyzing query and selecting appropriate agent"
        )
        
        await asyncio.sleep(0.5)
        await ws_manager.emit_progress(
            session_id, "Supervisor", "Processing", 50,
            "Routing to specialized agent"
        )
        
        result = await asyncio.to_thread(process_query, query)
        
        await ws_manager.emit_progress(
            session_id, "Supervisor", "Complete", 100,
            "Query processed successfully"
        )
        
        await ws_manager.emit_agent_complete(session_id, "Supervisor", result)
    
    except Exception as e:
        await ws_manager.emit_error(session_id, f"Query failed: {str(e)}")


async def handle_match_stream(session_id: str, data: Dict[str, Any]):
    """Handle job matching with streaming updates."""
    try:
        await ws_manager.emit_agent_start(session_id, "JobMatcher", "Finding matching jobs")
        
        await ws_manager.emit_progress(
            session_id, "JobMatcher", "Querying Database", 20,
            "Searching for relevant jobs"
        )
        await asyncio.sleep(0.5)
        
        await ws_manager.emit_progress(
            session_id, "JobMatcher", "Analyzing Matches", 50,
            "Computing match scores"
        )
        await asyncio.sleep(0.8)
        
        result = await asyncio.to_thread(match_jobs)
        
        confidence = None
        if result and len(result) > 0:
            top_scores = [job.get("match_score", 0) for job in result[:3]]
            if top_scores:
                confidence = sum(top_scores) / len(top_scores)
        
        await ws_manager.emit_progress(
            session_id, "JobMatcher", "Ranking Results", 90,
            f"Found {len(result)} matching jobs",
            confidence=confidence
        )
        await asyncio.sleep(0.3)
        
        await ws_manager.emit_progress(
            session_id, "JobMatcher", "Complete", 100,
            "Job matching complete",
            confidence=confidence
        )
        
        await ws_manager.emit_agent_complete(session_id, "JobMatcher", {
            "jobs": result,
            "count": len(result),
            "confidence": confidence
        })
    
    except Exception as e:
        await ws_manager.emit_error(session_id, f"Match failed: {str(e)}")


async def handle_roadmap_stream(session_id: str, data: Dict[str, Any]):
    """Handle learning roadmap with streaming updates."""
    try:
        await ws_manager.emit_agent_start(session_id, "LearningAdvisor", "Creating roadmap")
        
        await ws_manager.emit_progress(
            session_id, "LearningAdvisor", "Analyzing Skills Gap", 25,
            "Identifying missing skills"
        )
        await asyncio.sleep(0.7)
        
        await ws_manager.emit_progress(
            session_id, "LearningAdvisor", "Building Roadmap", 60,
            "Creating personalized learning path"
        )
        await asyncio.sleep(1.0)
        
        result = await asyncio.to_thread(generate_learning_roadmap)
        
        await ws_manager.emit_progress(
            session_id, "LearningAdvisor", "Adding Resources", 90,
            "Curating learning materials"
        )
        await asyncio.sleep(0.4)
        
        await ws_manager.emit_progress(
            session_id, "LearningAdvisor", "Complete", 100,
            "Roadmap ready"
        )
        
        await ws_manager.emit_agent_complete(session_id, "LearningAdvisor", result)
    
    except Exception as e:
        await ws_manager.emit_error(session_id, f"Roadmap failed: {str(e)}")


async def handle_application_stream(session_id: str, data: Dict[str, Any]):
    """Handle application package creation with streaming updates."""
    job_title = data.get("job_title", "")
    company = data.get("company", "")
    
    try:
        await ws_manager.emit_agent_start(
            session_id, "ApplicationSpecialist",
            f"Creating application for {job_title} at {company}"
        )
        
        await ws_manager.emit_progress(
            session_id, "ApplicationSpecialist", "Tailoring Resume", 30,
            "Optimizing resume for job requirements"
        )
        await asyncio.sleep(0.8)
        
        await ws_manager.emit_progress(
            session_id, "ApplicationSpecialist", "Writing Cover Letter", 65,
            "Crafting personalized cover letter"
        )
        await asyncio.sleep(1.2)
        
        result = await asyncio.to_thread(
            create_application_package,
            job_title,
            company
        )
        
        await ws_manager.emit_progress(
            session_id, "ApplicationSpecialist", "Final Review", 95,
            "Reviewing application materials"
        )
        await asyncio.sleep(0.3)
        
        await ws_manager.emit_progress(
            session_id, "ApplicationSpecialist", "Complete", 100,
            "Application package ready"
        )
        
        await ws_manager.emit_agent_complete(session_id, "ApplicationSpecialist", result)
    
    except Exception as e:
        await ws_manager.emit_error(session_id, f"Application failed: {str(e)}")


async def handle_interview_stream(session_id: str, data: Dict[str, Any]):
    """Handle interview prep with streaming updates."""
    job_title = data.get("job_title", "")
    company = data.get("company", "")
    
    try:
        await ws_manager.emit_agent_start(
            session_id, "InterviewCoach",
            f"Preparing for {job_title} at {company}"
        )
        
        await ws_manager.emit_progress(
            session_id, "InterviewCoach", "Researching Company", 25,
            "Gathering company insights"
        )
        await asyncio.sleep(0.6)
        
        await ws_manager.emit_progress(
            session_id, "InterviewCoach", "Generating Questions", 60,
            "Creating likely interview questions"
        )
        await asyncio.sleep(1.0)
        
        result = await asyncio.to_thread(
            generate_interview_prep,
            job_title,
            company
        )
        
        await ws_manager.emit_progress(
            session_id, "InterviewCoach", "Crafting Strategies", 90,
            "Developing answer strategies"
        )
        await asyncio.sleep(0.5)
        
        await ws_manager.emit_progress(
            session_id, "InterviewCoach", "Complete", 100,
            "Interview prep complete"
        )
        
        await ws_manager.emit_agent_complete(session_id, "InterviewCoach", result)
    
    except Exception as e:
        await ws_manager.emit_error(session_id, f"Interview prep failed: {str(e)}")
