from flask import Blueprint, request
from utils.auth import require_auth, get_current_user
from utils.response import success_response, error_response
from services.progress_service import calculate_overall_progress, get_user_analytics
from models import db, LearningActivity

progress_bp = Blueprint('progress', __name__)

@progress_bp.route('/progress', methods=['GET'])
@require_auth
def progress():
    user = get_current_user()
    return success_response({"overall_progress": calculate_overall_progress(user.id)})

@progress_bp.route('/analytics', methods=['GET'])
@require_auth
def analytics():
    user = get_current_user()
    analytics_data = get_user_analytics(user.id)
    return success_response(analytics_data)

@progress_bp.route('/gamification', methods=['GET'])
@require_auth
def gamification():
    user = get_current_user()
    from services.gamification_service import get_gamification_profile
    return success_response(get_gamification_profile(user.id))

@progress_bp.route('/activity', methods=['GET'])
@require_auth
def activity():
    user = get_current_user()
    activities = [a.to_dict() for a in LearningActivity.query.filter_by(user_id=user.id).order_by(LearningActivity.created_at.desc()).limit(20).all()]
    return success_response(activities)

@progress_bp.route('/career-readiness', methods=['GET'])
@require_auth
def career_readiness():
    user = get_current_user()
    analytics_data = get_user_analytics(user.id)
    overall_prog = float(analytics_data.get('overall_progress', 0))
    assess_count = int(analytics_data.get('assessment_count', 0))
    study_hours = float(analytics_data.get('study_hours_total', 0))

    readiness = min(100, int((overall_prog * 0.6) + (min(assess_count * 20, 40))))
    margin = 15 if assess_count == 0 else (10 if assess_count < 3 else 6)
    low = max(0, readiness - margin)
    high = min(100, readiness + margin)
    confidence_label = "Low" if assess_count == 0 else ("Medium" if assess_count < 3 else "High")

    return success_response({
        "readiness_score": readiness,
        "readiness_range": [low, high],
        "confidence_label": confidence_label,
        "inputs_used": {
            "overall_progress_pct": overall_prog,
            "assessments_completed": assess_count,
            "completed_topics": analytics_data.get('completed_topics', 0),
            "measured_study_hours": study_hours,
        },
        "disclaimer": "Career/exam readiness is a heuristic estimate based on platform progress and assessments, not a guarantee of exam rank or placement.",
        "overall_progress": overall_prog,
        "assessments_completed": assess_count,
        "completed_topics": analytics_data.get('completed_topics', 0),
        "study_hours": study_hours,
    })

@progress_bp.route('/progress/unit-complete', methods=['POST'])
@require_auth
def complete_unit():
    user = get_current_user()
    data = request.get_json(silent=True) or {}
    subject = str(data.get('subject') or 'physics').strip().lower()
    unit_id = str(data.get('unit_id') or '').strip()
    if not unit_id:
        return error_response("unit_id is required", 400)

    completed = bool(data.get('completed', True))
    duration_minutes = max(5, int(data.get('duration_minutes') or 30))
    activity_type = f"unit_completed:{subject}:{unit_id}"

    existing = LearningActivity.query.filter_by(user_id=user.id, activity_type=activity_type).all()
    if completed:
        if not existing:
            db.session.add(LearningActivity(
                user_id=user.id,
                activity_type=activity_type,
                duration_minutes=duration_minutes
            ))
            db.session.commit()
    else:
        if existing:
            for row in existing:
                db.session.delete(row)
            db.session.commit()

    analytics_data = get_user_analytics(user.id)
    return success_response(analytics_data)
