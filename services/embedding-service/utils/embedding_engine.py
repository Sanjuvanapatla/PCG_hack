from sentence_transformers import SentenceTransformer
import logging

logger = logging.getLogger(__name__)

class EmbeddingEngine:
    def __init__(self, model_name='all-MiniLM-L6-v2'):
        logger.info(f"Loading embedding model: {model_name}")
        try:
            self.model = SentenceTransformer(model_name)
            logger.info("Model loaded successfully.")
        except Exception as e:
            logger.error(f"Failed to load model {model_name}: {e}")
            raise e

    def generate_embedding(self, text):
        """
        Generates a vector embedding for the given text.
        Returns a numpy array (or list).
        """
        try:
            # Normalize embeddings for better thresholding (L2 distance ~ Cosine distance)
            embedding = self.model.encode(text, normalize_embeddings=True)
            return embedding
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            return None

# Singleton instance
# Initialize lazily or on startup? 
# For simplicitly, initializing here but in production might want lazy load 
# or strictly controlled lifecycle.
embedding_engine = EmbeddingEngine()
