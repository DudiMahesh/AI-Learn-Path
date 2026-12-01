from .embedding_interface import EmbeddingProvider
import logging

logger = logging.getLogger(__name__)

class SentenceTransformerEmbeddingProvider(EmbeddingProvider):
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        self.model_name = model_name
        try:
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer(model_name)
        except ImportError:
            logger.error("sentence_transformers is not installed.")
            raise ImportError("Please install sentence-transformers to use this provider.")
            
    def embed(self, text: str) -> list[float]:
        return self.model.encode(text).tolist()
        
    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        embeddings = self.model.encode(texts)
        return [emb.tolist() for emb in embeddings]
