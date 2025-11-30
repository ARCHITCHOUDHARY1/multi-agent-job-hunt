import requests
import json

API_URL = "http://localhost:8000"

def check_stats():
    try:
        response = requests.get(f"{API_URL}/stats")
        print(json.dumps(response.json(), indent=2))
    except Exception as e:
        print(e)

if __name__ == "__main__":
    check_stats()
