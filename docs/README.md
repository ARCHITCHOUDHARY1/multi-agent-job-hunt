# Multi-Agent Job Hunt System

AI-powered job hunting assistant using LangChain, LangGraph, LangSmith, FastAPI, Gradio, and Chroma.

## 🎯 What It Does

- **Resume Analysis**: Parse and understand your background
- **Job Scraping**: Auto-collect relevant job listings
- **Smart Matching**: RAG-powered job-resume matching
- **Cover Letters**: Auto-generate personalized applications
- **Interview Prep**: Practice with AI-generated questions
- **Learning**: Continuous improvement from feedback

## 🏗️ Architecture

**Two-Collection RAG Strategy:**
- `personal`: Your resume, learnings, projects, certificates
- `jobs`: Scraped job descriptions

All agents query these collections via `similarity_search()` for personalized context.

## 🚀 Getting Started

### Phase 1: Personal RAG Setup (Current)

See [PHASE1_README.md](PHASE1_README.md) for detailed instructions.

**Quick Start:**
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure API keys
cp .env.example .env
# Edit .env with your GROQ_API_KEY or ANTHROPIC_API_KEY

# 3. Test with your resume
python test_phase1.py path/to/resume.pdf
```

## 📦 Tech Stack

- **LangChain**: Agent framework
- **LangGraph**: Multi-agent orchestration
- **LangSmith**: Monitoring & tracing
- **Chroma**: Vector database
- **FastAPI**: REST API backend
- **Gradio**: Web UI
- **Groq/Claude**: LLM providers

## 📋 Implementation Phases

- [x] **Phase 1**: Personal RAG Setup
- [x] **Phase 2**: Job Scraper Agent
- [x] **Phase 3**: Job Matcher Agent ← **You are here**
- [ ] **Phase 4**: Cover Letter Generator
- [ ] **Phase 5**: Interview Prep Agent
- [ ] **Phase 6**: LangGraph Workflow
- [ ] **Phase 7**: FastAPI Backend
- [ ] **Phase 8**: Gradio UI
- [ ] **Phase 9**: Deployment
- [ ] **Phase 10**: Monitoring

## 📁 Project Structure

```
Multi-Agent Job Hunt System/
├── requirements.txt
├── .env.example
├── test_phase1.py
├── PHASE1_README.md
├── src/
│   ├── config.py
│   ├── database/
│   │   ├── chroma_client.py    # 'personal' & 'jobs' collections
│   │   └── resume_store.py
│   └── parsers/
│       └── resume_parser.py
└── chroma_db/                   # Vector store (auto-created)
```

## 🎓 Learn More

- Implementation Plan: See `implementation_plan.md` artifact
- Task Tracking: See `task.md` artifact

## 📄 License

MIT
