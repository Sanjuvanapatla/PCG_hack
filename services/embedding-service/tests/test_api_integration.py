
import unittest
import requests
import json
import uuid

class TestEmbeddingAPI(unittest.TestCase):
    BASE_URL = "http://localhost:3000/api/v1/embeddings"
    
    def test_full_flow(self):
        # 1. Index Document
        doc_id = str(uuid.uuid4())
        chunks = [
            {
                "chunk_id": str(uuid.uuid4()),
                "text": "The quick brown fox jumps over the lazy dog.",
                "page": 1,
                "section": "Example",
                "clause_number": "1.1",
                "ocr_confidence": 1.0,
                "parsing_confidence": 1.0
            },
            {
                "chunk_id": str(uuid.uuid4()),
                "text": "This is a clean, digitally created PDF with selectable text.",
                "page": 1,
                "section": "Example",
                "clause_number": None,
                "ocr_confidence": 1.0,
                "parsing_confidence": 1.0
            }
        ]
        
        index_payload = {
            "document_id": doc_id,
            "chunks": chunks
        }
        
        print(f"Sending Index Request for {doc_id}...")
        response = requests.post(f"{self.BASE_URL}/index-document", json=index_payload)
        
        # Debugging
        if response.status_code != 200:
            print(f"Index Failed: {response.text}")
            
        self.assertEqual(response.status_code, 200)
        self.assertIn("Successfully indexed", response.json().get("message", ""))
        
        # 2. Query Similarity
        query_payload = {
            "query": "selectable text",
            "top_k": 2
        }
        
        print("Sending Query Request...")
        response = requests.post(f"{self.BASE_URL}/query-similarity", json=query_payload)
        
        if response.status_code != 200:
            print(f"Query Failed: {response.text}")
            
        self.assertEqual(response.status_code, 200)
        results = response.json().get("results", [])
        self.assertTrue(len(results) > 0)
        
        print("Query Results:", json.dumps(results, indent=2))
        
        # Check if the relevant chunk is retrieved
        found = False
        for res in results:
            if "selectable text" in res['metadata']['text']:
                found = True
                break
        self.assertTrue(found, "Expected relevant chunk not found within top results.")

if __name__ == '__main__':
    unittest.main()
