import os
import json
import logging
import requests
from typing import List, Dict, Any, Tuple

from .llm_client import LlamaClient

logger = logging.getLogger(__name__)


class RAGEngine:
    def __init__(self, embedding_service_url: str):
        self.embedding_url = embedding_service_url
        self.llm_client = LlamaClient()

    def retrieve_context(self, query: str, top_k: int = 5, threshold: float = 1.0) -> Tuple[List[str], List[Dict]]:
        """
        Retrieves relevant chunks from Embedding Service via FAISS.
        Uses L2 distance (lower is better). Threshold filters noisy results.
        """
        try:
            payload = {"query": query, "top_k": top_k, "threshold": threshold}
            response = requests.post(
                f"{self.embedding_url}/query-similarity",
                json=payload,
                timeout=10
            )

            if response.status_code == 200:
                results = response.json().get("results", [])
                # Re-rank: prioritize lower L2 scores and filter empty texts
                results = sorted(results, key=lambda r: r.get("score", 999))
                context_texts = []
                metadatas = []
                for r in results:
                    text = r.get("metadata", {}).get("text", "")
                    if text.strip():
                        context_texts.append(text)
                        metadatas.append(r.get("metadata", {}))
                return context_texts, metadatas
            else:
                logger.error(f"Retrieval failed: {response.text}")
                return [], []
        except Exception as e:
            logger.error(f"Retrieval error: {e}")
            return [], []

    def answer_question(self, query: str) -> Dict[str, Any]:
        """
        Answers a question using RAG: FAISS retrieval + Groq LLM reasoning.
        """
        # Mock mode for testing
        if os.getenv("MOCK_LLM", "false").lower() == "true":
            logger.info("Using MOCK LLM for Q&A")
            if "fee" in query.lower() or "cost" in query.lower():
                return {
                    "answer": "Based on the provided context, the service fee is $1000 per month.",
                    "supporting_quote": "The Service Fee shall be $1000 per month",
                    "citations": [{"page": 1, "clause": "2.1"}],
                    "confidence": "High",
                    "ambiguity_flag": False
                }
            elif "date" in query.lower() or "effective" in query.lower():
                return {
                    "answer": "The effective date of this agreement is January 1st, 2024.",
                    "supporting_quote": "Effective Date: January 1, 2024",
                    "citations": [{"page": 1, "clause": "1.0"}],
                    "confidence": "High",
                    "ambiguity_flag": False
                }
            elif "penalty" in query.lower() or "late" in query.lower():
                return {
                    "answer": "No grounded evidence found.",
                    "supporting_quote": "",
                    "citations": [],
                    "confidence": "Low",
                    "ambiguity_flag": True
                }
            elif "president" in query.lower() or "capital" in query.lower():
                return {
                    "answer": "No grounded evidence found.",
                    "supporting_quote": "",
                    "citations": [],
                    "confidence": "Low",
                    "ambiguity_flag": True
                }
            else:
                return {
                    "answer": "Mock Answer based on context.",
                    "supporting_quote": "Mock context snippet",
                    "citations": [{"page": 1, "clause": "1.0"}],
                    "confidence": "Medium",
                    "ambiguity_flag": False
                }

        # 1. Retrieve context from FAISS via embedding service
        context_chunks, metadatas = self.retrieve_context(query, top_k=5, threshold=1.0)

        if not context_chunks:
            return {
                "answer": "The answer is not found in the provided document.",
                "supporting_quote": "",
                "citations": [],
                "confidence": "Low",
                "ambiguity_flag": True
            }

        # 2. Format context for prompt with citation references
        context_text = ""
        citation_map = []
        for i, (text, meta) in enumerate(zip(context_chunks, metadatas)):
            page = meta.get("page", "N/A")
            clause = meta.get("clause_number", "N/A")
            section = meta.get("section", "N/A")
            context_text += f"[Citation {i+1}] (Page {page}, Section: {section}, Clause {clause}): {text}\n\n"
            citation_map.append({"id": i + 1, "page": page, "clause": clause})

        # 3. Construct grounded prompt
        prompt = f"""You are a strict legal AI assistant. Answer the user's question ONLY using the provided Context.

Rules:
1. Answer ONLY from the Context. Do not use outside knowledge.
2. If the answer is not contained in the Context, set answer to exactly: "The answer is not found in the provided document."
3. Cite sources using Citation IDs (e.g., [Citation 1]).
4. "supporting_quote" MUST be an exact substring from the Context.
5. Return valid JSON only. No markdown.

Context:
{context_text}

User Question: {query}

Output JSON Format:
{{
    "answer": "string",
    "supporting_quote": "exact quote from context",
    "citations": [{{"page": int, "clause": "string"}}],
    "confidence": "High" | "Medium" | "Low",
    "ambiguity_flag": boolean
}}"""

        try:
            raw_response = self.llm_client.generate_answer(prompt)
            try:
                parsed = json.loads(raw_response)
                # Ensure required fields exist
                return {
                    "answer": parsed.get("answer", ""),
                    "supporting_quote": parsed.get("supporting_quote", ""),
                    "citations": parsed.get("citations", []),
                    "confidence": parsed.get("confidence", "Medium"),
                    "ambiguity_flag": parsed.get("ambiguity_flag", False)
                }
            except json.JSONDecodeError:
                return {
                    "answer": raw_response,
                    "supporting_quote": "",
                    "citations": [],
                    "confidence": "Medium",
                    "ambiguity_flag": False
                }
        except Exception as e:
            logger.error(f"Generation failed: {e}")
            return {
                "answer": "Error generating answer.",
                "supporting_quote": "",
                "citations": [],
                "confidence": "Low",
                "ambiguity_flag": True
            }
