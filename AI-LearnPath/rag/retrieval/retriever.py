import os
import re


def _keyword_rerank_score(query: str, content: str, base_score: float) -> float:
    """Hybrid lexical + bigram reranking boost used when optional cross-encoder isn't installed."""
    q_list = [w for w in re.findall(r"[a-zA-Z0-9]+", query.lower()) if len(w) > 2]
    c_list = [w for w in re.findall(r"[a-zA-Z0-9]+", (content or "").lower()) if len(w) > 2]
    q_tokens, c_tokens = set(q_list), set(c_list)
    if not q_tokens or not c_tokens:
        return base_score
    unigram_overlap = len(q_tokens & c_tokens) / len(q_tokens)
    q_bigrams = set(zip(q_list, q_list[1:]))
    c_bigrams = set(zip(c_list, c_list[1:]))
    bigram_overlap = (len(q_bigrams & c_bigrams) / len(q_bigrams)) if q_bigrams else 0.0
    return 0.65 * base_score + 0.25 * unigram_overlap + 0.10 * bigram_overlap


class RAGRetriever:
    def __init__(self, vector_store, embedding_provider, rerank_enabled: bool = None):
        self.vector_store = vector_store
        self.embedding_provider = embedding_provider
        self.default_top_k = int(os.getenv('RAG_TOP_K', '5'))
        self.default_min_score = float(os.getenv('RAG_MIN_SCORE', '0.3'))
        if rerank_enabled is None:
            self.rerank_enabled = os.getenv('RAG_RERANK_ENABLED', 'True').strip().lower() in ('1', 'true', 'yes', 'on')
        else:
            self.rerank_enabled = rerank_enabled
        self._cross_encoder = None

    def _rerank(self, query: str, results: list[dict]) -> list[dict]:
        if not results or not self.rerank_enabled:
            return results
        try:
            if self._cross_encoder is None:
                from sentence_transformers import CrossEncoder
                model_name = os.getenv('RAG_RERANK_MODEL', 'cross-encoder/ms-marco-MiniLM-L-6-v2')
                self._cross_encoder = CrossEncoder(model_name)
            pairs = [[query, r.get('content', '')] for r in results]
            ce_scores = self._cross_encoder.predict(pairs)
            for r, ce in zip(results, ce_scores):
                r['rerank_score'] = float(ce)
            return sorted(results, key=lambda x: x.get('rerank_score', x.get('score', 0.0)), reverse=True)
        except Exception:
            for r in results:
                r['rerank_score'] = _keyword_rerank_score(query, r.get('content', ''), float(r.get('score', 0.0)))
            return sorted(results, key=lambda x: x.get('rerank_score', 0.0), reverse=True)

    def retrieve(self, query: str, top_k: int = None, filters: dict = None, min_score: float = None) -> list[dict]:
        top_k = int(top_k if top_k is not None else self.default_top_k)
        min_score = float(min_score if min_score is not None else self.default_min_score)

        query_embedding = self.embedding_provider.embed(query)
        fetch_k = top_k * 2 if self.rerank_enabled else top_k
        results = self.vector_store.search(
            query_embedding=query_embedding,
            top_k=fetch_k,
            filters=filters
        )

        filtered_results = [r for r in results if r['score'] >= min_score]
        if self.rerank_enabled:
            filtered_results = self._rerank(query, filtered_results)[:top_k]
        return filtered_results

    def retrieve_with_context(self, query: str, user_context: dict, top_k: int = None) -> list[dict]:
        enhanced_query = f"User Context: Goal: {user_context.get('career_goal', 'None')}, "
        enhanced_query += f"Topic: {user_context.get('current_topic', 'None')}. "
        enhanced_query += f"Query: {query}"
        return self.retrieve(enhanced_query, top_k=top_k)
