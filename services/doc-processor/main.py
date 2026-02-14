from fastapi import FastAPI, File, UploadFile, HTTPException
from pydantic import BaseModel
import uvicorn
import os
import logging
import uuid
import shutil
import tempfile
from typing import List, Optional, Dict, Any

# Import custom utilities
from utils.pdf_parser import pdf_parser
from utils.chunker import chunker

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("doc-processor")

app = FastAPI(title="Document Processing Service", version="1.0.0")

class Chunk(BaseModel):
    chunk_id: str
    text: str
    page: int
    section: str
    clause_number: Optional[str] = None
    bbox: List[float] = []
    ocr_confidence: float
    parsing_confidence: float

class DocumentStructure(BaseModel):
    sections: List[Dict[str, Any]]
    tables_detected: List[Dict[str, Any]]
    signatures_detected: List[Dict[str, Any]]
    handwritten_regions: List[Dict[str, Any]] = []

class ProcessingResult(BaseModel):
    document_id: str
    chunks: List[Chunk]
    document_structure: DocumentStructure
    message: str

@app.get("/health")
def health_check():
    return {"status": "Document Processing Service is running"}

@app.post("/upload", response_model=ProcessingResult)
async def upload_document(file: UploadFile = File(...)):
    if file.content_type != "application/pdf":
         raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    doc_id = str(uuid.uuid4())
    logger.info(f"Received file: {file.filename}, assigning doc_id: {doc_id}")

    temp_file_path = os.path.join(tempfile.gettempdir(), f"{doc_id}.pdf")
    
    try:
        # Save uploaded file
        with open(temp_file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Read file bytes for processing
        with open(temp_file_path, "rb") as f:
            file_bytes = f.read()

        # Step 1: Extract Text (with OCR fallback)
        extracted_pages = pdf_parser.extract_text(file_bytes)
        logger.info(f"Extracted {len(extracted_pages)} pages for doc_id: {doc_id}")

        # Step 2: Chunk Document & Detect Structure
        chunks, layout_structure = chunker.chunk_document(extracted_pages, doc_id)
        logger.info(f"Generated {len(chunks)} chunks for doc_id: {doc_id}")

        return {
            "document_id": doc_id,
            "chunks": chunks,
            "document_structure": layout_structure,
            "message": f"Successfully processed {file.filename}"
        }

    except Exception as e:
        logger.error(f"Error processing document {doc_id}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        # Cleanup
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)

@app.get("/status/{doc_id}")
def get_status(doc_id: str):
    # In a real app, we'd query a DB. For this stateless mock:
    return {"doc_id": doc_id, "status": "unknown (stateless)"}

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8001))
    uvicorn.run(app, host="0.0.0.0", port=port)
