
import faiss
import numpy as np
import json
import os
import logging
import pickle

logger = logging.getLogger(__name__)

class VectorStore:
    def __init__(self, index_path="index.faiss", metadata_path="metadata.pkl", dimension=384):
        self.index_path = index_path
        self.metadata_path = metadata_path
        self.dimension = dimension
        self.index = None
        self.metadata = {}  # Map: index_id (int) -> metadata (dict)

        self._load_index()

    def _load_index(self):
        if os.path.exists(self.index_path) and os.path.exists(self.metadata_path):
            try:
                self.index = faiss.read_index(self.index_path)
                with open(self.metadata_path, "rb") as f:
                    self.metadata = pickle.load(f)
                logger.info(f"Loaded existing index with {self.index.ntotal} vectors.")
            except Exception as e:
                logger.error(f"Failed to load index: {e}")
                self._create_new_index()
        else:
            self._create_new_index()

    def _create_new_index(self):
        self.index = faiss.IndexFlatL2(self.dimension)
        self.metadata = {}
        logger.info("Created new FAISS index.")

    def _save_index(self):
        try:
            faiss.write_index(self.index, self.index_path)
            with open(self.metadata_path, "wb") as f:
                pickle.dump(self.metadata, f)
            logger.info("Index and metadata saved successfully.")
        except Exception as e:
            logger.error(f"Failed to save index: {e}")

    def add_documents(self, embeddings: list, metas: list):
        """
        Add embeddings and metadata to the index.
        embeddings: list of numpy arrays or list of lists
        metas: list of dicts corresponding to embeddings
        """
        if not embeddings:
            return

        # Ensure embeddings are float32 numpy array
        vectors = np.array(embeddings).astype('float32')
        
        # Current index size is start ID for new items
        start_id = self.index.ntotal
        
        # Add to FAISS
        self.index.add(vectors)
        
        # Add to metadata map
        for i, meta in enumerate(metas):
            self.metadata[start_id + i] = meta
            
        self._save_index()
        logger.info(f"Added {len(embeddings)} documents to index.")

    def search(self, query_embedding, k=5):
        """
        Search for top k similar documents.
        Returns list of results: {'id': int, 'score': float, 'metadata': dict}
        """
        # Ensure query is 2D float32 array
        query_vector = np.array([query_embedding]).astype('float32')
        
        distances, indices = self.index.search(query_vector, k)
        
        results = []
        for i, idx in enumerate(indices[0]):
            if idx == -1: continue # No match found
            
            meta = self.metadata.get(idx, {})
            score = float(distances[0][i])
            
            # Convert L2 distance to similarity score if needed, 
            # but L2 is fine (lower is better).
            # If using Inner Product (IndexFlatIP), higher is better.
            
            results.append({
                "index_id": int(idx),
                "score": score,
                "metadata": meta
            })
            
        return results

# Singleton instance
vector_store = VectorStore()
