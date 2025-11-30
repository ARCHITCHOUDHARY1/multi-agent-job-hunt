# 📱 Multi-Agent Job Hunt System - Complete UI Usage Guide

> **Step-by-Step Walkthrough with Screenshots**  
> Last Updated: November 22, 2024

---

## 🚀 Table of Contents

1. [Getting Started](#getting-started)
2. [Dashboard Overview](#1-dashboard-overview)
3. [Job Matching Feature](#2-job-matching-feature)
4. [AI Career Assistant](#3-ai-career-assistant)
5. [Resume Management](#4-resume-management)
6. [Tips & Best Practices](#tips--best-practices)

---

## Getting Started

### Prerequisites
- Backend running on `http://localhost:8000`
- Frontend running on `http://localhost:7860`
- Redis server active

### Access the Application
Open your web browser and navigate to: **http://localhost:7860**

---

## 1. 📊 Dashboard Overview

The Dashboard is the first thing you see when you open the application. It provides a real-time overview of your job hunting system.

### Step 1.1: View Dashboard

When you first load the application, you'll see:

![Dashboard Overview](file:///C:/Users/hp/.gemini/antigravity/brain/42e75420-012f-4388-b91d-599a0f87dce4/walkthrough_dashboard_overview_1763750957418.png)

**What you see:**
- ✨ **System Status**: Shows "System Fully Operational"
- 📁 **Documents Database**: Number of stored resumes and documents
- 💼 **Jobs Database**: Total jobs in your database
- 📚 **Learning Progress**: Your learning roadmaps and progress
- 🎯 **Interview Stats**: Interview preparation statistics

### Step 1.2: Refresh Statistics

Click the **"🔄 Refresh Stats"** button to get the latest data:

![Dashboard After Refresh](file:///C:/Users/hp/.gemini/antigravity/brain/42e75420-012f-4388-b91d-599a0f87dce4/walkthrough_dashboard_refreshed_1763751059876.png)

**Purpose**: 
- Updates all metrics in real-time
- Syncs with database
- Shows current system status

---

## 2. 🎯 Job Matching Feature

The Job Matching feature uses AI to match your resume with jobs based on semantic similarity.

### Step 2.1: Navigate to Job Matching Tab

Click on **"💼 Job Matching"** tab at the top.

![Job Matching Empty](file:///C:/Users/hp/.gemini/antigravity/brain/42e75420-012f-4388-b91d-599a0f87dce4/walkthrough_job_matching_empty_1763751132563.png)

**What you see:**
- Job description/title input field
- Minimum match score slider (0-100%)
- "Find Matching Jobs" button
- Clean, gradient card interface

### Step 2.2: Enter Job Query

1. **Type your desired job** in the text field
   - Example: "Python Developer"
   
2. **Set minimum match score** using the slider
   - Recommended: 70% for precise matches
   - Lower values (50-60%) for broader results

![Job Matching Filled](file:///C:/Users/hp/.gemini/antigravity/brain/42e75420-012f-4388-b91d-599a0f87dce4/walkthrough_job_matching_filled_1763751168183.png)

**Tips:**
- Be specific with job titles for better matches
- Higher scores = more precise matches
- Lower scores = more opportunities

### Step 2.3: View Match Results

Click **"🚀 Find Matching Jobs"** and wait for results:

![Job Matching Results](file:///C:/Users/hp/.gemini/antigravity/brain/42e75420-012f-4388-b91d-599a0f87dce4/walkthrough_job_matching_results_1763751238794.png)

**Results Display:**
- ✅ **Match Score**: Percentage match with your resume
- 💡 **Your Matching Skills**: Skills you have that match
- 📝 **Skills to Learn**: Gap analysis - what you need
- 📍 **Job Details**: Company, location, description

**No Matches Found?**
The system will show helpful suggestions:
- Lower the minimum score
- Use broader keywords
- Upload your resume first

---

## 3. 💬 AI Career Assistant

Your personal AI career coach powered by multiple specialized agents.

### Step 3.1: Open AI Assistant Tab

Click on **"💬 AI Assistant"** tab.

![AI Assistant Empty](file:///C:/Users/hp/.gemini/antigravity/brain/42e75420-012f-4388-b91d-599a0f87dce4/walkthrough_ai_assistant_empty_1763751302651.png)

**Features Highlighted:**
- ✨ Personalized career advice
- 🔍 Job search strategies
- 📄 Resume optimization tips
- 🎯 Interview preparation

### Step 3.2: Ask a Question

Type your question in the message box and click **"📤 Send"**.

**Example Query:**
"What are the top skills for a software engineer?"

![AI Assistant With Query](file:///C:/Users/hp/.gemini/antigravity/brain/42e75420-012f-4388-b91d-599a0f87dce4/walkthrough_ai_assistant_filled_1763751358129.png)

**Question Ideas:**
- "What skills do I need for a data scientist role?"
- "How can I prepare for technical interviews?"
- "Create a learning plan for React development"
- "What are the salary expectations for DevOps?"

### Step 3.3: Get AI Response

The AI will think and respond with detailed, personalized advice:

![AI Assistant Response](file:///C:/Users/hp/.gemini/antigravity/brain/42e75420-012f-4388-b91d-599a0f87dce4/walkthrough_ai_assistant_response_1763751425432.png)

**What the AI provides:**
- 🤖 **Agent Type**: Shows which specialized agent answered
  - SEARCH Agent: Job searching
  - MATCH Agent: Resume matching
  - IMPROVEMENT Agent: Learning plans
  - INTERVIEW Agent: Interview prep
- 📝 **Detailed Answer**: Comprehensive, actionable advice
- 💡 **Personalized**: Based on your resume (if uploaded)

**Response Features:**
- Markdown formatted for readability
- Bullet points and structure
- Actionable recommendations
- Context-aware responses

---

## 4. 📄 Resume Management

Upload your resume for personalized job matching and AI assistance.

### Step 4.1: Navigate to Resume & Data Tab

Click on **"📄 Resume & Data"** tab.

![Resume Upload Interface](file:///C:/Users/hp/.gemini/antigravity/brain/42e75420-012f-4388-b91d-599a0f87dce4/walkthrough_resume_upload_1763751518644.png)

**Upload Section:**
- 📤 **Drag & Drop or Click** to upload
- ✅ **Supported Formats**: PDF, DOCX
- 🔒 **Secure**: Files processed locally

### Step 4.2: Upload Your Resume

**How to Upload:**
1. Click on the upload area
2. Select your resume file (PDF or DOCX)
3. Wait for processing
4. See success message

**What Happens:**
- 🔍 **Automatic Parsing**: Extracts text from your resume
- 🧠 **Vector Embedding**: Creates semantic representation
- 💾 **Database Storage**: Saved in ChromaDB for matching
- 🏷️ **Skill Extraction**: Identifies your skills automatically

### Step 4.3: Export Career Summary

Scroll down to see the export section:

![Resume Export](file:///C:/Users/hp/.gemini/antigravity/brain/42e75420-012f-4388-b91d-599a0f87dce4/walkthrough_resume_export_1763751556608.png)

**Export Features:**
- 📊 **Career Summary**: AI-generated overview
- 📋 **Skills List**: All your skills organized
- 📈 **Progress Report**: Learning and interview stats
- 💾 **Download**: Export as markdown file

---

## 💡 Tips & Best Practices

### For Better Job Matching
1. ✅ **Upload Your Resume First**: Essential for accurate matching
2. 🎯 **Be Specific**: Use exact job titles when possible
3. 📊 **Adjust Score**: Start with 70%, lower if needed
4. 🔄 **Refresh Often**: New jobs added regularly

### For AI Assistant
1. 💬 **Ask Clear Questions**: Be specific about what you need
2. 🎯 **Context Matters**: Upload resume for personalized answers
3. 📝 **Follow Up**: Ask follow-up questions for clarity
4. 🔍 **Explore Agents**: Different questions route to different specialists

### For Resume Management
1. 📄 **PDF Preferred**: Better text extraction than DOCX
2. 📝 **Keep Updated**: Re-upload when you gain new skills
3. 🎯 **Detailed Resume**: More details = better matches
4. 🔄 **Regular Updates**: Update every 2-3 months

---

## 🎨 UI Features

### Premium Dark Theme
- 🌙 **Easy on Eyes**: Comfortable dark mode
- ✨ **Smooth Animations**: Fade-ins and transitions
- 🎨 **Gradient Accents**: Professional purple/blue gradients
- 📱 **Responsive**: Works on all screen sizes

### Navigation
- ⚡ **Fast Tabs**: Instant switching between features
- 🔄 **Auto-Refresh**: Real-time updates
- 💾 **State Preservation**: Your data persists across tabs
- 🎯 **Intuitive Layout**: Everything where you expect it

---

## 🚀 Workflow Example

### Complete Job Search Workflow

**1. Setup (One-time)**
```
Dashboard → Resume & Data → Upload Resume ✅
```

**2. Find Jobs**
```
Job Matching → Enter "Software Engineer" → Set score 70% → Search
```

**3. Get Help**
```
AI Assistant → "How to prepare for software engineering interviews?" → Get roadmap
```

**4. Track Progress**
```
Dashboard → View stats → See learning progress
```

**5. Refine Search**
```
Job Matching → Adjust score → "Python Developer" → Find matches
```

---

## ⚙️ System Requirements

- **Browser**: Chrome, Firefox, Safari, Edge (latest versions)
- **Screen**: Minimum 1024x768 (responsive to all sizes)
- **Internet**: Required for AI responses and job search
- **Backend**: Must be running on localhost:8000
- **Redis**: Must be active for caching

---

## 🎯 Feature Summary

| Feature | Purpose | Key Benefit |
|---------|---------|-------------|
| 📊 **Dashboard** | System overview | Quick status check |
| 💼 **Job Matching** | Find relevant jobs | AI-powered matching |
| 💬 **AI Assistant** | Get career advice | Personalized guidance |
| 📄 **Resume Management** | Upload/analyze resume | Better matches |

---

## 🆘 Troubleshooting

### "No Matches Found"
- ✅ Upload your resume first
- 📉 Lower the minimum score
- 🔍 Try broader search terms

### AI Not Responding
- ✅ Check backend is running
- 🔑 Verify API keys in `.env`
- 🔄 Try refreshing the page

### Upload Failed
- ✅ Check file format (PDF/DOCX only)
- 📏 File size under 10MB
- 🔄 Try again or use different file

---

## 📚 Additional Resources

- **Full Documentation**: See [docs/COMPLETE_GUIDE.md](../docs/COMPLETE_GUIDE.md)
- **API Reference**: http://localhost:8000/docs
- **GitHub Issues**: Report bugs and request features

---

## ✅ Success Checklist

Before you start using the system, ensure:

- [x] Backend running (check http://localhost:8000/docs)
- [x] Frontend loaded (http://localhost:7860)
- [x] Redis active (`redis-cli ping` returns PONG)
- [x] API keys configured in `.env`
- [x] Resume uploaded for best results

---

**Ready to find your dream job? Start with the Dashboard! 🚀**

---

*UI Guide v2.0 - November 2024*
