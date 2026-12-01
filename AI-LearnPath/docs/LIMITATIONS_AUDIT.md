# AI LearnPath — Limitations Audit & Prioritized Remediation Plan

**Branch:** `limitations-fix`  
**Audit Date:** 2026-11-29  
**Scope:** Full-stack audit of ML, RAG, LLM (xAI Grok), Platform/Security, Live Hosting, and Documentation against Production Safety Rules.

---

## 1. Current Production Configuration Findings

Inspected files:
- Root `render.yaml` (`AI-Learn-Path/render.yaml`)
- App `AI-LearnPath/render.yaml`, `AI-LearnPath/Procfile`, `AI-LearnPath/backend/render.yaml`, `AI-LearnPath/backend/Procfile`
- `AI-LearnPath/frontend/vercel.json`
- `AI-LearnPath/backend/.env.example`, `AI-LearnPath/backend/.env.production.example`
- `AI-LearnPath/backend/config/settings.py`, `AI-LearnPath/backend/app.py`

### 1.1 ChromaDB Persistence
- **Current State:** `plan: free` in both `render.yaml` files. Render's free tier uses an **ephemeral filesystem** with no persistent disk attached.
- **Behavior:** `ChromaVectorStore` (`AI-LearnPath/rag/vectorstore/chroma_store.py`) uses `chromadb.PersistentClient(path=db_path)`. Any pre-built `rag/chroma_db/` committed to git is available at deploy time, **but any documents uploaded or reindexed at runtime on Render are lost on every restart, sleep/wake cycle, or redeploy**. Furthermore, `AI-LearnPath/render.yaml` sets `VECTOR_DB_PATH=./rag/chroma_db` (with `rootDir: backend`), whereas root `render.yaml` sets `VECTOR_DB_PATH=../rag/chroma_db`.
- **Action Needed:** Document persistent disk setup (or startup/build-time reindex strategy) in `docs/DEPLOY_CHECKLIST.md` for Render.

### 1.2 Expected LLM & Embedding Environment Variables
- **Current `render.yaml`:** Configures `LLM_PROVIDER=groq`, `GROQ_API_KEY`, `GROQ_MODEL` (`openai/gpt-oss-120b` in root `render.yaml`; `llama-3.3-70b-versatile` in `AI-LearnPath/render.yaml`), and `EMBEDDING_PROVIDER=chroma_default`.
- **Current `backend/.env.example`:** Still references `LLM_PROVIDER=gemini`, `LLM_API_KEY=your-gemini-api-key`, `EMBEDDING_PROVIDER=gemini`, `FLASK_DEBUG=True`.
- **Current `backend/.env.production.example`:** References `LLM_PROVIDER=groq`, `GROQ_API_KEY`, `EMBEDDING_PROVIDER=sentence_transformer`, `EMBEDDING_MODEL=all-MiniLM-L6-v2`.
- **Current `backend/config/settings.py` & `rag/llm/grok_llm.py`:**
  - `settings.py` reads `GROK_API_KEY` or `XAI_API_KEY` and `GROK_MODEL` (default `'grok-2-latest'`).
  - `grok_llm.py` uses raw `requests.post` to `GROK_BASE_URL` (default `'https://api.x.ai/v1/chat/completions'`), NOT the `openai` SDK with `XAI_BASE_URL` / `XAI_API_KEY`, and has hardcoded `CANDIDATE_GROK_MODELS = ['grok-2-latest', 'grok-2', 'grok-beta']`.
  - `rag/services/rag_service.py` hardcodes `get_embedding_provider('chroma_default')` instead of reading `EMBEDDING_PROVIDER` from env.

