"""Modern Premium Gradio Frontend - Multi-Agent Job Hunt System."""
import gradio as gr
import httpx
from typing import List, Dict, Any, Optional
import json
import time
from pathlib import Path
import asyncio
import websockets

import os

# API Configuration
API_URL = os.getenv("API_URL", "http://localhost:8000")
WS_URL = f"{API_URL.replace('http', 'ws')}/ws/stream"

# Premium Modern CSS Design
PREMIUM_CSS = """
/* Modern Premium Design System */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --gradient-primary: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    --gradient-success: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
    --gradient-warning: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
    --gradient-info: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
    --bg-dark: #0f172a;
    --bg-card: #1e293b;
    --text-light: #f1f5f9;
    --text-muted: #94a3b8;
    --border-color: #334155;
    --shadow-lg: 0 20px 60px rgba(0, 0, 0, 0.3);
    --shadow-md: 0 10px 30px rgba(0, 0, 0, 0.2);
}

* {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
}

body {
    background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
}

/* Container Styling */
.gradio-container {
    max-width: 1400px !important;
    margin: 0 auto !important;
    background: rgba(30, 41, 59, 0.6) !important;
    backdrop-filter: blur(10px) !important;
    border-radius: 24px !important;
    box-shadow: var(--shadow-lg) !important;
    padding: 40px !important;
}

/* Header Styling */
.app-header {
    text-align: center;
    padding: 30px 20px;
    background: var(--gradient-primary);
    border-radius: 20px;
    margin-bottom: 40px;
    box-shadow: var(--shadow-md);
}

.app-header h1 {
    color: white;
    font-size: 3rem;
    font-weight: 800;
    margin: 0;
    text-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
}

.app-header p {
    color: rgba(255, 255, 255, 0.9);
    font-size: 1.2rem;
    margin-top: 10px;
}

/* Tab Navigation */
.tab-nav {
    background: var(--bg-card) !important;
    border-radius: 16px !important;
    padding: 8px !important;
    margin-bottom: 30px !important;
    box-shadow: var(--shadow-md) !important;
}

.tab-nav button {
    border-radius: 12px !important;
    padding: 14px 28px !important;
    font-weight: 600 !important;
    font-size: 1rem !important;
    color: var(--text-muted) !important;
    background: transparent !important;
    border: none !important;
    cursor: pointer !important;
    margin: 4px !important;
}

.tab-nav button:hover {
    background: rgba(99, 102, 241, 0.1) !important;
    color: #667eea !important;
    transform: translateY(-2px);
}

.tab-nav button.selected {
    background: var(--gradient-primary) !important;
    color: white !important;
    box-shadow: 0 8px 20px rgba(102, 126, 234, 0.4) !important;
}

/* Card Styling */
.card {
    background: var(--bg-card);
    border-radius: 16px;
    padding: 24px;
    margin: 16px 0;
    box-shadow: var(--shadow-md);
    border: 1px solid var(--border-color);
}

.card:hover {
    transform: translateY(-4px);
    box-shadow: 0 20px 40px rgba(0, 0, 0, 0.4);
}

/* Input Fields */
input, textarea, select {
    background: var(--bg-dark) !important;
    border: 2px solid var(--border-color) !important;
    border-radius: 12px !important;
    color: var(--text-light) !important;
    padding: 14px 18px !important;
    font-size: 1rem !important;
}

input:focus, textarea:focus, select:focus {
    border-color: #667eea !important;
    box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.2) !important;
    outline: none !important;
}

/* Buttons */
button[class*="primary"], .primary-btn {
    background: var(--gradient-primary) !important;
    color: white !important;
    font-weight: 700 !important;
    padding: 14px 32px !important;
    border-radius: 12px !important;
    border: none !important;
    cursor: pointer !important;
    font-size: 1.05rem !important;
    box-shadow: 0 8px 20px rgba(102, 126, 234, 0.4) !important;
}

button[class*="primary"]:hover, .primary-btn:hover {
    transform: translateY(-3px) scale(1.02);
    box-shadow: 0 12px 30px rgba(102, 126, 234, 0.5) !important;
}

button[class*="primary"]:active, .primary-btn:active {
    transform: scale(0.98);
}

/* Success Message */
.success-msg {
    background: linear-gradient(135deg, #0f766e 0%, #14b8a6 100%);
    color: white;
    padding: 20px;
    border-radius: 12px;
    box-shadow: 0 8px 20px rgba(20, 184, 166, 0.3);
    border-left: 4px solid #5eead4;
}

/* Error Message */
.error-msg {
    background: linear-gradient(135deg, #991b1b 0%, #dc2626 100%);
    color: white;
    padding: 20px;
    border-radius: 12px;
    box-shadow: 0 8px 20px rgba(220, 38, 38, 0.3);
    border-left: 4px solid #fca5a5;
}

/* Info Message */
.info-msg {
    background: linear-gradient(135deg, #1e40af 0%, #3b82f6 100%);
    color: white;
    padding: 20px;
    border-radius: 12px;
    box-shadow: 0 8px 20px rgba(59, 130, 246, 0.3);
    border-left: 4px solid #93c5fd;
}

/* Stats Card */
.stat-card {
    background: var(--bg-card);
    border-radius: 16px;
    padding: 24px;
    text-align: center;
    box-shadow: var(--shadow-md);
    border: 1px solid var(--border-color);
}

.stat-card:hover {
    transform: translateY(-6px);
    box-shadow: 0 20px 40px rgba(0, 0, 0, 0.5);
}

.stat-value {
    font-size: 3rem;
    font-weight: 800;
    background: var(--gradient-primary);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 12px 0;
}

.stat-label {
    color: var(--text-muted);
    font-size: 1rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 1px;
}

/* Loading Animation */
@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.5; }
}

.loading {
    animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
}

/* Fade In Animation */
.fade-in {
    animation: fadeIn 0.5s ease-in-out;
}

@keyframes fadeIn {
    from { 
        opacity: 0; 
        transform: translateY(20px);
    }
    to { 
        opacity: 1; 
        transform: translateY(0);
    }
}

/* Scrollbar */
::-webkit-scrollbar {
    width: 12px;
}

::-webkit-scrollbar-track {
    background: var(--bg-dark);
}

::-webkit-scrollbar-thumb {
    background: var(--gradient-primary);
    border-radius: 6px;
}

::-webkit-scrollbar-thumb:hover {
    background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
}

/* Chatbot Styling */
.chatbot-container {
    background: var(--bg-dark) !important;
    border-radius: 16px !important;
    border: 2px solid var(--border-color) !important;
    box-shadow: var(--shadow-md) !important;
}

/* Job Card */
.job-card {
    background: var(--bg-card);
    border-radius: 16px;
    padding: 24px;
    margin: 16px 0;
    border-left: 4px solid #667eea;
    box-shadow: var(--shadow-md);
}

.job-card:hover {
    transform: translateX(8px);
    box-shadow: 0 20px 40px rgba(0, 0, 0, 0.4);
}

.job-title {
    color: var(--text-light);
    font-size: 1.5rem;
    font-weight: 700;
    margin-bottom: 8px;
}

.job-company {
    color: #667eea;
    font-size: 1.1rem;
    font-weight: 600;
}

.job-score {
    background: var(--gradient-success);
    color: white;
    padding: 8px 16px;
    border-radius: 8px;
    font-weight: 700;
    display: inline-block;
}

/* Badge */
.badge {
    display: inline-block;
    padding: 6px 12px;
    border-radius: 8px;
    font-size: 0.875rem;
    font-weight: 600;
    margin: 4px;
}

.badge-success {
    background: #10b981;
    color: white;
}

.badge-warning {
    background: #f59e0b;
    color: white;
}

.badge-info {
    background: #3b82f6;
    color: white;
}

/* File Upload */
.file-upload {
    background: var(--bg-card);
    border: 2px dashed var(--border-color);
    border-radius: 16px;
    padding: 40px;
    text-align: center;
    cursor: pointer;
}

.file-upload:hover {
    border-color: #667eea;
    background: rgba(102, 126, 234, 0.05);
}

/* Glass Effect */
.glass {
    background: rgba(30, 41, 59, 0.7);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(255, 255, 255, 0.1);
}
"""


