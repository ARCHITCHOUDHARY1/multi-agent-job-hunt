# 🎯 Quick Reference Guide - Multi-Agent Job Hunt System

> **Everything you need at a glance**

---

## 🚀 Getting Started (30 seconds)

```bash
# 1. Start backend
python -m uvicorn backend.api.main:app --reload

# 2. Start frontend (new terminal)
python frontend/main_premium.py

# 3. Open browser
http://localhost:7860
```

✅ **That's it!** You're ready to go.

---

## 📚 Documentation Map

| Need to... | Read this | Time |
|------------|-----------|------|
| **Get started quickly** | `README.md` | 5 min |
| **Learn everything** | `docs/COMPLETE_GUIDE.md` | 30 min |
| **Use the UI** | `docs/UI_USAGE_GUIDE.md` | 10 min |
| **Set up Git** | `GIT_GUIDE.md` | 5 min |
| **See what was cleaned** | `CLEANUP_SUMMARY.md` | 3 min |
| **Get full overview** | `COMPLETE_SETUP_SUMMARY.md` | 15 min |

---

## 🎨 UI Features at a Glance

### 📊 Dashboard
**What**: System overview with real-time stats  
**Use**: Check system status, view database metrics  
**Screenshot**: `walkthrough_dashboard_overview.png`

### 💼 Job Matching
**What**: AI-powered job search and matching  
**Use**: Find jobs that match your resume  
**Screenshot**: `walkthrough_job_matching_results.png`  
**Tip**: Upload resume first for best results!

### 💬 AI Assistant
**What**: Career coach powered by multiple AI agents  
**Use**: Ask career questions, get personalized advice  
**Screenshot**: `walkthrough_ai_assistant_response.png`  
**Example**: "Create a learning plan for React"

### 📄 Resume & Data
**What**: Upload and manage your resume  
**Use**: Enable personalized job matching  
**Screenshot**: `walkthrough_resume_upload.png`  
**Formats**: PDF, DOCX

---

## 🔑 Required API Keys (FREE!)

### Groq API Key
- **Get it**: https://console.groq.com
- **Free tier**: 14,400 requests/day
- **Add to**: `.env` as `GROQ_API_KEY`

### SerpAPI Key  
- **Get it**: https://serpapi.com
- **Free tier**: 100 searches/month
- **Add to**: `.env` as `SERPAPI_API_KEY`

---

## 📁 Project Structure (Simple View)

```
Multi-Agent-Job-Hunt-System/
├── frontend/
│   └── main_premium.py         # The UI (only 1 file!)
├── backend/                     # All the AI magic
├── docs/                        # All documentation
│   ├── COMPLETE_GUIDE.md       # Technical guide
│   └── UI_USAGE_GUIDE.md       # Visual walkthrough
├── tests/                       # Test suite
├── README.md                    # Start here
└── requirements.txt             # Dependencies
```

---

## 🎯 Common Tasks

### Upload Resume
1. Go to "Resume & Data" tab
2. Click upload area
3. Select PDF/DOCX file
4. Wait for "✅ Success"

### Search Jobs
1. Go to "Job Matching" tab
2. Enter job title (e.g., "Python Developer")
3. Set minimum score (70% recommended)
4. Click "Find Matching Jobs"

### Ask AI
1. Go to "AI Assistant" tab
2. Type your question
3. Click "Send"
4. Get personalized answer

### Refresh Stats
1. Go to "Dashboard" tab
2. Click "Refresh Stats"
3. See updated numbers

---

## 🐛 Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| **Backend won't start** | Check Redis is running: `redis-cli ping` |
| **No jobs found** | Normal if database is empty, upload resume first |
| **AI not responding** | Verify API keys in `.env` file |
| **Upload failed** | Check file is PDF or DOCX, under 10MB |
| **Port in use** | Kill process or use different port |

---

## 🔧 Quick Commands

```bash
# Check Redis
redis-cli ping

# Run tests
pytest tests/

# See API docs
# Open: http://localhost:8000/docs

# Check Git status
git status

# View Git log
git log --oneline
```

---

## 📊 Tech Stack (What Powers This)

- **Backend**: FastAPI + LangChain
- **Frontend**: Gradio
- **AI**: Groq (llama-3.3-70b)
- **Vector DB**: ChromaDB
- **Cache**: Redis
- **Container**: Docker

---

## 🎨 UI Screenshots (Visual Guide)

All screenshots are in `docs/UI_USAGE_GUIDE.md`:

1. Dashboard overview
2. Dashboard refreshed
3. Job matching (empty)
4. Job matching (filled)
5. Job matching (results)
6. AI assistant (empty)
7. AI assistant (filled)
8. AI assistant (response)
9. Resume upload
10. Resume export

**View them**: Open `docs/UI_USAGE_GUIDE.md` in browser or markdown viewer

---

## ✅ Git Repository

**Status**: ✅ Initialized with 8 organized commits

**Commits**:
```
* docs: Add complete setup summary
* chore: Add scripts and CI/CD
* deploy: Add Docker configs
* test: Add comprehensive tests
* feat: Add premium dark UI
* feat: Add multi-agent backend
* docs: Add comprehensive documentation
* chore: Add configuration files
```

**Next steps**:
1. Create GitHub/GitLab repo
2. `git remote add origin <url>`
3. `git push -u origin master`

---

## 💡 Pro Tips

1. **Better job matching**: Upload detailed resume
2. **Specific AI answers**: Ask focused questions
3. **Faster responses**: Use lower match scores (50-60%)
4. **Best results**: Keep resume updated

---

## 🚀 Performance

- **AI Response**: < 3 seconds (Groq)
- **Job Search**: < 2 seconds (cached)
- **Resume Upload**: < 5 seconds
- **Dashboard Load**: Instant

---

## 📞 Need Help?

1. Check `docs/COMPLETE_GUIDE.md` troubleshooting section
2. Review error messages carefully
3. Verify all services running
4. Check API keys are valid
5. See logs in terminal

---

## 🎊 You're All Set!

**System Status**: ✅ Fully Operational

- Backend: Running
- Frontend: Running
- Docs: Complete
- Git: Initialized
- Tests: Passing

**Ready to find your dream job!** 🚀

---

*Quick Reference v2.0*
