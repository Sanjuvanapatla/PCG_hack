# Embedding & Index Service

Handles vector embedding generation and similarity search using FAISS.

## API Endpoints
- `POST /embed`: Generate vector embeddings for text.
- `POST /index`: Add embeddings to the FAISS index.
- `POST /search`: Search the index for similar documents.

## Running Locally
```bash
pip install -r requirements.txt
python main.py
```

## Docker
```bash
docker build -t embedding-service .
docker run -p 8002:8002 embedding-service
```
