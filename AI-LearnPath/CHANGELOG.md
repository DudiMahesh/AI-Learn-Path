# Changelog (`limitations-fix`)

## Group 4 — Platform, Security & Hosting Hardening
- Default `FLASK_DEBUG` to `False` outside `FLASK_ENV=development`; added env-driven `CORS_ORIGINS` restriction in production.
- Added JWT refresh token generation and `POST /api/auth/refresh`, `STRICT_AUTH_ENABLED` flag (OFF by default), sliding-window rate limiting (`AUTH_RATE_LIMIT_ENABLED`), and JSON schema validation.
- Enforced `@require_admin` on all `/api/rag/documents/*` and `/api/admin/*` routes with automated 403 tests.
- Added `DELETE /api/profile/me` (delete-my-data) and `docs/SECURITY.md`.
- Upgraded `/api/health` to report database, ChromaDB vector store, and LLM key/model status without calling the LLM.
- Added `X-Request-ID` structured JSON logging, optional non-blocking background ingestion (`RAG_ASYNC_INGESTION`, job status endpoint), local `scripts/load_test.py`, basic `frontend/public/manifest.json`, and NEET `source_basis` metadata + UI notice.

## Group 3 — xAI Grok LLM & Embeddings
- Implemented `XaiLLMProvider` using the `openai` SDK (`XAI_BASE_URL`, `XAI_API_KEY`, `LLM_MODEL`), with timeouts, exponential-backoff retries, circuit breaker, and friendly fallback so quizzes/paths/recommendations keep working if the LLM is unavailable.
- Added `GET /v1/models` validation at startup and in `/api/health`.
- Added per-user daily RAG quotas, `/api/rag/chat` rate limiting, response caching, token/context caps, and approximate token usage in `/api/admin/stats`.
- Set `EMBEDDING_PROVIDER=sentence_transformer` as default with optional `xai` embeddings and `rag/rebuild_index.py`.

## Group 2 — Recommendation & RAG Quality
- Added env-configurable `RAG_CHUNK_SIZE`, `RAG_CHUNK_OVERLAP`, `RAG_TOP_K`, `RAG_MIN_SCORE`, and optional cross-encoder reranking (`RAG_RERANK_ENABLED=False` default).
- Added ChromaDB collection `embedding_model` metadata verification and ingestion quality checks (empty, tiny, duplicate chunks).
- Added post-generation groundedness overlap check, low-confidence UI banner, thumbs up/down DB feedback (`rag_feedback`), `rag/kb_coverage.py` + admin UI panel, and unanswered query logging (`rag_unanswered_queries`).
- Added skill synonym expansion and optional hybrid TF-IDF + embedding recommender (`USE_HYBRID_RECOMMENDER=False` default).

## Group 1 — Data & ML
- Improved `ml/data/synthetic_data_generator.py` (correlated domains, class overlap, 5% label noise) and documented assumptions in `docs/ml_models.md`.
- Added `ml/export_real_data.py` (anonymized CSV) and `ml/retrain_from_real_data.py` (`N >= 200` guard).
- Preferred measured `LearningActivity` study time over self-reported fallback with `study_time_source` tracking.
- Upgraded `ml/kmeans/train_kmeans.py` (`k=2..6` silhouette/elbow, seed-stability ARI, versioned label map, centroid-shift warning).
- Centralized adaptive thresholds (`<50`, `50–75`, `>75`) in `ml/adaptive_config.py`, added optional Thompson sampling (`USE_THOMPSON_SAMPLING=False`), `adaptive_decision_logs`, and boundary tests for 50 and 75.
- Extended skill gap analyzer with optional importance weighting, time decay, question-count confidence, prerequisite awareness, and returned `formula`.
- Added `ml/item_analysis.py` (difficulty & discrimination) and `low_confidence` flag; updated `/api/career-readiness` & UI with range, confidence label, inputs used, and disclaimer.

## Group 5 — Documentation
- Updated `README.md` (xAI Grok wording, NEET sections, fixed paths/LaTeX/placeholders, Live Deployment section, updated Limitations).
- Added `docs/LIMITATIONS_AUDIT.md`, `docs/LIMITATIONS.md`, `docs/DEPLOY_CHECKLIST.md`, and `CHANGELOG.md`.
