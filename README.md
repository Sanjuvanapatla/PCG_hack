# AI Document Intelligence System

A microservices-based system for processing, embedding, extracting, and querying documents using AI.

## Architecture

- **API Gateway** (Node.js + Express): Port 3000
- **Document Processing Service** (FastAPI): Port 8001
- **Embedding & Index Service** (FastAPI + FAISS): Port 8002
- **Extraction & Comparison Service** (FastAPI + Gemini): Port 8003
- **Q&A Service** (FastAPI + RAG): Port 8004
- **Frontend** (React + Vite): Port 5173

## Getting Started

### Prerequisites
- Docker & Docker Compose
- Node.js (for local dev)
- Python 3.9+ (for local dev)

### Running with Docker Compose

1. Clone the repository.
2. Build and start all services:
   ```bash
   docker-compose up --build
   ```
3. Access the frontend at `http://localhost:5173`.
4. API Gateway is available at `http://localhost:3000`.

### Running Locally (Without Docker)

If Docker is unavailable, you can run the services individually using Python and Node.js.

1.  **Start Frontend**:
    ```bash
    cd frontend
    npm install
    npm run dev
    ```

2.  **Start Services** (Open separate terminals):
    - **API Gateway**:
      ```bash
      cd services/gateway
      npm install
      PORT=3000 DOC_PROCESSOR_URL=http://localhost:8001 EMBEDDING_URL=http://localhost:8002 EXTRACTION_URL=http://localhost:8003 QA_URL=http://localhost:8004 node server.js
      ```
    - **Doc Processor**:
      ```bash
      cd services/doc-processor
      pip install -r requirements.txt
      PORT=8001 python3 main.py
      ```
    - **Embedding Service**:
      ```bash
      cd services/embedding-service
      pip install -r requirements.txt
      PORT=8002 python3 main.py
      ```
    - **Extraction Service**:
      ```bash
      cd services/extraction-service
      pip install -r requirements.txt
      PORT=8003 LLM_BASE_URL=http://localhost:11434 MOCK_LLM=false EMBEDDING_SERVICE_URL=http://localhost:8002 python3 main.py
      ```
    - **Q&A Service**:
      ```bash
      cd services/qa-service
      pip install -r requirements.txt
      PORT=8004 LLM_BASE_URL=http://localhost:11434 MOCK_LLM=false EMBEDDING_SERVICE_URL=http://localhost:8002 python3 main.py
      ```

## Service Documentation

- [API Gateway](./services/gateway/README.md)
- [Document Processing](./services/doc-processor/README.md)
- [Embedding Service](./services/embedding-service/README.md)
- [Extraction Service](./services/extraction-service/README.md)
- [Q&A Service](./services/qa-service/README.md)
- [Frontend](./frontend/README.md)
