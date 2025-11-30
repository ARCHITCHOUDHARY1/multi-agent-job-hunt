# Multi-Agent Job Hunt System - Complete Documentation

**Version:** 3.0.0  
**Date:** November 23, 2025  
**Architecture:** Microservices with Docker  
**AI Framework:** LangChain + LangGraph

---

## Table of Contents

1. [System Overview](#system-overview)
2. [Architecture](#architecture)
3. [Directory Structure](#directory-structure)
4. [Backend Components](#backend-components)
5. [Frontend Components](#frontend-components)
6. [Database Layer](#database-layer)
7. [Agent System](#agent-system)
8. [API Endpoints](#api-endpoints)
9. [Workflow Diagrams](#workflow-diagrams)
10. [Testing & Verification](#testing--verification)
11. [Deployment](#deployment)
12. [Configuration](#configuration)

---

## 1. System Overview

### Purpose
An AI-powered job hunting automation system that uses multiple specialized agents to help candidates find jobs, prepare applications, learn new skills, and ace interviews.

### Key Features
- **Resume Analysis**: Parse and extract structured data from resumes using LLMs
- **Intelligent Job Scraping**: Search jobs across multiple platforms via SerpAPI
- **Smart Job Matching**: Match user profile to jobs with scoring algorithm
- **Learning Roadmaps**: Generate personalized study plans for skill gaps
- **Application Generation**: Auto-create cover letters, resumes, and emails
- **Interview Preparation**: Parse interview emails and generate prep materials
- **Mock Interviews**: AI-generated practice questions
- **Salary Negotiation**: Data-driven compensation guidance

### Technology Stack
- **Backend**: FastAPI (Python 3.11)
- **Frontend**: Gradio (Web UI)
- **AI/LLM**: LangChain, LangGraph, Groq API (Llama 3.3)
- **Vector DB**: ChromaDB (for RAG)
- **Cache**: Redis
- **Reverse Proxy**: Nginx
- **Containerization**: Docker + Docker Compose
- **Task Queue**: Celery (for async processing)

---

## 2. Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                          │
│                    (Gradio Web UI - Port 7860)                  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    NGINX REVERSE PROXY                          │
│                      (Port 80/443)                              │
│  - Load Balancing                                               │
│  - SSL Termination                                              │
│  - Request Routing                                              │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      FASTAPI BACKEND                            │
│                        (Port 8000)                              │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              LANGGRAPH SUPERVISOR                       │   │
│  │  (Intelligent Query Router - Multi-Agent Orchestrator)  │   │
│  └──────────┬──────────────────────────────────────────────┘   │
│             │                                                   │
│  ┌──────────▼──────────────────────────────────────────────┐   │
│  │                    SPECIALIZED AGENTS                    │   │
│  │  ┌──────────┬──────────┬──────────┬──────────────────┐  │   │
│  │  │ Profile  │ Matching │ Learning │ Application ...  │  │   │
│  │  │  Agent   │  Agent   │  Agent   │     Agent        │  │   │
│  │  └──────────┴──────────┴──────────┴──────────────────┘  │   │
│  └─────────────────────────────────────────────────────────┘   │
└────────────────────────────┬───────────┬────────────────────────┘
                             │           │
         ┌───────────────────┴─────┐     │
         ▼                         ▼     ▼
┌──────────────────┐    ┌──────────────────────┐
│   CHROMADB       │    │      REDIS CACHE     │
│  (Vector Store)  │    │   (Session/Stats)    │
│  - Personal Data │    │                      │
│  - Job Listings  │    │                      │
└──────────────────┘    └──────────────────────┘
         ▲
         │
         │
┌────────┴──────────┐
│   EXTERNAL APIs   │
│  - Groq (LLM)     │
│  - SerpAPI (Jobs) │
│  - HuggingFace    │
└───────────────────┘
```

### Data Flow

1. **User → Frontend**: User interacts with Gradio UI
2. **Frontend → API**: HTTP requests to FastAPI backend
3. **API → Supervisor**: Query routed to LangGraph supervisor
4. **Supervisor → Agent**: Intelligent routing to specialized agent
5. **Agent → LLM/DB**: Agent processes using LLM + ChromaDB
6. **Agent → Response**: Structured response back to user

---

## 3. Directory Structure

```
d:/Multi-Agent Job Hunt System/
│
├── backend/                    # Backend application code
│   ├── agents/                 # Specialized AI agents
│   │   ├── application.py      # Job application generator
│   │   ├── bonus.py            # Mock interview, salary, ATS
│   │   ├── improvement.py      # Learning roadmap generator
│   │   ├── interview.py        # Interview prep agent
│   │   ├── matcher.py          # Job matching algorithm
│   │   └── scraper.py          # Multi-platform job scraper
│   │
│   ├── api/                    # FastAPI REST API
│   │   ├── main.py             # App initialization
│   │   ├── routes/             # API endpoints
│   │   │   ├── applications.py # Application endpoints
│   │   │   ├── bonus.py        # Bonus feature endpoints
│   │   │   ├── general.py      # General/stats endpoints
│   │   │   ├── interviews.py   # Interview endpoints
│   │   │   ├── jobs.py         # Job search endpoints
│   │   │   ├── learning.py     # Learning roadmap endpoints
│   │   │   ├── monitoring.py   # System monitoring
│   │   │   ├── resume.py       # Resume upload/processing
│   │   │   ├── supervisor.py   # Query routing endpoint
│   │   │   ├── tasks.py        # Background task endpoints
│   │   │   └── websockets.py   # WebSocket streaming
│   │   │
│   │   ├── schemas/            # Request/response models
│   │   ├── middleware/         # Custom middleware
│   │   ├── cache.py            # Redis caching logic
│   │   └── error_handler.py    # Global error handling
│   │
│   ├── config/                 # Configuration management
│   │   └── settings.py         # Environment-based settings
│   │
│   ├── database/               # Database layer
│   │   ├── chroma/             # ChromaDB operations
│   │   │   ├── client.py       # ChromaDB client (sync)
│   │   │   ├── async_client.py # ChromaDB client (async)
│   │   │   ├── resume_store.py # Personal data storage
│   │   │   ├── job_store.py    # Job listings storage
│   │   │   └── async_*.py      # Async versions
│   │   │
│   │   ├── postgres/           # PostgreSQL (future use)
│   │   ├── redis/              # Redis operations
│   │   ├── db_config.py        # Database initialization
│   │   └── sync_manager.py     # DB sync utilities
│   │
│   ├── monitoring/             # System monitoring
│   │   └── monitor.py          # Metrics collection
│   │
│   ├── scrapers/               # Job scraping logic
│   │   └── serpapi.py          # SerpAPI integration
│   │
│   ├── security/               # Security layer
│   │   ├── auth.py             # JWT authentication
│   │   ├── env_validator.py    # Environment validation
│   │   └── file_validator.py   # File upload security
│   │
│   ├── supervisor/             # LangGraph orchestrator
│   │   └── supervisor.py       # Multi-agent router
│   │
│   ├── tasks/                  # Celery background tasks
│   │   ├── celery_app.py       # Celery configuration
│   │   ├── parsing_tasks.py    # Resume parsing tasks
│   │   ├── scraping_tasks.py   # Job scraping tasks
│   │   └── vectorization_tasks.py # Embeddings tasks
│   │
│   └── utils/                  # Utility functions
│       ├── helpers.py          # General utilities
│       └── parsers.py          # Resume parsers (PDF/DOCX)
│
├── frontend/                   # Gradio web interface
│   └── main_premium.py         # Premium Gradio UI
│
├── tests/                      # Test suites
│   ├── test_integration.py     # Full agent pipeline test
│   ├── test_complete_workflow.py # API-level tests
│   ├── test_full_functionality.py # Comprehensive tests
│   └── test_phase*.py          # Individual phase tests
│
├── data/                       # Data storage
│   ├── uploads/                # Resume uploads
│   └── jobhunt.db              # SQLite database
│
├── chroma_data/                # ChromaDB persistent storage
│
├── logs/                       # Application logs
│   ├── access.log              # API access logs
│   └── error.log               # Error logs
│
├── scripts/                    # Utility scripts
│
├── docs/                       # Documentation
│
├── .env                        # Environment variables (SECRET)
├── .env.example                # Environment template
├── docker-compose.yml          # Docker orchestration
├── Dockerfile.backend          # Backend container
├── Dockerfile.frontend         # Frontend container
├── nginx.conf                  # Nginx configuration
├── requirements.txt            # Python dependencies
└── README.md                   # Project overview
```

---

## 4. Backend Components

### 4.1 Agents (`backend/agents/`)

#### **Profile Agent** (`supervisor.py` - profile_agent)
- **Purpose**: Answer questions about user's resume/profile
- **Input**: Natural language query about user's background
- **Process**: 
  1. Queries ChromaDB personal collection
  2. Uses LLM to generate answer from context
- **Output**: Personalized answer based on user's data
- **Example**: "What are my technical skills?"

#### **Matching Agent** (`matcher.py`)
- **Purpose**: Find and match jobs to user profile
- **Functions**:
  - `match_jobs(query, n_jobs, min_score)`: Find matching jobs
  - `analyze_gaps_and_plan()`: Identify skill gaps
- **Process**:
  1. Retrieves user profile from ChromaDB
  2. Queries job database
  3. Calculates match score (0-100)
  4. Returns top matches
- **Scoring Algorithm**:
  ```
  - Skill overlap: 60%
  - Experience level: 20%
  - Location match: 10%
  - Job freshness: 10%
  ```

#### **Scraper Agent** (`scraper.py`)
- **Purpose**: Search and collect job listings
- **Functions**:
  - `scrape_jobs(query, location, platforms)`: Generic search
  - `scrape_jobs_for_resume()`: Resume-based smart search
  - `scrape_jobs_smart()`: AI-optimized search
- **Platforms Supported**:
  - Google Jobs (via SerpAPI)
  - LinkedIn
  - Indeed
  - Glassdoor
  - ZipRecruiter
  - All major job boards

#### **Improvement Agent** (`improvement.py`)
- **Purpose**: Generate personalized learning roadmaps
- **Functions**:
  - `generate_learning_roadmap()`: Create study plan
  - `log_daily_progress()`: Track learning
  - `get_learning_stats()`: View progress
- **Output**: 30/60/90 day structured plan with:
  - Daily topics
  - Resources
  - Practice problems
  - Time estimates

#### **Application Agent** (`application.py`)
- **Purpose**: Auto-generate job applications
- **Functions**:
  - `create_application_package()`: Generate all docs
  - `review_and_approve()`: Human-in-loop review
  - `send_application()`: Track and send
- **Components Generated**:
  1. **Cover Letter**: Personalized, ATS-optimized
  2. **Tailored Resume**: Job-specific formatting
  3. **Email**: Professional application email
  4. **Metadata**: Tracking info

#### **Interview Agent** (`interview.py`)
- **Purpose**: Interview preparation and email parsing
- **Functions**:
  - `parse_email_for_interview()`: Extract interview details
  - `generate_interview_prep()`: Create prep materials
  - `log_interview_outcome()`: Track results
- **Prep Materials**:
  - Company research
  - Technical topics
  - Behavioral questions
  - Questions to ask
  - Checklist

#### **Bonus Agents** (`bonus.py`)
- **Mock Interview**: `generate_mock_interview_questions()`
- **Salary Negotiation**: `get_salary_negotiation_guide()`
- **ATS Optimization**: `optimize_resume_for_ats()`

### 4.2 Supervisor (`backend/supervisor/supervisor.py`)

**LangGraph-based Intelligent Router**

```python
Query → Router → Agent Selector → Execute → Response
```

**Routing Logic**:
1. **LLM-Based**: Uses Groq to classify intent
2. **Keyword Fallback**: If LLM fails (rate limit, error)
   - "find jobs" → matching
   - "learn", "roadmap" → improvement
   - "my skills" → profile
   - etc.

**Graph Structure**:
```
             ┌─────────┐
             │  START  │
             └────┬────┘
                  │
                  ▼
            ┌──────────┐
            │  ROUTER  │
            └────┬─────┘
                 │
      ┌──────────┼──────────┐
      │          │          │
      ▼          ▼          ▼
  ┌────────┐ ┌───────┐ ┌──────┐
  │Profile │ │Matcher│ │Learn │  ... (9 agents)
  └───┬────┘ └───┬───┘ └──┬───┘
      │          │        │
      └──────────┼────────┘
                 │
                 ▼
              ┌─────┐
              │ END │
              └─────┘
```

### 4.3 API Layer (`backend/api/`)

**Main Application** (`main.py`):
- FastAPI app initialization
- CORS configuration
- Middleware setup
- Authentication
- Database initialization
- Error handling

**Routes**:
1. `/resume/*` - Resume upload/processing
2. `/jobs/*` - Job search/scraping
3. `/learning/*` - Learning roadmaps
4. `/applications/*` - Application generation
5. `/interviews/*` - Interview prep
6. `/query` - Supervisor endpoint (main)
7. `/health` - Health check
8. `/stats` - System statistics
9. `/ws/stream` - WebSocket streaming

---

## 5. Frontend Components

### Gradio Interface (`frontend/main_premium.py`)

**Premium Features**:
- Modern, glassmorphic design
- Dark/light theme support
- Real-time streaming
- File upload
- Tabbed interface
- Chat history
- Export functionality

**Tabs**:
1. **Chat**: Main conversational interface
2. **Resume**: Upload and manage resume
3. **Jobs**: Browse matched jobs
4. **Learning**: View roadmaps and progress
5. **Applications**: Track applications
6. **Stats**: System overview

**API Integration**:
```python
Frontend (Gradio) 
    ↓ HTTP Request
API (http://backend:8000)
    ↓ Response
Frontend renders UI
```

---

## 6. Database Layer

### 6.1 ChromaDB (Vector Database)

**Collections**:

1. **Personal Collection**
   - Resume text
   - Skills
   - Experience
   - Projects
   - Certifications
   - Learning notes
   - Interview feedback

2. **Jobs Collection**
   - Job descriptions
   - Company info
   - Requirements
   - Metadata (salary, location, etc.)

**Operations**:
```python
# Add
chroma_client.add_to_personal(documents, metadatas, ids)

# Query
results = chroma_client.query_personal(query, n_results=5)

# Get stats
stats = chroma_client.get_personal_stats()
```

### 6.2 Redis (Caching)

**Usage**:
- Session management
- API response caching
- Rate limiting
- Temporary data storage

**Configuration**:
- Max memory: 512MB
- Eviction policy: allkeys-lru
- Persistence: Append-only file (AOF)

### 6.3 PostgreSQL (Future)

Planned for:
- User accounts
- Application tracking
- Analytics
- Relational data

---

## 7. Agent System

### Agent Workflow

```
┌──────────────────────────────────────────────────────────┐
│                    USER QUERY                            │
│          "Find me Python developer jobs"                 │
└─────────────────────┬────────────────────────────────────┘
                      │
                      ▼
┌──────────────────────────────────────────────────────────┐
│               SUPERVISOR (LangGraph)                     │
│  1. Parse query with LLM                                 │
│  2. Classify intent → "matching"                         │
│  3. Extract parameters                                   │
└─────────────────────┬────────────────────────────────────┘
                      │
                      ▼
┌──────────────────────────────────────────────────────────┐
│              MATCHING AGENT                              │
│  1. Query personal collection for user profile           │
│  2. Query jobs collection for Python jobs                │
│  3. Calculate match scores                               │
│  4. Rank and filter results                              │
└─────────────────────┬────────────────────────────────────┘
                      │
                      ▼
┌──────────────────────────────────────────────────────────┐
│                   RESPONSE                               │
│  {                                                       │
│    "matches": 5,                                         │
│    "top_jobs": [                                         │
│      {"title": "Python Dev", "score": 95},              │
│      ...                                                 │
│    ]                                                     │
│  }                                                       │
└──────────────────────────────────────────────────────────┘
```

### Multi-Agent Collaboration

**Example: Complete Job Application Flow**

```
User: "Apply for the top Python job"
  │
  ├─► Matching Agent: Find top Python job
  │
  ├─► Profile Agent: Get user's background
  │
  ├─► Application Agent: Generate cover letter + resume
  │
  └─► Response: "Application created for Python Developer at TechCorp"
```

---

## 8. API Endpoints

### Core Endpoints

#### 1. **Query Endpoint** (Main Interface)
```http
POST /query
Content-Type: application/json

{
  "query": "What are my technical skills?"
}

Response:
{
  "success": true,
  "route": "profile",
  "result": {
    "agent": "profile",
    "answer": "Based on your resume, your technical skills include..."
  }
}
```

#### 2. **Resume Upload**
```http
POST /resume/upload
Content-Type: multipart/form-data

file: resume.pdf

Response:
{
  "filename": "resume.pdf",
  "status": "uploaded",
  "message": "Resume uploaded successfully. Processing started."
}
```

#### 3. **Job Search**
```http
POST /jobs/search
Content-Type: application/json

{
  "query": "Software Engineer",
  "location": "Remote",
  "platforms": ["google_jobs"]
}

Response:
{
  "total_jobs_scraped": 50,
  "platform_breakdown": {
    "Google Jobs": 50
  }
}
```

#### 4. **Job Matching**
```http
POST /jobs/match
Content-Type: application/json

{
  "query": "Python developer",
  "n_jobs": 5,
  "min_score": 70
}

Response:
{
  "matches": [
    {
      "job_title": "Senior Python Developer",
      "job_company": "TechCorp",
      "match_score": 95,
      "matching_skills": ["Python", "Django", "AWS"]
    }
  ]
}
```

#### 5. **Learning Roadmap**
```http
POST /learning/roadmap
Content-Type: application/json

{
  "target_skills": ["System Design", "Kubernetes"],
  "duration_days": 30
}

Response:
{
  "roadmap_title": "30-Day System Design & Kubernetes Mastery",
  "total_days": 30,
  "days": [
    {
      "day": 1,
      "topic": "Introduction to System Design",
      "resources": [...],
      "practice": [...]
    }
  ]
}
```

#### 6. **Stats**
```http
GET /stats

Response:
{
  "success": true,
  "data": {
    "database": {
      "personal_documents": 25,
      "total_jobs": 150
    },
    "learning": {
      "days_completed": 5,
      "total_days": 30
    }
  }
}
```

---

## 9. Workflow Diagrams

### Complete System Workflow

```
┌─────────────────────────────────────────────────────────────┐
│                     PHASE 1: ONBOARDING                     │
│                                                             │
│  User uploads resume (PDF/DOCX/TXT)                        │
│         ↓                                                   │
│  Backend parses with PyPDF2/python-docx                    │
│         ↓                                                   │
│  LLM (Groq) extracts structured data                       │
│         ↓                                                   │
│  Data stored in ChromaDB (personal collection)             │
│                                                             │
│  Output: Profile created with skills, experience, etc.     │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│                   PHASE 2: JOB DISCOVERY                    │
│                                                             │
│  Option A: User searches manually                          │
│     "Find software engineer jobs in USA"                   │
│         ↓                                                   │
│  Option B: Smart search (resume-based)                     │
│     System analyzes resume → generates queries             │
│         ↓                                                   │
│  SerpAPI searches Google Jobs + other platforms            │
│         ↓                                                   │
│  Jobs stored in ChromaDB (jobs collection)                 │
│                                                             │
│  Output: 50-100 jobs per search                            │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│                   PHASE 3: JOB MATCHING                     │
│                                                             │
│  User: "Show me matching jobs"                             │
│         ↓                                                   │
│  System retrieves user profile from ChromaDB               │
│         ↓                                                   │
│  System retrieves jobs from ChromaDB                       │
│         ↓                                                   │
│  Matching algorithm calculates scores                      │
│    - Skill overlap (60%)                                   │
│    - Experience level (20%)                                │
│    - Location (10%)                                        │
│    - Freshness (10%)                                       │
│         ↓                                                   │
│  Gap analysis identifies missing skills                    │
│                                                             │
│  Output: Ranked jobs + skill gaps                          │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│                  PHASE 4: SKILL DEVELOPMENT                 │
│                                                             │
│  User: "Create roadmap for [missing skills]"               │
│         ↓                                                   │
│  LLM generates personalized learning plan                  │
│    - 30/60/90 day options                                  │
│    - Daily topics                                          │
│    - Resources (courses, docs, practice)                   │
│    - Time estimates                                        │
│         ↓                                                   │
│  User logs daily progress                                  │
│         ↓                                                   │
│  System tracks and visualizes progress                     │
│                                                             │
│  Output: Complete learning roadmap                         │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│                 PHASE 5: APPLICATION                        │
│                                                             │
│  User: "Apply for [job]"                                   │
│         ↓                                                   │
│  System retrieves job description                          │
│         ↓                                                   │
│  System retrieves user profile                             │
│         ↓                                                   │
│  LLM generates:                                            │
│    1. Personalized cover letter                            │
│    2. Tailored resume                                      │
│    3. Professional email                                   │
│         ↓                                                   │
│  User reviews and approves                                 │
│         ↓                                                   │
│  System sends application (simulated)                      │
│         ↓                                                   │
│  Application tracked in system                             │
│                                                             │
│  Output: Complete application package                      │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│                PHASE 6: INTERVIEW PREP                      │
│                                                             │
│  System monitors email for interview invites               │
│         ↓                                                   │
│  LLM parses email to extract:                              │
│    - Company                                               │
│    - Position                                              │
│    - Date/time                                             │
│    - Interview type                                        │
│         ↓                                                   │
│  System generates prep materials:                          │
│    - Company research                                      │
│    - Technical topics                                      │
│    - Practice questions                                    │
│    - Behavioral prep                                       │
│    - Questions to ask                                      │
│         ↓                                                   │
│  User can also request mock interview                      │
│         ↓                                                   │
│  System generates realistic interview questions            │
│                                                             │
│  Output: Comprehensive interview prep                      │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│                     BONUS FEATURES                          │
│                                                             │
│  1. Salary Negotiation Guide                               │
│     - Market data analysis                                 │
│     - Negotiation scripts                                  │
│     - Counter-offer strategies                             │
│                                                             │
│  2. ATS Resume Optimization                                │
│     - Keyword optimization                                 │
│     - Format suggestions                                   │
│     - ATS compatibility check                              │
│                                                             │
│  3. Mock Interviews                                        │
│     - AI-generated questions                               │
│     - Difficulty levels                                    │
│     - Answer evaluation (future)                           │
└─────────────────────────────────────────────────────────────┘
```

---

## 10. Testing & Verification

### 10.1 Automated Test Suites

#### **Test 1: Complete Workflow (API-Level)**
```bash
docker exec jobhunt_frontend python tests/test_complete_workflow.py
```

**What it tests**:
- ✅ Backend health
- ✅ Frontend accessibility
- ✅ Resume upload & processing
- ✅ Profile agent queries
- ✅ Job matching
- ✅ Learning roadmap generation
- ✅ WebSocket connection
- ✅ All API routes

**Expected Output**:
```
📊 Results: 8/8 tests passed (100.0%)
🎉 ALL TESTS PASSED! System is working correctly.
```

#### **Test 2: Full Functionality**
```bash
docker exec jobhunt_frontend python tests/test_full_functionality.py
```

**What it tests**:
- Backend API health
- Frontend Gradio UI
- Agent routing (profile, matching, improvement, general)
- Resume upload with async processing
- ChromaDB collections
- End-to-end workflow

**Expected Output**:
```
✅ Passed: 13
❌ Failed: 0
📈 Pass Rate: 100.0%
```

#### **Test 3: Deep Integration (Backend Direct)**
```bash
# Copy resume first
docker cp resume.pdf jobhunt_backend:/app/resume.pdf

# Run test
docker exec jobhunt_backend python tests/test_integration.py resume.pdf
```

**What it tests**:
- Phase 1: Resume analysis
- Phase 2: Job scraping
- Phase 3: Job matching
- Phase 4: Learning roadmap
- Phase 5: Application generation
- Phase 6: Interview preparation

**Expected Output**:
```
🎉 ALL PHASES PASSED! System fully integrated and working!
```

### 10.2 Manual Verification Commands

#### **Check Docker Containers**
```bash
docker-compose ps
```
Expected all containers: `Up` and `healthy`

#### **Check Backend Health**
```bash
curl http://localhost:8000/health
```
Expected: `{"status": "healthy", "database": "operational"}`

#### **Check Frontend**
```bash
# Open browser
http://localhost:7860
# or
http://localhost (via Nginx)
```

#### **Check Stats**
```bash
curl http://localhost:8000/stats
```

#### **Check Logs**
```bash
# Backend logs
docker logs jobhunt_backend

# Frontend logs
docker logs jobhunt_frontend

# All logs
docker-compose logs -f
```

#### **Check ChromaDB Data**
```bash
docker exec jobhunt_backend python -c "
from backend.database.chroma.client import chroma_client
stats = chroma_client.get_stats()
print(f'Personal docs: {stats[\"personal_documents\"]}')
print(f'Jobs: {stats[\"total_jobs\"]}')
"
```

#### **Check Redis**
```bash
docker exec jobhunt_redis redis-cli PING
# Expected: PONG

docker exec jobhunt_redis redis-cli DBSIZE
# Shows number of keys
```

### 10.3 Agent-Specific Tests

#### **Test Profile Agent**
```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What are my skills?"}'
```

#### **Test Matching Agent**
```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Find me Python developer jobs"}'
```

#### **Test Learning Agent**
```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Create a learning roadmap for React"}'
```

#### **Test Resume Upload**
```bash
curl -X POST http://localhost:8000/resume/upload \
  -F "file=@resume.pdf"
```

---

## 11. Deployment

### 11.1 Local Development

```bash
# 1. Clone repository
git clone <repo-url>
cd "Multi-Agent Job Hunt System"

# 2. Create .env file
cp .env.example .env
# Edit .env and add API keys

# 3. Start all services
docker-compose up -d

# 4. Check status
docker-compose ps

# 5. View logs
docker-compose logs -f

# 6. Access application
# Frontend: http://localhost:7860
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### 11.2 Production Deployment

#### **Using Docker Hub**
```bash
# 1. Build images
docker-compose build

# 2. Tag images
docker tag multi-agentjobhuntsystem-backend:latest yourusername/jobhunt-backend:latest
docker tag multi-agentjobhuntsystem-frontend:latest yourusername/jobhunt-frontend:latest

# 3. Push to Docker Hub
docker push yourusername/jobhunt-backend:latest
docker push yourusername/jobhunt-frontend:latest

# 4. Deploy on server
docker-compose -f docker-compose.hub.yml up -d
```

#### **Using Render.com**
```yaml
# render.yaml is configured for deployment
# 1. Connect GitHub repo to Render
# 2. Deploy using render.yaml
# 3. Add environment variables in Render dashboard
```

### 11.3 Scaling

**Horizontal Scaling** (Multiple Backend Instances):
```yaml
# docker-compose.yml
backend:
  deploy:
    replicas: 3  # Run 3 backend instances
```

**Nginx Load Balancing**:
```nginx
upstream backend_servers {
    server backend:8000;
    server backend:8001;
    server backend:8002;
}
```

---

## 12. Configuration

### 12.1 Environment Variables

```bash
# .env file

# === LLM APIs (Required - Choose ONE) ===
GROQ_API_KEY=gsk_xxx...                    # FREE, Fast, Recommended
# OR
HUGGINGFACE_API_KEY=hf_xxx...              # FREE Alternative

# === Job Scraping (Optional) ===
SERPAPI_KEY=xxx...                         # For job scraping

# === Database ===
CHROMA_PERSIST_DIRECTORY=./chroma_data
REDIS_URL=redis://redis:6379

# === Security ===
SECRET_KEY=your-super-secret-key-change-this
CORS_ORIGINS=http://localhost:7860,http://localhost

# === Monitoring ===
LANGCHAIN_API_KEY=xxx...                   # Optional: LangSmith
LANGCHAIN_TRACING_V2=false
```

### 12.2 Docker Compose Configuration

**Services**:
1. **Backend**: FastAPI + agents (Port 8000)
2. **Frontend**: Gradio UI (Port 7860)
3. **Redis**: Cache (Port 6379)
4. **Nginx**: Reverse proxy (Port 80/443)

**Volumes**:
- `./chroma_data:/app/chroma_data` - Persistent vector DB
- `./logs:/app/logs` - Application logs
- `./tests:/app/tests` - Test suites

**Networks**:
- `jobhunt_network` - Internal bridge network

**Resource Limits**:
```yaml
backend:
  deploy:
    resources:
      limits:
        cpus: '2'
        memory: 4G
```

### 12.3 Nginx Configuration

```nginx
# nginx.conf

# Backend API
location /api/ {
    proxy_pass http://backend:8000/;
}

# Frontend
location / {
    proxy_pass http://frontend:7860/;
}

# WebSocket support
location /api/ws/ {
    proxy_pass http://backend:8000/ws/;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
}
```

---

## 13. Key Files Explained

### **backend/supervisor/supervisor.py**
- **Purpose**: LangGraph-based orchestrator
- **Function**: Routes queries to appropriate agents
- **Features**:
  - LLM-based intelligent routing
  - Keyword fallback for robustness
  - State management
  - Error handling

### **backend/database/chroma/client.py**
- **Purpose**: ChromaDB interface
- **Collections**:
  - `personal`: User resume/profile
  - `jobs`: Job listings
- **Operations**: Add, query, delete, stats

### **backend/agents/*.py**
- **Purpose**: Specialized AI agents
- **Pattern**:
  ```python
  def agent_function(input_params):
      # 1. Retrieve context from ChromaDB
      # 2. Process with LLM
      # 3. Return structured response
  ```

### **backend/api/routes/*.py**
- **Purpose**: REST API endpoints
- **Pattern**:
  ```python
  @router.post("/endpoint")
  async def endpoint_function(request: Schema):
      # 1. Validate input
      # 2. Call agent/database
      # 3. Return response
  ```

### **docker-compose.yml**
- **Purpose**: Multi-container orchestration
- **Defines**:
  - Services (backend, frontend, redis, nginx)
  - Networks
  - Volumes
  - Health checks
  - Resource limits

### **requirements.txt**
- **Purpose**: Python dependencies
- **Key Libraries**:
  - `langchain`, `langgraph` - AI framework
  - `fastapi`, `uvicorn` - Web framework
  - `chromadb` - Vector database
  - `gradio` - Frontend UI
  - `redis`, `celery` - Async processing

---

## 14. Common Issues & Solutions

### Issue 1: LLM Rate Limit
**Error**: `429 Too Many Requests`
**Solution**: System uses keyword fallback routing automatically

### Issue 2: ChromaDB Compaction Error
**Error**: `Failed to apply logs to metadata segment`
**Solution**: 
```bash
docker restart jobhunt_backend
```

### Issue 3: Resume Not Processing
**Check**:
```bash
docker logs jobhunt_backend | findstr "Parsing"
```
**Solution**: Ensure file format is PDF/DOCX/TXT

### Issue 4: No Jobs Found
**Reason**: SerpAPI key not configured
**Solution**: Add dummy jobs or configure SERPAPI_KEY

---

## 15. Performance Metrics

### Expected Performance

| Metric | Value |
|--------|-------|
| Resume Processing | 5-10 seconds |
| Job Scraping | 10-30 seconds (50 jobs) |
| Job Matching | 1-2 seconds |
| Roadmap Generation | 5-10 seconds |
| Application Generation | 10-15 seconds |
| API Response Time | < 500ms |

### Optimization Tips

1. **Redis Caching**: Enable for frequently accessed data
2. **Async Processing**: Use Celery for long-running tasks
3. **Batch Operations**: Group database operations
4. **Connection Pooling**: Reuse database connections
5. **CDN**: For static assets (future)

---

## 16. Security

### Implemented
- ✅ File upload validation
- ✅ JWT authentication (prepared)
- ✅ Environment variable protection
- ✅ CORS configuration
- ✅ Input sanitization
- ✅ Error message sanitization

### TODO
- [ ] Rate limiting per user
- [ ] OAuth integration
- [ ] Encrypted storage
- [ ] Audit logging
- [ ] Penetration testing

---

## 17. Future Enhancements

### Planned Features
1. **Real Email Integration**: Gmail API for interview parsing
2. **Calendar Integration**: Auto-add interview dates
3. **Application Tracking**: Full lifecycle management
4. **Company Database**: Pre-researched company data
5. **Networking Agent**: LinkedIn automation
6. **Referral Agent**: Network mapping
7. **Analytics Dashboard**: Success metrics
8. **Mobile App**: React Native
9. **Voice Interface**: Speech-to-text queries
10. **Multi-user Support**: Team features

### Architecture Improvements
1. **Microservices**: Split agents into separate services
2. **Kubernetes**: Container orchestration
3. **PostgreSQL**: Full relational DB
4. **Kafka**: Event streaming
5. **Prometheus**: Advanced monitoring
6. **GraphQL**: Flexible querying

---

## 18. Contact & Support

### Documentation
- **README**: Project overview
- **This Document**: Complete workflow
- **TESTING_IN_DOCKER.md**: Testing guide
- **API Docs**: http://localhost:8000/docs

### Resources
- **ChromaDB Docs**: https://docs.trychroma.com/
- **LangChain Docs**: https://python.langchain.com/
- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **Gradio Docs**: https://gradio.app/docs/

---

## 19. Quick Reference

### Start System
```bash
docker-compose up -d
```

### Stop System
```bash
docker-compose down
```

### View Logs
```bash
docker-compose logs -f backend frontend
```

### Run Tests
```bash
docker exec jobhunt_frontend python tests/test_complete_workflow.py
```

### Access UI
- Frontend: http://localhost:7860
- API: http://localhost:8000
- Docs: http://localhost:8000/docs

### Check Health
```bash
curl http://localhost:8000/health
```

---

**End of Documentation**

*Version: 3.0.0*  
*Last Updated: November 23, 2025*  
*Created by: Antigravity AI Assistant*
