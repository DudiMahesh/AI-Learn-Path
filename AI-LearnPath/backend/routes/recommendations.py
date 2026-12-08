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
    recs = []
    if records:
        skill_gaps = []
        for r in records:
            sk = Skill.query.get(r.skill_id)
            if sk and r.gap_score > 0:
                skill_gaps.append({'skill': sk.name, 'gap': r.gap_score, 'importance': 1.0})
        career = Career.query.get(user.career_id) if user.career_id else None
        career_name = career.name if career else "NEET (UG) 2026 Aspirant"
        recs = ml_get_recommendations(skill_gaps, career_name, top_k=6)

    # Append Collaborative Filtering & Knowledge Graph recommendations
    seen_titles = {str(r.get('title', '')).lower() for r in recs}
    try:
        from services.collaborative_filtering_service import get_collaborative_recommendations
        for cf_rec in get_collaborative_recommendations(user.id, top_k=4):
            if cf_rec['title'].lower() not in seen_titles:
                recs.append(cf_rec)
                seen_titles.add(cf_rec['title'].lower())
    except Exception:
        pass

    try:
        from services.knowledge_graph_service import analyze_knowledge_graph
        kg = analyze_knowledge_graph(user.id)
        for kg_rec in kg.get('recommended_next', [])[:3]:
            if kg_rec['title'].lower() not in seen_titles:
                recs.append({
                    'id': kg_rec['id'],
                    'title': kg_rec['title'],
                    'category': kg_rec['subject'],
                    'difficulty': 'beginner' if kg_rec['unit'] <= 3 else 'intermediate',
                    'relevance_score': 0.9,
                    'source': 'knowledge_graph',
                    'reason': kg_rec['reason'],
                })
                seen_titles.add(kg_rec['title'].lower())
    except Exception:
        pass

    return recs


@recommendations_bp.route('/recommendations/collaborative', methods=['GET'])
@require_auth
def get_collaborative_only():
    user = get_current_user()
    from services.collaborative_filtering_service import get_collaborative_recommendations
    return success_response(get_collaborative_recommendations(user.id, top_k=6))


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
