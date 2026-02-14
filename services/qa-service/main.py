
from fastapi import FastAPI, HTTPException, Body
from pydantic import BaseModel
import uvicorn
import os
import logging
from typing import List, Dict, Any, Optional
from utils.rag_engine import RAGEngine

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("qa-service")

app = FastAPI(title="Q&A Service", version="1.0.0")

# Configuration
EMBEDDING_SERVICE_URL = os.getenv("EMBEDDING_SERVICE_URL", "http://embedding-service:8002")
rag_engine = RAGEngine(EMBEDDING_SERVICE_URL)

class AskRequest(BaseModel):
    query: str
    document_id: Optional[str] = None # Filter by doc ID if needed (not implemented in embedding service yet)

class AskResponse(BaseModel):
    answer: str
    supporting_quote: str = ""
    citations: List[Dict[str, Any]] = []
    confidence: str = "Low"
    ambiguity_flag: bool = False

@app.get("/health")
def health_check():
    return {"status": "Q&A Service is running"}

@app.post("/ask", response_model=AskResponse)
def ask_question(request: AskRequest):
    try:
        logger.info(f"Received query: {request.query}")
        response = rag_engine.answer_question(request.query)
        return response
    except Exception as e:
        logger.error(f"Q&A error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8004))
    uvicorn.run(app, host="0.0.0.0", port=port)
