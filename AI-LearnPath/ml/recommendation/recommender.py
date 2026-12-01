"""
Content recommender (TF-IDF default + optional Hybrid TF-IDF & Embedding similarity).
"""
import os
import json
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
import joblib

SKILL_SYNONYMS = {
    "ml": "machine learning",
    "ai": "artificial intelligence machine learning",
    "bio": "biology botany zoology",
    "chem": "chemistry organic inorganic physical",
    "phy": "physics mechanics optics electrodynamics",
    "stats": "statistics probability",
    "viz": "data visualization charts",
    "js": "javascript",
    "db": "sql database",
}


def expand_query_with_synonyms(query: str) -> str:
    tokens = (query or "").lower().split()
    expanded = list(tokens)
    for tok in tokens:
        if tok in SKILL_SYNONYMS:
            expanded.append(SKILL_SYNONYMS[tok])
    return " ".join(expanded)


class ContentRecommender:
    def __init__(self, models_dir=None, embedding_provider=None, use_hybrid: bool = None):
        if models_dir is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            models_dir = os.path.join(base_dir, 'models')

        self.vectorizer = joblib.load(os.path.join(models_dir, 'tfidf_vectorizer.joblib'))
        self.matrix = np.load(os.path.join(models_dir, 'tfidf_matrix.npy'))

        with open(os.path.join(models_dir, 'course_metadata.json'), 'r') as f:
            self.metadata = json.load(f)

        self.course_ids = list(self.metadata.keys()) if isinstance(self.metadata, dict) else [str(i) for i in range(len(self.metadata))]
        self.embedding_provider = embedding_provider
        if use_hybrid is None:
            self.use_hybrid = os.getenv('USE_HYBRID_RECOMMENDER', 'False').strip().lower() in ('1', 'true', 'yes', 'on')
        else:
            self.use_hybrid = use_hybrid
        self.tfidf_weight = float(os.getenv('RECOMMENDER_TFIDF_WEIGHT', '0.7'))
        self.embedding_weight = float(os.getenv('RECOMMENDER_EMBEDDING_WEIGHT', '0.3'))
        self._course_embeddings = None

    def build_query_from_gaps(self, skill_gaps: list, career: str, current_skills: dict = None) -> str:
        query_parts = [career]
        for gap in skill_gaps:
            query_parts.append(gap['skill'])
        return expand_query_with_synonyms(" ".join(query_parts))

    def _get_course_dict(self, idx: int) -> dict:
        if isinstance(self.metadata, dict):
            return self.metadata[self.course_ids[idx]]
        return self.metadata[idx]

    def _compute_embedding_similarities(self, query: str) -> np.ndarray:
        if not self.embedding_provider:
            return None
        try:
            q_emb = np.array(self.embedding_provider.embed(query), dtype=float)
            if self._course_embeddings is None:
                texts = []
                for idx in range(len(self.course_ids)):
                    c = self._get_course_dict(idx)
                    texts.append(f"{c.get('title', '')} {c.get('skill', '')} {c.get('career', '')}")
                self._course_embeddings = np.array(self.embedding_provider.embed_batch(texts), dtype=float)
            return cosine_similarity([q_emb], self._course_embeddings)[0]
        except Exception:
            return None

    def recommend(self, query: str, skill_gaps: list, career: str, top_k=10) -> list:
        expanded_query = expand_query_with_synonyms(query)
        query_vec = self.vectorizer.transform([expanded_query]).toarray()
        tfidf_sims = cosine_similarity(query_vec, self.matrix)[0]

        emb_sims = self._compute_embedding_similarities(expanded_query) if self.use_hybrid else None

        gap_skills = {g['skill']: g for g in skill_gaps}
        scored_courses = []
        for idx, tfidf_sim in enumerate(tfidf_sims):
            course = self._get_course_dict(idx)
            if emb_sims is not None and idx < len(emb_sims):
                base_sim = self.tfidf_weight * float(tfidf_sim) + self.embedding_weight * float(emb_sims[idx])
                mode = "hybrid"
            else:
                base_sim = float(tfidf_sim)
                mode = "tfidf"

            boost = 0.0
            if course.get('skill') in gap_skills:
                gap_info = gap_skills[course['skill']]
                boost += 0.2 * gap_info.get('importance', 1.0)

            if course.get('career') == career:
                boost += 0.1

            final_score = base_sim + boost
            if final_score > 0:
                scored_courses.append({
                    'course_id': course.get('id'),
                    'title': course.get('title'),
                    'score': float(final_score),
                    'mode': mode,
                    'reason': f"Matches career {career} and skill gap" if course.get('skill') in gap_skills else "Matches interests",
                    'skill_addressed': course.get('skill')
                })

        scored_courses = sorted(scored_courses, key=lambda x: x['score'], reverse=True)
        return scored_courses[:top_k]
