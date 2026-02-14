import requests
import json
import logging
import os

logger = logging.getLogger(__name__)

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"


class GroqClient:
    def __init__(self):
        self.api_key = GROQ_API_KEY
        self.model = GROQ_MODEL
        if not self.api_key:
            logger.warning("GROQ_API_KEY not set. LLM calls will fail unless MOCK_LLM=true.")

    def generate_answer(self, prompt: str) -> str:
        """
        Generate answer using Groq API.
        The RAG engine constructs the full grounded prompt.
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": "You are a strict legal document Q&A assistant. Answer ONLY from provided context. Return valid JSON only."
                },
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.1,
            "max_tokens": 2048,
            "response_format": {"type": "json_object"}
        }

        try:
            response = requests.post(GROQ_API_URL, json=payload, headers=headers, timeout=60)
            response.raise_for_status()
            result = response.json()
            return result["choices"][0]["message"]["content"]
        except Exception as e:
            logger.error(f"Groq generation failed: {e}")
            return json.dumps({
                "answer": "Analysis failed due to LLM error.",
                "supporting_quote": "",
                "citations": [],
                "confidence": "Low",
                "ambiguity_flag": True
            })


# Backward-compatible alias
LlamaClient = GroqClient
