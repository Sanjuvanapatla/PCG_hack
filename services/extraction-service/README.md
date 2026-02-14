# Extraction & Comparison Service

Uses Gemini API to extract structured data from text and compare documents.

## API Endpoints
- `POST /extract`: Extract structured data from text.

## Running Locally
```bash
export API_KEY=your_api_key
pip install -r requirements.txt
python main.py
```

## Docker
```bash
docker build -t extraction-service .
docker run -p 8003:8003 -e API_KEY=your_api_key extraction-service
```
