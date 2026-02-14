# Document Processing Service

Handles document upload, parsing, and text extraction.

## API Endpoints
- `POST /upload`: Upload a document file.
- `GET /status/{doc_id}`: Check processing status.

## Running Locally
```bash
pip install -r requirements.txt
python main.py
```

## Docker
```bash
docker build -t doc-processor .
docker run -p 8001:8001 doc-processor
```
