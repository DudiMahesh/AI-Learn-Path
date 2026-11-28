"""
SYNTHETIC DATA GENERATOR
Generates correlated synthetic student assessment data with realistic noise,
class overlap, and label noise for training baseline ML models.
DO NOT treat as real student data.
"""
import os
import numpy as np
import pandas as pd


def generate_data(num_students: int = 1200, label_noise_rate: float = 0.05, seed: int = 42):
    rng = np.random.default_rng(seed)
    categories = ['beginner', 'intermediate', 'advanced']
    probs = [0.4, 0.4, 0.2]

    subjects = [
        'python', 'sql', 'statistics', 'ml', 'data_viz',
        'networking', 'linux', 'security', 'cloud',
        'javascript', 'html_css', 'backend'
    ]
    # Correlated domain groups (data, infra, web)
    group_weights = {
        'python': 0, 'sql': 0, 'statistics': 0, 'ml': 0, 'data_viz': 0,
        'networking': 1, 'linux': 1, 'security': 1, 'cloud': 1,
        'javascript': 2, 'html_css': 2, 'backend': 2,
    }

    data = []
    for _ in range(num_students):
        true_cat = rng.choice(categories, p=probs)

        if true_cat == 'beginner':
            latent = rng.normal(42, 13)  # wider std creates realistic overlap with intermediate
            hours = rng.normal(1.6 + 0.015 * latent, 0.7)
            completed = int(np.clip(rng.poisson(1.2), 0, 5))
            attempts = int(rng.integers(1, 5))
        elif true_cat == 'intermediate':
            latent = rng.normal(64, 12)
            hours = rng.normal(2.2 + 0.018 * latent, 0.9)
            completed = int(np.clip(rng.poisson(3.5), 1, 8))
            attempts = int(rng.integers(1, 4))
        else:
            latent = rng.normal(82, 10)
            hours = rng.normal(3.0 + 0.02 * latent, 1.1)
            completed = int(np.clip(rng.poisson(7.0), 3, 14))
            attempts = int(rng.integers(1, 3))

        latent = float(np.clip(latent, 0, 100))
        hours = float(np.clip(hours, 0.2, 8.0))

        # Correlated domain latent factors (3 domains)
        domain_offsets = rng.normal(0, 6.0, size=3)

        # Inject controlled label noise
        observed_cat = true_cat
        if rng.random() < label_noise_rate:
            observed_cat = str(rng.choice([c for c in categories if c != true_cat]))

        row = {
            'daily_study_hours': round(hours, 3),
            'previous_courses_completed': completed,
            'assessment_attempts': attempts,
            'skill_category': observed_cat,
        }

        for sub in subjects:
            g_idx = group_weights[sub]
            # Score depends on latent ability + domain correlation + study hours + noise
            score = latent + domain_offsets[g_idx] + 1.5 * (hours - 2.5) + rng.normal(0, 10.0)
            row[f'{sub}_score'] = round(float(np.clip(score, 0, 100)), 2)

        data.append(row)

    df = pd.DataFrame(data)
    out_dir = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, 'synthetic_students.csv')
    df.to_csv(out_path, index=False)
    print(f"Generated {len(df)} correlated synthetic records (label_noise={label_noise_rate}) at {out_path}")
    return df


if __name__ == '__main__':
    generate_data()
