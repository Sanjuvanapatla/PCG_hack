require('dotenv').config();
const express = require('express');
const cors = require('cors');
const helmet = require('helmet');
const morgan = require('morgan');
const { createProxyMiddleware } = require('http-proxy-middleware');

const app = express();
const PORT = process.env.PORT || 3000;

// Middleware
app.use(cors());
app.use(helmet());
app.use(morgan('dev'));

// Health Check
app.get('/health', (req, res) => {
    res.json({ status: 'API Gateway is running' });
});

// Service URLs (from environment or defaults for Docker/Local hybrid)
const services = {
    docProcessor: process.env.DOC_PROCESSOR_URL || 'http://doc-processor:8001',
    embedding: process.env.EMBEDDING_SERVICE_URL || 'http://embedding-service:8002',
    extraction: process.env.EXTRACTION_SERVICE_URL || 'http://extraction-service:8003',
    qa: process.env.QA_SERVICE_URL || 'http://qa-service:8004'
};

// Proxy Configuration
const createServiceProxy = (target) => {
    return createProxyMiddleware({
        target: target,
        changeOrigin: true,
        pathRewrite: {
            '^/api/v1/documents': '', // Remove prefix when forwarding to doc-processor
            '^/api/v1/embeddings': '',
            '^/api/v1/extraction': '',
            '^/api/v1/qa': ''
        },
        onProxyReq: (proxyReq, req, res) => {
            // Optional: Log proxy requests
            // console.log(`Proxying ${req.method} request to ${target}${req.url}`);
        },
        onError: (err, req, res) => {
            console.error('Proxy Error:', err);
            res.status(500).json({ error: 'Proxy Error', message: err.message });
        }
    });
};

// Routes
// Note: We mount proxies BEFORE parsing body (express.json) to handle streams/files correctly
app.use('/api/v1/documents', createServiceProxy(services.docProcessor));
app.use('/api/v1/embeddings', createServiceProxy(services.embedding));
app.use('/api/v1/extraction', createServiceProxy(services.extraction));
app.use('/api/v1/qa', createServiceProxy(services.qa));

// Only parse JSON for non-proxy routes if any (or error handlers)
app.use(express.json());

app.listen(PORT, () => {
    console.log(`API Gateway running on port ${PORT}`);
    console.log('Service mapping:', services);
});
