"""
Rebuilds the ChromaDB vector index using the currently configured EMBEDDING_PROVIDER.
Usage: python rag/rebuild_index.py
"""
import os
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from rag.embeddings.embedding_factory import get_embedding_provider
from rag.vectorstore.chroma_store import ChromaVectorStore
from rag.retrieval.retriever import RAGRetriever
from rag.prompting.prompt_builder import PromptBuilder
from rag.llm.llm_factory import DummyLLMProvider
from rag.services.rag_pipeline_service import RAGPipelineService
from rag.services.knowledge_base_service import KnowledgeBaseService


def rebuild_index():
    emb_provider = get_embedding_provider()
    vec_store = ChromaVectorStore()
    vec_store.reset_collection()
    retriever = RAGRetriever(vec_store, emb_provider)
    pipeline = RAGPipelineService(
        embedding_provider=emb_provider,
        vector_store=vec_store,
        retriever=retriever,
        prompt_builder=PromptBuilder(),
        llm=DummyLLMProvider(),
    )
    kb = KnowledgeBaseService()
    res = kb.ingest_builtin_content(pipeline)
    print(f"Rebuild complete: {res}")
    return res


if __name__ == '__main__':
    rebuild_index()
