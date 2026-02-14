
from fastapi import FastAPI, HTTPException, Body
from pydantic import BaseModel
import uvicorn
import os
import logging
from typing import List, Optional, Dict, Any

from utils.embedding_engine import embedding_engine
from utils.vector_store import vector_store

# Logging setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("embedding-service")

app = FastAPI(title="Embedding & Index Service", version="1.0.0")

class Chunk(BaseModel):
    chunk_id: str
    text: str
    page: int
    section: str
    clause_number: Optional[str] = None
    ocr_confidence: float = 1.0
    parsing_confidence: float = 1.0

class IndexRequest(BaseModel):
    document_id: str
    chunks: List[Chunk]

class QueryRequest(BaseModel):
    query: str
    top_k: int = 5
    threshold: Optional[float] = None # L2 distance threshold (lower is better)

@app.get("/health")
def health_check():
    return {"status": "Embedding Service is running"}

@app.post("/index-document")
def index_document(request: IndexRequest):
    try:
        logger.info(f"Indexing document {request.document_id} with {len(request.chunks)} chunks.")
        
        embeddings = []
        metas = []
        
        for chunk in request.chunks:
            # Generate embedding
            emb = embedding_engine.generate_embedding(chunk.text)
            if emb is None:
                continue # Skip failed embeddings
            
            embeddings.append(emb)
            
            # Prepare metadata
            meta = chunk.dict()
            meta['document_id'] = request.document_id
            metas.append(meta)
            
        if embeddings:
            vector_store.add_documents(embeddings, metas)
            return {"message": f"Successfully indexed {len(embeddings)} chunks.", "document_id": request.document_id}
        else:
            return {"message": "No valid chunks to index.", "document_id": request.document_id}

    except Exception as e:
        logger.error(f"Indexing failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/query-similarity")
def query_similarity(request: QueryRequest):
    try:
        logger.info(f"Querying: {request.query}")
        
        # Generate query embedding
        query_emb = embedding_engine.generate_embedding(request.query)
        if query_emb is None:
             raise HTTPException(status_code=500, detail="Failed to generate query embedding.")
             
        # Search
        raw_results = vector_store.search(query_emb, k=request.top_k)
        
        # Apply threshold filtering if provided
        results = []
        if request.threshold is not None:
            for res in raw_results:
                if res['score'] <= request.threshold:
                    results.append(res)
        else:
            results = raw_results
        
        return {"query": request.query, "results": results}
        
    except Exception as e:
        logger.error(f"Query failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/generate-embeddings")
def generate_embeddings_batch(request: List[str] = Body(...)):
    """
    Generate embeddings for a list of text strings.
    Returns a list of list of floats.
    """
    try:
        embeddings = []
        for text in request:
            emb = embedding_engine.generate_embedding(text)
            if emb is not None:
                embeddings.append(emb.tolist())
            else:
                embeddings.append([]) # Or handle error
        return {"embeddings": embeddings}
    except Exception as e:
        logger.error(f"Batch embedding generation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8002))
    uvicorn.run(app, host="0.0.0.0", port=port)
