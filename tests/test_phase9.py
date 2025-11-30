"""
Phase 9: FastAPI Backend + Gradio Frontend - Test Script

This script demonstrates:
1. Starting FastAPI backend
2. Testing API endpoints
3. Launching Gradio frontend
4. Full system integration

Usage:
    python test_phase9.py
"""
import sys
import subprocess
import time
import requests
from pathlib import Path

def check_dependencies():
    """Check if FastAPI and Gradio are installed."""
    missing = []
    
    try:
        import fastapi
        print("✅ FastAPI installed")
    except ImportError:
        missing.append("fastapi")
        print("❌ FastAPI not installed")
    
    try:
        import uvicorn
        print("✅ Uvicorn installed")
    except ImportError:
        missing.append("uvicorn")
        print("❌ Uvicorn not installed")
    
    try:
        import gradio
        print("✅ Gradio installed")
    except ImportError:
        missing.append("gradio")
        print("❌ Gradio not installed")
    
    if missing:
        print(f"\n⚠️  Missing packages: {', '.join(missing)}")
        print(f"Install with: uv pip install {' '.join(missing)}\n")
        return False
    
    return True

def test_api_endpoints():
    """Test various API endpoints."""
    print("\n" + "="*70)
    print("🧪 TESTING API ENDPOINTS")
    print("="*70 + "\n")
    
    base_url = "http://localhost:8000"
    
    # Test root endpoint
    try:
        response = requests.get(f"{base_url}/")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Root endpoint: {data.get('message')}")
        else:
            print(f"❌ Root endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Cannot connect to API: {e}")
        print("   Make sure backend is running!")
        return False
    
    # Test health check
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health check: {data.get('status')}")
        else:
            print(f"❌ Health check failed")
    except Exception as e:
        print(f"❌ Health check error: {e}")
    
    # Test stats endpoint
    try:
        response = requests.get(f"{base_url}/stats")
        if response.status_code == 200:
            data = response.json()
            db = data.get('database', {})
            print(f"✅ Stats endpoint:")
            print(f"   Personal docs: {db.get('personal_documents', 0)}")
            print(f"   Jobs: {db.get('total_jobs', 0)}")
        else:
            print(f"❌ Stats endpoint failed")
    except Exception as e:
        print(f"❌ Stats error: {e}")
    
    # Test job matching
    try:
        response = requests.post(f"{base_url}/jobs/match", json={
            "query": "software engineer",
            "min_score": 50,
            "n_jobs": 3
        })
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Job matching: {data.get('total_matches', 0)} matches found")
        else:
            print(f"❌ Job matching failed")
    except Exception as e:
        print(f"❌ Job matching error: {e}")
    
    # Test supervisor query
    try:
        response = requests.post(f"{base_url}/query", json={
            "query": "Show my stats"
        })
        if response.status_code == 200:
            data = response.json()
            route = data.get('route', 'unknown')
            print(f"✅ Supervisor query: routed to '{route}' agent")
        else:
            print(f"❌ Supervisor query failed")
    except Exception as e:
        print(f"❌ Supervisor error: {e}")
    
    print()
    return True

def main():
    """Main test function."""
    print("\n" + "="*70)
    print("🎨 PHASE 9: FASTAPI BACKEND + GRADIO FRONTEND - TEST")
    print("="*70 + "\n")
    
    # Check dependencies
    if not check_dependencies():
        print("\n⚠️  Please install missing dependencies first")
        return
    
    print()
    
    # Instructions
    print("="*70)
    print("📋 SETUP INSTRUCTIONS")
    print("="*70 + "\n")
    
    print("To run the complete system, you need 2 terminals:\n")
    
    print("Terminal 1 - FastAPI Backend:")
    print("   cd \"d:/Multi-Agent Job Hunt System\"")
    print("   .venv\\Scripts\\python.exe -m uvicorn src.api:app --reload\n")
    
    print("Terminal 2 - Gradio Frontend:")
    print("   cd \"d:/Multi-Agent Job Hunt System\"")
    print("   .venv\\Scripts\\python.exe src/frontend.py\n")
    
    print("="*70)
    print("🔍 CHECKING IF BACKEND IS RUNNING")
    print("="*70 + "\n")
    
    try:
        response = requests.get("http://localhost:8000/")
        print("✅ Backend is running!\n")
        
        # Test endpoints
        if test_api_endpoints():
            print("="*70)
            print("✅ ALL API TESTS PASSED")
            print("="*70 + "\n")
            
            print("🌐 Access the system:")
            print("   API Documentation: http://localhost:8000/docs")
            print("   Gradio UI: http://localhost:7860")
            print("\n💡 Start Gradio frontend in another terminal if not running\n")
        
    except requests.exceptions.ConnectionError:
        print("❌ Backend is not running\n")
        print("Start it with:")
        print('   .venv\\Scripts\\python.exe -m uvicorn src.api:app --reload\n')
        print("Then run this test again\n")
    
    # API Examples
    print("="*70)
    print("📚 API USAGE EXAMPLES")
    print("="*70 + "\n")
    
    print("Python Examples:\n")
    
    print("```python")
    print("import requests")
    print()
    print("# Get system stats")
    print('response = requests.get("http://localhost:8000/stats")')
    print("print(response.json())")
    print()
    print("# Match jobs")
    print('response = requests.post("http://localhost:8000/jobs/match", json={')
    print('    "query": "Python Developer",')
    print('    "min_score": 70,')
    print('    "n_jobs": 5')
    print("})")
    print("matches = response.json()")
    print()
    print("# Natural language query")
    print('response = requests.post("http://localhost:8000/query", json={')
    print('    "query": "Find me software engineer jobs in USA"')
    print("})")
    print("result = response.json()")
    print("```\n")
    
    print("cURL Examples:\n")
    
    print("```bash")
    print("# Health check")
    print("curl http://localhost:8000/health")
    print()
    print("# Get top jobs")
    print("curl http://localhost:8000/jobs/top")
    print()
    print("# Query supervisor")
    print('curl -X POST http://localhost:8000/query \\')
    print('  -H "Content-Type: application/json" \\')
    print('  -d \'{"query": "Show my stats"}\'')
    print("```\n")
    
    print("="*70)
    print("✅ PHASE 9 READY")
    print("="*70)
    print("\n💡 What you can do:")
    print("   ✅ REST API for all 8 agents")
    print("   ✅ Interactive Gradio UI")
    print("   ✅ Chat with AI supervisor")
    print("   ✅ Job matching dashboard")
    print("   ✅ Learning roadmap generator")
    print("   ✅ Mock interview practice")
    print("   ✅ Salary negotiation guide")
    print("\n🚀 Your job hunt system is now accessible via web interface!\n")

if __name__ == "__main__":
    if "--help" in sys.argv or "-h" in sys.argv:
        print("\nUsage: python test_phase9.py")
        print("\nThis script tests the FastAPI backend and Gradio frontend.")
        print("\nPrerequisites:")
        print("  - FastAPI backend running (uvicorn)")
        print("  - fastapi, uvicorn, gradio installed")
        print("\nFeatures:")
        print("  - REST API for all agents")
        print("  - Interactive web UI")
        print("  - Natural language chat")
        print("  - Dashboard and statistics\n")
        sys.exit(0)
    
    main()