### 1.3 Cold Start & Runtime Behavior
- **Render Free Tier Cold Start:** After 15 minutes of inactivity, Render spins down the service. Cold start takes ~30–60s (loading Python, Gunicorn with `--workers 2 --timeout 120`, Flask, SQLAlchemy, scikit-learn `.joblib` models at module import in `backend/services/ml_service.py`, and NeonDB connection pool wake-up).
- **Database Pre-flight & Fallback (`backend/app.py`):** On startup, `create_app()` performs a DNS check (`socket.gethostbyname`) on `DATABASE_URL` and falls back to local SQLite (`backend/ailearnpath.db`) if unreachable, then runs `db.create_all()`.
- **Lazy RAG Initialization (`backend/services/rag_service.py`):** `_pipeline_instance` is initialized lazily on the first `/api/rag/chat` or document request rather than at app boot, which keeps `/api/health` fast but makes the first RAG request slower.
- **Health Check (`backend/app.py`):** `/api/health` currently returns static `{"status": "ok", "message": "API is running"}` without checking DB, vector store, or LLM configuration.
- **Security Defaults (`backend/app.py`, `backend/config/settings.py`, `render.yaml`):**
  - `render.yaml` sets `CORS_ORIGINS="*"`.
  - `settings.py` defaults `FLASK_DEBUG` to `'True'` if unset.
  - `backend/routes/auth.py` has a permissive login fallback that auto-registers missing users and accepts mismatched passwords.

---

## 2. Item-by-Item Audit

Legend:
- **Already handled** — Implemented and verified in current code.
- **Can be reduced by code** — Mechanism/improvement can be built in code (behind feature flags / additive DB migrations where needed).
- **Cannot be solved by code (document only)** — Inherent external/data/hosting limitation; build supporting hooks if applicable and document honestly.

### Group 1: Data and ML

| ID | Item | Status | Current Files & Observations |
|---|---|---|---|
| 1.1a | Synthetic data generator realism (correlated features, noise, class overlap, label noise) & assumptions doc | **Can be reduced by code** | `ml/data/synthetic_data_generator.py` generates independent normal samples per subject around `base_score` with no feature correlation matrix, no label noise, and minimal overlap. `docs/ml_models.md` does not exist yet in `docs/`. |
| 1.1b | Real student data availability | **Cannot be solved by code (document only)** | No real student cohort dataset exists in the repo; `ml/export_real_data.py` and `ml/retrain_from_real_data.py` can be built as mechanisms, while real data collection remains external. |
| 1.1c | Anonymized export & conditional retrain pipeline (`export_real_data.py`, `retrain_from_real_data.py`) | **Can be reduced by code** | Neither script exists yet. `ModelPrediction`, `AssessmentAttempt`, `LearningActivity` exist in `backend/models/analytics.py` and `backend/models/assessment.py`. |
| 1.2 | Self-reported vs measured study time | **Can be reduced by code** | `backend/services/ml_service.py` (`run_full_ml_pipeline`) hardcodes `daily_study_hours: 4.0` and `study_time: 2.0`. `backend/routes/dashboard.py` hardcodes `"daily_study_time_avg": 2.5, # mocked`. `LearningActivity.duration_minutes` exists and can be aggregated with source tracking (`measured` vs `self_reported`). |
| 1.3 | K-Means (`k=2..6` silhouette + elbow, seed stability ARI, versioned label map, centroid-shift warning) | **Can be reduced by code** | `ml/kmeans/train_kmeans.py` hardcodes `k=3`, `random_state=42`, no elbow/ARI check, no label mapping version, and no centroid-shift detection. |
| 1.4 | Adaptive engine (configurable thresholds, optional Thompson-sampling flag OFF by default, decision/outcome logging, tests for 50 & 75) | **Can be reduced by code** | `ml/adaptive_engine.py` (`<50`, `<=75`, `>75`) and `backend/services/adaptive_engine.py` (`<50`, `<75`, `>=75` — inconsistent boundary at 75!) have hardcoded thresholds, no Thompson sampling, and no outcome logging. |
| 1.5 | Skill gap (keep `required - current` default; optional importance weighting, time decay, question-count confidence, prerequisite awareness, return formula) | **Can be reduced by code** | `ml/skill_gap/gap_analyzer.py` and `backend/services/skill_gap_service.py` compute `max(0, required - current)` with hardcoded `weight = 1.0`, no time decay, no question-count confidence, no prerequisite awareness, and no formula field returned. |
| 1.6 | Assessment quality (`ml/item_analysis.py` difficulty/discrimination, low-confidence flag for few questions) | **Can be reduced by code** | `ml/item_analysis.py` does not exist. `backend/routes/assessment.py` does not flag skills with too few questions as low confidence. |
| 1.7 | Career readiness (range + confidence label + inputs used + UI disclaimer) | **Can be reduced by code** | `backend/routes/what_if.py` returns a static stub (`estimated_completion_time_weeks: 4`, `is_estimate: True`). No readiness range, confidence label, inputs list, or UI disclaimer is surfaced. |

