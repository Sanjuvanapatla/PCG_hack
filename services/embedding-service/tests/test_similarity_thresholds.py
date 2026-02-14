
import unittest
import requests
import json
import uuid

class TestSimilarityAndThresholds(unittest.TestCase):
    BASE_URL = "http://localhost:3000/api/v1/embeddings"
    
    def setUp(self):
        # Create a unique doc ID for this test run
        self.doc_id = str(uuid.uuid4())
        
        # Define chunks with distinct content
        self.chunks = [
            {
                "chunk_id": str(uuid.uuid4()),
                "text": "The quick brown fox jumps over the lazy dog.",
                "page": 1,
                "section": "Animals",
                "clause_number": "1.1",
                "ocr_confidence": 1.0,
                "parsing_confidence": 1.0
            },
            {
                "chunk_id": str(uuid.uuid4()),
                "text": "Python is a high-level programming language.",
                "page": 2,
                "section": "Programming",
                "clause_number": None,
                "ocr_confidence": 1.0,
                "parsing_confidence": 1.0
            },
            {
                "chunk_id": str(uuid.uuid4()),
                "text": "Photosynthesis is the process used by plants.",
                "page": 3,
                "section": "Biology",
                "clause_number": "3.2",
                "ocr_confidence": 0.95,
                "parsing_confidence": 1.0
            }
        ]
        
        # Index the document
        payload = {"document_id": self.doc_id, "chunks": self.chunks}
        requests.post(f"{self.BASE_URL}/index-document", json=payload)

    def test_similarity_query(self):
        # Query for "fox"
        payload = {"query": "brown fox dog", "top_k": 3}
        response = requests.post(f"{self.BASE_URL}/query-similarity", json=payload)
        self.assertEqual(response.status_code, 200)
        
        results = response.json().get("results", [])
        self.assertTrue(len(results) > 0)
        
        # Top result should be the animal chunk
        top_match = results[0]
        self.assertIn("fox", top_match['metadata']['text'])
        self.assertEqual(top_match['metadata']['section'], "Animals")
        
        # Score check (L2 distance): Should be relatively low for good match
        print(f"Fox Query Score: {top_match['score']}")
        self.assertLess(top_match['score'], 1.5) # Normalized L2 max is 2.0 (for opposite vectors), unrelated ~1.4

    def test_threshold_filtering(self):
        # Query for "programming" with a strict threshold
        # First, find expected score
        payload_no_thresh = {"query": "computer language", "top_k": 5}
        resp = requests.post(f"{self.BASE_URL}/query-similarity", json=payload_no_thresh)
        best_score = resp.json()['results'][0]['score']
        print(f"Programming Query Best Score: {best_score}")
        
        # Now set threshold slightly below the score of unrelated items but above the best match
        # Unrelated items (biology) will have score > 1.0 likely
        # Related (programming) should have score < 1.0
        
        strict_threshold = 1.0 
        payload_thresh = {"query": "computer language", "top_k": 5, "threshold": strict_threshold}
        
        response = requests.post(f"{self.BASE_URL}/query-similarity", json=payload_thresh)
        results = response.json().get("results", [])
        
        for res in results:
            self.assertLessEqual(res['score'], strict_threshold)
            
        # Ensure we still got the programming chunk (assuming it's close enough)
        # "computer language" vs "Python is a high-level programming language" should match reasonably well
        if results:
            self.assertIn("Python", results[0]['metadata']['text'])
            
        # Test impossible threshold
        payload_impossible = {"query": "computer language", "top_k": 5, "threshold": 0.1}
        response = requests.post(f"{self.BASE_URL}/query-similarity", json=payload_impossible)
        results = response.json().get("results", [])
        self.assertEqual(len(results), 0, "Should return no results for strict threshold")

    def test_metadata_alignment(self):
        # Query for "plants"
        payload = {"query": "plants process", "top_k": 1}
        response = requests.post(f"{self.BASE_URL}/query-similarity", json=payload)
        result = response.json()['results'][0]
        
        # Verify all metadata fields
        meta = result['metadata']
        self.assertEqual(meta['section'], "Biology")
        self.assertEqual(meta['page'], 3)
        self.assertEqual(meta['clause_number'], "3.2")
        self.assertEqual(meta['document_id'], self.doc_id)
        self.assertEqual(meta['ocr_confidence'], 0.95)

if __name__ == '__main__':
    unittest.main()
