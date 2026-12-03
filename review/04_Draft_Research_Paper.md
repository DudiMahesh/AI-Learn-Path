# 4. Draft Research Paper

# AI LearnPath: A Closed-Loop Hybrid Machine Learning and Grounded RAG Architecture for Personalized Adaptive Learning

**Mahesh Dudi**  
*Department of Computer Applications (MCA), Final Year Project*  
*Repository: https://github.com/DudiMahesh/AI-Learn-Path*

---

## Abstract

Conventional Learning Management Systems (LMS) deliver static, uniform curricula that fail to account for individual learner proficiency, behavioral pacing, or topic-level prerequisites. Conversely, standalone Large Language Model (LLM) chatbots used in education frequently produce unverified hallucinations and lack integration with structured assessment outcomes. This paper presents **AI LearnPath**, a closed-loop adaptive educational platform that unifies discriminative machine learning, unsupervised learner profiling, prerequisite-aware path adaptation, and grounded Retrieval-Augmented Generation (RAG), with a specialized evaluation suite for the Indian **NEET (UG) 2026** medical entrance examination. Diagnostic and ongoing assessments feed a Random Forest skill-tier classifier, a K-Means learner-persona clustering pipeline, a multi-factor skill-gap analyzer, and a TF-IDF/hybrid content recommender. To mitigate LLM unreliability, the RAG assistant enforces ChromaDB embedding-model metadata locking, cosine similarity filtering, post-generation lexical groundedness verification without auxiliary LLM calls, and circuit-breaker resilience. On a 1,200-sample synthetic cohort, the Random Forest classifier achieved **93.92% accuracy** (Macro F1: **89.78%**) and K-Means (`k=3`) yielded a Silhouette Score of **0.1761**. Across 30 benchmark NEET queries (Physics, Chemistry, Biology), the RAG retriever achieved **80.0% Top-1 Hit Rate**, **93.3% Top-3 Hit Rate**, **96.7% Top-5 Hit Rate**, and **0.8694 Mean Reciprocal Rank (MRR)**. Finally, we document honest limitations—including synthetic-to-real data transition guards (`N >= 200`), ephemeral free-tier vector storage, and inherent LLM verification requirements.

**Keywords:** Adaptive Learning, Personalized Education, Random Forest, K-Means Clustering, Retrieval-Augmented Generation (RAG), Hallucination Mitigation, NEET (UG), EdTech.

---

## I. Introduction

Online learning platforms have democratized access to educational resources, yet most remain structurally passive: every student receives the same sequence of videos and documents regardless of prior mastery or conceptual gaps. In high-stakes competitive examinations such as India's National Eligibility cum Entrance Test (NEET UG), where Physics, Chemistry, and Biology span dozens of interdependent units with negative marking (`+4 / -1 / 0`), static study plans cause learners to over-invest in familiar topics while neglecting foundational prerequisites.

Recent adoption of generative AI tutors has introduced a second challenge: **pedagogical unreliability**. Unconstrained LLMs can fabricate physical constants, chemical mechanisms, or syllabus facts while presenting them with high fluency. Furthermore, their responses are rarely linked back to a student's quantitative assessment history.

To address both gaps, **AI LearnPath** implements a closed-loop architecture with five contributions:
1. **Hybrid ML Diagnostic & Profiling:** Random Forest skill-tier classification coupled with K-Means behavioral clustering (`k=2..6` silhouette/elbow evaluation and seed-stability checks via Adjusted Rand Index).
2. **Configurable Adaptive & Skill-Gap Engine:** Centralized threshold rules (`<50`, `50–75`, `>75`) with an optional Beta-Bernoulli Thompson-sampling selector and outcome logging, paired with a skill-gap analyzer supporting importance weighting, time decay, question-count confidence, and prerequisite awareness.
3. **Grounded RAG Assistant:** ChromaDB retrieval with embedding-model consistency checks, configurable chunking/top-K/thresholds, post-generation groundedness scoring, unanswered-query logging, and circuit-breaker LLM fallback.
4. **Assessment Quality & Bounded Readiness:** Classical Test Theory (CTT) item difficulty and discrimination analysis, `low_confidence` skill flags, and confidence-labeled career readiness ranges.
5. **Production-Safe Full-Stack Engineering:** React 18 + Flask 3 + PostgreSQL (NeonDB) with bcrypt cost-12 hashing, brute-force login lockout, RBAC enforcement, and 113 automated tests.

