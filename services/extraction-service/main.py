from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
import os
import logging
from typing import List, Dict, Any
from utils.llm_client import LlamaClient
from utils.comparator import Comparator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("extraction-service")

app = FastAPI(title="Extraction & Comparison Service", version="1.0.0")

llm_client = LlamaClient()
EMBEDDING_SERVICE_URL = os.getenv("EMBEDDING_SERVICE_URL", "http://embedding-service:8002")
comparator = Comparator(EMBEDDING_SERVICE_URL)


class ExtractRequest(BaseModel):
    text: str


class CompareRequest(BaseModel):
    old_doc_chunks: List[Dict[str, Any]]
    new_doc_chunks: List[Dict[str, Any]]


class RiskRequest(BaseModel):
    text: str


@app.get("/health")
def health_check():
    return {"status": "Extraction Service is running"}


@app.post("/extract")
def extract_metadata(request: ExtractRequest):
    try:
        data = llm_client.extract_metadata(request.text)
        return data
    except Exception as e:
        logger.error(f"Extraction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/compare")
def compare_documents(request: CompareRequest):
    try:
        report = comparator.compare_documents(request.old_doc_chunks, request.new_doc_chunks)
        return report
    except Exception as e:
        logger.error(f"Comparison error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/risks")
def detect_risks(request: RiskRequest):
    try:
        data = llm_client.detect_risks(request.text)
        return data
    except Exception as e:
        logger.error(f"Risk detection error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    port = int(os.getenv("PORT", 8003))
    uvicorn.run(app, host="0.0.0.0", port=port)
