from flask import Blueprint, request
from models import (
    db, User, UserSettings, UserSkill, LearningPath, LearningPathItem,
    LearningActivity, ModelPrediction, ClusterAssignment, SkillGapRecord,
    Recommendation, Notification, AssessmentAttempt, AssessmentAnswer,
    RAGConversation, RAGMessage,
)
from utils.auth import require_auth, get_current_user
from utils.response import success_response, error_response
from utils.validators import validate_json_schema

profile_bp = Blueprint('profile', __name__)


@profile_bp.route('', methods=['GET'])
@require_auth
def get_profile():
    user = get_current_user()
    settings = UserSettings.query.filter_by(user_id=user.id).first()
    data = user.to_dict()
    data['settings'] = settings.settings if settings else {}
    return success_response(data)


@profile_bp.route('', methods=['PUT'])
@require_auth
def update_profile():
    from models.career import Career
    user = get_current_user()
    data = request.get_json(silent=True) or {}
    ok, msg = validate_json_schema(
        data,
        field_types={'name': str, 'career': str},
        max_lengths={'name': 150, 'career': 150},
    )
    if not ok:
        return error_response(msg, 400)

    if 'name' in data and data['name'] is not None:
        user.name = data['name'].strip()
    if 'career_id' in data:
        user.career_id = data['career_id']
    if 'career' in data and data['career']:
        career = Career.query.filter_by(name=data['career']).first()
        if career:
            user.career_id = career.id
    db.session.commit()
    return success_response(user.to_dict())


@profile_bp.route('/settings', methods=['PUT'])
@require_auth
def update_settings():
    user = get_current_user()
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return error_response("Settings payload must be a JSON object", 400)

    settings = UserSettings.query.filter_by(user_id=user.id).first()
    if not settings:
        settings = UserSettings(user_id=user.id, settings=data)
        db.session.add(settings)
    else:
        settings.settings = data
    db.session.commit()
    return success_response(settings.to_dict())


@profile_bp.route('/me', methods=['DELETE'])
@require_auth
def delete_my_data():
    """GDPR/privacy self-deletion endpoint: removes user's personal records and account."""
    user = get_current_user()
    if not user:
        return error_response("User not found", 404)

    uid = user.id
    # Delete dependent records cleanly
    convs = RAGConversation.query.filter_by(user_id=uid).all()
    for c in convs:
        RAGMessage.query.filter_by(conversation_id=c.id).delete()
    RAGConversation.query.filter_by(user_id=uid).delete()

    attempts = AssessmentAttempt.query.filter_by(user_id=uid).all()
    for a in attempts:
        AssessmentAnswer.query.filter_by(attempt_id=a.id).delete()
    AssessmentAttempt.query.filter_by(user_id=uid).delete()

    paths = LearningPath.query.filter_by(user_id=uid).all()
    for p in paths:
        LearningPathItem.query.filter_by(path_id=p.id).delete()
    LearningPath.query.filter_by(user_id=uid).delete()

    UserSkill.query.filter_by(user_id=uid).delete()
    LearningActivity.query.filter_by(user_id=uid).delete()
    ModelPrediction.query.filter_by(user_id=uid).delete()
    ClusterAssignment.query.filter_by(user_id=uid).delete()
    SkillGapRecord.query.filter_by(user_id=uid).delete()
    Recommendation.query.filter_by(user_id=uid).delete()
    Notification.query.filter_by(user_id=uid).delete()
    UserSettings.query.filter_by(user_id=uid).delete()

    db.session.delete(user)
    db.session.commit()
    return success_response({"deleted": True}, message="Your account and associated data have been deleted.")