### Group 2: Recommendation and RAG

| ID | Item | Status | Current Files & Observations |
|---|---|---|---|
| 2.1 | Hybrid recommender (TF-IDF + embedding similarity with config weights, skill synonym map, keep `reason`, default TF-IDF-only) | **Can be reduced by code** | `ml/recommendation/recommender.py` and `backend/services/ml_service.py` (`get_recommendations`) use TF-IDF + cosine only, with no embedding blend or synonym map. `backend/routes/recommendations.py` returns `[]`. |
| 2.2 | Knowledge base coverage (`rag/kb_coverage.py`, admin UI display, unanswered/fallback question logging) | **Can be reduced by code** | `rag/kb_coverage.py` does not exist. `rag/services/knowledge_base_service.py` lists 12 files, only 6 of which exist in `rag/knowledge_base/sample_documents/`. No fallback/unanswered query logging exists. |
| 2.3 | Hallucination mitigation (post-generation groundedness check without extra LLM call, low-confidence note, thumbs up/down DB feedback, keep sources) | **Can be reduced by code** | `rag/retrieval/retriever.py` only checks `min_score >= 0.3` pre-generation. No post-generation groundedness similarity check, no low-confidence note, and no thumbs up/down feedback table/endpoint. *(Note: inherent LLM hallucination risk cannot be 100% eliminated by code and must also be documented.)* |
| 2.4 | Retrieval settings & evaluation (env-configurable chunk size, overlap, top-K, threshold; `rag/evaluate_rag.py` tuning & Top-K/MRR/Precision@K; optional cross-encoder reranking flag OFF) | **Can be reduced by code** | `rag/chunking/text_chunker.py` hardcodes `chunk_size=512, overlap=50`; `rag/retrieval/retriever.py` hardcodes `top_k=5, min_score=0.3`; `backend/services/rag_service.py` hardcodes `top_k=4`. `rag/evaluate_rag.py` and `rag/evaluation/rag_evaluator.py` exist and can compute Top-K hit rate, MRR, Precision@K. |
| 2.5 | Index safety (embedding model name in ChromaDB metadata + mismatch error; ingestion quality checks for empty pages, tiny chunks, duplicates) | **Can be reduced by code** | `rag/vectorstore/chroma_store.py` only stores `{"hnsw:space": "cosine"}` in collection metadata. `rag/services/rag_pipeline_service.py` has no empty-page, tiny-chunk, or duplicate-chunk checks. |

### Group 3: Grok (xAI)

| ID | Item | Status | Current Files & Observations |
|---|---|---|---|
| 3.1 | `XaiLLMProvider` behind `LLMProvider` (`openai` SDK, `XAI_BASE_URL`, `XAI_API_KEY`), timeout, exponential-backoff retry, circuit breaker, friendly fallback | **Can be reduced by code** | `rag/llm/grok_llm.py` uses `requests.post` with `GROK_BASE_URL` / `GROK_API_KEY` and no retry/circuit breaker. `openai` SDK is not yet used. |
| 3.2 | Cost control (per-user daily limits, rate limiting on `/api/rag/chat`, response caching, max token & context caps, approx token usage in admin stats, remove free-tier claim) | **Can be reduced by code** | No daily quota, rate limiting, response caching, or token usage tracking exists in `backend/routes/rag.py` or `backend/routes/admin.py`. `rag/llm/llm_factory.py` and `.env.production.example` mention free tier for Groq. |
| 3.3 | Model names (never hardcode; read `LLM_MODEL` from env; check `GET /v1/models` at startup & `/api/health`, warn if missing) | **Can be reduced by code** | `rag/llm/grok_llm.py` hardcodes `CANDIDATE_GROK_MODELS`. No `GET /v1/models` validation exists. *(Checking live available model IDs requires `XAI_API_KEY` or user input.)* |
| 3.4 | Embeddings (`EMBEDDING_PROVIDER=sentence_transformer` default, optional xAI embeddings switch if supported, index rebuild script, Render rebuild warning in `DEPLOY_CHECKLIST.md`) | **Can be reduced by code** | `rag/embeddings/embedding_factory.py` defaults to `chroma_default` (and `backend/services/rag_service.py` hardcodes `'chroma_default'`). `sentence_transformer_embeddings.py` exists. |
| 3.5 | README xAI Grok wording (replace Gemini, update diagram/stack/env vars/Getting API Keys with `console.x.ai`, remove "Free Tier") | **Can be reduced by code** | `AI-LearnPath/README.md` still references Gemini / Groq free tier in sections. |

