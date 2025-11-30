"""LangGraph Supervisor - Orchestrate all agents with intelligent routing."""
from typing import Dict, Any, List, Literal, TypedDict
import logging
import json
from datetime import datetime

from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, END

from backend.database.chroma.client import chroma_client
from backend.database.chroma.resume_store import get_llm
from backend.agents.matcher import match_jobs
from backend.agents.improvement import generate_learning_roadmap, get_learning_stats
from backend.agents.application import create_application_package
from backend.agents.interview import parse_email_for_interview, generate_interview_prep
from backend.agents.bonus import (
    generate_mock_interview_questions,
    get_salary_negotiation_guide,
    optimize_resume_for_ats
)
from backend.config.settings import settings

logger = logging.getLogger(__name__)


# Router Prompt
ROUTER_PROMPT = """You are an intelligent routing agent for a job hunt automation system.

**User Query:** {query}

Classify the user's intent and route to the appropriate agent.

**Available Agents:**
1. **matching** - Find and match jobs to user profile
   - Keywords: "find jobs", "match jobs", "job search", "what jobs", "apply for"
   
2. **improvement** - Generate learning roadmaps and track progress
   - Keywords: "learn", "improve skills", "roadmap", "study plan", "gap analysis"
   
3. **application** - Create job applications (resume + cover letter + email)
   - Keywords: "apply", "create application", "cover letter", "resume for job"
   
4. **interview** - Interview preparation and email parsing
   - Keywords: "interview", "prepare", "interview tips", "upcoming interview"
   
5. **mock** - Mock interview and practice
   - Keywords: "mock interview", "practice", "interview questions", "test me"
   
6. **salary** - Salary negotiation guidance
   - Keywords: "salary", "negotiate", "compensation", "offer", "pay"
   
7. **resume** - Resume optimization
   - Keywords: "optimize resume", "ATS", "improve resume", "resume keywords"
   
8. **profile** - Questions about user's own profile, resume, or experience
   - Keywords: "my experience", "my skills", "what did I do", "summary of my resume", "my background"
   
9. **general** - General queries, stats, or unclear intent
   - Keywords: "help", "status", "stats", "what can you do"

Return ONLY valid JSON with NO additional text:
{{
  "route": "matching",
  "confidence": 0.95,
  "reasoning": "User wants to find jobs",
  "extracted_params": {{
    "query": "software engineer",
    "location": "USA"
  }}
}}

Return only JSON:"""


class GraphState(TypedDict):
    """State for the LangGraph supervisor."""
    query: str
    route: str
    result: Dict[str, Any]
    error: str
    history: List[Dict[str, Any]]


def route_query(state: GraphState) -> GraphState:
    """Route user query to appropriate agent."""
    query = state["query"]
    logger.info(f"🎯 Routing query: {query}")
    
    try:
        llm = get_llm()
        prompt = ChatPromptTemplate.from_template(ROUTER_PROMPT)
        chain = prompt | llm
        
        response = chain.invoke({"query": query})
        
        content = response.content
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        routing = json.loads(content)
        
        route = routing.get("route", "general")
        logger.info(f"✅ Routed to: {route} (confidence: {routing.get('confidence', 0)})")
        
        state["route"] = route
        state["history"].append({
            "action": "routing",
            "route": route,
            "confidence": routing.get("confidence"),
            "timestamp": datetime.now().isoformat()
        })
        
        return state
        
    except Exception as e:
        logger.error(f"❌ Routing failed: {e}")
        logger.info("⚠️  Falling back to keyword-based routing")
        
        # Keyword fallback
        q = query.lower()
        if any(k in q for k in ["find", "job", "search", "looking for", "vacancy", "opening"]):
            route = "matching"
        elif any(k in q for k in ["learn", "roadmap", "study", "guide", "course", "skill"]):
            route = "improvement"
        elif any(k in q for k in ["apply", "application", "cover letter"]):
            route = "application"
        elif any(k in q for k in ["interview", "prepare", "prep"]):
            route = "interview"
        elif any(k in q for k in ["mock", "practice"]):
            route = "mock"
        elif any(k in q for k in ["salary", "negotiate", "compensation"]):
            route = "salary"
        elif any(k in q for k in ["resume", "cv", "optimize"]):
            route = "resume"
        elif any(k in q for k in ["my experience", "my skills", "profile", "about me"]):
            route = "profile"
        else:
            route = "general"
            
        state["route"] = route
        state["error"] = f"Routing error (fallback used): {str(e)}"
        return state


