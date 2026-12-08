from flask import Blueprint
from utils.auth import require_auth, get_current_user
from utils.response import success_response
from models import db, LearningPath, LearningPathItem, UserSkill, LearningActivity, ClusterAssignment, Recommendation, SkillGapRecord, Notification, Career, AssessmentAttempt

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('', methods=['GET'])
@require_auth
def get_dashboard():
    user = get_current_user()
    career = Career.query.get(user.career_id) if user.career_id else None
    c_name = career.name if career else "NEET (UG) 2026 Aspirant"
    if 'data scientist' in c_name.lower():
        c_name = "NEET (UG) 2026 Aspirant"
    
    # Path stats
    path = LearningPath.query.filter_by(user_id=user.id, is_active=True).first()
    completed_topics = 0
    total_topics = 0
    overall_progress = 0.0
    if path:
        items = LearningPathItem.query.filter_by(path_id=path.id).all()
        total_topics = len(items)
        completed_topics = sum(1 for i in items if i.status == 'completed')
        overall_progress = (completed_topics / total_topics * 100) if total_topics > 0 else 0
        
    # Assessments & Skill score
    attempts = AssessmentAttempt.query.filter_by(user_id=user.id).all()
    user_skills = UserSkill.query.filter_by(user_id=user.id).all()
    if user_skills:
        skill_score = round(sum(us.proficiency_score for us in user_skills) / len(user_skills), 1)
    elif attempts:
        skill_score = round(sum(float(a.score or 0) for a in attempts) / len(attempts), 1)
    else:
        skill_score = None

    if overall_progress == 0.0 and attempts:
        overall_progress = round(sum(float(a.score or 0) for a in attempts) / len(attempts), 1)

    diagnostic_done = len(attempts) > 0 or bool(getattr(user, 'diagnostic_completed', False))
    career_readiness = min(100, int((overall_progress * 0.6) + min(len(attempts) * 20, 40)))
    
    # Activities & measured study time
    all_activities = LearningActivity.query.filter_by(user_id=user.id).order_by(LearningActivity.created_at.desc()).all()
    recent_activity = [a.to_dict() for a in all_activities[:5]]
    total_minutes = sum(float(a.duration_minutes or 0) for a in all_activities)
    if total_minutes > 0:
        active_days = max(1, len({a.created_at.date() for a in all_activities if a.created_at}))
        daily_study_time_avg = round((total_minutes / 60.0) / active_days, 2)
        study_time_source = "measured"
    else:
        daily_study_time_avg = 0.0
        study_time_source = "self_reported"
    
    # Profile
    cluster = ClusterAssignment.query.filter_by(user_id=user.id).order_by(ClusterAssignment.created_at.desc()).first()
    
    # Gaps & Recs
    gaps = [g.to_dict() for g in SkillGapRecord.query.filter_by(user_id=user.id).order_by(SkillGapRecord.gap_score.desc()).limit(3).all()]
    recs = [r.to_dict() for r in Recommendation.query.filter_by(user_id=user.id).order_by(Recommendation.created_at.desc()).limit(3).all()]
    
    unread = Notification.query.filter_by(user_id=user.id, is_read=False).count()
    
    return success_response({
        "greeting_info": {"name": user.name},
        "career_name": c_name,
        "career": c_name,
        "overall_progress": overall_progress,
        "completed_topics": completed_topics,
        "total_topics": total_topics,
        "skill_score": skill_score,
        "daily_study_time_avg": daily_study_time_avg,
        "study_hours_this_week": round(total_minutes / 60.0, 1),
        "career_readiness": career_readiness,
        "study_time_source": study_time_source,
        "current_streak": len({a.created_at.date() for a in all_activities if a.created_at}) if all_activities else 0,
        "learning_profile": cluster.to_dict() if cluster else None,
        "recent_activity": recent_activity,
        "top_recommendations": recs,
        "skill_gaps": gaps,
        "diagnostic_completed": diagnostic_done,
        "onboarding_completed": getattr(user, 'onboarding_completed', False),
        "notifications": unread
    })