### Group 4: Platform and Security

| ID | Item | Status | Current Files & Observations |
|---|---|---|---|
| 4.1 | Security (bcrypt, JWT expiry, refresh tokens, admin checks on `/api/admin/*` and `/api/rag/documents/*`, 403 tests, schema validation, consistent JSON errors, login/register rate limit, `FLASK_DEBUG` default False outside dev, CORS restricted to Vercel origin via env var, `docs/SECURITY.md` + delete-my-data endpoint) | **Can be reduced by code** | `backend/utils/auth.py` uses `bcrypt` and JWT (30-day expiry, no refresh tokens). `/api/rag/documents` GET is `@require_auth`, upload/delete/reindex are `@require_admin`. `backend/routes/auth.py` has permissive password fallback. `FLASK_DEBUG` defaults to `True` in `settings.py`. `render.yaml` sets `CORS_ORIGINS="*"`. No rate limiting, no `delete-my-data` endpoint, no `docs/SECURITY.md`. |
| 4.2 | Live-hosting hardening (cold start, ChromaDB disk vs ephemeral, gunicorn workers/timeout, enhanced `/api/health` without calling LLM, document Render steps in `DEPLOY_CHECKLIST.md`) | **Partially code / Partially hosting** | Code can enhance `/api/health` and document/verify gunicorn & cold-start behavior; Render plan/disk changes require user action in Render dashboard (`docs/DEPLOY_CHECKLIST.md`). |
| 4.3 | Scalability (non-blocking document ingestion/reindexing with status endpoint, structured logging with request IDs, optional local load-test script & `docs/LOAD_TEST.md`) | **Can be reduced by code** | `backend/routes/rag.py` runs `rag_ingest()` and `reindex_all()` synchronously on request threads. No request-ID structured logging or load-test script exists. |
| 4.4 | NEET licensing (scan for official NTA papers / textbook text, list in audit, propose official links or original questions, add "source and usage basis" field & show in UI) | **Partially code / Partially legal & content decision** | **Scan findings:** `frontend/src/data/neetPYQPapersData.js` + `neet50QuestionBanks.js` present papers labeled as "Official NEET Previous Year Papers (PYQs)" (2021–2024 codes M1, T4, E1, Q1) assembled from 50-question banks; `frontend/src/data/neetUnitTextbooks.js`, `neetStudyChaptersData.js`, `neetUnitStudyData.js`, `frontend/public/materials/*.pdf`, and `rag/knowledge_base/sample_documents/neet_ug_*.md` contain NEET study guides/chapters. Adding a `source_basis` / "source and usage basis" metadata field and UI badge is solvable by code; replacing/removing or licensing official NTA/NCERT text requires user decision. |
| 4.5 | Mobile & collaboration (do not build native/collab; verify responsive UI + safe PWA manifest if low risk; document rest as future work) | **Cannot be solved by code (document only)** / **Minor UI polish** | `AI-LearnPath/README.md` already documents no mobile app and no real-time collaboration. Basic PWA manifest and responsive check can be done safely if non-breaking. |

### Group 5: Documentation

