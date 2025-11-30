"""Self-Improvement Agent - Personalized learning roadmaps and progress tracking."""
from typing import List, Dict, Any, Optional
import logging
import json
from datetime import datetime, timedelta

from langchain_core.prompts import ChatPromptTemplate

from backend.database.chroma.client import chroma_client
from backend.database.chroma.resume_store import get_llm, add_learning_to_personal
from backend.config.settings import settings

logger = logging.getLogger(__name__)


# LLM Prompt for Learning Roadmap
ROADMAP_PROMPT = """You are an expert technical mentor creating a personalized learning roadmap.

**Student Profile:**
{personal_context}

**Skills to Learn:**
{target_skills}

**Current Level:** {experience_level}
**Target Role:** {target_role}
**Time Available:** {duration_days} days

IMPORTANT: Return ONLY a valid JSON object with NO additional text or markdown formatting.

Create a detailed, day-by-day learning plan using FREE resources.

Return this exact JSON structure:
{{
  "roadmap_title": "30-Day DSA & System Design Mastery",
  "total_days": 30,
  "difficulty": "Intermediate",
  "daily_hours": 2,
  "days": [
    {{
      "day": 1,
      "topic": "Arrays & Hashing Basics",
      "focus": "Understand array operations and hash map usage",
      "theory": ["GeeksforGeeks Arrays Tutorial", "NeetCode Arrays Introduction"],
      "practice": ["LeetCode #1 Two Sum", "LeetCode #217 Contains Duplicate"],
      "resources": ["https://neetcode.io/roadmap", "Striver A2Z Sheet - Arrays"],
      "time_estimate": "2 hours",
      "mini_project": "",
      "checkpoint": "Solve 3 easy array problems"
    }}
  ],
  "milestones": [
    {{"week": 1, "goal": "Master Arrays and Strings", "assessment": "Solve 15 problems"}},
    {{"week": 2, "goal": "Learn LinkedList and Trees", "assessment": "Implement basic data structures"}}
  ],
  "resources_summary": {{
    "primary": ["Striver A2Z DSA Sheet", "NeetCode 150", "GeeksforGeeks"],
    "practice": ["LeetCode", "HackerRank", "CodeChef"],
    "system_design": ["ByteByteGo YouTube", "Gaurav Sen", "System Design Primer GitHub"]
  }}
}}

FREE Resources to use:
- **DSA**: Striver's A2Z DSA Sheet, NeetCode 150, GeeksforGeeks, LeetCode (free)
- **System Design**: ByteByteGo (free videos), Gaurav Sen YouTube, System Design Primer (GitHub)
- **Coding Practice**: LeetCode, HackerRank, CodeChef, Codeforces
- **Projects**: FreeCodeCamp, The Odin Project, Build your own X
- **ML/AI**: Kaggle, fast.ai, Google ML Crash Course, Andrew Ng Coursera

Make it practical, achievable, and progressive. Return only the JSON:"""


# Daily Progress Prompt
PROGRESS_ANALYSIS_PROMPT = """Analyze learning progress and provide feedback.

**Original Plan:**
Topic: {topic}
Focus: {focus}
Practice: {practice_tasks}

**Student Report:**
{progress_report}

Return JSON with feedback:
{{
  "completed": true/false,
  "completion_percentage": 85,
  "strengths": ["Good understanding of concept X"],
  "areas_to_improve": ["Practice more edge cases"],
  "next_steps": ["Move to Day 2", "Review topic Y"],
  "encouragement": "Great progress! Keep it up!"
}}

Return only JSON:"""


def generate_learning_roadmap(
    target_skills: List[str],
    experience_level: str = "Fresher",
    target_role: str = "SDE",
    duration_days: int = 30,
    user_id: str = "default_user"
) -> Dict[str, Any]:
    """Generate personalized learning roadmap based on skill gaps."""
    logger.info(f"📚 Generating {duration_days}-day learning roadmap for: {', '.join(target_skills)}")
    
    query = f"my current skills and experience relevant to {', '.join(target_skills)}"
    personal_results = chroma_client.query_personal(query, n_results=5)
    personal_context = "\n".join(personal_results['documents'][0]) if personal_results['documents'][0] else "No profile data"
    
    llm = get_llm()
    prompt = ChatPromptTemplate.from_template(ROADMAP_PROMPT)
    chain = prompt | llm
    
    response = chain.invoke({
        "personal_context": personal_context[:1000],
        "target_skills": ", ".join(target_skills),
        "experience_level": experience_level,
        "target_role": target_role,
        "duration_days": duration_days
    })
    
    try:
        content = response.content
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        roadmap = json.loads(content)
        
        roadmap['created_at'] = datetime.now().isoformat()
        roadmap['user_id'] = user_id
        roadmap['target_skills'] = target_skills
        roadmap['status'] = 'active'
        roadmap['current_day'] = 1
        roadmap['progress'] = []
        
        roadmap_summary = (
            f"Learning Roadmap: {roadmap.get('roadmap_title', 'Custom Plan')}\n"
            f"Duration: {duration_days} days\n"
            f"Skills: {', '.join(target_skills)}\n"
            f"Level: {experience_level}\n"
            f"Created: {datetime.now().strftime('%Y-%m-%d')}"
        )
        
        add_learning_to_personal(
            roadmap_summary,
            category="learning_roadmap",
            user_id=user_id
        )
        
        logger.info(f"✅ Generated {duration_days}-day roadmap: {roadmap.get('roadmap_title')}")
        return roadmap
        
    except json.JSONDecodeError as e:
        logger.error(f"❌ Failed to parse roadmap JSON: {e}")
        return create_fallback_roadmap(target_skills, duration_days, experience_level)


