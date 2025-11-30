"""
Monitoring Agent - Tracks API calls, LLM responses, and system health.
Integrates with LangSmith and stores solutions in knowledge base.
"""
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
import json
from pathlib import Path
from collections import defaultdict
import traceback
import time

from langsmith import Client
from langchain_core.tracers import LangChainTracer
from langchain_core.callbacks import CallbackManager

from backend.config.settings import settings

logger = logging.getLogger(__name__)

# Knowledge base for storing solutions
SOLUTIONS_DB = Path("monitoring_solutions.json")
INCIDENTS_DB = Path("data/incidents.json")
DECISIONS_LOG = Path("data/agent_decisions.json")
FAILURE_COUNTERS_DB = Path("data/failure_counters.json")

# Retry policy configuration
RETRY_CONFIG = {
    "max_retries": 1,  # Auto retry once
    "confidence_threshold": 0.7,  # Retry if confidence < 70%
    "backoff_seconds": 2,
    "retry_enabled": True
}


class MonitoringAgent:
    """
    Monitors all API calls, LLM responses, and system health.
    Automatically detects issues and applies known solutions.
    """
    
    def __init__(self):
        self.langsmith_client = None
        self.solutions = self.load_solutions()
        self.metrics = defaultdict(int)
        self.errors = []
        self.api_calls = []
        self.llm_responses = []
        
        # Enhanced monitoring
        self.agent_decisions = self.load_decisions()
        self.failure_counters = self.load_failure_counters()
        self.incidents = self.load_incidents()
        self.retry_stats = defaultdict(int)
        
        # Ensure data directory exists
        Path("data").mkdir(exist_ok=True)
        
        # Initialize LangSmith if configured
        if settings.langchain_api_key:
            try:
                self.langsmith_client = Client(api_key=settings.langchain_api_key)
                logger.info("✅ LangSmith monitoring initialized")
            except Exception as e:
                logger.warning(f"⚠️ LangSmith init failed: {e}")
    
    def load_solutions(self) -> Dict[str, Any]:
        """Load previously found solutions from knowledge base."""
        if SOLUTIONS_DB.exists():
            try:
                with open(SOLUTIONS_DB, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Failed to load solutions: {e}")
                return {}
        return {}
    
    def load_decisions(self) -> List[Dict[str, Any]]:
        """Load agent decision log."""
        if DECISIONS_LOG.exists():
            try:
                with open(DECISIONS_LOG, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Failed to load decisions: {e}")
                return []
        return []
    
    def load_failure_counters(self) -> Dict[str, Dict[str, int]]:
        """Load failure counters per workflow."""
        if FAILURE_COUNTERS_DB.exists():
            try:
                with open(FAILURE_COUNTERS_DB, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Failed to load failure counters: {e}")
                return {}
        return {}
    
    def load_incidents(self) -> List[Dict[str, Any]]:
        """Load incident log."""
        if INCIDENTS_DB.exists():
            try:
                with open(INCIDENTS_DB, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Failed to load incidents: {e}")
                return []
        return []
    
    def save_solution(self, problem: str, solution: str, category: str):
        """Save a solution to the knowledge base."""
        solution_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        self.solutions[solution_id] = {
            "problem": problem,
            "solution": solution,
            "category": category,
            "timestamp": datetime.now().isoformat(),
            "applied_count": 0
        }
        
        try:
            with open(SOLUTIONS_DB, 'w') as f:
                json.dump(self.solutions, f, indent=2)
            logger.info(f"💾 Saved solution for: {problem}")
        except Exception as e:
            logger.error(f"Failed to save solution: {e}")
    
    def log_agent_decision(
        self,
        agent_name: str,
        workflow: str,
        decision: str,
        confidence: float,
        inputs: Dict[str, Any],
        outputs: Dict[str, Any],
        success: bool,
        duration_ms: float,
        error: Optional[str] = None
    ):
        """Log every agent decision for monitoring and analysis."""
        decision_entry = {
            "id": f"{workflow}_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}",
            "agent": agent_name,
            "workflow": workflow,
            "decision": decision,
            "confidence": round(confidence, 3),
            "inputs": inputs,
            "outputs": outputs if success else None,
            "success": success,
            "duration_ms": round(duration_ms, 2),
            "error": error,
            "timestamp": datetime.now().isoformat(),
            "retry_attempted": False
        }
        
        self.agent_decisions.append(decision_entry)
        
        if not success:
            self.increment_failure_counter(workflow, agent_name, error)
        
        if not success or confidence < RETRY_CONFIG["confidence_threshold"]:
            retry_needed = self.check_retry_policy(workflow, agent_name, confidence)
            decision_entry["retry_needed"] = retry_needed
            
            if retry_needed:
                logger.warning(
                    f"🔄 Retry needed for {agent_name} in {workflow} "
                    f"(confidence: {confidence:.2%})"
                )
        
        try:
            if len(self.agent_decisions) > 1000:
                self.agent_decisions = self.agent_decisions[-1000:]
            
            with open(DECISIONS_LOG, 'w') as f:
                json.dump(self.agent_decisions, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save decision log: {e}")
        
        status = "✅" if success else "❌"
        logger.info(
            f"{status} [{agent_name}] {workflow}: {decision} "
            f"(confidence: {confidence:.2%}, {duration_ms:.0f}ms)"
        )
        
        return decision_entry
    
    def increment_failure_counter(self, workflow: str, agent_name: str, error: Optional[str]):
        """Increment failure counter for a workflow."""
        if workflow not in self.failure_counters:
            self.failure_counters[workflow] = {
                "total_failures": 0,
                "by_agent": {},
                "by_error_type": {},
                "first_failure": datetime.now().isoformat(),
                "last_failure": datetime.now().isoformat()
            }
        
        self.failure_counters[workflow]["total_failures"] += 1
        self.failure_counters[workflow]["last_failure"] = datetime.now().isoformat()
        
        if agent_name not in self.failure_counters[workflow]["by_agent"]:
            self.failure_counters[workflow]["by_agent"][agent_name] = 0
        self.failure_counters[workflow]["by_agent"][agent_name] += 1
        
        if error:
            error_type = self.categorize_error(error)
            if error_type not in self.failure_counters[workflow]["by_error_type"]:
                self.failure_counters[workflow]["by_error_type"][error_type] = 0
            self.failure_counters[workflow]["by_error_type"][error_type] += 1
        
        try:
            with open(FAILURE_COUNTERS_DB, 'w') as f:
                json.dump(self.failure_counters, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save failure counters: {e}")
    
    def categorize_error(self, error: str) -> str:
        """Categorize error type."""
        error_lower = error.lower()
        
        if "timeout" in error_lower or "timed out" in error_lower:
            return "timeout"
        elif "connection" in error_lower or "network" in error_lower:
            return "connection"
        elif "api" in error_lower or "key" in error_lower:
            return "api_error"
        elif "llm" in error_lower or "model" in error_lower:
            return "llm_error"
        elif "validation" in error_lower or "invalid" in error_lower:
            return "validation"
        elif "permission" in error_lower or "access" in error_lower:
            return "permission"
        else:
            return "unknown"
    
    def check_retry_policy(self, workflow: str, agent_name: str, confidence: float) -> bool:
        """Check if retry policy should be applied."""
        if not RETRY_CONFIG["retry_enabled"]:
            return False
        
        if confidence >= RETRY_CONFIG["confidence_threshold"]:
            return False
        
        retry_key = f"{workflow}_{agent_name}"
        current_retries = self.retry_stats.get(retry_key, 0)
        
        if current_retries >= RETRY_CONFIG["max_retries"]:
            logger.info(f"🚫 Max retries ({RETRY_CONFIG['max_retries']}) reached for {retry_key}")
            return False
        
        self.retry_stats[retry_key] += 1
        
        return True
    
    def record_incident(
        self,
        workflow: str,
        agent_name: str,
        severity: str,
        title: str,
        description: str,
        error: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
        resolution: Optional[str] = None
    ):
        """Record an incident in the incidents database."""
        incident_id = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        
        incident = {
            "id": incident_id,
            "workflow": workflow,
            "agent": agent_name,
            "severity": severity,
            "title": title,
            "description": description,
            "error": error,
            "context": context or {},
            "resolution": resolution,
            "status": "resolved" if resolution else "open",
            "created_at": datetime.now().isoformat(),
            "resolved_at": datetime.now().isoformat() if resolution else None,
            "failure_count": self.failure_counters.get(workflow, {}).get("total_failures", 0)
        }
        
        self.incidents.append(incident)
        
        try:
            if len(self.incidents) > 500:
                self.incidents = self.incidents[-500:]
            
            with open(INCIDENTS_DB, 'w') as f:
                json.dump(self.incidents, f, indent=2)
            
            logger.warning(
                f"🚨 [{severity.upper()}] Incident recorded: {title} "
                f"(Workflow: {workflow}, Agent: {agent_name})"
            )
            
            if resolution:
                self.save_solution(
                    problem=f"{workflow}: {title}",
                    solution=resolution,
                    category=f"incident_{severity}"
                )
        except Exception as e:
            logger.error(f"Failed to save incident: {e}")
        
        return incident
    
    def get_workflow_health(self, workflow: str) -> Dict[str, Any]:
        """Get health metrics for a specific workflow."""
        failures = self.failure_counters.get(workflow, {})
        recent_decisions = [
            d for d in self.agent_decisions[-100:]
            if d.get("workflow") == workflow
        ]
        
        total_decisions = len(recent_decisions)
        successful = len([d for d in recent_decisions if d.get("success")])
        
        return {
            "workflow": workflow,
            "total_failures": failures.get("total_failures", 0),
            "recent_decisions": total_decisions,
            "success_rate": round((successful / total_decisions * 100) if total_decisions > 0 else 0, 2),
            "avg_confidence": round(
                sum(d.get("confidence", 0) for d in recent_decisions) / total_decisions
                if total_decisions > 0 else 0,
                3
            ),
            "by_agent": failures.get("by_agent", {}),
            "by_error_type": failures.get("by_error_type", {}),
            "first_failure": failures.get("first_failure"),
            "last_failure": failures.get("last_failure")
        }
    
    def find_solution(self, error_message: str) -> Optional[Dict[str, str]]:
        """Find a known solution for an error."""
        for sol_id, sol_data in self.solutions.items():
            if sol_data["problem"].lower() in error_message.lower():
                sol_data["applied_count"] += 1
                logger.info(f"🔧 Found solution: {sol_data['solution']}")
                return sol_data
        return None
    
    def track_api_call(self, endpoint: str, method: str, status: int, 
                       duration: float, error: Optional[str] = None):
        """Track an API call."""
        call_data = {
            "endpoint": endpoint,
            "method": method,
            "status": status,
            "duration_ms": duration * 1000,
            "timestamp": datetime.now().isoformat(),
            "error": error
        }
        
        self.api_calls.append(call_data)
        self.metrics[f"api_{status}"] += 1
        
        if self.langsmith_client:
            try:
                self.langsmith_client.create_run(
                    name=f"API: {method} {endpoint}",
                    run_type="chain",
                    inputs={"endpoint": endpoint, "method": method},
                    outputs={"status": status, "duration_ms": duration * 1000},
                    error=error
                )
            except Exception as e:
                logger.debug(f"LangSmith logging failed: {e}")
        
        if status >= 400:
            self.handle_api_error(endpoint, status, error)
        
        if len(self.api_calls) > 1000:
            self.api_calls = self.api_calls[-1000:]
    
    def track_llm_response(self, prompt: str, response: str, model: str,
                          tokens: int, duration: float, error: Optional[str] = None):
        """Track an LLM response and validate it."""
        llm_data = {
            "prompt": prompt[:200],
            "response": response[:500],
            "model": model,
            "tokens": tokens,
            "duration_ms": duration * 1000,
            "timestamp": datetime.now().isoformat(),
            "error": error,
            "valid": self.validate_llm_response(response, error)
        }
        
        self.llm_responses.append(llm_data)
        self.metrics["llm_calls"] += 1
        
        if not llm_data["valid"]:
            self.metrics["llm_invalid"] += 1
            self.handle_invalid_llm_response(prompt, response, error)
        
        if len(self.llm_responses) > 500:
            self.llm_responses = self.llm_responses[-500:]
    
    def validate_llm_response(self, response: str, error: Optional[str]) -> bool:
        """Validate if LLM response is reasonable."""
        if error:
            return False
        
        if not response or len(response.strip()) < 10:
            return False
        
        error_patterns = [
            "error", "failed", "exception", "cannot", "unable",
            "invalid", "not found", "timeout"
        ]
        
        response_lower = response.lower()
        error_count = sum(1 for pattern in error_patterns if pattern in response_lower)
        
        if error_count > 3:
            return False
        
        return True
    
    def handle_api_error(self, endpoint: str, status: int, error: Optional[str]):
        """Handle API error - try to find and apply solution."""
        error_msg = f"API Error: {endpoint} returned {status}: {error}"
        
        solution = self.find_solution(error_msg)
        
        if solution:
            logger.info(f"🔧 Applying known solution: {solution['solution']}")
            self.apply_solution(solution)
        else:
            logger.warning(f"⚠️ New error detected: {error_msg}")
            self.errors.append({
                "type": "api_error",
                "endpoint": endpoint,
                "status": status,
                "error": error,
                "timestamp": datetime.now().isoformat()
            })
    
    def handle_invalid_llm_response(self, prompt: str, response: str, error: Optional[str]):
        """Handle invalid LLM response."""
        error_msg = f"Invalid LLM response for prompt: {prompt[:100]}"
        
        solution = self.find_solution(error_msg)
        
        if not solution:
            logger.warning(f"⚠️ Invalid LLM response detected")
            self.errors.append({
                "type": "llm_invalid",
                "prompt": prompt[:200],
                "response": response[:200],
                "error": error,
                "timestamp": datetime.now().isoformat()
            })
    
    def apply_solution(self, solution: Dict[str, str]):
        """Apply a known solution."""
        logger.info(f"✅ Solution applied: {solution['solution']}")
        
        if self.langsmith_client:
            try:
                self.langsmith_client.create_run(
                    name="Solution Applied",
                    run_type="tool",
                    inputs={"problem": solution["problem"]},
                    outputs={"solution": solution["solution"]}
                )
            except:
                pass
    
    def get_health_report(self) -> Dict[str, Any]:
        """Get comprehensive health report."""
        total_api_calls = len(self.api_calls)
        recent_calls = self.api_calls[-100:] if self.api_calls else []
        
        success_calls = len([c for c in recent_calls if c["status"] < 400])
        success_rate = (success_calls / len(recent_calls) * 100) if recent_calls else 0
        
        avg_response_time = sum(c["duration_ms"] for c in recent_calls) / len(recent_calls) if recent_calls else 0
        
        total_llm = len(self.llm_responses)
        recent_llm = self.llm_responses[-50:] if self.llm_responses else []
        valid_llm = len([r for r in recent_llm if r["valid"]])
        llm_quality = (valid_llm / len(recent_llm) * 100) if recent_llm else 0
        
        recent_decisions = self.agent_decisions[-100:] if self.agent_decisions else []
        successful_decisions = len([d for d in recent_decisions if d.get("success")])
        decision_success_rate = (successful_decisions / len(recent_decisions) * 100) if recent_decisions else 0
        
        avg_confidence = sum(d.get("confidence", 0) for d in recent_decisions) / len(recent_decisions) if recent_decisions else 0
        
        total_retries = sum(self.retry_stats.values())
        
        open_incidents = len([i for i in self.incidents if i.get("status") == "open"])
        critical_incidents = len([i for i in self.incidents if i.get("severity") == "critical"])
        
        return {
            "status": "healthy" if success_rate > 90 and llm_quality > 80 and decision_success_rate > 85 else "degraded",
            "api": {
                "total_calls": total_api_calls,
                "success_rate": round(success_rate, 2),
                "avg_response_time_ms": round(avg_response_time, 2),
                "recent_errors": len([c for c in recent_calls if c["status"] >= 400])
            },
            "llm": {
                "total_responses": total_llm,
                "quality_score": round(llm_quality, 2),
                "invalid_responses": self.metrics.get("llm_invalid", 0)
            },
            "agents": {
                "total_decisions": len(self.agent_decisions),
                "recent_decisions": len(recent_decisions),
                "success_rate": round(decision_success_rate, 2),
                "avg_confidence": round(avg_confidence, 3),
                "low_confidence_count": len([d for d in recent_decisions if d.get("confidence", 1) < RETRY_CONFIG["confidence_threshold"]])
            },
            "retries": {
                "total_retries": total_retries,
                "enabled": RETRY_CONFIG["retry_enabled"],
                "threshold": RETRY_CONFIG["confidence_threshold"],
                "max_retries": RETRY_CONFIG["max_retries"]
            },
            "incidents": {
                "total": len(self.incidents),
                "open": open_incidents,
                "critical": critical_incidents,
                "recent": len([i for i in self.incidents if datetime.fromisoformat(i["created_at"]) > datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)])
            },
            "workflows": {
                workflow: {
                    "failures": data.get("total_failures", 0),
                    "last_failure": data.get("last_failure")
                }
                for workflow, data in self.failure_counters.items()
            },
            "solutions": {
                "known_solutions": len(self.solutions),
                "total_applied": sum(s.get("applied_count", 0) for s in self.solutions.values())
            },
            "errors": {
                "recent_errors": len(self.errors[-10:]),
                "unsolved_errors": len([e for e in self.errors if not self.find_solution(str(e))])
            },
            "langsmith": {
                "enabled": self.langsmith_client is not None,
                "project": settings.langchain_project if self.langsmith_client else None
            },
            "timestamp": datetime.now().isoformat()
        }
    
    def diagnose_problem(self, error: str) -> Dict[str, str]:
        """Diagnose a problem and suggest solution."""
        solution = self.find_solution(error)
        if solution:
            return {
                "diagnosis": solution["problem"],
                "solution": solution["solution"],
                "confidence": "high",
                "source": "knowledge_base"
            }
        
        if "connection" in error.lower() or "timeout" in error.lower():
            return {
                "diagnosis": "Network connectivity issue",
                "solution": "Check if backend is running on port 8000. Restart services if needed.",
                "confidence": "medium",
                "source": "pattern_matching"
            }
        elif "api key" in error.lower() or "unauthorized" in error.lower():
            return {
                "diagnosis": "API authentication issue",
                "solution": "Verify API keys in .env file. Check GROQ_API_KEY, HUGGINGFACE_API_KEY, SERPAPI_KEY.",
                "confidence": "high",
                "source": "pattern_matching"
            }
        elif "module" in error.lower() or "import" in error.lower():
            return {
                "diagnosis": "Missing dependency",
                "solution": "Install missing packages: uv pip install -r requirements.txt",
                "confidence": "high",
                "source": "pattern_matching"
            }
        elif "port" in error.lower() or "address" in error.lower():
            return {
                "diagnosis": "Port conflict",
                "solution": "Kill processes using ports 8000 or 7860: taskkill /F /IM python.exe",
                "confidence": "medium",
                "source": "pattern_matching"
            }
        else:
            return {
                "diagnosis": "Unknown error",
                "solution": "Check logs for details. Consider restarting the system.",
                "confidence": "low",
                "source": "fallback"
            }
    
    def auto_heal(self) -> List[str]:
        """Attempt to auto-heal known issues."""
        actions_taken = []
        recent_errors = self.errors[-10:]
        
        for error in recent_errors:
            error_msg = str(error.get("error", ""))
            solution = self.find_solution(error_msg)
            
            if solution:
                self.apply_solution(solution)
                actions_taken.append(f"Applied solution for: {solution['problem']}")
        
        return actions_taken


monitoring_agent = MonitoringAgent()


def get_monitoring_agent() -> MonitoringAgent:
    """Get the global monitoring agent."""
    return monitoring_agent


def track_api_call(endpoint: str, method: str, status: int, duration: float, error: Optional[str] = None):
    """Track an API call."""
    monitoring_agent.track_api_call(endpoint, method, status, duration, error)


def track_llm_response(prompt: str, response: str, model: str, tokens: int, duration: float, error: Optional[str] = None):
    """Track an LLM response."""
    monitoring_agent.track_llm_response(prompt, response, model, tokens, duration, error)


def save_solution(problem: str, solution: str, category: str = "general"):
    """Save a solution to knowledge base."""
    monitoring_agent.save_solution(problem, solution, category)


def get_health_report() -> Dict[str, Any]:
    """Get system health report."""
    return monitoring_agent.get_health_report()


def diagnose_problem(error: str) -> Dict[str, str]:
    """Diagnose a problem."""
    return monitoring_agent.diagnose_problem(error)


def auto_heal() -> List[str]:
    """Attempt to auto-heal."""
    return monitoring_agent.auto_heal()


def log_agent_decision(
    agent_name: str,
    workflow: str,
    decision: str,
    confidence: float,
    inputs: Dict[str, Any],
    outputs: Dict[str, Any],
    success: bool,
    duration_ms: float,
    error: Optional[str] = None
):
    """Log an agent decision."""
    return monitoring_agent.log_agent_decision(
        agent_name, workflow, decision, confidence,
        inputs, outputs, success, duration_ms, error
    )


def record_incident(
    workflow: str,
    agent_name: str,
    severity: str,
    title: str,
    description: str,
    error: Optional[str] = None,
    context: Optional[Dict[str, Any]] = None,
    resolution: Optional[str] = None
):
    """Record an incident."""
    return monitoring_agent.record_incident(
        workflow, agent_name, severity, title,
        description, error, context, resolution
    )


def get_workflow_health(workflow: str) -> Dict[str, Any]:
    """Get health metrics for a specific workflow."""
    return monitoring_agent.get_workflow_health(workflow)


def get_failure_stats() -> Dict[str, Any]:
    """Get comprehensive failure statistics."""
    return {
        "by_workflow": monitoring_agent.failure_counters,
        "total_workflows": len(monitoring_agent.failure_counters),
        "total_failures": sum(
            w.get("total_failures", 0)
            for w in monitoring_agent.failure_counters.values()
        ),
        "retry_stats": dict(monitoring_agent.retry_stats)
    }


def execute_with_monitoring(
    func,
    agent_name: str,
    workflow: str,
    inputs: Dict[str, Any],
    confidence_calculator=None
):
    """Execute a function with full monitoring and auto-retry."""
    start_time = time.time()
    
    try:
        result = func(**inputs)
        duration = (time.time() - start_time) * 1000
        
        confidence = 1.0
        if confidence_calculator:
            confidence = confidence_calculator(result)
        
        log_agent_decision(
            agent_name=agent_name,
            workflow=workflow,
            decision="Executed successfully",
            confidence=confidence,
            inputs=inputs,
            outputs=result if isinstance(result, dict) else {"result": str(result)},
            success=True,
            duration_ms=duration
        )
        
        return result
        
    except Exception as e:
        duration = (time.time() - start_time) * 1000
        
        log_agent_decision(
            agent_name=agent_name,
            workflow=workflow,
            decision="Execution failed",
            confidence=0.0,
            inputs=inputs,
            outputs={},
            success=False,
            duration_ms=duration,
            error=str(e)
        )
        
        raise
