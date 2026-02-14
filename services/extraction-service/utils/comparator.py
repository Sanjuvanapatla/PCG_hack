
import requests
import logging
import numpy as np
from typing import List, Dict, Any, Tuple
from .llm_client import LlamaClient

logger = logging.getLogger(__name__)

class Comparator:
    def __init__(self, embedding_service_url: str):
        self.embedding_url = embedding_service_url
        self.llm_client = LlamaClient()

    def _get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Batch fetch embeddings.
        """
        try:
            response = requests.post(
                f"{self.embedding_url}/generate-embeddings",
                json=texts,
                timeout=30
            )
            if response.status_code == 200:
                return response.json().get("embeddings", [])
            else:
                logger.error(f"Embedding service error: {response.text}")
                return []
        except Exception as e:
            logger.error(f"Embedding request failed: {e}")
            return []

    def _cosine_similarity(self, v1: List[float], v2: List[float]) -> float:
        """
        Compute cosine similarity.
        """
        if not v1 or not v2: return 0.0
        vec1 = np.array(v1)
        vec2 = np.array(v2)
        return float(np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2)))

    def compare_documents(self, old_chunks: List[Dict], new_chunks: List[Dict]) -> Dict[str, Any]:
        """
        Compare two lists of chunks.
        """
        # 1. Get Embeddings
        old_texts = [c['text'] for c in old_chunks]
        new_texts = [c['text'] for c in new_chunks]
        
        old_vecs = self._get_embeddings(old_texts)
        new_vecs = self._get_embeddings(new_texts)
        
        if not old_vecs or not new_vecs:
            raise Exception("Failed to retrieve embeddings for comparison.")

        changed_clauses = []
        added_clauses = []
        removed_clauses = []
        risks = []
        
        # Track which old chunks are matched
        matched_old_indices = set()

        # 2. Match New -> Old
        for i, new_vec in enumerate(new_vecs):
            best_idx = -1
            best_score = -1.0
            
            # Find best match in old_vecs
            for j, old_vec in enumerate(old_vecs):
                score = self._cosine_similarity(new_vec, old_vec)
                if score > best_score:
                    best_score = score
                    best_idx = j
            
            threshold = 0.75 # Cosine similarity threshold for "Same Clause"
            
            if best_score > threshold:
                matched_old_indices.add(best_idx)
                
                # Check for textual difference even if semantic match is high
                old_text = old_texts[best_idx]
                new_text = new_texts[i]
                
                if old_text.strip() != new_text.strip():
                    # Content Modified
                    comparison = self.llm_client.compare_clauses(old_text, new_text)
                    if comparison.get("is_modified"):
                         changed_clauses.append({
                            "type": "modified",
                            "page": new_chunks[i].get("page", 1),
                            "old_clause": old_text,
                            "new_clause": new_text,
                            "risk_level": comparison.get("risk_level", "Unknown"),
                            "risk_explanation": comparison.get("risk_explanation", ""),
                            "numeric_changes": comparison.get("numeric_changes", []),
                            "similarity_score": best_score
                        })
                         risks.append(comparison.get("risk_level"))
            else:
                # No good match -> Added Payload
                added_clauses.append({
                    "type": "added",
                    "page": new_chunks[i].get("page", 1),
                    "clause": new_texts[i],
                    "risk_level": "Unknown",
                    "explanation": "New clause added."
                })

        # 3. specific check for Removals
        for j in range(len(old_chunks)):
            if j not in matched_old_indices:
                removed_clauses.append({
                    "type": "removed",
                    "page": old_chunks[j].get("page", 1),
                    "clause": old_texts[j],
                    "risk_level": "High", # Removal of clauses is often risky
                    "explanation": "Clause removed completely."
                })
                risks.append("High")

        return {
            "changed_clauses": changed_clauses,
            "added_clauses": added_clauses,
            "removed_clauses": removed_clauses,
            "risk_summary": "High" if "High" in risks else ("Medium" if "Medium" in risks else "Low")
        }