| ID | Item | Status | Current Files & Observations |
|---|---|---|---|
| 5.1 | Fix path mismatches (`ml/random_forest/train_rf.py`, `ml/kmeans/train_kmeans.py` vs `train_random_forest.py`, `train_kmeans.py`) | **Can be reduced by code** | Both root `ml/train_*.py` and nested `ml/random_forest/train_rf.py` / `ml/kmeans/train_kmeans.py` exist; `README.md` is inconsistent. |
| 5.2 | Remove "Segregated Synthetic and Real Cohorts" wording unless real cohort exists | **Can be reduced by code** | No real cohort exists; wording should be removed/clarified. |
| 5.3 | Add NEET to Objectives, Solution Overview, API Reference, Database sections | **Can be reduced by code** | `AI-LearnPath/README.md` only mentions NEET under Features, missing it in Objectives, Solution Overview, API Reference, and Database. |
| 5.4 | Add `WORKSPACE_RULES.md`, `ML_BENCHMARK_RESULTS.md`, `RAG_EVALUATION_RESULTS.md` to project structure | **Can be reduced by code** | These files exist in `AI-LearnPath/docs/` but are omitted from the Project Structure tree in `README.md`. |
| 5.5 | Fix raw LaTeX `"$\ge 70\%$"`, cut-off Testing comment, `"Multiuser"`, `YOUR_USERNAME`, broken emoji headings | **Can be reduced by code** | Confirmed `$\ge 70\%$` on line 71 of `AI-LearnPath/README.md`; other formatting issues to be cleaned in Group 5. |
| 5.6 | Add "Live deployment" section with Vercel/Render URL placeholders | **Can be reduced by code** | Not present in `AI-LearnPath/README.md`. |
| 5.7 | Rewrite `docs/LIMITATIONS.md` & README Limitations to match final code (Resolved / Reduced / Still open) | **Can be reduced by code** | `docs/LIMITATIONS.md` does not exist yet. |

---

## 3. Prioritized Implementation Plan (Awaiting Approval)

1. **Priority 1 — Group 4 (Platform, Security & Health Hardening):**
   - Fix `FLASK_DEBUG` default (`False` outside development), restrict CORS via `CORS_ORIGINS` env var, add schema validation, consistent JSON error responses, login/register rate limiting, JWT refresh token support (backward-compatible), strict password check behind flag / cleanup, admin-role tests (student -> 403), and `DELETE /api/profile/me` (delete-my-data) + `docs/SECURITY.md`.
   - Upgrade `/api/health` (DB, ChromaDB, LLM key present, model check without calling LLM), add request-ID structured logging, and make document ingestion/reindex non-blocking with job status endpoint.
   - Add `source_basis` ("source and usage basis") metadata to NEET content items and display in UI (without deleting any existing content).
2. **Priority 2 — Group 3 (xAI Grok LLM & Embeddings):**
   - Implement/update `XaiLLMProvider` using `openai` SDK (`XAI_BASE_URL`, `XAI_API_KEY`), timeout, exponential-backoff retry, circuit breaker, and graceful fallback so quizzes/paths/recommendations work if LLM is down.
   - Add `LLM_MODEL` env-driven selection + `GET /v1/models` startup/health validation, per-user daily limits, `/api/rag/chat` rate limiting, response caching, token/context caps, and approximate token usage in admin stats.
   - Default `EMBEDDING_PROVIDER=sentence_transformer` (with optional xAI switch if supported) and provide index rebuild script.
3. **Priority 3 — Group 2 (Recommendation & RAG Quality):**
   - Add env-configurable chunk size, overlap, top-K, threshold; re-tune threshold via `rag/evaluate_rag.py` and record before/after metrics; add optional cross-encoder reranking (flag OFF by default).
   - Add ChromaDB collection embedding-model metadata check + ingestion quality checks (empty/tiny/duplicate).
   - Add post-generation groundedness check + low-confidence note + thumbs up/down DB feedback (additive migration), `rag/kb_coverage.py` + admin UI + unanswered query logging.
   - Add hybrid recommender (TF-IDF + embedding similarity + synonym map, default TF-IDF-only).
4. **Priority 4 — Group 1 (Data & ML):**
   - Improve `ml/data/synthetic_data_generator.py` (correlated features, overlap, label noise) and document in `docs/ml_models.md`; add `ml/export_real_data.py` and `ml/retrain_from_real_data.py`.
   - Use measured `LearningActivity` study time first with self-reported fallback + source tracking; upgrade `ml/kmeans/train_kmeans.py` (k=2..6, silhouette+elbow, ARI stability, versioned label map, centroid-shift warning).
   - Centralize adaptive thresholds (`<50`, `50-75`, `>75`), add Thompson-sampling flag (OFF by default), decision/outcome logging, and boundary tests for 50 and 75.
   - Extend skill gap analyzer (importance, time decay, question-count confidence, prerequisites, formula returned), add `ml/item_analysis.py` + low-confidence flag, and career readiness range + confidence + inputs + UI disclaimer.
5. **Priority 5 — Group 5 (Documentation & Checklists):**
   - Update `README.md`, `docs/LIMITATIONS.md`, `docs/DEPLOY_CHECKLIST.md`, `CHANGELOG.md`, and compile final items needing user input.
