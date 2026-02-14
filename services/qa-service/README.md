# Q&A Service

Handles Question Answering using RAG pipeline (Retrieval Augmented Generation) with Gemini.

## API Endpoints
- `POST /ask`: Ask a question about uploaded documents.

## Running Locally
```bash
export API_KEY=your_api_key
pip install -r requirements.txt
python main.py
```

## Docker
```bash
docker build -t qa-service .
docker run -p 8004:8004 -e API_KEY=your_api_key qa-service
```
