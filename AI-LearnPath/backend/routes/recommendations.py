from flask import Blueprint
from utils.auth import require_auth, get_current_user
from utils.response import success_response
from models.analytics import SkillGapRecord
from models.skill import Skill
from models.career import Career
from services.ml_service import get_recommendations as ml_get_recommendations

recommendations_bp = Blueprint('recommendations', __name__)


def _build_user_recommendations(user):
    if not user:
        return []
    records = SkillGapRecord.query.filter_by(user_id=user.id).order_by(SkillGapRecord.gap_score.desc()).limit(5).all()
    if not records:
        return []
    skill_gaps = []
    for r in records:
        sk = Skill.query.get(r.skill_id)
        if sk and r.gap_score > 0:
            skill_gaps.append({'skill': sk.name, 'gap': r.gap_score, 'importance': 1.0})
    career = Career.query.get(user.career_id) if user.career_id else None
    career_name = career.name if career else "NEET (UG) 2026 Aspirant"
    return ml_get_recommendations(skill_gaps, career_name, top_k=10)


@recommendations_bp.route('/recommendations', methods=['GET'])
@require_auth
def get_recommendations():
    user = get_current_user()
    return success_response(_build_user_recommendations(user))


@recommendations_bp.route('/ai-recommendations', methods=['GET'])
@require_auth
def get_ai_recommendations():
    user = get_current_user()
    return success_response(_build_user_recommendations(user))
