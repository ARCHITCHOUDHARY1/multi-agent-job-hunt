"""WebSocket Manager for Real-Time Streaming."""
from typing import List, Dict, Any
from fastapi import WebSocket
import json
import logging
import asyncio
from datetime import datetime

logger = logging.getLogger(__name__)


class ConnectionManager:
    """Manages WebSocket connections and broadcasts messages."""
    
    def __init__(self):
        """Initialize connection manager."""
        self.active_connections: List[WebSocket] = []
        self.session_data: Dict[str, Any] = {}
    
    async def connect(self, websocket: WebSocket, session_id: str = None):
        """Accept a new WebSocket connection."""
        await websocket.accept()
        self.active_connections.append(websocket)
        
        if session_id:
            self.session_data[session_id] = {
                "websocket": websocket,
                "connected_at": datetime.now().isoformat()
            }
        
        logger.info(f"✅ WebSocket connected. Total: {len(self.active_connections)}")
        
        await self.send_message(websocket, {
            "type": "connection",
            "status": "connected",
            "message": "Connected to Multi-Agent Job Hunt System",
            "timestamp": datetime.now().isoformat()
        })
    
    def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection."""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        
        for session_id, data in list(self.session_data.items()):
            if data.get("websocket") == websocket:
                del self.session_data[session_id]
        
        logger.info(f"❌ WebSocket disconnected. Total: {len(self.active_connections)}")
    
    async def send_message(self, websocket: WebSocket, message: Dict[str, Any]):
        """Send a message to a specific WebSocket."""
        try:
            await websocket.send_json(message)
        except Exception as e:
            logger.error(f"Failed to send message: {e}")
    
    async def broadcast(self, message: Dict[str, Any]):
        """Broadcast a message to all connected clients."""
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Broadcast failed: {e}")
                disconnected.append(connection)
        
        for conn in disconnected:
            self.disconnect(conn)
    
    async def send_to_session(self, session_id: str, message: Dict[str, Any]):
        """Send a message to a specific session."""
        session = self.session_data.get(session_id)
        if session and session.get("websocket"):
            await self.send_message(session["websocket"], message)
        else:
            logger.warning(f"Session {session_id} not found")
    
    async def emit_progress(
        self,
        session_id: str,
        agent_name: str,
        stage: str,
        progress: int,
        details: str = "",
        confidence: float = None
    ):
        """Emit progress update for an agent."""
        message = {
            "type": "progress",
            "agent": agent_name,
            "stage": stage,
            "progress": progress,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
        
        if confidence is not None:
            message["confidence"] = round(confidence * 100, 1)
        
        await self.send_to_session(session_id, message)
        logger.info(f"📡 [{agent_name}] {stage} - {progress}%")
    
    async def emit_agent_start(self, session_id: str, agent_name: str, query: str):
        """Emit agent start event."""
        await self.send_to_session(session_id, {
            "type": "agent_start",
            "agent": agent_name,
            "query": query,
            "timestamp": datetime.now().isoformat()
        })
    
    async def emit_agent_complete(
        self,
        session_id: str,
        agent_name: str,
        result: Any,
        success: bool = True
    ):
        """Emit agent completion event."""
        await self.send_to_session(session_id, {
            "type": "agent_complete",
            "agent": agent_name,
            "success": success,
            "result": result,
            "timestamp": datetime.now().isoformat()
        })
    
    async def emit_error(self, session_id: str, error: str):
        """Emit error event."""
        await self.send_to_session(session_id, {
            "type": "error",
            "error": error,
            "timestamp": datetime.now().isoformat()
        })
    
    async def emit_log(self, session_id: str, level: str, message: str):
        """Emit log message."""
        await self.send_to_session(session_id, {
            "type": "log",
            "level": level,
            "message": message,
            "timestamp": datetime.now().isoformat()
        })
    
    # Synchronous versions for Celery tasks
    def emit_progress_sync(
        self,
        session_id: str,
        agent_name: str,
        stage: str,
        progress: int,
        details: str = "",
        confidence: float = None
    ):
        """Synchronous wrapper for emit_progress (for Celery tasks)."""
        message = {
            "type": "progress",
            "agent": agent_name,
            "stage": stage,
            "progress": progress,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
        
        if confidence is not None:
            message["confidence"] = round(confidence * 100, 1)
        
        session = self.session_data.get(session_id)
        if session and session.get("websocket"):
            try:
                loop = asyncio.get_event_loop()
                if loop.is_running():
                    asyncio.create_task(self.send_to_session(session_id, message))
                else:
                    loop.run_until_complete(self.send_to_session(session_id, message))
            except Exception as e:
                logger.debug(f"Could not send WebSocket message (no event loop): {e}")
        
        logger.info(f"📡 [{agent_name}] {stage} - {progress}%")
    
    def emit_agent_start_sync(self, session_id: str, agent_name: str, query: str):
        """Synchronous wrapper for emit_agent_start (for Celery tasks)."""
        message = {
            "type": "agent_start",
            "agent": agent_name,
            "query": query,
            "timestamp": datetime.now().isoformat()
        }
        
        session = self.session_data.get(session_id)
        if session and session.get("websocket"):
            try:
                loop = asyncio.get_event_loop()
                if loop.is_running():
                    asyncio.create_task(self.send_to_session(session_id, message))
                else:
                    loop.run_until_complete(self.send_to_session(session_id, message))
            except Exception:
                pass
    
    def emit_agent_complete_sync(self, session_id: str, agent_name: str, result: Any, success: bool = True):
        """Synchronous wrapper for emit_agent_complete (for Celery tasks)."""
        message = {
            "type": "agent_complete",
            "agent": agent_name,
            "success": success,
            "result": result,
            "timestamp": datetime.now().isoformat()
        }
        
        session = self.session_data.get(session_id)
        if session and session.get("websocket"):
            try:
                loop = asyncio.get_event_loop()
                if loop.is_running():
                    asyncio.create_task(self.send_to_session(session_id, message))
                else:
                    loop.run_until_complete(self.send_to_session(session_id, message))
            except Exception:
                pass
    
    def emit_error_sync(self, session_id: str, error: str):
        """Synchronous wrapper for emit_error (for Celery tasks)."""
        message = {
            "type": "error",
            "error": error,
            "timestamp": datetime.now().isoformat()
        }
        
        session = self.session_data.get(session_id)
        if session and session.get("websocket"):
            try:
                loop = asyncio.get_event_loop()
                if loop.is_running():
                    asyncio.create_task(self.send_to_session(session_id, message))
                else:
                    loop.run_until_complete(self.send_to_session(session_id, message))
            except Exception:
                pass


ws_manager = ConnectionManager()
