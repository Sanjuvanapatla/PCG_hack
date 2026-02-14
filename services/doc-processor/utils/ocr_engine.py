import logging
import base64
import os
import json
import requests

logger = logging.getLogger(__name__)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
GEMINI_API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"


class GeminiVisionOCR:
    def __init__(self):
        self.api_key = GEMINI_API_KEY
        if not self.api_key:
            logger.warning("GEMINI_API_KEY not set. OCR via Gemini will not function.")

    def _empty_layout(self):
        return {
            "sections": [],
            "tables": [],
            "signatures": [],
            "handwritten_regions": [],
            "multi_column": False
        }

    def perform_ocr(self, image_bytes: bytes, mime_type: str = "image/png") -> dict:
        """
        Perform OCR + visual layout understanding on an image using Gemini Vision API.

        Returns:
            {
                "text": str,
                "layout": {
                    "sections": [...],
                    "tables": [...],
                    "signatures": [...],
                    "handwritten_regions": [...],
                    "multi_column": bool
                }
            }
        """
        if not self.api_key:
            return {"text": "[OCR Not Available - Set GEMINI_API_KEY]", "layout": self._empty_layout()}

        b64_image = base64.b64encode(image_bytes).decode("utf-8")

        prompt = (
            "Analyze this document page image. Return a JSON object with exactly these keys:\n\n"
            '1. "text": The full OCR text extracted from the page, preserving paragraph structure. '
            "Merge broken lines intelligently. Remove scanning artifacts and noise.\n\n"
            '2. "layout": An object with:\n'
            '   - "sections": Array of {"title": string, "summary": string} for detected section headers\n'
            '   - "tables": Array of {"description": string, "rows": number} for detected tables\n'
            '   - "signatures": Array of {"context": string} for signature areas\n'
            '   - "handwritten_regions": Array of {"description": string} for handwritten annotations\n'
            '   - "multi_column": boolean, true if multi-column layout\n\n'
            "Return ONLY valid JSON. No markdown code fences. No explanation."
        )

        payload = {
            "contents": [{
                "parts": [
                    {"text": prompt},
                    {"inline_data": {"mime_type": mime_type, "data": b64_image}}
                ]
            }],
            "generationConfig": {
                "temperature": 0.1,
                "maxOutputTokens": 8192
            }
        }

        try:
            response = requests.post(
                f"{GEMINI_API_URL}?key={self.api_key}",
                json=payload,
                timeout=60
            )
            response.raise_for_status()
            result = response.json()
            content = result["candidates"][0]["content"]["parts"][0]["text"]

            # Strip markdown fences if present
            content = content.strip()
            if content.startswith("```"):
                content = content.split("\n", 1)[1] if "\n" in content else content[3:]
            if content.endswith("```"):
                content = content[:-3]
            content = content.strip()
            if content.startswith("json"):
                content = content[4:].strip()

            parsed = json.loads(content)
            return {
                "text": parsed.get("text", ""),
                "layout": {
                    "sections": parsed.get("layout", {}).get("sections", []),
                    "tables": parsed.get("layout", {}).get("tables", []),
                    "signatures": parsed.get("layout", {}).get("signatures", []),
                    "handwritten_regions": parsed.get("layout", {}).get("handwritten_regions", []),
                    "multi_column": parsed.get("layout", {}).get("multi_column", False)
                }
            }

        except json.JSONDecodeError as e:
            logger.error(f"Gemini returned non-JSON: {e}")
            try:
                raw_text = result["candidates"][0]["content"]["parts"][0]["text"]
                return {"text": raw_text, "layout": self._empty_layout()}
            except Exception:
                return {"text": "", "layout": self._empty_layout()}
        except Exception as e:
            logger.error(f"Gemini Vision OCR failed: {e}")
            return {"text": "", "layout": self._empty_layout()}


# Singleton
ocr_engine = GeminiVisionOCR()
