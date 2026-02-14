
import requests
import time
import subprocess
import os
import signal
import sys
import json

# Configuration
SERVICE_PORT = 8005
SERVICE_URL = f"http://localhost:{SERVICE_PORT}"

def start_service():
    print("Starting qa-service...")
    process = subprocess.Popen(
        [sys.executable, "services/qa-service/main.py"],
        env={**os.environ, "PORT": str(SERVICE_PORT), "MOCK_LLM": "true", "EMBEDDING_SERVICE_URL": "http://localhost:8002"},
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    time.sleep(5) # Fast startup for mock
    return process

def test_ask():
    print("Testing QA with mock questions...")
    
    # Test 1: Found
    payload = {"query": "What is the effective date?"}
    try:
        response = requests.post(f"{SERVICE_URL}/ask", json=payload)
    except Exception as e:
        print(f"Connection failed: {e}")
        return False
        
    if response.status_code != 200:
        print(f"Failed: {response.text}")
        return False
        
    data = response.json()
    print("Response (Found):", json.dumps(data, indent=2))
    
    if "supporting_quote" not in data or "confidence" not in data:
        print("FAIL: Missing structure keys.")
        return False
        
    if data["answer"] == "No grounded evidence found.":
         print("FAIL: Should have found answer.")
         return False

    # Test 2: Not Found
    payload = {"query": "What is the capital of Mars?"}
    response = requests.post(f"{SERVICE_URL}/ask", json=payload)
    data = response.json()
    print("Response (Not Found):", json.dumps(data, indent=2))
    
    # Check for "No grounded evidence found" (case insensitive or exact?)
    # Mock returns: "No grounded evidence found."
    if "No grounded evidence found" not in data["answer"]:
        print("FAIL: strict not found policy broken.")
        return False
        
    return True

if __name__ == "__main__":
    process = start_service()
    try:
        if test_ask():
            print("SUCCESS: QA Service verification passed.")
        else:
            print("FAILURE: QA Service verification failed.")
    finally:
        process.terminate()
        process.wait()
