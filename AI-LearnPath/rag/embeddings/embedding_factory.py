import os
import logging
from .embedding_interface import EmbeddingProvider
from .chroma_embeddings import ChromaDefaultEmbeddingProvider
from .gemini_embeddings import GeminiEmbeddingProvider

logger = logging.getLogger(__name__)


class XaiEmbeddingProvider(EmbeddingProvider):
    """Optional xAI OpenAI-compatible embeddings provider."""

    def __init__(self, api_key: str, model: str = None, base_url: str = None):
        from openai import OpenAI
        self.model = model or os.getenv('XAI_EMBEDDING_MODEL', 'v1')
        raw_base = (base_url or os.getenv('XAI_BASE_URL') or 'https://api.x.ai/v1').strip().rstrip('/')
        self.client = OpenAI(api_key=api_key.strip(), base_url=raw_base, timeout=20.0)

    def embed(self, text: str) -> list[float]:
        resp = self.client.embeddings.create(model=self.model, input=text)
        return list(resp.data[0].embedding)

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        resp = self.client.embeddings.create(model=self.model, input=texts)
        return [list(item.embedding) for item in resp.data]


def get_embedding_provider(provider: str = None) -> EmbeddingProvider:
    provider = (provider or os.getenv('EMBEDDING_PROVIDER', 'sentence_transformer')).strip().lower()

    if provider == 'sentence_transformer':
        try:
            from .sentence_transformer_embeddings import SentenceTransformerEmbeddingProvider
            model_name = os.getenv('EMBEDDING_MODEL', 'all-MiniLM-L6-v2')
            return SentenceTransformerEmbeddingProvider(model_name=model_name)
        except Exception as exc:
            logger.warning(f"sentence_transformer unavailable ({exc}); falling back to chroma_default.")
            return ChromaDefaultEmbeddingProvider()

    if provider == 'xai':
        api_key = os.getenv('XAI_API_KEY') or os.getenv('EMBEDDING_API_KEY')
        if api_key:
            try:
                return XaiEmbeddingProvider(api_key=api_key)
            except Exception as exc:
                logger.warning(f"xAI embedding init failed ({exc}); falling back to chroma_default.")
        return ChromaDefaultEmbeddingProvider()

    if provider == 'gemini':
        api_key = os.getenv('LLM_API_KEY') or os.getenv('GEMINI_API_KEY')
        if api_key:
            try:
                return GeminiEmbeddingProvider(api_key=api_key)
            except Exception as exc:
                logger.warning(f"Gemini embedding failed ({exc}); falling back to chroma_default.")
        return ChromaDefaultEmbeddingProvider()

    return ChromaDefaultEmbeddingProvider()
