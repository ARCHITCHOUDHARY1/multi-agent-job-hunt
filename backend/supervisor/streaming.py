"""Streaming Supervisor - Enhanced supervisor with WebSocket progress updates."""
from typing import Dict, Any, Optional
import logging
import asyncio

from backend.supervisor.supervisor import process_query as original_process_query
from backend.api.websockets.manager import ws_manager

logger = logging.getLogger(__name__)


async def process_query_with_streaming(
    query: str,
    session_id: Optional[str] = None
) -> Dict[str, Any]:
    """Process query with real-time streaming updates."""
    if not session_id:
        return await asyncio.to_thread(original_process_query, query)
    
    try:
        await ws_manager.emit_agent_start(session_id, "Supervisor", query)
        
        await ws_manager.emit_progress(
            session_id=session_id,
            agent_name="Supervisor",
            stage="Query Analysis",
            progress=15,
            details="Analyzing intent and context"
        )
        await asyncio.sleep(0.3)
        
        await ws_manager.emit_progress(
            session_id=session_id,
            agent_name="Supervisor",
            stage="Agent Selection",
            progress=35,
            details="Selecting optimal agent for task"
        )
        await asyncio.sleep(0.4)
        
        await ws_manager.emit_progress(
            session_id=session_id,
            agent_name="Supervisor",
            stage="Agent Invocation",
            progress=50,
            details="Routing to specialized agent"
        )
        
        result = await asyncio.to_thread(original_process_query, query)
        
        await ws_manager.emit_progress(
            session_id=session_id,
            agent_name="Supervisor",
            stage="Result Processing",
            progress=85,
            details="Processing agent response"
        )
        await asyncio.sleep(0.3)
        
        await ws_manager.emit_progress(
            session_id=session_id,
            agent_name="Supervisor",
            stage="Complete",
            progress=100,
            details="Query processed successfully"
        )
        
        await ws_manager.emit_agent_complete(
            session_id=session_id,
            agent_name="Supervisor",
            result=result,
            success=True
        )
        
        return result
    
    except Exception as e:
        logger.error(f"Streaming supervisor error: {e}")
        
        if session_id:
            await ws_manager.emit_error(session_id, str(e))
        
        raise


class StreamingAgentWrapper:
    """Wrapper for agents to emit progress updates via WebSocket."""
    
    def __init__(self, session_id: str, agent_name: str):
        self.session_id = session_id
        self.agent_name = agent_name
    
    async def run(
        self,
        agent_function,
        *args,
        stages: list = None,
        **kwargs
    ) -> Any:
        """Run agent function with progress streaming."""
        try:
            await ws_manager.emit_agent_start(
                self.session_id,
                self.agent_name,
                f"Executing {self.agent_name}"
            )
            
            if not stages:
                stages = [
                    {
                        "name": "Initializing",
                        "duration": 0.3,
                        "details": f"Starting {self.agent_name}"
                    },
                    {
                        "name": "Processing",
                        "duration": 1.5,
                        "details": "Executing main task"
                    },
                    {
                        "name": "Finalizing",
                        "duration": 0.3,
                        "details": "Preparing results"
                    }
                ]
            
            total_stages = len(stages)
            
            task = asyncio.create_task(
                asyncio.to_thread(agent_function, *args, **kwargs)
            )
            
            for idx, stage in enumerate(stages):
                stage_name = stage.get("name", f"Stage {idx + 1}")
                duration = stage.get("duration", 1.0)
                details = stage.get("details", "")
                
                base_progress = int((idx / total_stages) * 100)
                stage_increment = int(100 / total_stages)
                
                steps = 5
                for step in range(steps):
                    if task.done():
                        break
                    
                    progress = base_progress + int((step + 1) / steps * stage_increment)
                    
                    await ws_manager.emit_progress(
                        session_id=self.session_id,
                        agent_name=self.agent_name,
                        stage=stage_name,
                        progress=min(progress, 95),
                        details=details
                    )
                    
                    await asyncio.sleep(duration / steps)
            
            result = await task
            
            await ws_manager.emit_progress(
                session_id=self.session_id,
                agent_name=self.agent_name,
                stage="Complete",
                progress=100,
                details=f"{self.agent_name} finished successfully"
            )
            
            await ws_manager.emit_agent_complete(
                session_id=self.session_id,
                agent_name=self.agent_name,
                result=result,
                success=True
            )
            
            return result
        
        except Exception as e:
            logger.error(f"{self.agent_name} error: {e}")
            
            await ws_manager.emit_error(
                self.session_id,
                f"{self.agent_name} failed: {str(e)}"
            )
            
            raise
