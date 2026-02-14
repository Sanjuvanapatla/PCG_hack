
import unittest
import numpy as np
import shutil
import os
import sys

# Add service root to path
sys.path.append(os.path.join(os.getcwd(), 'services/embedding-service'))

from utils.embedding_engine import EmbeddingEngine
from utils.vector_store import VectorStore

class TestEmbeddingService(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Create temp dir for index
        os.makedirs("temp_test_index", exist_ok=True)

    @classmethod
    def tearDownClass(cls):
        # Cleanup
        if os.path.exists("temp_test_index"):
            shutil.rmtree("temp_test_index")

    def test_embedding_generation(self):
        engine = EmbeddingEngine()
        text = "Hello AI"
        emb = engine.generate_embedding(text)
        self.assertIsNotNone(emb)
        self.assertEqual(len(emb), 384) # MiniLM-L6-v2 dimension

    def test_vector_store(self):
        index_path = "temp_test_index/test.faiss"
        meta_path = "temp_test_index/test_meta.pkl"
        
        store = VectorStore(index_path, meta_path)
        
        # Test add
        emb1 = np.random.rand(384).astype('float32') # random vector
        meta1 = {"id": "1", "text": "test1"}
        
        store.add_documents([emb1], [meta1])
        self.assertEqual(store.index.ntotal, 1)
        
        # Test search (search for itself)
        results = store.search(emb1, k=1)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]['metadata']['text'], "test1")

if __name__ == '__main__':
    unittest.main()
