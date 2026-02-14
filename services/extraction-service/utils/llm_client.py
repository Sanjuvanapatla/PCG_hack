import requests
import json
import logging
import os
import re
from typing import Dict, Any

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
        logger.info(f"Initialized GroqClient with model {self.model}")

    def _generate(self, prompt: str, system_prompt: str = "") -> Dict[str, Any]:
        """Call Groq API with JSON mode."""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.1,
            "max_tokens": 4096,
            "response_format": {"type": "json_object"}
        }

        try:
            response = requests.post(GROQ_API_URL, json=payload, headers=headers, timeout=60)
            response.raise_for_status()
            result = response.json()
            content = result["choices"][0]["message"]["content"]

            # Strip markdown fences if present
            content = content.strip()
            if content.startswith("```"):
                content = content.split("\n", 1)[1] if "\n" in content else content[3:]
            if content.endswith("```"):
                content = content[:-3]
            content = content.strip()
            if content.lower().startswith("json"):
                content = content[4:].strip()

            return json.loads(content)
        except json.JSONDecodeError as e:
            logger.error(f"Groq returned non-JSON: {e}")
            return {"error": f"JSON parse error: {e}"}
        except Exception as e:
            logger.error(f"Groq generation failed: {e}")
            return {"error": str(e)}

    def extract_metadata(self, text: str) -> Dict[str, Any]:
        """
        Extracts key contract metadata using Groq with strict schema.
        """
        if os.getenv("MOCK_LLM", "false").lower() == "true":
            logger.info("Using MOCK LLM for extraction")
            return {
                "Document Title": {"value": "Mock Service Agreement", "quoted_text": "Service Agreement", "page": 1, "bbox": [], "confidence": 95},
                "Parties": {"value": "Mock Company A vs Mock Company B", "quoted_text": "Agreement between Mock Company A and Mock Company B", "page": 1, "bbox": [], "confidence": 99},
                "Effective Date": {"value": "2024-01-01", "quoted_text": "effective as of January 1, 2024", "page": 1, "bbox": [], "confidence": 95},
                "Payment Terms": {"value": "Net 30", "quoted_text": "Payment shall be made within 30 days", "page": 2, "bbox": [], "confidence": 90},
                "Termination Clause": {"value": "Not Found in Document", "quoted_text": "", "page": 0, "bbox": [], "confidence": 0},
                "Liability Cap": {"value": "Not Found in Document", "quoted_text": "", "page": 0, "bbox": [], "confidence": 0},
                "Indemnity Clause": {"value": "Not Found in Document", "quoted_text": "", "page": 0, "bbox": [], "confidence": 0},
                "Governing Law": {"value": "Not Found in Document", "quoted_text": "", "page": 0, "bbox": [], "confidence": 0},
                "Signature Present": {"value": "No", "quoted_text": "", "page": 0, "bbox": [], "confidence": 80}
            }

        system_prompt = """You are a strict document intelligence extraction engine. Extract key fields from the provided document text.

Fields to Extract:
- Document Title
- Effective Date
- Parties
- Payment Terms
- Termination Clause
- Liability Cap
- Indemnity Clause
- Governing Law
- Total Amount (for invoices)
- Due Date (for invoices)
- Signature Present (Yes/No)

Output Format (Strict JSON Only):
{
  "Field Name": {
    "value": "extracted value or 'Not Found in Document'",
    "quoted_text": "exact substring from the document text",
    "page": 1,
    "bbox": [],
    "confidence": 95
  }
}

RULES:
1. If a field is not found, set "value" to "Not Found in Document" and confidence to 0.
2. "quoted_text" MUST be an exact substring from the input text. Do NOT paraphrase.
3. confidence is an integer 0-100.
4. Do NOT hallucinate. Do NOT infer beyond provided text.
5. Return ONLY valid JSON. No markdown. No explanation."""

        return self._generate(text, system_prompt)

    def compare_clauses(self, old_clause: str, new_clause: str) -> Dict[str, Any]:
        """
        Compares two clauses using Groq with strict schema.
        Returns comparison result used by comparator.
        """
        if os.getenv("MOCK_LLM", "false").lower() == "true":
            # Detect financial changes in mock
            old_nums = re.findall(r'\$[\d,]+', old_clause)
            new_nums = re.findall(r'\$[\d,]+', new_clause)
            has_financial = old_nums != new_nums and (old_nums or new_nums)

            risk = "Medium" if has_financial else "Low"
            if any(kw in old_clause.lower() or kw in new_clause.lower() for kw in ["liability", "indemnity", "penalty"]):
                risk = "High"

            return {
                "is_modified": True,
                "risk_level": risk,
                "risk_explanation": f"Clause text changed. Financial change: {has_financial}",
                "numeric_changes": [{"old": old_nums, "new": new_nums}] if has_financial else []
            }

        system_prompt = """Compare the two contract clauses semantically. Return a JSON analysis.

Output Format (Strict JSON Only):
{
  "is_modified": true/false,
  "risk_level": "Low" | "Medium" | "High",
  "risk_explanation": "Explanation of semantic change and risk impact",
  "numeric_changes": [{"field": "name", "old": "value", "new": "value"}]
}

RULES:
1. "High" risk: liability changes, indemnity changes, penalty changes, unlimited liability.
2. "Medium" risk: financial amount changes, payment term changes, date changes.
3. "Low" risk: wording changes with same semantic meaning.
4. Return ONLY valid JSON."""

        prompt = f"Old Clause:\n{old_clause}\n\nNew Clause:\n{new_clause}"
        return self._generate(prompt, system_prompt)

    def detect_risks(self, text: str) -> Dict[str, Any]:
        """
        Auto-detect risk flags in document text.
        """
        if os.getenv("MOCK_LLM", "false").lower() == "true":
            return {"risk_flags": []}

        system_prompt = """Analyze the document text for legal/financial risks. Flag any of:
- Unlimited liability
- Missing termination clause
- One-sided indemnity
- Ambiguous payment terms
- Missing signature
- Retroactive clauses
- Excessive penalty clauses

Output Format (Strict JSON Only):
{
  "risk_flags": [
    {
      "risk_type": "description of risk",
      "severity": "Low" | "Medium" | "High",
      "supporting_quote": "exact text from document",
      "page": 1
    }
  ]
}

If no risks found, return {"risk_flags": []}.
Return ONLY valid JSON. No markdown. Do NOT hallucinate risks."""

        return self._generate(text, system_prompt)


# Backward-compatible alias
LlamaClient = GroqClient