# Helper Functions
def query_api(endpoint: str, method: str = "GET", data: Dict = None, files: Dict = None) -> Dict:
    """Query the FastAPI backend with retry logic and error handling."""
    url = f"{API_URL}{endpoint}"
    max_retries = 3
    
    for attempt in range(max_retries):
        try:
            with httpx.Client(timeout=30.0) as client:
                if method == "GET":
                    response = client.get(url)
                elif method == "POST":
                    if files:
                        response = client.post(url, files=files)
                    else:
                        response = client.post(url, json=data)
                else:
                    return {"success": False, "error": "Unsupported HTTP method"}
                
                response.raise_for_status()
                result = response.json()
                
                # Handle standardized API response
                if isinstance(result, dict) and "success" in result:
                    return result
                
                # Legacy format support
                return {"success": True, "data": result}
                
        except httpx.TimeoutException:
            if attempt < max_retries - 1:
                time.sleep(1)
                continue
            return {"success": False, "error": "⏱️ Request timeout. Backend might be slow."}
        except httpx.ConnectError:
            return {"success": False, "error": "🔌 Cannot connect to backend. Is it running?"}
        except httpx.HTTPStatusError as e:
            error_msg = f"HTTP {e.response.status_code}"
            try:
                error_data = e.response.json()
                error_msg = error_data.get("detail", error_msg)
            except:
                pass
            return {"success": False, "error": error_msg}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    return {"success": False, "error": "Max retries exceeded"}


