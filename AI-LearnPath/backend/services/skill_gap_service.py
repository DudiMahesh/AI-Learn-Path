import os
from models import db
from models.skill import UserSkill, CareerSkill, Skill
from models.analytics import SkillGapRecord
from models.user import User


def calculate_skill_gaps(user_id: int, enhanced: bool = None) -> list:
    user = User.query.get(user_id)
    if not user or not user.career_id:
        return []

    if enhanced is None:
        enhanced = os.getenv('USE_ENHANCED_SKILL_GAP', 'False').strip().lower() in ('1', 'true', 'yes', 'on')

    career_skills = CareerSkill.query.filter_by(career_id=user.career_id).all()
    user_skill_rows = {us.skill_id: us for us in UserSkill.query.filter_by(user_id=user_id).all()}

    gaps = []
    importance_weights = {'critical': 1.5, 'high': 1.2, 'medium': 1.0, 'low': 0.7}

    for cs in career_skills:
        skill = Skill.query.get(cs.skill_id)
        if not skill:
            continue
        us_row = user_skill_rows.get(cs.skill_id)
        current = float(us_row.proficiency_score) if us_row else 0.0
        required = float(cs.target_score)
        gap = max(0.0, required - current)

        if enhanced:
            imp_label = getattr(cs, 'importance', None) or 'medium'
            weight = importance_weights.get(str(imp_label).lower(), 1.0)
            formula = "max(0, required - current) * importance_weight"
        else:
            weight = 1.0
            formula = "required - current"

        priority_score = round(gap * weight, 2)

        if gap > 0:
            if priority_score > 60: priority = 'critical'
            elif priority_score > 40: priority = 'high'
            elif priority_score > 20: priority = 'medium'
            else: priority = 'low'
        else:
            priority = 'none'

        gaps.append({
            'skill_id': cs.skill_id,
            'skill': skill.name,
            'required': required,
            'current': current,
            'gap': gap,
            'priority': priority,
            'priority_score': priority_score,
            'formula': formula,
        })

        record = SkillGapRecord(
            user_id=user_id,
            skill_id=cs.skill_id,
            gap_score=gap
        )
        db.session.add(record)

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()

    return sorted(gaps, key=lambda x: x['priority_score'], reverse=True)