def matching_agent(state: GraphState) -> GraphState:
    """Execute job matching agent."""
    logger.info("💼 Executing matching agent")
    
    try:
        query = state["query"]
        job_query = "software engineer"  # Can be improved with NER
        
        matches = match_jobs(query=job_query, n_jobs=5, min_score=60)
        
        state["result"] = {
            "agent": "matching",
            "matches": len(matches),
            "top_jobs": [
                {
                    "title": m["job_title"],
                    "company": m["job_company"],
                    "score": m["match_score"]
                }
                for m in matches[:3]
            ] if matches else [],
            "message": f"Found {len(matches)} matching jobs" if matches else "No matches found"
        }
        
        logger.info(f"✅ Found {len(matches)} matches")
        
    except Exception as e:
        logger.error(f"❌ Matching failed: {e}")
        state["result"] = {"error": str(e), "agent": "matching"}
        state["error"] = str(e)
    
    return state


def improvement_agent(state: GraphState) -> GraphState:
    """Execute improvement/learning agent."""
    logger.info("📚 Executing improvement agent")
    
    try:
        skills = ["Data Structures", "Algorithms"]
        
        roadmap = generate_learning_roadmap(
            target_skills=skills,
            experience_level="Fresher",
            duration_days=30
        )
        
        state["result"] = {
            "agent": "improvement",
            "roadmap_title": roadmap.get("roadmap_title"),
            "days": roadmap.get("total_days"),
            "skills": skills,
            "message": f"Generated {roadmap.get('total_days')}-day learning roadmap"
        }
        
        logger.info("✅ Roadmap generated")
        
    except Exception as e:
        logger.error(f"❌ Improvement failed: {e}")
        state["result"] = {"error": str(e), "agent": "improvement"}
        state["error"] = str(e)
    
    return state


def application_agent(state: GraphState) -> GraphState:
    """Execute application creation agent."""
    logger.info("📨 Executing application agent")
    
    try:
        from backend.database.chroma.job_store import query_jobs
        jobs = query_jobs("software engineer", n_results=1)
        
        if jobs:
            package = create_application_package(
                job=jobs[0],
                candidate_name="Candidate",
                recipient_email="hr@company.com"
            )
            
            state["result"] = {
                "agent": "application",
                "package_created": package.get("status") != "error",
                "job": jobs[0].get("title"),
                "company": jobs[0].get("company"),
                "message": "Application package created successfully"
            }
        else:
            state["result"] = {
                "agent": "application",
                "message": "No jobs available to apply for"
            }
        
        logger.info("✅ Application package created")
        
    except Exception as e:
        logger.error(f"❌ Application failed: {e}")
        state["result"] = {"error": str(e), "agent": "application"}
        state["error"] = str(e)
    
    return state


def interview_agent(state: GraphState) -> GraphState:
    """Execute interview preparation agent."""
    logger.info("🎯 Executing interview agent")
    
    try:
        interview_details = {
            "company": "TechCorp",
            "position": "Software Engineer",
            "interview_type": "Technical",
            "round_number": 1
        }
        
        prep = generate_interview_prep(interview_details)
        
        state["result"] = {
            "agent": "interview",
            "company": interview_details["company"],
            "position": interview_details["position"],
            "topics": len(prep.get("technical_prep", {}).get("key_topics", [])),
            "message": "Interview prep materials generated"
        }
        
        logger.info("✅ Interview prep generated")
        
    except Exception as e:
        logger.error(f"❌ Interview prep failed: {e}")
        state["result"] = {"error": str(e), "agent": "interview"}
        state["error"] = str(e)
    
    return state


def mock_agent(state: GraphState) -> GraphState:
    """Execute mock interview agent."""
    logger.info("🎤 Executing mock interview agent")
    
    try:
        questions = generate_mock_interview_questions(
            position="Software Engineer",
            interview_type="technical",
            num_questions=5
        )
        
        state["result"] = {
            "agent": "mock",
            "questions_generated": len(questions),
            "sample_question": questions[0]["question"] if questions else None,
            "message": f"Generated {len(questions)} mock interview questions"
        }
        
        logger.info(f"✅ Generated {len(questions)} mock questions")
        
    except Exception as e:
        logger.error(f"❌ Mock interview failed: {e}")
        state["result"] = {"error": str(e), "agent": "mock"}
        state["error"] = str(e)
    
    return state


def salary_agent(state: GraphState) -> GraphState:
    """Execute salary negotiation agent."""
    logger.info("💰 Executing salary agent")
    
    try:
        guide = get_salary_negotiation_guide(
            position="Software Engineer",
            company="TechCorp",
            years_experience=3
        )
        
        salary_range = guide.get("salary_range", {})
        
        state["result"] = {
            "agent": "salary",
            "range": f"₹{salary_range.get('minimum', 0)/100000:.1f}-{salary_range.get('maximum', 0)/100000:.1f} LPA",
            "target": f"₹{salary_range.get('target', 0)/100000:.1f} LPA",
            "message": "Salary negotiation guide generated"
        }
        
        logger.info("✅ Salary guide generated")
        
    except Exception as e:
        logger.error(f"❌ Salary guide failed: {e}")
        state["result"] = {"error": str(e), "agent": "salary"}
        state["error"] = str(e)
    
    return state


