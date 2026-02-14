
import requests
import json
import time
import os

# Configuration
GATEWAY_URL = "http://localhost:3000/api/v1"
UPLOAD_ENDPOINT = f"{GATEWAY_URL}/documents/upload"
INDEX_ENDPOINT = f"{GATEWAY_URL}/embeddings/index-document"
QUERY_ENDPOINT = f"{GATEWAY_URL}/embeddings/query-similarity"

SAMPLE_PDF = "test_clean.pdf"

def step_1_upload_document():
    print(f"\n[1/3] Uploading {SAMPLE_PDF}...")
    if not os.path.exists(SAMPLE_PDF):
        # Create a dummy PDF if strictly needed, but we should have it from previous steps
        # For now assuming it exists or using one of the generated ones
        pass

    try:
        with open(SAMPLE_PDF, "rb") as f:
            # Explicitly set filename and content_type
            files = {"file": (SAMPLE_PDF, f, "application/pdf")}
            response = requests.post(UPLOAD_ENDPOINT, files=files)
            
        if response.status_code == 200:
            print("✅ Upload Successful")
            data = response.json()
            # print(json.dumps(data, indent=2))
            return data
        else:
            print(f"❌ Upload Failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ Upload Error: {e}")
        return None

def step_2_index_document(doc_data):
    print(f"\n[2/3] Indexing Document {doc_data.get('document_id')}...")
    
    # doc_data matches the structure expected by IndexRequest:
    # { "document_id": "...", "chunks": [...] }
    # So we can pass it directly
    
    try:
        response = requests.post(INDEX_ENDPOINT, json=doc_data)
        
        if response.status_code == 200:
            print("✅ Indexing Successful")
            print(f"Response: {response.json()}")
            return True
        else:
            print(f"❌ Indexing Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Indexing Error: {e}")
        return False

def step_3_query_document():
    print(f"\n[3/3] Querying for 'selectable text'...")
    
    payload = {
        "query": "selectable text",
        "top_k": 3,
        "threshold": 1.0
    }
    
    try:
        response = requests.post(QUERY_ENDPOINT, json=payload)
        
        if response.status_code == 200:
            results = response.json().get("results", [])
            print(f"✅ Query Successful. Found {len(results)} results.")
            if results:
                top_match = results[0]
                print(f"Top Match Score: {top_match['score']}")
                print(f"Expected Text snippet: 'selectable text'")
                print(f"Actual Text: {top_match['metadata']['text']}")
                
                if "selectable text" in top_match['metadata']['text']:
                    print("✅ Verification PASSED: Content match confirmed.")
                    return True
                else:
                    print("❌ Verification FAILED: Top result content mismatch.")
                    return False
            else:
                print("❌ Verification FAILED: No results found.")
                return False
        else:
            print(f"❌ Query Failed: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Query Error: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Starting End-to-End System Verification")
    
    # Prerequisite: ensure test_clean.pdf exists
    if not os.path.exists(SAMPLE_PDF):
        print(f"Generating {SAMPLE_PDF}...")
        try:
            from reportlab.pdfgen import canvas
            c = canvas.Canvas(SAMPLE_PDF)
            c.drawString(100, 750, "This is a clean, digitally created PDF with selectable text.")
            c.save()
        except:
            print("Could not generate PDF. Please ensure test_clean.pdf exists.")
            exit(1)

    doc_data = step_1_upload_document()
    if doc_data:
        success = step_2_index_document(doc_data)
        if success:
            # Short wait for indexing to persist/be available if async (it's sync now but good practice)
            time.sleep(1) 
            step_3_query_document()
