# 1. Functional Working Product / Prototype

## 1.1 System Overview
**AI LearnPath** is a deployed, end-to-end full-stack AI EdTech platform comprising:
- **Frontend (`AI-LearnPath/frontend/`):** React 18, Vite, Tailwind CSS, React Router v6, Recharts, Axios (deployed on Vercel).
- **Backend (`AI-LearnPath/backend/`):** Flask 3, Flask-JWT-Extended (access + refresh tokens), SQLAlchemy, bcrypt, PostgreSQL (NeonDB) with automatic local SQLite fallback for offline development/testing (deployed on Render).
- **Machine Learning (`AI-LearnPath/ml/`):** scikit-learn Random Forest Classifier (skill-tier prediction), K-Means Clustering (learner persona profiling with `k=2..6` silhouette/elbow analysis and seed-stability ARI), TF-IDF + Cosine / optional hybrid course recommender, DAG-aware Adaptive Learning Engine, and Classical Test Theory Item Analysis (`ml/item_analysis.py`).
- **RAG Learning Assistant (`AI-LearnPath/rag/`):** ChromaDB persistent vector store, configurable embeddings (`sentence_transformer` / `chroma_default` / optional `xai`), xAI Grok LLM (`XaiLLMProvider` via `openai` SDK with exponential-backoff retries and circuit breaker), post-generation groundedness verification, and thumbs up/down feedback persistence.
- **NEET (UG) 2026 Suite:** 20-unit syllabus tracking, NTA-pattern marking (`+4 / -1 / 0`), 50-question subject/model papers, previous-year-pattern papers, high-yield formula sheets, and subject-specialized AI Tutor.

---

## 1.2 Live & Local Verification

### Automated Verification (Verified on `limitations-fix`)
- **Automated Test Suite (`python run_tests.py`):** **113/113 tests passing** across scoring engine, ML/adaptive paths, RAG pipeline, xAI Grok resilience/cost controls, security/RBAC/strong-auth/lockout, and black/white-box API contracts.
- **Frontend Production Build (`npm run build`):** Vite production bundle builds cleanly with zero errors.

### How to Run the Prototype Locally
1. **Backend:**
   ```bash
   cd AI-LearnPath/backend
   pip install -r requirements.txt
   python app.py
   # Runs on http://localhost:5000 (health check: GET /api/health)
   ```
2. **Frontend:**
   ```bash
   cd AI-LearnPath/frontend
   npm install
   npm run dev
   # Runs on http://localhost:5173 (or :3000)
   ```
3. **Run All Tests:**
   ```bash
   cd AI-LearnPath
   python run_tests.py
   ```

---

## 1.3 End-to-End Prototype Walkthrough (For Live Review Demo)
1. **Strong Registration & Login (`/register`, `/login`):** Register a student account (enforces 8+ chars, uppercase, lowercase, number, special character; bcrypt cost-12 hashing; JWT access + refresh tokens; brute-force lockout after 5 failed attempts).
2. **Diagnostic & ML Profiling (`/assessments`, `/learning-path`):** Complete diagnostic quiz → Random Forest tier + K-Means learner profile + Skill Gap Analysis + personalized prerequisite-aware roadmap.
3. **AI Study Assistant (`/ai-assistant`):** Ask a NEET Physics/Chemistry/Biology question → ChromaDB retrieves syllabus chunks → xAI Grok generates grounded answer with source citations, groundedness badge, and thumbs up/down feedback.
4. **Career Readiness (`/career-readiness`):** Displays readiness score range, confidence label, inputs used, and transparent disclaimer.
5. **Admin Control Console (`/adm` → `/admin`):** View platform stats & LLM usage, manage Knowledge Base documents & KB coverage gaps, and manage/remove registered user accounts (`/admin/users`).