# UI Components
def create_header():
    """Create premium header."""
    return f"""
<div class="app-header fade-in">
    <h1>🚀 AI Career Assistant</h1>
    <p>Your intelligent job hunt companion powered by multi-agent AI</p>
</div>
"""


def get_dashboard_stats():
    """Get and display dashboard statistics."""
    try:
        result = query_api("/stats")
        
        if not result.get("success", True):
            return f"""
<div class="error-msg fade-in">
    <h3>❌ Error Loading Stats</h3>
    <p>{result.get('error', 'Unknown error')}</p>
</div>
"""
        
        # Extract data from standardized response
        stats = result.get("data", result)
        db = stats.get("database", {})
        learning = stats.get("learning", {})
        interviews = stats.get("interviews", {})
        
        return f"""
<div class="fade-in">
    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 24px; margin: 30px 0;">
        <div class="stat-card" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
            <div style="color: white;">
                <div style="font-size: 2.5rem; margin: 10px 0;">📊</div>
                <div class="stat-value" style="-webkit-text-fill-color: white;">{db.get('personal_documents', 0)}</div>
                <div class="stat-label" style="color: rgba(255,255,255,0.9);">Personal Documents</div>
                <div style="margin-top: 16px; font-size: 1.8rem; font-weight: 700; color: rgba(255,255,255,0.95);">{db.get('total_jobs', 0)}</div>
                <div class="stat-label" style="color: rgba(255,255,255,0.9);">Jobs Available</div>
            </div>
        </div>
        
        <div class="stat-card" style="background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);">
            <div style="color: white;">
                <div style="font-size: 2.5rem; margin: 10px 0;">📚</div>
                <div class="stat-value" style="-webkit-text-fill-color: white;">{learning.get('days_completed', 0)}</div>
                <div class="stat-label" style="color: rgba(255,255,255,0.9);">Days Completed</div>
                <div style="margin-top: 16px; font-size: 1.8rem; font-weight: 700; color: rgba(255,255,255,0.95);">{learning.get('time_invested', 0)}h</div>
                <div class="stat-label" style="color: rgba(255,255,255,0.9);">Time Invested</div>
            </div>
        </div>
        
        <div class="stat-card" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
            <div style="color: white;">
                <div style="font-size: 2.5rem; margin: 10px 0;">🎯</div>
                <div class="stat-value" style="-webkit-text-fill-color: white;">{interviews.get('total', 0)}</div>
                <div class="stat-label" style="color: rgba(255,255,255,0.9);">Total Interviews</div>
                <div style="margin-top: 16px; font-size: 1.8rem; font-weight: 700; color: rgba(255,255,255,0.95);">{interviews.get('success_rate', 0)}%</div>
                <div class="stat-label" style="color: rgba(255,255,255,0.9);">Success Rate</div>
            </div>
        </div>
    </div>
    
    <div class="success-msg" style="text-align: center; margin-top: 30px;">
        <h3 style="margin: 0;">✅ System Fully Operational</h3>
        <p style="margin: 8px 0 0 0;">All backend services are running smoothly</p>
    </div>
</div>
"""
    except Exception as e:
        return f"""
<div class="error-msg fade-in">
    <h3>❌ Error</h3>
    <p>{str(e)}</p>
</div>
"""