def resume_agent(state: GraphState) -> GraphState:
    """Execute resume optimization agent."""
    logger.info("📝 Executing resume agent")
    
    try:
        resume_results = chroma_client.query_personal("resume full text", n_results=1)
        current_resume = resume_results['documents'][0][0] if resume_results['documents'][0] else "No resume"
        
        jd = "Looking for Python developer with ML experience"
        
        optimized = optimize_resume_for_ats(current_resume, jd)
        
        state["result"] = {
            "agent": "resume",
            "optimized_length": len(optimized),
            "message": "Resume optimized for ATS"
        }
        
        logger.info("✅ Resume optimized")
        
    except Exception as e:
        logger.error(f"❌ Resume optimization failed: {e}")
        state["result"] = {"error": str(e), "agent": "resume"}
        state["error"] = str(e)
    
    return state


def profile_agent(state: GraphState) -> GraphState:
    """Execute profile QA agent."""
    logger.info("👤 Executing profile agent")
    
    try:
        query = state["query"]
        
        # Retrieve context
        results = chroma_client.query_personal(query, n_results=3)
        context = "\n\n".join(results['documents'][0]) if results['documents'][0] else "No profile information found."
        
        # Generate answer
        llm = get_llm()
        prompt = ChatPromptTemplate.from_template("""
        You are a helpful career assistant. Answer the user's question based ONLY on their profile context below.
        
        User Query: {query}
        
        Profile Context:
        {context}
        
        If the answer is not in the context, say "I don't have that information in your profile yet. Please upload your resume."
        """)
        
        chain = prompt | llm
        response = chain.invoke({"query": query, "context": context})
        
        state["result"] = {
            "agent": "profile",
            "answer": response.content,
            "message": "Answered from profile"
        }
        
        logger.info("✅ Profile query answered")
        
    except Exception as e:
        logger.error(f"❌ Profile query failed: {e}")
        state["result"] = {"error": str(e), "agent": "profile"}
        state["error"] = str(e)
    
    return state


def general_agent(state: GraphState) -> GraphState:
    """Handle general queries and provide stats."""
    logger.info("ℹ️  Executing general agent")
    
    try:
        from backend.utils.helpers import get_stats
        stats = get_stats()
        
        state["result"] = {
            "agent": "general",
            "stats": stats,
            "message": f"System has {stats['personal_documents']} personal docs and {stats['total_jobs']} jobs",
            "available_agents": [
                "matching", "improvement", "application",
                "interview", "mock", "salary", "resume", "profile"
            ]
        }
        
        logger.info("✅ Stats retrieved")
        
    except Exception as e:
        logger.error(f"❌ General failed: {e}")
        state["result"] = {"error": str(e), "agent": "general"}
        state["error"] = str(e)
    
    return state


def create_supervisor_graph() -> StateGraph:
    """Create the LangGraph supervisor workflow."""
    workflow = StateGraph(GraphState)
    
    workflow.add_node("router", route_query)
    workflow.add_node("matching", matching_agent)
    workflow.add_node("improvement", improvement_agent)
    workflow.add_node("application", application_agent)
    workflow.add_node("interview", interview_agent)
    workflow.add_node("mock", mock_agent)
    workflow.add_node("salary", salary_agent)
    workflow.add_node("resume", resume_agent)
    workflow.add_node("profile", profile_agent)
    workflow.add_node("general", general_agent)
    
    def route_decision(state: GraphState) -> str:
        return state["route"]
    
    workflow.set_entry_point("router")
    
    workflow.add_conditional_edges(
        "router",
        route_decision,
        {
            "matching": "matching",
            "improvement": "improvement",
            "application": "application",
            "interview": "interview",
            "mock": "mock",
            "salary": "salary",
            "resume": "resume",
            "profile": "profile",
            "general": "general"
        }
    )
    
    for agent in ["matching", "improvement", "application", "interview", "mock", "salary", "resume", "profile", "general"]:
        workflow.add_edge(agent, END)
    
    return workflow.compile()


supervisor_graph = None

def get_supervisor():
    """Get or create supervisor graph."""
    global supervisor_graph
    if supervisor_graph is None:
        supervisor_graph = create_supervisor_graph()
    return supervisor_graph


def process_query(query: str) -> Dict[str, Any]:
    """Process a user query through the supervisor."""
    logger.info(f"🚀 Processing query: {query}")
    
    graph = get_supervisor()
    
    initial_state = {
        "query": query,
        "route": "",
        "result": {},
        "error": "",
        "history": []
    }
    
    try:
        final_state = graph.invoke(initial_state)
        
        logger.info(f"✅ Query processed via {final_state.get('route')} agent")
        
        return {
            "success": True,
            "route": final_state.get("route"),
            "result": final_state.get("result"),
            "history": final_state.get("history"),
            "error": final_state.get("error")
        }
        
    except Exception as e:
        logger.error(f"❌ Query processing failed: {e}")
        return {
            "success": False,
            "error": str(e),
            "result": {}
        }
