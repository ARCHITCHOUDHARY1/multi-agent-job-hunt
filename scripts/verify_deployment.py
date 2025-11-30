"""
Verify Deployment - Comprehensive System Test
Checks all endpoints, frontend availability, and new features.
"""
import requests
import sys
import time
import json
from pathlib import Path

BACKEND_URL = "http://localhost:8000"
FRONTEND_URL = "http://localhost:7860"

def print_status(name, success, details=""):
    status = "✅ PASS" if success else "❌ FAIL"
    print(f"{status} - {name}")
    if details:
        print(f"   {details}")

def test_backend_health():
    try:
        response = requests.get(f"{BACKEND_URL}/health")
        success = response.status_code == 200
        print_status("Backend Health", success, f"Status: {response.status_code}")
        return success
    except Exception as e:
        print_status("Backend Health", False, str(e))
        return False

def test_frontend_availability():
    try:
        response = requests.get(FRONTEND_URL)
        success = response.status_code == 200
        print_status("Frontend Availability", success, f"Status: {response.status_code}")
        return success
    except Exception as e:
        print_status("Frontend Availability", False, str(e))
        return False

def test_monitoring_health():
    try:
        response = requests.get(f"{BACKEND_URL}/monitoring/health")
        data = response.json()
        success = response.status_code == 200 and data.get("success")
        details = ""
        if success:
            report = data.get("report", {})
            details = f"System Status: {report.get('status')}, API Success: {report.get('api', {}).get('success_rate')}%"
        print_status("Monitoring Health", success, details)
        return success
    except Exception as e:
        print_status("Monitoring Health", False, str(e))
        return False

def test_ai_query():
    try:
        payload = {"query": "Hello, are you working?"}
        response = requests.post(f"{BACKEND_URL}/query", json=payload)
        data = response.json()
        success = response.status_code == 200 and data.get("success")
        details = ""
        if success:
            details = f"Route: {data.get('route')}"
        print_status("AI Query Agent", success, details)
        return success
    except Exception as e:
        print_status("AI Query Agent", False, str(e))
        return False

def test_job_matching():
    try:
        payload = {"query": "python developer", "min_score": 50, "n_jobs": 1}
        response = requests.post(f"{BACKEND_URL}/jobs/match", json=payload)
        data = response.json()
        success = response.status_code == 200 and data.get("success")
        details = ""
        if success:
            matches = data.get("matches", [])
            details = f"Found {len(matches)} matches"
        print_status("Job Matching", success, details)
        return success
    except Exception as e:
        print_status("Job Matching", False, str(e))
        return False

def test_resume_upload_mock():
    # Create a dummy PDF file
    dummy_pdf = Path("test_resume.pdf")
    with open(dummy_pdf, "wb") as f:
        f.write(b"%PDF-1.4 dummy content")
    
    try:
        with open(dummy_pdf, "rb") as f:
            files = {"file": ("test_resume.pdf", f, "application/pdf")}
            response = requests.post(f"{BACKEND_URL}/resume/upload", files=files)
        
        data = response.json()
        success = response.status_code == 200 and data.get("success")
        details = ""
        if success:
            details = f"Chunks stored: {data.get('chunks_stored')}"
        else:
            details = f"Status: {response.status_code}, Error: {data.get('error')}"
        print_status("Resume Upload", success, details)
        
        # Cleanup
        if dummy_pdf.exists():
            dummy_pdf.unlink()
            
        return success
    except Exception as e:
        print_status("Resume Upload", False, str(e))
        if dummy_pdf.exists():
            dummy_pdf.unlink()
        return False

def test_data_clearing():
    try:
        response = requests.post(f"{BACKEND_URL}/data/clear")
        data = response.json()
        success = response.status_code == 200 and data.get("success")
        details = ""
        if success:
            details = data.get("message")
        print_status("Data Clearing", success, details)
        return success
    except Exception as e:
        print_status("Data Clearing", False, str(e))
        return False

def main():
    print("\n🚀 Starting System Verification...\n")
    
    # Wait a bit for services to stabilize
    time.sleep(2)
    
    checks = [
        test_backend_health(),
        test_frontend_availability(),
        test_monitoring_health(),
        test_ai_query(),
        test_job_matching(),
        test_resume_upload_mock(),
        test_data_clearing()
    ]
    
    print("\n" + "="*40)
    if all(checks):
        print("✅ ALL SYSTEMS OPERATIONAL")
        print("="*40)
        print("\nAccess Points:")
        print(f"Frontend: {FRONTEND_URL}")
        print(f"Backend:  {BACKEND_URL}")
        print(f"Docs:     {BACKEND_URL}/docs")
    else:
        print("⚠️  SOME CHECKS FAILED")
        print("="*40)
        print("Check the logs above for details.")

if __name__ == "__main__":
    main()
