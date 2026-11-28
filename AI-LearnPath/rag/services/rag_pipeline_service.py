import hashlib
import os
import re
import uuid
from ..ingestion.document_loader import DocumentLoader
from ..chunking.text_chunker import TextChunker

MIN_CHUNK_CHARS = 30


def compute_groundedness(answer: str, retrieved_chunks: list[dict]) -> float:
    """
    Post-generation groundedness check (no extra LLM call).
    Computes substantive token overlap between the answer and retrieved chunks.
    """
    if not answer or not retrieved_chunks:
        return 0.0
    ans_tokens = {w for w in re.findall(r"[a-zA-Z0-9]+", answer.lower()) if len(w) > 3}
    if not ans_tokens:
        return 0.0
    context_text = " ".join(c.get("content", "") for c in retrieved_chunks)
    ctx_tokens = {w for w in re.findall(r"[a-zA-Z0-9]+", context_text.lower()) if len(w) > 3}
    if not ctx_tokens:
        return 0.0
    overlap = len(ans_tokens & ctx_tokens) / len(ans_tokens)
    return round(min(1.0, overlap), 4)


class RAGPipelineService:
    def __init__(self, embedding_provider, vector_store, retriever, prompt_builder, llm):
        self.embedding_provider = embedding_provider
        self.vector_store = vector_store
        self.retriever = retriever
        self.prompt_builder = prompt_builder
        self.llm = llm

        self.loader = DocumentLoader()
        self.chunker = TextChunker()

    def ingest_document(self, document_path: str, metadata: dict = None) -> dict:
        metadata = metadata or {}
        document_id = metadata.get('document_id', str(uuid.uuid4()))
        metadata['document_id'] = document_id

        doc_data = self.loader.load(document_path)
        metadata['title'] = doc_data['title']
        metadata['source_type'] = doc_data['source_type']

        return self._process_and_store(doc_data['content'], metadata)

    def ingest_text(self, text: str, title: str, metadata: dict = None) -> dict:
        metadata = metadata or {}
        document_id = metadata.get('document_id', str(uuid.uuid4()))
        metadata['document_id'] = document_id
        metadata['title'] = title
        metadata['source_type'] = 'text'

        return self._process_and_store(text, metadata)

    def _process_and_store(self, text: str, metadata: dict) -> dict:
        if not text or not str(text).strip():
            return {"chunk_count": 0, "skipped_empty": 1, "skipped_tiny": 0, "skipped_duplicate": 0, "status": "empty_document"}

        clean_text = self.loader.clean_text(text)
        if not clean_text or len(clean_text.strip()) < MIN_CHUNK_CHARS:
            return {"chunk_count": 0, "skipped_empty": 1, "skipped_tiny": 0, "skipped_duplicate": 0, "status": "empty_document"}

        raw_chunks = self.chunker.chunk(clean_text, metadata)
        seen_hashes = set()
        valid_chunks = []
        skipped_tiny = 0
        skipped_duplicate = 0

        for c in raw_chunks:
            content = (c.get('content') or '').strip()
            if len(content) < MIN_CHUNK_CHARS:
                skipped_tiny += 1
                continue
            h = hashlib.sha256(content.lower().encode('utf-8')).hexdigest()
            if h in seen_hashes:
                skipped_duplicate += 1
                continue
            seen_hashes.add(h)
            valid_chunks.append(c)

        if not valid_chunks:
            return {
                "chunk_count": 0,
                "skipped_empty": 0,
                "skipped_tiny": skipped_tiny,
                "skipped_duplicate": skipped_duplicate,
                "status": "no_valid_chunks",
            }

        texts_to_embed = [c['content'] for c in valid_chunks]
        embeddings = self.embedding_provider.embed_batch(texts_to_embed)
        chunk_ids = self.vector_store.add_documents(valid_chunks, embeddings)

        return {
            "chunk_count": len(chunk_ids),
            "skipped_empty": 0,
            "skipped_tiny": skipped_tiny,
            "skipped_duplicate": skipped_duplicate,
            "status": "success",
            "document_id": metadata['document_id']
        }

    def chat(self, query: str, conversation_history: list[dict], user_context: dict = None, top_k: int = None) -> dict:
        top_k = int(top_k if top_k is not None else os.getenv('RAG_TOP_K', '5'))
        retrieved_chunks = []
        try:
            retrieved_chunks = self.retriever.retrieve_with_context(query, user_context or {}, top_k=top_k)
        except Exception:
            try:
                retrieved_chunks = self.retriever.retrieve(query, top_k=top_k)
            except Exception:
                retrieved_chunks = []

        # Cap retrieved context size for cost control
        max_ctx_chars = int(os.getenv('RAG_MAX_CONTEXT_CHARS', '6000'))
        total_chars = 0
        capped_chunks = []
        for ch in retrieved_chunks:
            c_len = len(ch.get('content', ''))
            if total_chars + c_len > max_ctx_chars and capped_chunks:
                break
            capped_chunks.append(ch)
            total_chars += c_len
        retrieved_chunks = capped_chunks

        messages = self.prompt_builder.build_rag_prompt(query, retrieved_chunks, conversation_history, user_context)

        depth = (user_context or {}).get('depth', 'comprehensive').lower()
        if depth == 'exhaustive':
            token_limit = 2500
        elif depth == 'quick':
            token_limit = 1200
        else:
            token_limit = 2000

        answer = self.llm.generate(messages, max_tokens=token_limit)
        sources = self.prompt_builder.format_sources(retrieved_chunks) if retrieved_chunks else []

        groundedness = compute_groundedness(answer, retrieved_chunks)
        ground_threshold = float(os.getenv('RAG_GROUNDEDNESS_THRESHOLD', '0.15'))
        low_confidence = (not retrieved_chunks) or (groundedness < ground_threshold)
        confidence_note = (
            "Low confidence — please verify this answer against your NCERT/course textbook and cited sources."
            if low_confidence else None
        )

        return {
            "answer": answer,
            "sources": sources,
            "retrieval_used": len(retrieved_chunks) > 0,
            "chunks_retrieved": len(retrieved_chunks),
            "groundedness": groundedness,
            "low_confidence": low_confidence,
            "confidence_note": confidence_note,
        }

    def delete_document(self, document_id: str, chunk_vector_references: list[str] = None) -> bool:
        return self.vector_store.delete_document(document_id)

    def get_stats(self) -> dict:
        return self.vector_store.get_collection_stats()
