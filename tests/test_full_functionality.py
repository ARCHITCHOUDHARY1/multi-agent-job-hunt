"""Comprehensive Full-Stack Functionality Test"""
import requests
import json
import time
from pathlib import Path

import os

# Configuration
API_URL = os.getenv("API_URL", "http://localhost:8000")
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:7860")

def print_section(title):
    print(f"\n{'='*70}")
    print(f"  {title}")
    print('='*70)

def test_result(test_name, passed, details=""):
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"{status}: {test_name}")
    if details:
        print(f"   {details}")
    return passed

# Test Results Tracker
results = {"passed": 0, "failed": 0, "tests": []}

def run_test(name, func):
    try:
        result = func()
        results["tests"].append({"name": name, "passed": result})
        if result:
            results["passed"] += 1
        else:
            results["failed"] += 1
        return result
    except Exception as e:
        print(f"❌ FAIL: {name}")
        print(f"   Error: {e}")
        results["tests"].append({"name": name, "passed": False})
        results["failed"] += 1
        return False

# ============================================================================
# BACKEND TESTS
# ============================================================================

print_section("BACKEND API TESTS")

def test_backend_health():
    r = requests.get(f"{API_URL}/health", timeout=10)
    data = r.json()
    return test_result(
        "Backend Health Check",
        r.status_code == 200 and data["status"] == "healthy",
        f"Status: {data['status']}, DB: {data['database']}"
    )

def test_backend_stats():
    r = requests.get(f"{API_URL}/stats", timeout=10)
    data = r.json()
    return test_result(
        "Stats Endpoint",
        r.status_code == 200 and "data" in data,
        f"Personal docs: {data['data']['database']['personal_documents']}"
    )

def test_backend_root():
    r = requests.get(f"{API_URL}/", timeout=10)
    data = r.json()
    return test_result(
        "Root Endpoint",
        r.status_code == 200 and "message" in data,
        data.get("message", "")[:50]
    )

# ============================================================================
# FRONTEND TESTS
# ============================================================================

print_section("FRONTEND TESTS")

def test_frontend_accessible():
    r = requests.get(FRONTEND_URL, timeout=10)
    return test_result(
        "Frontend Accessibility",
        r.status_code == 200,
        f"Response size: {len(r.text)} bytes"
    )

def test_frontend_gradio():
    r = requests.get(FRONTEND_URL, timeout=10)
    has_gradio = "gradio" in r.text.lower() or "ai career assistant" in r.text.lower()
    return test_result(
        "Gradio Interface Loaded",
        has_gradio,
        "Gradio UI elements detected" if has_gradio else "Gradio not found"
    )

# ============================================================================
# AGENT TESTS
# ============================================================================

print_section("AI AGENT TESTS")

def test_query_agent(query, expected_route):
    r = requests.post(
        f"{API_URL}/query",
        json={"query": query},
        timeout=30
    )
    data = r.json()
    route = data.get("route", "")
    success = data.get("success", False)
    
    return test_result(
        f"Query Agent ({expected_route})",
        r.status_code == 200 and success and route == expected_route,
        f"Query: '{query[:40]}...' → Route: {route}"
    )

def test_profile_agent():
    return test_query_agent("What is my experience?", "profile")

def test_matching_agent():
    return test_query_agent("Find me Python developer jobs", "matching")

def test_learning_agent():
    return test_query_agent("Create a learning roadmap for React", "improvement")

def test_general_agent():
    return test_query_agent("What can you do?", "general")

# ============================================================================
# RESUME UPLOAD TEST
# ============================================================================

print_section("RESUME UPLOAD & PROCESSING")

def test_resume_upload():
    # Create test resume
    resume_content = """
JOHN DOE
Senior Software Engineer

SKILLS:
Python, JavaScript, React, Node.js, Docker, AWS

EXPERIENCE:
Senior Software Engineer | TechCorp | 2020-Present
- Built scalable microservices
- Led team of 5 developers

Software Engineer | StartupXYZ | 2018-2020
- Developed web applications
- Implemented CI/CD pipelines
"""
    
    resume_path = Path("test_resume_fullcheck.txt")
    resume_path.write_text(resume_content, encoding='utf-8')
    
    try:
        # Upload
        with open(resume_path, 'rb') as f:
            files = {'file': ('test_resume.txt', f, 'text/plain')}
            r = requests.post(f"{API_URL}/resume/upload", files=files, timeout=10)
        
        upload_success = r.status_code == 200
        
        # Wait for processing
        time.sleep(3)
        
        # Verify stats increased
        stats = requests.get(f"{API_URL}/stats", timeout=10).json()
        docs_count = stats['data']['database']['personal_documents']
        
        # Clean up
        resume_path.unlink()
        
        return test_result(
            "Resume Upload & Processing",
            upload_success and docs_count > 0,
            f"Upload: {r.status_code}, Documents: {docs_count}"
        )
    except Exception as e:
        if resume_path.exists():
            resume_path.unlink()
        raise e

# ============================================================================
# DATABASE TESTS
# ============================================================================

