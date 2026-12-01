"""
Exports anonymized real student learning & assessment data to CSV.
Strips all personal identifiers (no name, email, or user_id).
Usage: python ml/export_real_data.py --out ml/data/real_students.csv
"""
import argparse
import os
import sys
import pandas as pd

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKEND_DIR = os.path.join(ROOT_DIR, 'backend')
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)


def export_anonymized_data(output_path: str) -> pd.DataFrame:
    from app import create_app
    from models import db, ModelPrediction, AssessmentAttempt, LearningActivity

    app = create_app()
    rows = []
    with app.app_context():
        attempts = AssessmentAttempt.query.all()
        by_user_hours = {}
        for act in LearningActivity.query.all():
            by_user_hours[act.user_id] = by_user_hours.get(act.user_id, 0.0) + float(act.duration_minutes or 0) / 60.0

        preds_by_user = {}
        for pred in ModelPrediction.query.order_by(ModelPrediction.created_at.desc()).all():
            if pred.user_id not in preds_by_user:
                preds_by_user[pred.user_id] = pred.prediction_data or {}

        for att in attempts:
            pdata = preds_by_user.get(att.user_id, {})
            inp = pdata.get('input', {}) if isinstance(pdata, dict) else {}
            rows.append({
                'score': float(att.score or 0.0),
                'measured_study_hours': round(by_user_hours.get(att.user_id, 0.0), 3),
                'physics_score': float(inp.get('physics_score', att.score or 0.0)),
                'chemistry_score': float(inp.get('chemistry_score', att.score or 0.0)),
                'biology_score': float(inp.get('biology_score', att.score or 0.0)),
                'skill_level': pdata.get('level', 'Intermediate'),
            })

    df = pd.DataFrame(rows)
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"Exported {len(df)} anonymized records to {output_path}")
    return df


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', default=os.path.join(ROOT_DIR, 'ml', 'data', 'real_students.csv'))
    args = parser.parse_args()
    export_anonymized_data(args.out)