---

## II. Related Work

Intelligent Tutoring Systems (ITS) historically relied on Bayesian Knowledge Tracing (BKT) and rule-based expert systems, which require costly manual authoring of domain knowledge graphs. Modern EdTech recommender systems apply collaborative filtering or content-based TF-IDF similarity, but often ignore prerequisite dependencies.

In generative AI for education, Retrieval-Augmented Generation (RAG) reduces factual errors by conditioning LLM outputs on retrieved textbook passages. However, production educational deployments still face three practical issues: (1) **index-embedding mismatch** when embedding models change silently, (2) **post-generation drift** where an LLM ignores retrieved context, and (3) **cost/latency failures** when external LLM APIs time out. AI LearnPath directly targets these engineering gaps through lightweight, deterministic safeguards.

---

## III. System Architecture and Methodology

### A. Full-Stack & Data Architecture
The platform follows a decoupled three-tier architecture:
- **Presentation Tier:** React 18 Single-Page Application (Vite, Tailwind CSS, Recharts) serving student learning paths, NTA-style assessments, readiness reports, RAG chat, and an Admin Control Console.
- **Application Tier:** Flask 3 REST API with JWT access/refresh authentication, sliding-window IP rate limiting, per-account brute-force lockout, JSON schema validation, and structured `X-Request-ID` JSON logging.
- **Persistence & AI Tier:** PostgreSQL (NeonDB) via SQLAlchemy ORM for relational state (`users`, `assessments`, `assessment_attempts`, `learning_activities`, `adaptive_decision_logs`, `rag_feedback`, `rag_unanswered_queries`), paired with serialized scikit-learn models and ChromaDB.

### B. Machine Learning Pipeline
1. **Synthetic Data & Real-Data Transition:** Because large-scale longitudinal student records are not bundled, `ml/data/synthetic_data_generator.py` models correlated subject domains, realistic class overlap, and controlled label noise (5%). An anonymized exporter (`ml/export_real_data.py`) strips personal identifiers, and `ml/retrain_from_real_data.py` enforces a minimum threshold (`N >= 200` real records) before training a separate real-cohort model—never mixing synthetic and real metrics.
2. **Skill-Tier Classification (Random Forest):** Predicts learner tier (`Beginner`, `Intermediate`, `Advanced`) from subject scores, accuracy, mock attempts, and study hours—preferring measured `LearningActivity` duration over self-reported hours and recording `study_time_source`.
3. **Learner Persona Clustering (K-Means):** Evaluates `k=2..6` via Silhouette Score and inertia, retains `k=3` (`Foundation Learner`, `Skill Builder`, `Advanced Learner`) for UI stability, measures cross-seed Adjusted Rand Index (ARI), versions `cluster_labels.json`, and warns on centroid shift beyond tolerance.
4. **Adaptive Engine & Skill-Gap Analysis:** Centralizes `<50` (`reinforce`), `50–75` (`continue`), and `>75` (`advance`) thresholds, logs every decision and subsequent outcome, and offers an opt-in Thompson-sampling arm selector. Skill gaps default to `required - current` with opt-in importance weighting, exponential time decay, question-count confidence, and prerequisite awareness.

### C. Grounded RAG & Resilient LLM Integration
- **Index Safety & Ingestion Quality:** `ChromaVectorStore` stores `embedding_model` in collection metadata and aborts on mismatch; ingestion rejects empty pages, tiny chunks, and duplicate chunks.
- **Retrieval & Groundedness Check:** Configurable chunk size, overlap, top-K, and minimum cosine score filter retrieved context. After generation, `compute_groundedness` measures substantive token overlap between the answer and retrieved chunks without an extra LLM call; low-groundedness answers display a `"low confidence, verify"` notice and users can submit thumbs up/down feedback.
- **LLM Resilience & Cost Control:** `XaiLLMProvider` wraps the OpenAI-compatible xAI Grok endpoint (`XAI_BASE_URL`, `XAI_API_KEY`, `LLM_MODEL` validated via `GET /v1/models`) with timeouts, exponential-backoff retries, a 3-state circuit breaker (`closed` / `open` / `half-open`), per-user daily quotas, IP rate limits, and response caching. Quizzes, learning paths, and recommendations continue operating if the LLM is unavailable.