print_section("DATABASE OPERATIONS")

def test_chromadb_personal():
    r = requests.get(f"{API_URL}/stats", timeout=10)
    data = r.json()
    personal_docs = data['data']['database']['personal_documents']
    return test_result(
        "ChromaDB Personal Collection",
        personal_docs >= 0,
        f"Documents stored: {personal_docs}"
    )

def test_chromadb_jobs():
    r = requests.get(f"{API_URL}/stats", timeout=10)
    data = r.json()
    jobs = data['data']['database']['total_jobs']
    return test_result(
        "ChromaDB Jobs Collection",
        jobs >= 0,
        f"Jobs stored: {jobs}"
    )

# ============================================================================
# INTEGRATION TESTS
# ============================================================================

print_section("END-TO-END INTEGRATION")

def test_full_workflow():
    """Test complete workflow: upload resume → query profile"""
    try:
        # 1. Get initial stats
        r = requests.get(f"{API_URL}/stats", timeout=10)
        initial_docs = r.json()['data']['database']['personal_documents']
        
        # 2. Upload resume
        timestamp = int(time.time())
        resume_content = f"Software Engineer with 5 years Python experience. Unique ID: {timestamp}. Skills: Python, Docker, Kubernetes."
        resume_path = Path(f"test_e2e_resume_{timestamp}.txt")
        resume_path.write_text(resume_content, encoding='utf-8')
        
        with open(resume_path, 'rb') as f:
            files = {'file': (f'test_e2e_{timestamp}.txt', f, 'text/plain')}
            r = requests.post(f"{API_URL}/resume/upload", files=files, timeout=10)
        
        upload_ok = r.status_code == 200
        
        # 3. Wait for processing
        time.sleep(10)
        
        # 4. Query profile
        r = requests.post(
            f"{API_URL}/query",
            json={"query": "What are my skills?"},
            timeout=30
        )
        query_data = r.json()
        query_ok = query_data.get("success", False)
        
        # 5. Verify stats updated
        r = requests.get(f"{API_URL}/stats", timeout=10)
        final_docs = r.json()['data']['database']['personal_documents']
        
        # Clean up
        if resume_path.exists():
            resume_path.unlink()
        
        workflow_ok = upload_ok and query_ok and final_docs > initial_docs
        
        return test_result(
            "Full Workflow (Upload → Process → Query)",
            workflow_ok,
            f"Upload: {upload_ok}, Query: {query_ok}, Docs: {initial_docs}→{final_docs}"
        )
    except Exception as e:
        if 'resume_path' in locals() and resume_path.exists():
            resume_path.unlink()
        raise e

# ============================================================================
# RUN ALL TESTS
# ============================================================================

print("\n" + "="*70)
print("  MULTI-AGENT JOB HUNT SYSTEM - FULL FUNCTIONALITY TEST")
print("="*70)

try:
    # Backend Tests
    run_test("Backend Health", test_backend_health)
    run_test("Backend Stats", test_backend_stats)
    run_test("Backend Root", test_backend_root)
    
    # Frontend Tests
    run_test("Frontend Accessible", test_frontend_accessible)
    run_test("Frontend Gradio UI", test_frontend_gradio)
    
    # Agent Tests
    run_test("Profile Agent", test_profile_agent)
    run_test("Matching Agent", test_matching_agent)
    run_test("Learning Agent", test_learning_agent)
    run_test("General Agent", test_general_agent)
    
    # Resume Upload
    run_test("Resume Upload", test_resume_upload)
    
    # Database Tests
    run_test("ChromaDB Personal", test_chromadb_personal)
    run_test("ChromaDB Jobs", test_chromadb_jobs)
    
    # Integration Test
    run_test("Full E2E Workflow", test_full_workflow)

except KeyboardInterrupt:
    print("\n\n⚠️  Tests interrupted by user")
except Exception as e:
    print(f"\n\n❌ Test suite crashed: {e}")
    import traceback
    traceback.print_exc()

# ============================================================================
# RESULTS SUMMARY
# ============================================================================

print("\n" + "="*70)
print("  TEST RESULTS SUMMARY")
print("="*70)

total = results["passed"] + results["failed"]
pass_rate = (results["passed"] / total * 100) if total > 0 else 0

print(f"\n📊 Overall Results:")
print(f"   Total Tests: {total}")
print(f"   ✅ Passed: {results['passed']}")
print(f"   ❌ Failed: {results['failed']}")
print(f"   📈 Pass Rate: {pass_rate:.1f}%")

if results["failed"] > 0:
    print(f"\n⚠️  Failed Tests:")
    for test in results["tests"]:
        if not test["passed"]:
            print(f"   - {test['name']}")

print("\n" + "="*70)

if results["failed"] == 0:
    print("🎉 ALL TESTS PASSED - SYSTEM FULLY FUNCTIONAL!")
    exit(0)
else:
    print(f"⚠️  {results['failed']} TEST(S) FAILED - REVIEW REQUIRED")
    exit(1)
