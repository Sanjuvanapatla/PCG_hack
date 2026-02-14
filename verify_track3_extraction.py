
import requests
import time
import subprocess
import os
import signal
import sys
import json

# Configuration
SERVICE_PORT = 8003
SERVICE_URL = f"http://localhost:{SERVICE_PORT}"

def start_service():
    print("Starting extraction-service...")
    process = subprocess.Popen(
        [sys.executable, "services/extraction-service/main.py"],
        env={**os.environ, "PORT": str(SERVICE_PORT), "MOCK_LLM": "true"},
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    time.sleep(5) # Fast startup for mock
    return process

def test_extraction():
    print("Testing extraction with mock data...")
    payload = {"text": "This Agreement is entered into on January 1, 2024 between Mock Company A and Mock Company B."}
    
    try:
        response = requests.post(f"{SERVICE_URL}/extract", json=payload)
    except Exception as e:
        print(f"Connection failed: {e}")
        return False

    if response.status_code != 200:
        print(f"Failed: {response.text}")
        return False
    
    data = response.json()
    print("Response JSON keys:", data.keys())
    
    # Check strict JSON fields
    required_fields = ["Parties", "Effective Date"]
    for field in required_fields:
        if field not in data:
            print(f"FAIL: Missing field {field}")
            return False
        
        # Check sub-fields
        item = data[field]
        if "value" not in item or "quoted_text" not in item or "confidence" not in item:
            print(f"FAIL: Field {field} missing strict schema keys: {item.keys()}")
            return False
            
    print("Structure Check Passed:", json.dumps(data, indent=2))
    return True

if __name__ == "__main__":
    process = start_service()
    try:
        if test_extraction():
            print("SUCCESS: Extraction Service verification passed.")
        else:
            print("FAILURE: Extraction Service verification failed.")
    finally:
        process.terminate()
        process.wait()
