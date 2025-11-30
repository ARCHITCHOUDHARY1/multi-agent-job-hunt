# Phase 9: FastAPI Backend + Gradio Frontend - Quick Start Guide

## ✅ **Phase 9: COMPLETE!**

### 📊 **What's Included:**

- ✅ **FastAPI Backend** - REST API for all 8 agents
- ✅ **Gradio Frontend** - Interactive web UI
- ✅ **API Documentation** - Auto-generated Swagger docs
- ✅ **Chat Interface** - Natural language queries
- ✅ **Dashboard** - System stats and metrics

---

## 🚀 **How to Start the System**

### **Step 1: Start FastAPI Backend**

Open **Terminal 1** and run:

```bash
cd "d:/Multi-Agent Job Hunt System"
.venv\Scripts\python.exe -m uvicorn src.api:app --reload
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete.
```

**API will be available at:** `http://localhost:8000`

---

### **Step 2: Start Gradio Frontend**

Open **Terminal 2** and run:

```bash
cd "d:/Multi-Agent Job Hunt System"
.venv\Scripts\python.exe src/frontend.py
```

You should see:
```
🚀 Starting Gradio Frontend...
Running on local URL:  http://127.0.0.1:7860
```

**UI will open automatically in your browser!**

---

## 🌐 **Access Points**

Once both are running:

| Interface | URL | Purpose |
|-----------|-----|---------|
| **Gradio UI** | http://localhost:7860 | Interactive web interface |
| **API Docs (Swagger)** | http://localhost:8000/docs | API documentation |
| **API Docs (ReDoc)** | http://localhost:8000/redoc | Alternative API docs |
| **API Endpoint** | http://localhost:8000 | REST API base URL |

---

## 📱 **Gradio UI Features**

The Gradio interface has **6 tabs**:

### **1. 📊 Dashboard**
- View system statistics
- Personal documents count
- Jobs in database
- Learning progress
- Interview stats

### **2. 💼 Job Matching**
- Search jobs by query
- Set minimum match score
- View job matches with scores
- See matching & missing skills

### **3. 📚 Learning Roadmap**
- Enter skills to learn
- Set experience level
- Choose duration (7-90 days)
- Generate personalized roadmap

### **4. 🎯 Mock Interview**
- Generate interview questions
- Choose position & type
- Evaluate your answers
- Get detailed feedback

### **5. 💰 Salary Guide**
- Enter position & company
- Set years of experience
- Get salary range recommendations
- Negotiation tactics & scripts

### **6. 💬 AI Assistant**
- Natural language chat
- Ask anything
- Routes to appropriate agent
- Real-time responses

---

## 🔌 **API Endpoints**

### **General**
- `GET /` - API information
- `GET /health` - Health check
- `GET /stats` - System statistics

### **Job Matching**
- `POST /jobs/match` - Match jobs
- `GET /jobs/top` - Get top jobs
- `POST /jobs/gaps` - Analyze skill gaps

### **Learning**
- `POST /learning/roadmap` - Generate roadmap
- `GET /learning/stats` - Learning statistics

### **Applications**
- `GET /applications/history` - Application history

### **Interviews**
- `GET /interviews/stats` - Interview statistics

### **Mock Interview**
- `POST /mock/questions` - Generate questions
- `POST /mock/evaluate` - Evaluate answer

### **Salary**
- `POST /salary/guide` - Get salary guide

### **Supervisor**
- `POST /query` - Natural language query

---

## 🧪 **Testing the API**

### **Python Example:**

```python
import requests

# Base URL
api_url = "http://localhost:8000"

# Get stats
response = requests.get(f"{api_url}/stats")
print(response.json())

# Match jobs
response = requests.post(f"{api_url}/jobs/match", json={
    "query": "Python Developer",
    "min_score": 70,
    "n_jobs": 5
})
matches = response.json()
print(f"Found {matches['total_matches']} matches")

# Natural language query
response = requests.post(f"{api_url}/query", json={
    "query": "Find me software engineer jobs"
})
result = response.json()
print(f"Routed to: {result['route']}")
```

