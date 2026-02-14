
import axios from 'axios';

// Point to API Gateway
const API_BASE_URL = 'http://localhost:3000/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Helper to log actions for Audit Interface
const logAction = (action, details, status = 'success') => {
    try {
        const logs = JSON.parse(localStorage.getItem('sessionLogs') || '[]');
        logs.push({
            timestamp: new Date().toISOString(),
            action,
            details,
            status
        });
        localStorage.setItem('sessionLogs', JSON.stringify(logs));
    } catch (e) { console.error(e); }
};

export const uploadDocument = async (file) => {
  try {
    const formData = new FormData();
    formData.append('file', file);
    const response = await api.post('/documents/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    logAction('UPLOAD_DOCUMENT', `Uploaded ${file.name}`);
    return response.data;
  } catch (e) {
    logAction('UPLOAD_DOCUMENT', `Failed to upload ${file.name}`, 'error');
    throw e;
  }
};

export const indexDocument = async (chunks, docId) => {
  const response = await api.post('/embeddings/index-document', {
    chunks,
    document_id: docId
  });
  logAction('INDEX_DOCUMENT', `Indexed ${chunks.length} chunks`);
  return response.data;
};

export const extractMetadata = async (text) => {
  const response = await api.post('/extraction/extract', { text });
  logAction('EXTRACT_METADATA', `Extracted from text block`);
  return response.data;
};

export const compareDocuments = async (oldChunks, newChunks) => {
  const response = await api.post('/extraction/compare', {
    old_doc_chunks: oldChunks,
    new_doc_chunks: newChunks
  });
  logAction('COMPARE_DOCUMENTS', `Compared ${oldChunks.length} vs ${newChunks.length} chunks`);
  return response.data;
};

export const askQuestion = async (query) => {
  const response = await api.post('/qa/ask', { query });
  logAction('QA_QUERY', `Query: "${query}"`);
  return response.data;
};

export const detectRisks = async (text) => {
  const response = await api.post('/extraction/risks', { text });
  logAction('DETECT_RISKS', 'Risk analysis performed');
  return response.data;
};

export default api;