---

## IV. Experimental Setup and Empirical Results

All metrics below were measured directly by executing the repository's evaluation and test scripts (`ml/evaluate_models.py`, `rag/evaluate_rag.py`, and `run_tests.py`).

### A. ML Model Evaluation (Synthetic Cohort, N = 1,200)
From `docs/ML_BENCHMARK_RESULTS.md`:

| Model | Metric | Measured Value |
|---|---|---|
| **Random Forest Classifier** | Accuracy | **93.92%** (0.9392) |
| **Random Forest Classifier** | Precision (Macro) | **84.85%** (0.8485) |
| **Random Forest Classifier** | Recall (Macro) | **96.43%** (0.9643) |
| **Random Forest Classifier** | F1-Score (Macro) | **89.78%** (0.8978) |
| **K-Means Clustering (`k=3`)** | Silhouette Score | **0.1761** |
| **K-Means Clustering (`k=3`)** | Davies-Bouldin Index | **1.7553** |
| **K-Means Clustering (`k=3`)** | Cluster Inertia | **3986.02** |

*Real-Cohort Status:* Real-user production evaluation remains `PENDING` (`N = 0` in repository benchmark) until sufficient anonymized student attempts (`N >= 200`) are collected in production.

### B. RAG Retrieval & Grounding Evaluation (30 NEET Queries)
From `docs/RAG_EVALUATION_RESULTS.md` (10 Physics, 10 Chemistry, 10 Biology queries):

| Metric | Overall Measured Value | Physics (10) | Chemistry (10) | Biology (10) |
|---|---|---|---|---|
| **Top-1 Hit Rate** | **80.0%** | 70.0% | 70.0% | 100.0% |
| **Top-3 Hit Rate** | **93.3%** | 90.0% | 90.0% | 100.0% |
| **Top-5 Hit Rate** | **96.7%** | 90.0% | 100.0% | 100.0% |
| **Mean Reciprocal Rank (MRR)** | **0.8694** | 0.8000 | 0.8083 | 1.0000 |
| **Average Top-1 Cosine Similarity** | **0.4039** | — | — | — |
| **Precision@1 / @3 / @5** | **0.8000 / 0.5889 / 0.5000** | — | — | — |
| **Mean Lexical Groundedness** | **54.3%** | — | — | — |

### C. Software Verification & Build
- **Automated Test Suite (`python run_tests.py`):** **113/113** unit, integration, ML, RAG, RBAC, and black/white-box tests passing.
- **Frontend Production Build (`npm run build`):** Succeeds cleanly via Vite.

---

## V. Limitations and Ethical Considerations

1. **Synthetic Training Data:** Baseline ML metrics reflect synthetic Gaussian/correlated cohorts rather than longitudinal real-student outcomes; real-data retraining activates only at `N >= 200`.
2. **Lexical Groundedness Approximation:** Post-generation groundedness uses token overlap for zero-latency/zero-cost checking rather than a full NLI cross-encoder; human verification remains essential for medical/exam study content.
3. **Hosting & Persistence Constraints:** On Render's free tier, the filesystem is ephemeral, resetting runtime ChromaDB uploads to the Git-committed snapshot unless a persistent disk is attached.
4. **Content Licensing:** Practice banks and study guides carry `source_basis` attribution; institutional deployment requires verifying licensing or linking directly to official NTA/NCERT materials.

---

## VI. Conclusion and Future Work

AI LearnPath demonstrates that combining classical ML profiling, prerequisite-aware adaptation, and guardrailed RAG yields a practical, resilient, and auditable personalized learning system. Future work includes collecting real anonymized student cohorts (`N >= 200`) for empirical model validation, integrating NLI cross-encoder entailment scoring for deeper groundedness checks, and adding collaborative peer-study features.

---

## References
1. L. Breiman, "Random Forests," *Machine Learning*, vol. 45, no. 1, pp. 5–32, 2001.
2. P. Lewis et al., "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks," *NeurIPS*, 2020.
3. F. Pedregosa et al., "Scikit-learn: Machine Learning in Python," *JMLR*, vol. 12, pp. 2825–2830, 2011.
4. National Testing Agency (NTA), *NEET (UG) Information Bulletin & Syllabus Guidelines*, `https://neet.nta.nic.in`.
