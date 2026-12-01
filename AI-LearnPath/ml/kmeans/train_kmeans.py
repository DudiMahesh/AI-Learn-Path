"""
Trains K-Means clustering model on SYNTHETIC data.
Evaluates k=2..6 (silhouette + inertia elbow), checks seed stability (ARI),
versions the label mapping, and warns if centroids shift beyond tolerance.
"""
import json
import logging
import os
import joblib
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import StandardScaler

logger = logging.getLogger(__name__)
LABEL_MAP_VERSION = "1.1.0"
CENTROID_SHIFT_TOLERANCE = 0.5


def evaluate_k_range(X_scaled: np.ndarray, k_min: int = 2, k_max: int = 6) -> list[dict]:
    results = []
    for k in range(k_min, k_max + 1):
        km = KMeans(n_clusters=k, random_state=42, n_init=10)
        labels = km.fit_predict(X_scaled)
        sil = float(silhouette_score(X_scaled, labels))
        results.append({"k": k, "silhouette": round(sil, 4), "inertia": round(float(km.inertia_), 2)})
    return results


def compute_seed_stability(X_scaled: np.ndarray, k: int = 3, seeds=(42, 7, 99, 123)) -> float:
    base_labels = KMeans(n_clusters=k, random_state=seeds[0], n_init=10).fit_predict(X_scaled)
    aris = []
    for s in seeds[1:]:
        lbls = KMeans(n_clusters=k, random_state=s, n_init=10).fit_predict(X_scaled)
        aris.append(adjusted_rand_score(base_labels, lbls))
    return round(float(np.mean(aris)), 4)


def main():
    print("Training KMeans on synthetic data...")
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_path = os.path.join(base_dir, 'data', 'synthetic_students.csv')

    if not os.path.exists(data_path):
        print("Data not found.")
        return

    df = pd.read_csv(data_path)
    subjects = [
        'python', 'sql', 'statistics', 'ml', 'data_viz',
        'networking', 'linux', 'security', 'cloud',
        'javascript', 'html_css', 'backend'
    ]
    feature_cols = [f'{sub}_score' for sub in subjects] + ['daily_study_hours', 'previous_courses_completed']
    X = df[feature_cols]

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    k_eval = evaluate_k_range(X_scaled, 2, 6)
    print("K evaluation (k=2..6):", k_eval)

    # Keep 3 labels by default for product consistency
    k_default = 3
    kmeans = KMeans(n_clusters=k_default, random_state=42, n_init=10)
    clusters = kmeans.fit_predict(X_scaled)
    sil = float(silhouette_score(X_scaled, clusters))
    ari = compute_seed_stability(X_scaled, k=k_default)
    print(f"k={k_default} | Silhouette: {sil:.4f} | Seed Stability (ARI): {ari:.4f}")

    models_dir = os.path.join(base_dir, 'models')
    os.makedirs(models_dir, exist_ok=True)
    prev_model_path = os.path.join(models_dir, 'kmeans_model.joblib')
    if os.path.exists(prev_model_path):
        try:
            prev_km = joblib.load(prev_model_path)
            if prev_km.cluster_centers_.shape == kmeans.cluster_centers_.shape:
                old_sorted = np.sort(prev_km.cluster_centers_, axis=0)
                new_sorted = np.sort(kmeans.cluster_centers_, axis=0)
                shift = float(np.linalg.norm(new_sorted - old_sorted))
                if shift > CENTROID_SHIFT_TOLERANCE:
                    logger.warning(f"K-Means centroid shift detected ({shift:.3f} > {CENTROID_SHIFT_TOLERANCE}). Revalidate cluster labels.")
                    print(f"WARNING: K-Means centroid shift {shift:.3f} > {CENTROID_SHIFT_TOLERANCE}")
        except Exception:
            pass

    centroids = scaler.inverse_transform(kmeans.cluster_centers_)
    subject_indices = [feature_cols.index(f'{sub}_score') for sub in subjects]
    avg_scores = [np.mean(centroid[subject_indices]) for centroid in centroids]
    sorted_idx = np.argsort(avg_scores)

    label_map = {
        "version": LABEL_MAP_VERSION,
        str(int(sorted_idx[0])): {"label": "Foundation Learner", "description": "Focuses on core fundamentals."},
        str(int(sorted_idx[1])): {"label": "Skill Builder", "description": "Strengthens applied problem solving."},
        str(int(sorted_idx[2])): {"label": "Advanced Learner", "description": "Ready for advanced topics and mocks."},
    }

    joblib.dump(kmeans, prev_model_path)
    joblib.dump(scaler, os.path.join(models_dir, 'kmeans_scaler.joblib'))
    with open(os.path.join(models_dir, 'cluster_labels.json'), 'w') as f:
        json.dump(label_map, f, indent=2)

    print("KMeans model saved with versioned label map.")


if __name__ == '__main__':
    main()