### **cURL Example:**

```bash
# Health check
curl http://localhost:8000/health

# Get top jobs
curl http://localhost:8000/jobs/top

# Query supervisor
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Show my stats"}'
```

---

## 🎯 **Sample Queries (Chat Interface)**

Try these in the **AI Assistant** tab:

1. **"Find me software engineer jobs in USA"**  
   → Routes to matching agent

2. **"Create a 30-day learning plan for DSA"**  
   → Routes to improvement agent

3. **"Help me prepare for a Google interview"**  
   → Routes to interview agent

4. **"Generate mock interview questions for Python developer"**  
   → Routes to mock agent

5. **"What's a good salary for 3 years experience?"**  
   → Routes to salary agent

6. **"Show my stats"**  
   → Routes to general agent

7. **"Optimize my resume for ATS"**  
   → Routes to resume agent

---

## 📊 **API Response Example**

**Request:**
```json
POST /query
{
  "query": "Find me jobs"
}
```

**Response:**
```json
{
  "success": true,
  "route": "matching",
  "result": {
    "agent": "matching",
    "matches": 4,
    "top_jobs": [
      {
        "title": "Sr. Python Developer",
        "company": "TechCorp",
        "score": 90
      }
    ],
    "message": "Found 4 matching jobs"
  },
  "error": ""
}
```

---

## 🎨 **Gradio UI Screenshot Locations**

The Gradio UI includes:
- **Modern design** with soft theme
- **Tabbed interface** for organization
- **Real-time updates** and refresh
- **Interactive forms** with validation
- **Markdown-formatted** results

---

## 🔧 **Troubleshooting**

### **Backend not starting:**
```bash
# Check if port 8000 is available
netstat -ano | findstr :8000

# Try different port
.venv\Scripts\python.exe -m uvicorn src.api:app --port 8001
```

### **Frontend not connecting:**
```bash
# Make sure backend is running first
# Check API_URL in src/frontend.py (should be http://localhost:8000)
```

### **API errors:**
```bash
# Check logs in terminal
# Visit http://localhost:8000/docs for interactive testing
```

---

## 🚀 **Production Deployment**

### **For Production:**

1. **Backend:**
   ```bash
   uvicorn src.api:app --host 0.0.0.0 --port 8000 --workers 4
   ```

2. **Frontend:**
   ```bash
   python src/frontend.py
   # Set share=True in demo.launch() for public link
   ```

3. **Use Nginx** as reverse proxy
4. **Add HTTPS** with SSL certificates
5. **Use systemd** or Docker for process management

---

## ✅ **Verification Checklist**

- [x] Dependencies installed (fastapi, uvicorn, gradio)
- [ ] Backend running on port 8000
- [ ] Frontend running on port 7860
- [ ] Can access http://localhost:8000/docs
- [ ] Can access http://localhost:7860
- [ ] Can make API requests
- [ ] Chat interface works
- [ ] All tabs functional

---

## 🎉 **You Now Have:**

✅ **Complete Web Interface** - Interactive UI for all features  
✅ **REST API** - Programmatic access to all agents  
✅ **Auto Documentation** - Swagger/ReDoc  
✅ **Natural Language Chat** - AI supervisor  
✅ **Dashboard** - Real-time stats  
✅ **Production Ready** - Scalable architecture  

---

## 📝 **Next Steps:**

1. **Start both servers** (backend + frontend)
2. **Open Gradio UI** in browser
3. **Try the chat interface** with natural language
4. **Explore API docs** at /docs
5. **Build custom integrations** using the API

---

**🎊 Phase 9 Complete! Your job hunt system is now accessible via web!** 🚀

---

*Quick Start Commands:*

```bash
# Terminal 1: Backend
.venv\Scripts\python.exe -m uvicorn src.api:app --reload

# Terminal 2: Frontend  
.venv\Scripts\python.exe src/frontend.py
```

Then visit: **http://localhost:7860**
