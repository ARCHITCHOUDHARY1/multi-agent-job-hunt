import requests
import json
import os

API_URL = "http://localhost:8000"

def test_query():
    print("\n--- Testing /query Endpoint ---")
    payload = {"query": "Find me a python job"}
    try:
        response = requests.post(f"{API_URL}/query", json=payload)
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            print("Response:", json.dumps(response.json(), indent=2))
        else:
            print("Error:", response.text)
    except Exception as e:
        print(f"Exception: {e}")

def test_stats():
    print("\n--- Testing /stats Endpoint ---")
    try:
        response = requests.get(f"{API_URL}/stats")
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            print("Response:", json.dumps(response.json(), indent=2))
        else:
            print("Error:", response.text)
    except Exception as e:
        print(f"Exception: {e}")

def test_resume_upload_and_query():
    print("\n--- Testing Resume Upload and Query ---")
    # Create a dummy resume file
    with open("dummy_resume.txt", "w") as f:
        f.write("I am a Python Developer with 5 years of experience in AI and Machine Learning.")
    
    try:
        # Upload
        with open("dummy_resume.txt", "rb") as f:
            files = {"file": ("dummy_resume.txt", f, "text/plain")}
            response = requests.post(f"{API_URL}/resume/upload", files=files)
            print(f"Upload Status: {response.status_code}")
            print("Upload Response:", response.text)
            
        # Wait a bit for async processing
        import time
        time.sleep(2)
        
        # Query specifically for resume info
        payload = {"query": "What is my experience?"}
        response = requests.post(f"{API_URL}/query", json=payload)
        print(f"Query Status: {response.status_code}")
        print("Query Response:", json.dumps(response.json(), indent=2))
        
    except Exception as e:
        print(f"Exception: {e}")
    finally:
        if os.path.exists("dummy_resume.txt"):
            os.remove("dummy_resume.txt")

if __name__ == "__main__":
    test_query()
    test_stats()
    test_resume_upload_and_query()
