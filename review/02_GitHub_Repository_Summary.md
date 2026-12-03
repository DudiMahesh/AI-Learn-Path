# 2. Publicly Accessible GitHub Repository

- **Repository URL:** https://github.com/DudiMahesh/AI-Learn-Path
- **Clone URL:** `https://github.com/DudiMahesh/AI-Learn-Path.git`
- **Branches:**
  - `main` — Baseline deployed release
  - `limitations-fix` — Hardened release with strong auth, ML/RAG improvements, xAI Grok integration, admin user management, and 113 automated tests

---

## Repository Structure

```text
AI-Learn-Path/
├── render.yaml                         # Render deployment blueprint
├── review/                             # MCA Review deliverables (this folder)
└── AI-LearnPath/
    ├── README.md                       # Full project documentation
    ├── CHANGELOG.md                    # Summary of limitation fixes
    ├── PROJECT_NOVELTY.md              # Novelty statement
    ├── run_tests.py                    # Unified test runner (113 tests)
    ├── frontend/                       # React 18 + Vite + Tailwind CSS app
    │   ├── src/
    │   │   ├── pages/                  # Student, Auth, Assessment, Admin pages
    │   │   ├── components/             # Reusable UI, charts, AI chat, career cards
    │   │   ├── services/               # Axios API clients
    │   │   └── context/                # Auth, Theme, Toast providers
    │   └── vercel.json                 # Vercel SPA rewrite & cache config
    ├── backend/                        # Flask 3 REST API
    │   ├── app.py                      # App factory, CORS, /api/health, security headers
    │   ├── config/settings.py          # Environment-driven configuration & flags
    │   ├── models/                     # SQLAlchemy ORM models
    │   ├── routes/                     # Auth, Profile, Assessment, LearningPath, RAG, Admin
    │   ├── services/                   # ML, Adaptive, SkillGap, RAG, NEET Scoring services
    │   └── utils/                      # Auth/RBAC, Rate Limit/Lockout, Validators, Logging
    ├── ml/                             # scikit-learn ML pipeline & evaluation
    │   ├── data/                       # Synthetic data generator & CSVs
    │   ├── random_forest/              # RF training scripts
    │   ├── kmeans/                     # K-Means (k=2..6, ARI, drift check)
    │   ├── recommendation/             # TF-IDF & optional hybrid recommender
    │   ├── skill_gap/                  # Skill gap analyzer
    │   ├── adaptive_engine.py          # Configurable thresholds + optional Thompson sampling
    │   ├── item_analysis.py            # CTT difficulty & discrimination analysis
    │   ├── export_real_data.py         # Anonymized real-data exporter
    │   └── retrain_from_real_data.py   # Real-cohort retraining (N >= 200 guard)
    ├── rag/                            # ChromaDB + xAI Grok RAG pipeline
    │   ├── chunking/                   # Configurable sentence chunker
    │   ├── embeddings/                 # SentenceTransformer / Chroma / optional xAI
    │   ├── llm/                        # XaiLLMProvider (OpenAI SDK + circuit breaker)
    │   ├── retrieval/                  # Retriever + optional cross-encoder rerank
    │   ├── kb_coverage.py              # Knowledge base coverage auditor
    │   ├── evaluate_rag.py             # Top-K Hit Rate, MRR, Precision@K evaluator
    │   └── rebuild_index.py            # Safe index rebuild script
    ├── database/                       # Schema, seed, and additive SQL migrations
    ├── docs/                           # Architecture, ML, RAG, Security, Limitations, Deploy docs
    └── tests/                          # 113 automated unit, integration, and security tests
```
