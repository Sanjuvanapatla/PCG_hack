
import requests
import json
import logging

# Configuration
EXTRACTION_SERVICE_URL = "http://localhost:8003"

def test_extraction():
    print("\n[1/2] Testing Metadata Extraction...")
    payload = {"text": "This Agreement is made between Parties A and B..."}
    try:
        response = requests.post(f"{EXTRACTION_SERVICE_URL}/extract", json=payload)
        if response.status_code == 200:
            print("✅ Extraction Successful")
            print(json.dumps(response.json(), indent=2))
        else:
            print(f"❌ Extraction Failed: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ Extraction Error: {e}")

def test_comparison():
    print("\n[2/2] Testing Document Comparison...")
    
    # Mock Chunks
    old_chunks = [
        {"text": "The service fee shall be $1000 per month.", "page": 1, "chunk_id": "1"},
        {"text": "This agreement terminates in 30 days.", "page": 1, "chunk_id": "2"}
    ]
    
    new_chunks = [
        {"text": "The service fee shall be $5000 per month.", "page": 1, "chunk_id": "1a"}, # Modified
        {"text": "This agreement terminates in 30 days.", "page": 1, "chunk_id": "2a"}, # Same
        {"text": "New liability clause added.", "page": 1, "chunk_id": "3a"} # Added
    ]
    
    payload = {
        "old_doc_chunks": old_chunks,
        "new_doc_chunks": new_chunks
    }
    
    try:
        response = requests.post(f"{EXTRACTION_SERVICE_URL}/compare", json=payload)
        if response.status_code == 200:
            data = response.json()
            print("✅ Comparison Successful")
            print(json.dumps(data, indent=2))
            
            # Assertions
            changed = data.get("changed_clauses", [])
            added = data.get("added_clauses", [])
            
            if len(changed) >= 1 and len(added) >= 1:
                print("✅ Logic Verification PASSED: Detected changes and additions.")
            else:
                print("❌ Logic Verification FAILED: Missing expected changes/additions.")
        else:
            print(f"❌ Comparison Failed: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ Comparison Error: {e}")

if __name__ == "__main__":
    test_extraction()
    test_comparison()
