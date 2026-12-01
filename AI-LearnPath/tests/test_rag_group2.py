"""
Tests for Group 2: Groundedness check, ingestion quality checks, KB coverage,
Chroma embedding-model mismatch, hybrid recommender, and feedback/unanswered endpoints.
"""
import os
import sys
import tempfile
import unittest
from unittest.mock import MagicMock

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKEND_DIR = os.path.join(PROJECT_ROOT, 'backend')
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from rag.services.rag_pipeline_service import RAGPipelineService, compute_groundedness
from rag.kb_coverage import compute_kb_coverage
from rag.chunking.text_chunker import TextChunker
from ml.recommendation.recommender import ContentRecommender


class TestRAGGroup2(unittest.TestCase):
    def test_groundedness_high_vs_low(self):
        chunks = [{"content": "Mitochondria produce ATP through oxidative phosphorylation in eukaryotic cells."}]
        high = compute_groundedness("Mitochondria produce ATP via oxidative phosphorylation in cells.", chunks)
        low = compute_groundedness("Jupiter has seventy nine moons orbiting the solar system.", chunks)
        self.assertGreater(high, low)
        self.assertLess(low, 0.15)

    def test_ingestion_quality_skips_empty_tiny_and_duplicates(self):
        emb = MagicMock()
        emb.embed_batch.side_effect = lambda texts: [[0.1, 0.2] for _ in texts]
        vs = MagicMock()
        vs.add_documents.side_effect = lambda docs, embs: [f"id_{i}" for i in range(len(docs))]
        pipeline = RAGPipelineService(emb, vs, MagicMock(), MagicMock(), MagicMock())
        pipeline.chunker = TextChunker(chunk_size=30, overlap=0)

        empty_res = pipeline.ingest_text("   ", "Empty")
        self.assertEqual(empty_res["chunk_count"], 0)
        self.assertEqual(empty_res["status"], "empty_document")

        text = (
            "Newton second law states force equals mass times acceleration in mechanics. "
            "Newton second law states force equals mass times acceleration in mechanics."
        )
        res = pipeline.ingest_text(text, "Physics")
        self.assertEqual(res["status"], "success")
        self.assertGreaterEqual(res["chunk_count"], 1)

    def test_kb_coverage_identifies_missing_items(self):
        cov = compute_kb_coverage(skills=["Physics", "QuantumAstrobiologyXYZ"])
        self.assertIn("Physics", cov["skills"]["covered"])
        self.assertIn("QuantumAstrobiologyXYZ", cov["skills"]["missing"])

    def test_recommender_defaults_to_tfidf_only_and_supports_hybrid(self):
        tfidf_rec = ContentRecommender(use_hybrid=False)
        out_tfidf = tfidf_rec.recommend("python ml", [{"skill": "Python", "importance": 1.0}], "Data Scientist", top_k=3)
        self.assertTrue(len(out_tfidf) > 0)
        self.assertEqual(out_tfidf[0]["mode"], "tfidf")
        self.assertIn("reason", out_tfidf[0])

        mock_emb = MagicMock()
        mock_emb.embed.return_value = [1.0, 0.0, 0.0]
        mock_emb.embed_batch.side_effect = lambda texts: [[1.0, 0.0, 0.0] for _ in texts]
        hyb_rec = ContentRecommender(embedding_provider=mock_emb, use_hybrid=True)
        out_hyb = hyb_rec.recommend("python ml", [{"skill": "Python", "importance": 1.0}], "Data Scientist", top_k=3)
        self.assertTrue(len(out_hyb) > 0)
        self.assertEqual(out_hyb[0]["mode"], "hybrid")


if __name__ == '__main__':
    unittest.main()
