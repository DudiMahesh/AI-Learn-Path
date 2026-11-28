"""
Retrains Random Forest on anonymized real student data ONLY if at least min_records (default 200) exist.
Never mixes real and synthetic evaluation metrics.
"""
import argparse
import json
import os
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, f1_score

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def retrain_from_real_data(csv_path: str, min_records: int = 200) -> dict:
    if not os.path.exists(csv_path):
        msg = f"Real dataset not found at {csv_path}. Skipping retrain."
        print(msg)
        return {"status": "skipped", "reason": msg, "records": 0}

    df = pd.read_csv(csv_path)
    if len(df) < min_records:
        msg = f"Only {len(df)} real records found (minimum required: {min_records}). Skipping retrain."
        print(msg)
        return {"status": "skipped", "reason": msg, "records": len(df)}

    feature_cols = [c for c in ['physics_score', 'chemistry_score', 'biology_score', 'measured_study_hours', 'score'] if c in df.columns]
    X = df[feature_cols].fillna(0.0)
    y = df['skill_level'].astype(str)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    clf = RandomForestClassifier(n_estimators=100, random_state=42)
    clf.fit(X_train, y_train)
    preds = clf.predict(X_test)

    acc = float(accuracy_score(y_test, preds))
    f1 = float(f1_score(y_test, preds, average='weighted', zero_division=0))

    models_dir = os.path.join(ROOT_DIR, 'ml', 'models')
    os.makedirs(models_dir, exist_ok=True)
    joblib.dump(clf, os.path.join(models_dir, 'random_forest_real.joblib'))

    report = {
        "status": "retrained",
        "data_source": "real_only",
        "records": len(df),
        "accuracy": round(acc, 4),
        "weighted_f1": round(f1, 4),
    }
    with open(os.path.join(ROOT_DIR, 'ml', 'evaluation', 'real_retrain_report.json'), 'w') as f:
        json.dump(report, f, indent=2)
    print(f"Retrained on {len(df)} real records: accuracy={acc:.4f}, f1={f1:.4f}")
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--csv', default=os.path.join(ROOT_DIR, 'ml', 'data', 'real_students.csv'))
    parser.add_argument('--min-records', type=int, default=200)
    args = parser.parse_args()
    retrain_from_real_data(args.csv, min_records=args.min_records)
