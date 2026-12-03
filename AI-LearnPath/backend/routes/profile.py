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
    settings_dict = settings.settings if (settings and isinstance(settings.settings, dict)) else {}
    data['settings'] = settings_dict
    if 'preferred_language' in settings_dict:
        data['preferred_language'] = settings_dict['preferred_language']
    return success_response(data)


@profile_bp.route('', methods=['PUT'])
@require_auth
def update_profile():
    from models.career import Career
    user = get_current_user()
    data = request.get_json(silent=True) or {}
    ok, msg = validate_json_schema(
        data,
        field_types={'name': str, 'career': str, 'preferred_language': str},
        max_lengths={'name': 150, 'career': 150, 'preferred_language': 50},
    )
    if not ok:
        return error_response(msg, 400)

    if 'name' in data and data['name'] is not None:
        cleaned_name = data['name'].strip()
        if not cleaned_name:
            return error_response("Name cannot be empty", 400)
        user.name = cleaned_name
    if 'career_id' in data:
        user.career_id = data['career_id']
    if 'career' in data and data['career']:
        career = Career.query.filter_by(name=data['career']).first()
        if career:
            user.career_id = career.id

    preferred_language = data.get('preferred_language')
    if preferred_language:
        settings = UserSettings.query.filter_by(user_id=user.id).first()
        if not settings:
            settings = UserSettings(user_id=user.id, settings={'preferred_language': preferred_language})
            db.session.add(settings)
        else:
            merged = dict(settings.settings) if isinstance(settings.settings, dict) else {}
            merged['preferred_language'] = preferred_language
            settings.settings = merged

    db.session.commit()
    result = user.to_dict()
    settings = UserSettings.query.filter_by(user_id=user.id).first()
    settings_dict = settings.settings if (settings and isinstance(settings.settings, dict)) else {}
    result['settings'] = settings_dict
    if 'preferred_language' in settings_dict:
        result['preferred_language'] = settings_dict['preferred_language']
    return success_response(result)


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


def delete_user_and_records(user):
    """Remove a user's dependent records and the user row cleanly."""
    uid = user.id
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


@profile_bp.route('/me', methods=['DELETE'])
@require_auth
def delete_my_data():
    """GDPR/privacy self-deletion endpoint: removes user's personal records and account."""
    user = get_current_user()
    if not user:
        return error_response("User not found", 404)

    delete_user_and_records(user)
    return success_response({"deleted": True}, message="Your account and associated data have been deleted.")
