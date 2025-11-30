# Multi-Agent Job Hunt System - Complete Guide

> **Last Updated**: November 21, 2024  
> **Version**: 2.0 (Premium UI Release)

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Redis (for caching and Celery)
- API Keys: GROQ_API_KEY, SERPAPI_API_KEY

### Installation

```bash
# 1. Clone and setup
git clone <repository-url>
cd Multi-Agent-Job-Hunt-System

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env and add your API keys

# 4. Start backend
python -m uvicorn backend.api.main:app --reload

# 5. Start frontend (new terminal)
python frontend/main_premium.py
```

### Access
- **Frontend UI**: http://localhost:7860
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

---

## 📖 System Architecture

### Components

```
┌─────────────────────────────────────────────────────────┐
│                   Premium Gradio UI                      │
│              (localhost:7860)                            │
└───────────────────┬─────────────────────────────────────┘
                    │
                    │ HTTP/WebSocket
                    ▼
┌─────────────────────────────────────────────────────────┐
│                  FastAPI Backend                         │
│              (localhost:8000)                            │
│  ┌────────────────────────────────────────────────────┐ │
│  │  Supervisor Agent (Query Router)                   │ │
│  └────────────┬───────────────────────────────────────┘ │
│               │                                          │
│   ┌───────────┴───────────┐                            │
│   ▼           ▼           ▼           ▼                 │
│┌─────┐   ┌─────┐     ┌─────┐     ┌─────┐              │
││Search│   │Match│     │Learn│     │More...│             │
││Agent │   │Agent│     │Agent│     │Agents │             │
│└─────┘   └─────┘     └─────┘     └─────┘              │
└───────────────────┬─────────────────────────────────────┘
                    │
    ┌───────────────┼───────────────┐
    ▼               ▼               ▼
┌─────────┐   ┌──────────┐   ┌──────────┐
│ ChromaDB│   │  Redis   │   │   LLM    │
│ (Vector)│   │ (Cache)  │   │  (Groq)  │
└─────────┘   └──────────┘   └──────────┘
```

### Multi-Agent System

**Supervisor Agent**: Routes queries to specialized agents
- **Search Agent**: Job searching via SerpAPI
- **Job Match Agent**: Resume-job matching with scores
- **Improvement Agent**: Learning roadmap generation
- **Interview Agent**: Mock interviews and feedback
- **Application Agent**: Application status tracking

---

## 🎨 Features

### 1. **Premium Dark UI**
- Modern gradient design
- Smooth animations
- Real-time updates
- Mobile-responsive

### 2. **Job Matching**
- AI-powered semantic search
- Match score calculation
- Skills gap analysis
- Personalized recommendations

### 3. **AI Career Coach**
- Context-aware responses
- Resume analysis
- Interview preparation
- Learning path generation

### 4. **Resume Management**
- PDF/DOCX upload
- Automatic parsing
- Vector embedding
- Skill extraction

---

## 🔧 Configuration

### Environment Variables

```env
# LLM Configuration
GROQ_API_KEY=your_groq_api_key_here
LLM_PROVIDER=groq
LLM_MODEL=llama-3.3-70b-versatile

# Job Search
SERPAPI_API_KEY=your_serpapi_key_here

# Database
REDIS_HOST=localhost
REDIS_PORT=6379
CHROMA_DB_PATH=./chroma_db

# API
API_HOST=0.0.0.0
API_PORT=8000
```

### Getting API Keys

**GROQ (FREE)**:
1. Visit https://console.groq.com
2. Sign up for free account
3. Generate API key
4. 14,400 requests/day free tier

**SerpAPI**:
1. Visit https://serpapi.com
2. Sign up (100 searches/month free)
3. Get API key from dashboard

---

## 💾 Database Setup

### ChromaDB (Vector Database)
- **Auto-initialized** on first run
- Stores: resumes, jobs, learning plans
- Collections: `personal`, `jobs`, `applications`

### Redis (Caching & Queue)

**Installation**:

**Windows**:
```bash
# Download from: https://github.com/microsoftarchive/redis/releases
# Or use WSL/Docker
```

**Mac**:
```bash
brew install redis
brew services start redis
```

**Linux**:
```bash
sudo apt-get install redis-server
sudo systemctl start redis
```

**Verify**:
```bash
redis-cli ping
# Should return: PONG
```

---

## 🔐 Security Features

### Implemented
- ✅ API rate limiting
- ✅ Input validation
- ✅ CORS protection
- ✅ Error sanitization
- ✅ Secure file upload

### Best Practices
- Never commit `.env` file
- Rotate API keys regularly
- Use HTTPS in production
- Implement authentication for production

---

## 🌐 WebSocket Streaming

### Real-time Updates
The system supports WebSocket connections for live progress updates:

```python
# Backend: backend/api/routes/websocket.py
@router.websocket("/ws/stream")
async def websocket_endpoint(websocket: WebSocket):
    # Streams agent progress to frontend
```

