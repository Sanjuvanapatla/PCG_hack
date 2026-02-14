# API Gateway

The entry point for the AI Document Intelligence System. Routes requests to appropriate microservices.

## running locally
```bash
npm install
npm start
```

## Docker
```bash
docker build -t api-gateway .
docker run -p 3000:3000 api-gateway
```

## Routes
- `/api/v1/documents` -> Document Processing Service
- `/api/v1/search` -> Embedding Service
- `/api/v1/extract` -> Extraction Service
- `/api/v1/qa` -> Q&A Service