def upload_resume_ui(file):
    """Handle resume upload with premium UI feedback."""
    if file is None:
        return """
<div class="error-msg fade-in">
    <h4>⚠️ No File Selected</h4>
    <p>Please upload a valid resume file</p>
    <ul style="margin-top: 12px; text-align: left;">
        <li>Supported formats: PDF, DOCX</li>
        <li>Maximum size: 10 MB</li>
    </ul>
</div>
"""
    
    try:
        with open(file.name, "rb") as f:
            files = {"file": (Path(file.name).name, f)}
            result = query_api("/resume/upload", method="POST", files=files)
        
        if result.get("status") == "uploaded" or result.get("success"):
            filename = result.get('filename', Path(file.name).name)
            return f"""
<div class="success-msg fade-in">
    <h3>🎉 Resume Uploaded Successfully!</h3>
    <div style="margin: 16px 0;">
        <strong>📄 File:</strong> {filename}<br>
        <p style="margin-top: 12px;">Your resume has been processed and indexed for intelligent job matching.</p>
    </div>
    <hr style="opacity: 0.3; margin: 16px 0;">
    <h4>🚀 What's Next?</h4>
    <ul style="text-align: left; margin-top: 12px;">
        <li>Ask AI about your skills and experience</li>
        <li>Find the best job matches instantly</li>
        <li>Generate personalized learning paths</li>
        <li>Practice interviews with AI coaching</li>
    </ul>
    <div style="margin-top: 16px; opacity: 0.9;">
        ✔ All AI agents now have access to your profile
    </div>
</div>
"""
        else:
            return f"""
<div class="error-msg fade-in">
    <h4>❌ Upload Failed</h4>
    <p>{result.get('detail', result.get('error', 'Unknown error'))}</p>
</div>
"""
    except Exception as e:
        return f"""
<div class="error-msg fade-in">
    <h4>❌ Error</h4>
    <p>{str(e)}</p>
</div>
"""


