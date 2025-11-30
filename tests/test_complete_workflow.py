"""Complete workflow test for Multi-Agent Job Hunt System."""
import requests
import json
import time
import os
from pathlib import Path

API_URL = os.getenv("API_URL", "http://localhost:8000")
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:7860")

def print_step(step, description):
    print(f"\n{'='*60}")
    print(f"STEP {step}: {description}")
    print('='*60)

def test_services_health():
    """Test 1: Check all services are running."""
    print_step(1, "Checking Service Health")
    
    try:
        # Test backend health
        response = requests.get(f"{API_URL}/health", timeout=30)
        print(f"✅ Backend Health: {response.status_code}")
        print(json.dumps(response.json(), indent=2))
        
        # Test frontend
        response = requests.get(FRONTEND_URL, timeout=30)
        print(f"✅ Frontend: {response.status_code}")
        
        return True
    except Exception as e:
        print(f"❌ Service health check failed: {e}")
        return False

def test_stats_endpoint():
    """Test 2: Check stats endpoint."""
    print_step(2, "Testing Stats Endpoint")
    
    try:
        response = requests.get(f"{API_URL}/stats")
        data = response.json()
        print(f"✅ Stats retrieved:")
        print(f"  - Personal documents: {data['data']['database']['personal_documents']}")
        print(f"  - Total jobs: {data['data']['database']['total_jobs']}")
        print(f"  - Learning days: {data['data']['learning']['days_completed']}")
        return data
    except Exception as e:
        print(f"❌ Stats check failed: {e}")
        return None

def create_test_resume():
    """Create a realistic test resume."""
    resume_content = """
JOHN DOE
Software Engineer | Full Stack Developer
Email: john.doe@email.com | Phone: +1-234-567-8900
LinkedIn: linkedin.com/in/johndoe | GitHub: github.com/johndoe

PROFESSIONAL SUMMARY
Experienced Software Engineer with 5 years of expertise in Python, JavaScript, and cloud technologies.
Passionate about building scalable applications and solving complex problems.

TECHNICAL SKILLS
- Programming: Python, JavaScript, TypeScript, Java, SQL
- Frameworks: React, Node.js, Django, FastAPI, Express
- Databases: PostgreSQL, MongoDB, Redis, ChromaDB
- Cloud: AWS (EC2, S3, Lambda), Docker, Kubernetes
- Tools: Git, CI/CD, Agile, REST APIs, GraphQL

WORK EXPERIENCE

Senior Software Engineer | TechCorp Inc. | 2021 - Present
- Led development of microservices architecture serving 1M+ users
- Implemented real-time data processing pipeline using Python and Redis
- Reduced API response time by 40% through optimization
- Mentored 5 junior developers

Software Engineer | StartupXYZ | 2019 - 2021
- Built full-stack web applications using React and Node.js
- Designed and implemented RESTful APIs
- Collaborated with cross-functional teams in agile environment

EDUCATION
Bachelor of Science in Computer Science
State University | 2015 - 2019 | GPA: 3.8/4.0

PROJECTS
- Job Hunt Automation System: Multi-agent AI system for job search
- E-commerce Platform: Built scalable online marketplace
- Data Analytics Dashboard: Real-time visualization tool

CERTIFICATIONS
- AWS Certified Solutions Architect
- Docker Certified Associate
"""
    
    resume_path = Path("test_resume.txt")
    resume_path.write_text(resume_content, encoding='utf-8')
    return resume_path

def test_resume_upload():
    """Test 3: Upload resume and verify processing."""
    print_step(3, "Testing Resume Upload & Processing")
    
    try:
        resume_path = create_test_resume()
        
        with open(resume_path, 'rb') as f:
            files = {'file': ('test_resume.txt', f, 'text/plain')}
            response = requests.post(f"{API_URL}/resume/upload", files=files)
        
        print(f"✅ Upload Status: {response.status_code}")
        print(f"   Response: {response.json()}")
        
        # Wait for async processing
        print("⏳ Waiting 5 seconds for async processing...")
        time.sleep(5)
        
        # Check if data was stored
        stats = requests.get(f"{API_URL}/stats").json()
        docs = stats['data']['database']['personal_documents']
        print(f"✅ Personal documents after upload: {docs}")
        
        # Clean up
        resume_path.unlink()
        
        return docs > 0
    except Exception as e:
        print(f"❌ Resume upload failed: {e}")
        return False

