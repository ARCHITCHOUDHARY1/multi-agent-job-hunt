# 🚀 Multi-Agent Job Hunt System

> **Premium AI-Powered Career Assistant**  
> Version 2.0 - November 2024

[![Status](https://img.shields.io/badge/status-active-success.svg)]()
[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)]()
[![License](https://img.shields.io/badge/license-MIT-green.svg)]()

An intelligent job search assistant powered by multi-agent AI system, featuring a premium dark UI and advanced job matching capabilities.

---

## ✨ Features

- 🎨 **Premium Dark UI** - Modern, responsive interface with smooth animations
- 🤖 **Multi-Agent AI** - Specialized agents for different career tasks
- 🎯 **Smart Job Matching** - AI-powered resume-job matching with scores
- 📚 **Learning Roadmaps** - Personalized 30-day learning plans
- 💬 **AI Career Coach** - Context-aware career guidance
- 📄 **Resume Analysis** - Automatic parsing and skill extraction
- 🔍 **Job Search** - Integrated SerpAPI job discovery
- 📊 **Real-time Stats** - Dashboard with system metrics

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11 or higher
- Redis (for caching)
- API Keys:
  - [Groq API Key](https://console.groq.com) - FREE (14,400 requests/day)
  - [SerpAPI Key](https://serpapi.com) - FREE (100 searches/month)

### Installation

```bash
# 1. Clone repository
git clone <your-repo-url>
cd Multi-Agent-Job-Hunt-System

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env and add your API keys:
# GROQ_API_KEY=your_key_here
# SERPAPI_API_KEY=your_key_here

# 4. Start Redis (if not running)
# Windows: redis-server.exe
# Mac: brew services start redis
# Linux: sudo systemctl start redis

# 5. Start backend
python -m uvicorn backend.api.main:app --reload

# 6. Start frontend (new terminal)
python frontend/main_premium.py
```

### Access

- **Frontend UI**: http://localhost:7860
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

---

## 📁 Project Structure

```
Multi-Agent-Job-Hunt-System/
├── frontend/
│   └── main_premium.py          # Premium Gradio UI
│
├── backend/
│   ├── agents/                   # Specialized AI agents
│   │   ├── search.py            # Job search agent
│   │   ├── analysis.py          # Resume analysis
│   │   ├── improvement.py       # Learning paths
│   │   └── ...
│   ├── api/                      # FastAPI endpoints
│   │   ├── main.py              # Main application
│   │   ├── routes/              # API routes
│   │   ├── cache.py             # Caching layer
│   │   └── ...
│   ├── database/                 # Data layer
│   │   ├── chroma/              # Vector database
│   │   └── redis/               # Cache & queue
│   └── supervisor/               # Query routing
│
├── docs/
│   └── COMPLETE_GUIDE.md        # 📘 Comprehensive guide
│
├── tests/                        # Test suite
├── requirements.txt              # Dependencies
├── docker-compose.yml            # Docker orchestration
└── README.md                     # This file
```

---

## 🎯 Usage

### 1. Dashboard
View system statistics and database metrics in real-time.

### 2. Job Matching
- Enter job title or description
- Set minimum match score (0-100%)
- View matched jobs with:
  - Match percentage
  - Your matching skills
  - Skills to learn
  - Job details

### 3. AI Assistant
Chat with your AI career coach for:
- Career advice
- Resume optimization
- Interview preparation
- Learning recommendations
- Job search strategies

### 4. Resume Management
- Upload PDF/DOCX resume
- Automatic parsing and indexing
- Vector embedding for semantic search
- Export career summary

---

## 🏗️ System Architecture

```
┌──────────────────────────────────────┐
│      Premium Gradio UI (7860)        │
└──────────────┬───────────────────────┘
               │ HTTP/WebSocket
               ▼
┌──────────────────────────────────────┐
│    FastAPI Backend (8000)            │
│  ┌─────────────────────────────────┐ │
│  │  Supervisor Agent               │ │
│  └────┬─────────┬──────────┬───────┘ │
│       ▼         ▼          ▼          │
│   Search    Match    Improvement      │
│   Agent     Agent      Agent...       │
└────┬──────────┬────────────┬─────────┘
     │          │            │
┌────▼──┐  ┌───▼────┐  ┌───▼─────┐
│ChromaDB│  │ Redis │  │ Groq LLM│
└────────┘  └────────┘  └─────────┘
```

---

## 🔧 Configuration

### Environment Variables

```env
# Required
GROQ_API_KEY=your_groq_api_key_here
SERPAPI_API_KEY=your_serpapi_key_here

# Optional (defaults shown)
LLM_PROVIDER=groq
LLM_MODEL=llama-3.3-70b-versatile
REDIS_HOST=localhost
REDIS_PORT=6379
API_HOST=0.0.0.0
API_PORT=8000
```

### API Keys

**Get Groq API Key** (FREE):
1. Visit https://console.groq.com
2. Sign up for free account
3. Generate API key
4. 14,400 requests/day free tier

**Get SerpAPI Key** (FREE):
1. Visit https://serpapi.com
2. Sign up (100 searches/month free)
3. Copy API key from dashboard

---

## 🐳 Docker Deployment

```bash
# Build and run
docker-compose up --build

# Run in background
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

---

## 🧪 Testing

```bash
# Run all tests
pytest tests/

# Run specific test
pytest tests/test_integration.py

# With coverage
pytest --cov=backend tests/
```

---

## 📚 Documentation

- **[Complete Guide](docs/COMPLETE_GUIDE.md)** - Comprehensive documentation
- **[Architecture](docs/ARCHITECTURE.md)** - System design & components
- **[Deployment](docs/DEPLOYMENT.md)** - Production deployment guide
- **[Security](docs/SECURITY.md)** - Security implementation
- **[API Docs](http://localhost:8000/docs)** - Interactive API documentation (when running)

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 🐛 Troubleshooting

### Common Issues

**Redis Connection Error**
```bash
# Check if Redis is running
redis-cli ping

# Start Redis
redis-server  # or redis-server.exe on Windows
```

**Backend Not Starting**
- Verify API keys in `.env` file
- Check Redis is running
- Ensure port 8000 is not in use

**Frontend Not Loading**
- Verify backend is running
- Check port 7860 is not in use
- Check browser console for errors

For more help, see [docs/COMPLETE_GUIDE.md](docs/COMPLETE_GUIDE.md)

---

## 📈 Performance

- **Caching**: Redis-based caching for API responses
- **Async**: Fully asynchronous architecture
- **Vector Search**: ChromaDB for semantic matching
- **Fast LLM**: Groq for sub-second responses

---

## 🔐 Security

- Rate limiting on API endpoints
- Input validation and sanitization
- Secure file upload handling
- CORS protection
- Error sanitization

---

## 📊 Stats

- **Files**: Clean, organized structure
- **Documentation**: Comprehensive guides
- **Tests**: Full test coverage
- **Dependencies**: Minimal, well-maintained
- **Code Quality**: High standards

---

## 🌟 Credits

Built with:
- [FastAPI](https://fastapi.tiangolo.com/) - Modern Python web framework
- [Gradio](https://gradio.app/) - ML web interface
- [ChromaDB](https://www.trychroma.com/) - Vector database
- [LangChain](https://python.langchain.com/) - LLM framework
- [Groq](https://groq.com/) - Fast LLM inference
- [Redis](https://redis.io/) - Caching & queue

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 💡 Support

If you find this project helpful, please consider:
- ⭐ Starring the repository
- 🐛 Reporting bugs
- 💡 Suggesting features
- 🤝 Contributing code

---

## 📞 Contact

For questions or support:
- Open an issue on GitHub
- Check the [docs/COMPLETE_GUIDE.md](docs/COMPLETE_GUIDE.md)
- Review API docs at http://localhost:8000/docs

---

**Made with ❤️ for job seekers worldwide**

*Last Updated: November 21, 2024*