### Progress Events
- `connection`: WebSocket connected
- `progress`: Agent progress (0-100%)
- `agent_start`: Agent begins work
- `agent_complete`: Agent finished
- `error`: Error occurred

---

## 🔄 Async Architecture

### Why Async?
- Non-blocking operations
- Better performance
- Concurrent request handling
- Efficient I/O operations

### Key Components
```python
# All database operations are async
await async_chroma_client.add_documents(...)

# API routes use async
@router.post("/jobs/match")
async def match_jobs(request: JobMatchRequest):
    return await process_job_match(request)
```

---

## 📊 API Endpoints

### Core Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/stats` | GET | System statistics |
| `/query` | POST | Process AI query |
| `/jobs/match` | POST | Match jobs to resume |
| `/jobs/search` | POST | Search jobs |
| `/resume/upload` | POST | Upload resume |
| `/ws/stream` | WS | WebSocket streaming |

### Response Format

```json
{
  "success": true,
  "message": "Operation successful",
  "data": { },
  "timestamp": "2024-11-21T23:30:00"
}
```

---

## 🧪 Testing

### Run Tests
```bash
# All tests
pytest tests/

# Specific test
pytest tests/test_integration.py

# With coverage
pytest --cov=backend tests/
```

### Manual Testing
- Use Swagger UI: http://localhost:8000/docs
- Test frontend features individually
- Check browser console for errors

---

## 🚀 Deployment

### Docker Deployment

```bash
# Build and run
docker-compose up --build

# Background mode
docker-compose up -d

# View logs
docker-compose logs -f
```

### Production Checklist
- [ ] Set `DEBUG=False`
- [ ] Configure proper CORS origins
- [ ] Use production database
- [ ] Enable HTTPS
- [ ] Set up monitoring
- [ ] Configure rate limits
- [ ] Backup database regularly

---

## 🐛 Troubleshooting

### Common Issues

**1. Redis Connection Error**
```bash
# Check if Redis is running
redis-cli ping

# Start Redis
# Windows: Run redis-server.exe
# Mac: brew services start redis
# Linux: sudo systemctl start redis
```

**2. ChromaDB Errors**
```bash
# Delete and reinitialize
rm -rf chroma_db/
# Restart backend - will auto-create
```

**3. Frontend Not Loading**
```bash
# Check if port 7860 is in use
netstat -ano | findstr :7860

# Try different port
python frontend/main_premium.py --server-port 7861
```

**4. API Errors**
- Check `.env` file has all required keys
- Verify API keys are valid
- Check backend logs for details

---

## 📈 Performance Optimization

### Caching Strategy
- API responses cached (Redis)
- TTL: 5 minutes for stats, 3 minutes for job matches
- Clear cache: `POST /api/cache/clear`

### Database Optimization
- Async operations throughout
- Connection pooling
- Bulk operations where possible
- Indexed collections

---

## 🎯 Best Practices

### Code Organization
```
backend/
├── agents/       # Specialized AI agents
├── api/          # FastAPI routes & middleware
├── database/     # ChromaDB & Redis clients
├── supervisor/   # Query routing logic
└── utils/        # Shared utilities

frontend/
└── main_premium.py  # Gradio UI (single file)
```

### Development Workflow
1. Make changes to code
2. Backend auto-reloads (--reload flag)
3. Frontend: restart manually
4. Test in browser
5. Check logs for errors

---

## 📚 Additional Resources

### Documentation
- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [Gradio Docs](https://gradio.app/)
- [ChromaDB Docs](https://docs.trychroma.com/)
- [LangChain Docs](https://python.langchain.com/)

### Support
- Check logs: Backend terminal & frontend terminal
- API documentation: http://localhost:8000/docs
- GitHub Issues: Report bugs and feature requests

---

## 🎊 Success Indicators

Your system is working correctly when you see:

✅ **Backend Console**:
```
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
✅ Redis connected successfully
✅ ChromaDB initialized
```

✅ **Frontend Console**:
```
🎨 Starting Premium AI Career Assistant
🌐 Access UI at: http://localhost:7860
Running on local URL:  http://localhost:7860
```

✅ **UI Dashboard**:
- Stats cards showing numbers
- "System Fully Operational" message
- All tabs accessible

---

## 🔮 Future Enhancements

### Planned Features
- [ ] User authentication
- [ ] Multi-user support
- [ ] Email notifications
- [ ] Calendar integration
- [ ] Interview scheduling
- [ ] Company insights
- [ ] Salary negotiations AI
- [ ] Network mapping

---

## 📄 License

MIT License - See LICENSE file for details

---

## 🙏 Credits

Built with:
- **FastAPI** - Modern Python web framework
- **Gradio** - ML web interface
- **ChromaDB** - Vector database
- **LangChain** - LLM framework
- **Groq** - Fast LLM inference
- **Redis** - Caching & queue

---

**Happy Job Hunting! 🎯**