def match_jobs_ui(query: str, min_score: int):
    """Match jobs with premium UI display."""
    if not query.strip():
        return """
<div class="info-msg fade-in">
    <h4>💡 Enter a Job Query</h4>
    <p>Try: "Python developer", "Data scientist with ML", "Frontend React developer"</p>
</div>
"""
    
    try:
        result = query_api("/jobs/match", "POST", {
            "query": query,
            "min_score": min_score,
            "n_jobs": 10
        })
        
        if not result.get("success", True):
            return f"""
<div class="error-msg fade-in">
    <h4>❌ Search Failed</h4>
    <p>{result.get('error', 'Unknown error')}</p>
</div>
"""
        
        # Handle nested response structure
        data = result.get("data", result)
        if isinstance(data, dict):
            matches = data.get("matches", [])
        else:
            matches = []
        
        if not matches:
            return f"""
<div class="info-msg fade-in">
    <h3>🔍 No Matches Found</h3>
    <p style="margin: 16px 0;">No jobs match your criteria. Try:</p>
    <ul style="text-align: left;">
        <li>Lowering the minimum score to {max(min_score - 20, 30)}%</li>
        <li>Using broader keywords</li>
        <li>Uploading your resume first for better matching</li>
    </ul>
</div>
"""
        
        output = f"""
<div class="fade-in">
    <div style="text-align: center; margin-bottom: 30px;">
        <h2 style="background: linear-gradient(135deg, #667eea, #764ba2); -webkit-background-clip: text; -webkit-text-fill-color: transparent; font-size: 2.5rem;">
            🎯 Found {len(matches)} Perfect Matches
        </h2>
        <p style="color: #94a3b8; font-size: 1.1rem;">Showing top results for "{query}"</p>
    </div>
"""
        
        for i, match in enumerate(matches, 1):
            score = match.get('match_score', 0)
            if score >= 80:
                score_gradient = "linear-gradient(135deg, #11998e, #38ef7d)"
                score_label = "Excellent Match"
            elif score >= 60:
                score_gradient = "linear-gradient(135deg, #f093fb, #f5576c)"
                score_label = "Good Match"
            else:
                score_gradient = "linear-gradient(135deg, #4facfe, #00f2fe)"
                score_label = "Fair Match"
            
            matching_skills = match.get('matching_skills', [])[:5]
            missing_skills = match.get('missing_skills', [])[:3]
            
            output += f"""
<div class="job-card fade-in" style="animation-delay: {i * 0.1}s;">
    <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 16px;">
        <div style="flex: 1;">
            <div class="job-title">{i}. {match.get('job_title', 'Unknown Position')}</div>
            <div class="job-company">{match.get('job_company', 'Unknown Company')}</div>
            <div style="color: #64748b; margin-top: 8px;">📍 {match.get('job_location', 'Remote')}</div>
        </div>
        <div style="text-align: center;">
            <div class="job-score" style="background: {score_gradient};">
                {score}%
            </div>
            <div style="color: #94a3b8; font-size: 0.875rem; margin-top: 8px;">{score_label}</div>
        </div>
    </div>
    
    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-top: 20px; padding-top: 20px; border-top: 1px solid #334155;">
        <div>
            <div style="color: #10b981; font-weight: 700; margin-bottom: 8px;">✅ Your Matching Skills</div>
            <div style="display: flex; flex-wrap: wrap; gap: 8px;">
                {"".join([f'<span class="badge badge-success">{skill}</span>' for skill in matching_skills]) if matching_skills else '<span style="color: #64748b;">None found</span>'}
            </div>
        </div>
        <div>
            <div style="color: #f59e0b; font-weight: 700; margin-bottom: 8px;">📚 Skills to Learn</div>
            <div style="display: flex; flex-wrap: wrap; gap: 8px;">
                {"".join([f'<span class="badge badge-warning">{skill}</span>' for skill in missing_skills]) if missing_skills else '<span style="color: #64748b;">None</span>'}
            </div>
        </div>
    </div>
</div>
"""
        
        output += "</div>"
        return output
        
    except Exception as e:
        return f"""
<div class="error-msg fade-in">
    <h4>❌ Error</h4>
    <p>{str(e)}</p>
</div>
"""


