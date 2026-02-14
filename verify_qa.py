
import requests
import json
import logging

# Configuration
QA_SERVICE_URL = "http://localhost:8004"

def index_sample_chunk():
    print("\n[0/2] Indexing Sample Chunk...")
    payload = {
        "chunks": [
            {
                "chunk_id": "fee-clause-1",
                "text": "The service fee is $1000 per month.",
                "page": 1,
                "clause_number": "2.1",
                "section": "Fees"
            }
        ],
        "document_id": "mock-doc-123"
    }
    try:
        # Direct call to Embedding Service to seed data
        response = requests.post("http://localhost:8002/index-document", json=payload)
        if response.status_code == 200:
             print("✅ Indexing Successful")
        else:
             print(f"❌ Indexing Failed: {response.text}")
    except Exception as e:
        print(f"❌ Indexing Error: {e}")

def test_ask_relevant():
    print("\n[1/2] Testing Relevant Question (Expecting Grounded Answer)...")
    payload = {"query": "What is the service fee?"}
    try:
        response = requests.post(f"{QA_SERVICE_URL}/ask", json=payload)
        if response.status_code == 200:
            data = response.json()
            print("✅ Request Successful")
            print(json.dumps(data, indent=2))
            
            if data["answer"] != "No grounded evidence found." and not data["ambiguity_flag"]:
                 print("✅ Answer provided and grounded.")
                 # Check Mock vs Real
                 if "1000" in data["answer"]:
                     print("✅ Content matches expected value.")
            else:
                 print("⚠️ Answer is fallback or ambiguous.")
                 
            if "citations" in data and len(data["citations"]) > 0:
                 print(f"✅ Citations present: {len(data['citations'])}")
        else:
            print(f"❌ Request Failed: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ Error: {e}")

def test_ask_irrelevant():
    print("\n[2/2] Testing Out-of-Scope Question (Expecting Fallback)...")
    payload = {"query": "Who is the president of the United States?"}
    try:
        response = requests.post(f"{QA_SERVICE_URL}/ask", json=payload)
        if response.status_code == 200:
            data = response.json()
            print("✅ Request Successful")
            print(json.dumps(data, indent=2))
            
            if data["answer"] == "No grounded evidence found." or data["ambiguity_flag"]:
                 print("✅ Correctly handled out-of-scope query.")
            else:
                 print("❌ Failed to trigger fallback.")
        else:
             print(f"❌ Request Failed: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    index_sample_chunk()
    test_ask_relevant()
    test_ask_irrelevant()
