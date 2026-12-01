# Machine Learning Models & Data Assumptions

## 1. Synthetic Training Data (`ml/data/synthetic_data_generator.py`)
Because no large-scale real student cohort is bundled in this repository, the baseline Random Forest and K-Means models are trained on synthetic data.

### Generator Assumptions
- **Class Priors:** `beginner` (40%), `intermediate` (40%), `advanced` (20%).
- **Correlated Domain Factors:** Subjects are grouped into 3 correlated domains (Data, Infrastructure, Web) with shared domain latent offsets (`N(0, 6.0)`) and coupling to `daily_study_hours`.
- **Class Overlap & Noise:** Wider standard deviations (`10–13` points) create realistic boundary overlap between adjacent tiers, plus `5%` controlled label noise (`label_noise_rate=0.05`) to prevent artificially inflated 100% synthetic accuracy.
- **Limitation:** Synthetic data cannot replace real student longitudinal outcomes. Never mix synthetic and real evaluation metrics.

## 2. Real Student Data Pipeline
- `ml/export_real_data.py`: Exports anonymized records from `model_predictions`, `assessment_attempts`, and `learning_activities` with all personal identifiers (`name`, `email`, `user_id`) stripped.
- `ml/retrain_from_real_data.py`: Retrains Random Forest **only** when at least `N=200` real records are present (`--min-records`), saving a separate `random_forest_real.joblib` and `real_retrain_report.json`.

## 3. K-Means Learner Profiling (`ml/kmeans/train_kmeans.py`)
- Evaluates `k=2..6` using Silhouette Score and Inertia (Elbow method).
- Retains `k=3` (`Foundation Learner`, `Skill Builder`, `Advanced Learner`) by default for UI consistency.
- Reports multi-seed stability via **Adjusted Rand Index (ARI)**.
- Stores a versioned label mapping (`cluster_labels.json`, `version: "1.1.0"`) and logs a warning if retrained centroids shift beyond `CENTROID_SHIFT_TOLERANCE = 0.5`.

## 4. Adaptive Engine, Skill Gap & Item Analysis
- **Adaptive Engine (`ml/adaptive_config.py`, `ml/adaptive_engine.py`):** Thresholds `<50` (`reinforce`), `50–75` (`continue`), `>75` (`advance`) are centralized; optional Thompson-sampling selector (`USE_THOMPSON_SAMPLING`, default `False`); decisions and subsequent outcomes are logged in `adaptive_decision_logs`.
- **Skill Gap (`ml/skill_gap/gap_analyzer.py`):** Default `required - current`; optional enhanced mode (`USE_ENHANCED_SKILL_GAP`, default `False`) adds importance weighting, exponential time decay, question-count confidence, and prerequisite awareness, returning the `formula` used.
- **Item Analysis (`ml/item_analysis.py`):** Computes Classical Test Theory item difficulty (`p`) and discrimination (`D = p_top - p_bottom`), flagging skills with `< 3` questions as `low_confidence`.