def chat_with_ai(message: str, history):
    """Chat with AI assistant."""
    if not message.strip():
        return history
    
    if history is None:
        history = []
    
    # Add user message
    history.append({"role": "user", "content": message})
    history.append({"role": "assistant", "content": "🤖 Thinking..."})
    
    try:
        result = query_api("/query", "POST", {"query": message})
        
        if result.get("success", True):
            # Extract data from nested structure
            data = result.get("data", result.get("result", {}))
            agent = result.get("route", data.get("route", "Assistant"))
            
            # Build response from various possible fields
            if isinstance(data, dict):
                answer = data.get('answer', data.get('roadmap_title', data.get('message', '')))
                if not answer and 'days' in data:
                    # Learning roadmap
                    answer = f"**{data.get('roadmap_title', 'Learning Plan')}**\n\n"
                    answer += f"Duration: {data.get('days', 30)} days\n"
                    answer += f"Skills to learn: {', '.join(data.get('skills', []))}\n\n"
                    if 'daily_plan' in data:
                        answer += "I've created a personalized learning roadmap for you!\n\n"
                        for day, task in list(data['daily_plan'].items())[:5]:
                            answer += f"• {day}: {task}\n"
                        answer += "\n...and more!"
                elif not answer:
                    answer = json.dumps(data, indent=2)
            else:
                answer = str(data)
            
            response = f"**🤖 {agent.upper()} Agent**\n\n{answer}"
        else:
            response = f"❌ **Error:** {result.get('error', 'Unknown error')}\n\n💡 Make sure your resume is uploaded for personalized responses."
        
        history[-1]["content"] = response
        return history
        
    except Exception as e:
        history[-1]["content"] = f"❌ **Error:** {str(e)}"
        return history


def export_summary_ui():
    """Export job hunt summary."""
    try:
        result = query_api("/stats")
        stats = result.get("data", result)
        
        summary = f"""# 📊 Your Job Hunt Summary

## Database Stats
- Personal Documents: {stats.get('database', {}).get('personal_documents', 0)}
- Jobs Available: {stats.get('database', {}).get('total_jobs', 0)}

## Learning Progress
- Days Completed: {stats.get('learning', {}).get('days_completed', 0)}
- Time Invested: {stats.get('learning', {}).get('time_invested', 0)} hours

## Interview Performance
- Total Interviews: {stats.get('interviews', {}).get('total', 0)}
- Success Rate: {stats.get('interviews', {}).get('success_rate', 0)}%

---
Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}
"""
        
        filename = f"job_hunt_summary_{time.strftime('%Y%m%d_%H%M%S')}.md"
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(summary)
        
        return f"""
<div class="success-msg fade-in">
    <h3>✅ Summary Exported!</h3>
    <p><strong>File:</strong> {filename}</p>
    <div style="margin-top: 16px; padding: 16px; background: rgba(0,0,0,0.2); border-radius: 8px;">
        <pre style="color: white; margin: 0;">{summary}</pre>
    </div>
</div>
"""
    except Exception as e:
        return f"""
<div class="error-msg">
    <h4>❌ Error</h4>
    <p>{str(e)}</p>
</div>
"""