def create_fallback_roadmap(skills: List[str], days: int, level: str) -> Dict[str, Any]:
    """Create a basic fallback roadmap if LLM fails."""
    logger.warning("Creating fallback roadmap")
    
    daily_plan = []
    topics = skills * (days // len(skills) + 1)
    
    for day in range(1, days + 1):
        topic = topics[day - 1] if day - 1 < len(topics) else skills[0]
        daily_plan.append({
            "day": day,
            "topic": f"{topic} - Day {day}",
            "focus": f"Study {topic} fundamentals",
            "theory": ["Online tutorials", "Documentation"],
            "practice": ["Practice problems", "Coding exercises"],
            "resources": ["GeeksforGeeks", "LeetCode"],
            "time_estimate": "2 hours",
            "mini_project": "" if day < days - 5 else f"Mini project using {topic}",
            "checkpoint": f"Complete {day} of {days}"
        })
    
    return {
        "roadmap_title": f"{days}-Day {', '.join(skills)} Learning Plan",
        "total_days": days,
        "difficulty": level,
        "daily_hours": 2,
        "days": daily_plan,
        "milestones": [],
        "resources_summary": {
            "primary": ["Striver A2Z Sheet", "NeetCode 150", "GeeksforGeeks"],
            "practice": ["LeetCode", "HackerRank"],
            "system_design": ["ByteByteGo", "Gaurav Sen"]
        },
        "status": "active",
        "current_day": 1
    }


def log_daily_progress(
    day_number: int,
    topic: str,
    completed: bool = True,
    notes: str = "",
    problems_solved: List[str] = None,
    time_spent: int = 0,
    user_id: str = "default_user"
) -> Dict[str, Any]:
    """Log progress for a specific day of learning."""
    if problems_solved is None:
        problems_solved = []
    
    progress_entry = {
        "day": day_number,
        "topic": topic,
        "completed": completed,
        "completion_date": datetime.now().isoformat(),
        "notes": notes,
        "problems_solved": problems_solved,
        "time_spent_minutes": time_spent,
        "user_id": user_id
    }
    
    progress_text = (
        f"Day {day_number} Progress - {topic}\n"
        f"Status: {'✅ Completed' if completed else '⏳ In Progress'}\n"
        f"Time Spent: {time_spent} minutes\n"
    )
    
    if problems_solved:
        progress_text += f"Problems Solved: {', '.join(problems_solved)}\n"
    
    if notes:
        progress_text += f"Notes: {notes}\n"
    
    add_learning_to_personal(
        progress_text,
        category="daily_progress",
        user_id=user_id
    )
    
    logger.info(f"✅ Logged Day {day_number} progress: {topic}")
    
    return progress_entry


def get_learning_stats(user_id: str = "default_user") -> Dict[str, Any]:
    """Get learning statistics and progress summary."""
    progress_results = chroma_client.query_personal(
        "daily progress learning completed",
        n_results=50
    )
    
    roadmap_results = chroma_client.query_personal(
        "learning roadmap",
        n_results=10
    )
    
    total_days_completed = 0
    total_time_spent = 0
    
    if progress_results['documents'][0]:
        for doc in progress_results['documents'][0]:
            if "✅ Completed" in doc:
                total_days_completed += 1
            if "Time Spent:" in doc:
                try:
                    time_str = doc.split("Time Spent:")[1].split("minutes")[0].strip()
                    total_time_spent += int(time_str)
                except:
                    pass
    
    return {
        "total_days_completed": total_days_completed,
        "total_time_spent_hours": round(total_time_spent / 60, 1),
        "active_roadmaps": len(roadmap_results['documents'][0]) if roadmap_results['documents'][0] else 0,
        "recent_progress": progress_results['documents'][0][:5] if progress_results['documents'][0] else []
    }


def get_next_steps(user_id: str = "default_user") -> Dict[str, Any]:
    """Get recommended next steps based on progress."""
    stats = get_learning_stats(user_id)
    recent_progress = stats['recent_progress']
    
    if not recent_progress:
        return {
            "message": "Start your learning journey!",
            "suggestions": [
                "Create a learning roadmap with generate_learning_roadmap()",
                "Identify skill gaps from job matching",
                "Set daily learning goals"
            ]
        }
    
    last_day = stats['total_days_completed']
    
    return {
        "current_day": last_day + 1,
        "days_completed": last_day,
        "total_time_invested": f"{stats['total_time_spent_hours']} hours",
        "next_action": f"Continue with Day {last_day + 1}",
        "motivation": "Keep up the great work! Consistency is key! 🚀"
    }
