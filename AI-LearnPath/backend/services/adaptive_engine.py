from models import db, AssessmentAttempt
from models.analytics import AdaptiveDecisionLog
from ml.adaptive_engine import AdaptiveLearningEngine


def adapt_learning_path(user_id, assessment_attempt_id):
    attempt = AssessmentAttempt.query.get(assessment_attempt_id)
    if not attempt:
        return {}

    score = float(attempt.score or 0.0)
    engine = AdaptiveLearningEngine()
    decision = engine.determine_action(score)

    # Update previous open decision outcome if any
    prev = (
        AdaptiveDecisionLog.query
        .filter_by(user_id=user_id, outcome_score=None)
        .order_by(AdaptiveDecisionLog.created_at.desc())
        .first()
    )
    if prev:
        prev.outcome_score = score
        prev.outcome_improved = score > prev.score

    log = AdaptiveDecisionLog(
        user_id=user_id,
        assessment_attempt_id=assessment_attempt_id,
        score=score,
        strategy=decision.get('strategy', 'threshold'),
        action=decision.get('action', 'continue'),
    )
    db.session.add(log)
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()

    return {
        "action": decision.get('action'),
        "strategy": decision.get('strategy'),
        "message": decision.get('message') or f"Adapted based on score: {score}",
        "add_prerequisites": decision.get('add_prerequisites', False),
        "unlock_next": decision.get('unlock_next', False),
    }