# Build Premium UI
def build_premium_ui():
    """Build the premium Gradio interface."""
    
    with gr.Blocks(title="AI Career Assistant") as app:
        # Inject CSS
        gr.HTML(f"<style>{PREMIUM_CSS}</style>")
        
        # Header
        gr.HTML(create_header())
        
        with gr.Tabs() as tabs:
            # Dashboard Tab
            with gr.Tab("📊 Dashboard", id=0):
                gr.HTML("""
                <div class="card fade-in">
                    <h2 style="color: #f1f5f9; margin-bottom: 16px;">System Overview</h2>
                    <p style="color: #94a3b8;">Real-time statistics and system status</p>
                </div>
                """)
                dashboard_output = gr.HTML(get_dashboard_stats())
                refresh_btn = gr.Button("🔄 Refresh Stats", variant="primary", size="lg")
                refresh_btn.click(get_dashboard_stats, outputs=dashboard_output)
            
            # Job Matching Tab
            with gr.Tab("🎯 Job Matching", id=1):
                gr.HTML("""
                <div class="card fade-in">
                    <h2 style="color: #f1f5f9; margin-bottom: 16px;">Find Your Perfect Job</h2>
                    <p style="color: #94a3b8;">AI-powered job matching based on your profile</p>
                </div>
                """)
                
                with gr.Row():
                    with gr.Column(scale=3):
                        job_query = gr.Textbox(
                            label="🔍 Job Title or Description",
                            placeholder="e.g., Python developer, Data Scientist with ML experience...",
                            lines=2
                        )
                    with gr.Column(scale=1):
                        min_score = gr.Slider(
                            label="🎯 Minimum Match Score",
                            minimum=0,
                            maximum=100,
                            value=70,
                            step=5
                        )
                
                match_btn = gr.Button("🚀 Find Matching Jobs", variant="primary", size="lg")
                match_output = gr.HTML()
                match_btn.click(match_jobs_ui, inputs=[job_query, min_score], outputs=match_output)
            
            # AI Assistant Tab
            with gr.Tab("💬 AI Assistant", id=2):
                gr.HTML("""
                <div class="card fade-in">
                    <h2 style="color: #f1f5f9; margin-bottom: 16px;">Chat with Your AI Career Coach</h2>
                    <div style="background: linear-gradient(135deg, #667eea, #764ba2); padding: 16px; border-radius: 12px; margin: 16px 0;">
                        <strong style="color: white;">✨ Features:</strong><br>
                        <span style="color: rgba(255,255,255,0.9);">
                        • Personalized career advice<br>
                        • Job search strategies<br>
                        • Resume optimization tips<br>
                        • Interview preparation
                        </span>
                    </div>
                </div>
                """)
                
                chatbot = gr.Chatbot(
                    height=500,
                    show_label=False,
                    type="messages"
                )
                msg = gr.Textbox(
                    label="Your Message",
                    placeholder="Ask me anything about your career...",
                    lines=2
                )
                
                with gr.Row():
                    send_btn = gr.Button("📤 Send", variant="primary", size="lg", scale=2)
                    clear_btn = gr.Button("🗑️ Clear Chat", size="lg", scale=1)
                
                send_btn.click(chat_with_ai, inputs=[msg, chatbot], outputs=chatbot)
                msg.submit(chat_with_ai, inputs=[msg, chatbot], outputs=chatbot)
                clear_btn.click(lambda: [], outputs=chatbot)
            
            # Resume & Data Tab
            with gr.Tab("📄 Resume & Data", id=3):
                gr.HTML("""
                <div class="card fade-in">
                    <h2 style="color: #f1f5f9; margin-bottom: 16px;">Manage Your Profile</h2>
                    <p style="color: #94a3b8;">Upload your resume and manage your data</p>
                </div>
                """)
                
                with gr.Row():
                    with gr.Column():
                        gr.HTML("<h3 style='color: #f1f5f9;'>📤 Upload Resume</h3>")
                        resume_file = gr.File(
                            label="Choose your resume (PDF or DOCX)",
                            file_types=[".pdf", ".docx"]
                        )
                        upload_btn = gr.Button("🚀 Upload & Process", variant="primary", size="lg")
                        upload_output = gr.HTML()
                        upload_btn.click(upload_resume_ui, inputs=resume_file, outputs=upload_output)
                    
                    with gr.Column():
                        gr.HTML("<h3 style='color: #f1f5f9;'>📊 Export Data</h3>")
                        export_btn = gr.Button("💾 Export Summary", variant="secondary", size="lg")
                        export_output = gr.HTML()
                        export_btn.click(export_summary_ui, outputs=export_output)
        
        # Footer
        gr.HTML("""
        <div style="text-align: center; margin-top: 40px; padding: 24px; background: linear-gradient(135deg, #667eea, #764ba2); border-radius: 16px;">
            <p style="color: white; font-size: 1.1rem; margin: 0;">
                <strong>🚀 Powered by Multi-Agent AI System</strong><br>
                <span style="opacity: 0.9;">Built with FastAPI, LangChain & ChromaDB</span>
            </p>
        </div>
        """)
    
    return app


if __name__ == "__main__":
    print("\n" + "="*60)
    print("  🎨 Starting Premium AI Career Assistant")
    print("="*60)
    print("\n✨ Features:")
    print("   • Modern premium dark theme")
    print("   • Smooth animations & transitions")  
    print("   • Intelligent job matching")
    print("   • AI-powered career coaching")
    print("   • Resume analysis & optimization")
    print("\n🌐 Access UI at: http://localhost:7860")
    print("="*60 + "\n")
    
    app = build_premium_ui()
    app.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        show_error=True
    )
