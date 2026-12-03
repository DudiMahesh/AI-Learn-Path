# 3. Copyright & Patent Filing Progress Dossier

**Project Title:** AI LearnPath: Closed-Loop Hybrid Machine Learning & Grounded RAG Adaptive Learning Platform  
**Inventor / Author:** Mahesh Dudi (MCA Final Year Project)  
**Repository:** https://github.com/DudiMahesh/AI-Learn-Path  
**Status:** Technical Novelty Statement, System Claims, Prior-Art Differentiation, and Software Copyright Documentation Prepared for Filing. *(Note: Formal government submission/registration with the Indian Copyright Office / Patent Office is an external administrative step to be completed by the author.)*

---

## 3.1 Software Copyright Filing Readiness (Literary Work — Computer Software)

Under the Indian Copyright Act, 1957 (Section 2(o) — *Computer Programme*), original source code, database schemas, and UI layouts qualify for copyright registration as a Literary Work (Form XIV).

### Prepared Copyright Package Details
- **Work Title:** *AI LearnPath — Adaptive Learning Path, Skill Gap & RAG Learning Assistant Software*
- **Nature of Work:** Computer Software (Full-Stack Web Application, ML Pipeline, and RAG Engine)
- **Language / Stack:** Python 3.11 (Flask, scikit-learn, ChromaDB), JavaScript/JSX (React 18, Vite), SQL (PostgreSQL)
- **Original Code Modules Covered:**
  1. `AI-LearnPath/backend/` — REST API, RBAC/Auth hardening, NEET scoring engine, adaptive & skill-gap services
  2. `AI-LearnPath/ml/` — Random Forest tiering, K-Means stability/drift pipeline, hybrid TF-IDF/embedding recommender, CTT item analysis, Thompson-sampling adaptive selector
  3. `AI-LearnPath/rag/` — Groundedness-checked RAG pipeline, KB coverage auditor, embedding-model index safety guard, xAI Grok circuit-breaker provider
  4. `AI-LearnPath/frontend/` — React SPA, NEET (UG) 2026 suite, Career Readiness range & confidence UI, Admin Console
- **Next Administrative Steps for Author:**
  1. Export first 10 and last 10 pages of source code PDF (per Copyright Office rules) from `AI-LearnPath/`.
  2. File Form XIV online at `copyright.gov.in` with Statement of Particulars and NOC (if applicable from institution).

---

## 3.2 Patent / Invention Disclosure & Novelty Claims

### Technical Problem Solved
Existing LMS platforms use static playlists, while generic LLM tutors hallucinate domain facts and lack structured mastery gating or real-time curriculum restructuring.

### Five Core Technical Novelties (from `AI-LearnPath/PROJECT_NOVELTY.md` & Hardened Architecture)

| Novelty | Technical Mechanism | Key Differentiator vs. Prior Art |
|---|---|---|
| **1. Dual-Stage Hybrid ML Profiling** | Combines supervised Random Forest tier prediction, unsupervised K-Means persona clustering (with `k=2..6` silhouette/elbow sweep, multi-seed ARI stability, and centroid-drift detection), and TF-IDF/embedding hybrid recommendation. | Separates synthetic baseline evaluation from real-cohort retraining (`N >= 200` guard) and prefers measured `LearningActivity` duration over self-reported study time. |
| **2. Groundedness-Verified Educational RAG** | Vector retrieval (ChromaDB with embedding-model metadata lock) + cosine similarity threshold + post-generation lexical groundedness check (no extra LLM call) + unanswered-query logging + circuit-breaker LLM fallback. | Flags low-groundedness responses (`"low confidence, verify"`) and logs KB coverage gaps without blocking non-LLM platform features. |
| **3. Configurable DAG + Thompson-Sampling Adaptive Engine** | Prerequisite-aware curriculum adaptation combining configurable score thresholds (`<50`, `50–75`, `>75`) with an optional Beta-Bernoulli Thompson-sampling arm selector and outcome logging (`adaptive_decision_logs`). | Enables transition from deterministic rules to online bandit optimization while auditing every adaptive decision and subsequent quiz outcome. |
| **4. Multi-Factor Skill Gap & CTT Item Analysis** | Extends `required - current` with optional importance weighting, exponential time decay, question-count confidence, prerequisite boost, and Classical Test Theory item difficulty (`p`) & discrimination (`D`). | Flags `low_confidence` skills when assessment item count is insufficient (`< 3` questions). |
| **5. Bounded Career Readiness & NTA Exam Engine** | Computes readiness as a confidence-labeled range (`readiness_range`) with transparent inputs alongside `+4 / -1 / 0` NTA marking and mastery gating. | Prevents false certainty from single-point progress bars. |

### Draft Patent Claims Outline (System & Method)
1. **Independent Claim 1 (System):** A computer-implemented adaptive learning system comprising: a diagnostic assessment module; a dual-stage machine learning engine (Random Forest classifier + K-Means clustering with centroid-drift monitoring); a prerequisite-aware adaptive engine logging decisions and subsequent outcomes; and a retrieval-augmented generation (RAG) assistant configured with an embedding-model-locked vector store and a post-generation groundedness verifier.
2. **Dependent Claim 2:** The system of claim 1, wherein the adaptive engine selectively switches between threshold-based rules and a Beta-Bernoulli Thompson-sampling policy using logged assessment outcomes.
3. **Dependent Claim 3:** The system of claim 1, wherein the skill-gap analyzer computes a confidence-weighted gap incorporating time decay, item-analysis difficulty/discrimination, and prerequisite dependencies, flagging skills below a minimum question threshold as low confidence.
4. **Dependent Claim 4:** The system of claim 1, wherein the RAG assistant executes a post-generation token-overlap groundedness check against retrieved passages without invoking an auxiliary LLM call, attaches a verification notice when below threshold, and logs unanswered queries for knowledge-base coverage auditing.

### Prior-Art Search Checklist (Before Formal Filing)
- [ ] Search Google Patents / IP India (`ipindiaservices.gov.in`) for: *"adaptive learning path" + "retrieval augmented generation" + "skill gap"*
- [ ] Search IEEE Xplore / ACM DL for recent RAG-based ITS (Intelligent Tutoring Systems) papers (2023–2026)
- [ ] Prepare formal patent drawings (System Architecture, RAG Groundedness Flow, DAG Adaptive Loop) and consult institutional IPR cell.