def test_profile_queries():
    """Test 4: Test profile agent with various queries."""
    print_step(4, "Testing Profile Agent Queries")
    
    queries = [
        "What is my experience?",
        "What are my technical skills?",
        "Tell me about my projects",
        "What is my educational background?"
    ]
    
    results = []
    for query in queries:
        try:
            response = requests.post(
                f"{API_URL}/query",
                json={"query": query},
                timeout=30
            )
            data = response.json()
            
            print(f"\n📝 Query: '{query}'")
            print(f"   Route: {data.get('route')}")
            print(f"   Agent: {data.get('result', {}).get('agent')}")
            
            if data.get('result', {}).get('answer'):
                answer = data['result']['answer'][:200]
                print(f"   Answer: {answer}...")
                results.append(True)
            else:
                print(f"   ⚠️  No answer in response")
                results.append(False)
                
        except Exception as e:
            print(f"❌ Query failed: {e}")
            results.append(False)
    
    return all(results)

def test_job_matching():
    """Test 5: Test job matching agent."""
    print_step(5, "Testing Job Matching")
    
    try:
        response = requests.post(
            f"{API_URL}/query",
            json={"query": "Find me Python developer jobs"},
            timeout=30
        )
        data = response.json()
        
        print(f"✅ Route: {data.get('route')}")
        print(f"   Agent: {data.get('result', {}).get('agent')}")
        print(f"   Matches: {data.get('result', {}).get('matches', 0)}")
        print(f"   Message: {data.get('result', {}).get('message')}")
        
        return True
    except Exception as e:
        print(f"❌ Job matching failed: {e}")
        return False

def test_learning_roadmap():
    """Test 6: Test learning roadmap generation."""
    print_step(6, "Testing Learning Roadmap Generation")
    
    try:
        response = requests.post(
            f"{API_URL}/query",
            json={"query": "Create a learning roadmap for system design"},
            timeout=30
        )
        data = response.json()
        
        print(f"✅ Route: {data.get('route')}")
        print(f"   Agent: {data.get('result', {}).get('agent')}")
        
        if 'roadmap_title' in data.get('result', {}):
            print(f"   Title: {data['result']['roadmap_title']}")
            print(f"   Days: {data['result']['days']}")
        
        return True
    except Exception as e:
        print(f"❌ Learning roadmap failed: {e}")
        return False

def test_websocket():
    """Test 7: Test WebSocket connection."""
    print_step(7, "Testing WebSocket Connection")
    
    try:
        import websockets
        import asyncio
        
        async def test_ws():
            ws_url = API_URL.replace("http", "ws")
            uri = f"{ws_url}/ws/stream"
            async with websockets.connect(uri) as ws:
                # Receive welcome message
                msg = await ws.recv()
                data = json.loads(msg)
                print(f"✅ WebSocket connected")
                print(f"   Session: {data.get('session_id')}")
                print(f"   Status: {data.get('status')}")
                return True
        
        result = asyncio.run(test_ws())
        return result
        
    except ImportError:
        print("⚠️  websockets module not available, skipping")
        return True
    except Exception as e:
        print(f"❌ WebSocket test failed: {e}")
        return False

def test_api_routes():
    """Test 8: Test various API routes."""
    print_step(8, "Testing API Routes")
    
    routes = [
        ("/", "GET", "Root endpoint"),
        ("/health", "GET", "Health check"),
        ("/stats", "GET", "Statistics"),
    ]
    
    results = []
    for route, method, description in routes:
        try:
            if method == "GET":
                response = requests.get(f"{API_URL}{route}", timeout=30)
            
            status = "✅" if response.status_code == 200 else "❌"
            print(f"{status} {route} ({description}): {response.status_code}")
            results.append(response.status_code == 200)
            
        except Exception as e:
            print(f"❌ {route} failed: {e}")
            results.append(False)
    
    return all(results)

def run_complete_workflow():
    """Run complete workflow test."""
    print("\n" + "="*60)
    print("MULTI-AGENT JOB HUNT SYSTEM - COMPLETE WORKFLOW TEST")
    print("="*60)
    
    tests = [
        ("Service Health", test_services_health),
        ("Stats Endpoint", test_stats_endpoint),
        ("Resume Upload & Processing", test_resume_upload),
        ("Profile Queries", test_profile_queries),
        ("Job Matching", test_job_matching),
        ("Learning Roadmap", test_learning_roadmap),
        ("WebSocket Connection", test_websocket),
        ("API Routes", test_api_routes),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ Test '{name}' crashed: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {name}")
    
    print(f"\n📊 Results: {passed}/{total} tests passed ({passed/total*100:.1f}%)")
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED! System is working correctly.")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Please review the output above.")
    
    return passed == total

if __name__ == "__main__":
    success = run_complete_workflow()
    exit(0 if success else 1)
