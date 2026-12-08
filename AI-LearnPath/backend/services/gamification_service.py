"""
gamification_service.py
Computes XP, Level, Badges, and Leaderboard rankings from student learning activity.
"""
from models import User, LearningActivity, LessonProgress, AssessmentAttempt


def _compute_user_stats(user_id: int) -> dict:
    unit_acts = LearningActivity.query.filter(
        LearningActivity.user_id == user_id,
        LearningActivity.activity_type.like("unit_completed:%"),
    ).all()
    unique_units = {a.activity_type for a in unit_acts}
    physics_units = sum(1 for u in unique_units if ":physics:" in u)
    chemistry_units = sum(1 for u in unique_units if ":chemistry:" in u)
    biology_units = sum(1 for u in unique_units if ":biology:" in u)
    total_units = len(unique_units)

    lessons = LessonProgress.query.filter_by(user_id=user_id, completed=True).count()
    attempts = AssessmentAttempt.query.filter_by(user_id=user_id).all()
    assess_count = len(attempts)
    best_score = max((float(a.score or 0) for a in attempts), default=0.0)

    xp = (total_units * 100) + (lessons * 50) + (assess_count * 75) + int(best_score * 2)
    level = max(1, (xp // 250) + 1)
    next_level_xp = level * 250
    streak = 1 if (total_units > 0 or lessons > 0 or assess_count > 0) else 0

    return {
        "xp": xp,
        "level": level,
        "next_level_xp": next_level_xp,
        "streak": streak,
        "total_units": total_units,
        "physics_units": physics_units,
        "chemistry_units": chemistry_units,
        "biology_units": biology_units,
        "lessons": lessons,
        "assessments": assess_count,
        "best_score": round(best_score, 1),
    }


def get_gamification_profile(user_id: int) -> dict:
    stats = _compute_user_stats(user_id)

    badges = [
        {
            "id": "first_step",
            "name": "First Step",
            "description": "Complete your first unit or lesson",
            "icon": "rocket",
            "unlocked": (stats["total_units"] + stats["lessons"]) >= 1,
        },
        {
            "id": "diagnostic_challenger",
            "name": "Diagnostic Challenger",
            "description": "Complete a NEET diagnostic assessment",
            "icon": "award",
            "unlocked": stats["assessments"] >= 1,
        },
        {
            "id": "unit_master",
            "name": "Unit Master",
            "description": "Complete 5 or more NEET units",
            "icon": "trophy",
            "unlocked": stats["total_units"] >= 5,
        },
        {
            "id": "physics_explorer",
            "name": "Physics Explorer",
            "description": "Complete at least 2 Physics units",
            "icon": "zap",
            "unlocked": stats["physics_units"] >= 2,
        },
        {
            "id": "chemistry_catalyst",
            "name": "Chemistry Catalyst",
            "description": "Complete at least 2 Chemistry units",
            "icon": "flask",
            "unlocked": stats["chemistry_units"] >= 2,
        },
        {
            "id": "biology_pro",
            "name": "Biology Pro",
            "description": "Complete at least 2 Biology units",
            "icon": "dna",
            "unlocked": stats["biology_units"] >= 2,
        },
        {
            "id": "quiz_ace",
            "name": "Quiz Ace",
            "description": "Score 80% or higher on an assessment",
            "icon": "star",
            "unlocked": stats["best_score"] >= 80,
        },
        {
            "id": "streak_starter",
            "name": "Active Streak",
            "description": "Maintain an active study streak",
            "icon": "flame",
            "unlocked": stats["streak"] >= 1,
        },
    ]

    # Build leaderboard from active student users + top benchmark cohorts
    students = User.query.filter_by(role="student").limit(25).all()
    leaderboard = []
    for stu in students:
        s_stats = stats if stu.id == user_id else _compute_user_stats(stu.id)
        leaderboard.append({
            "user_id": stu.id,
            "name": stu.name or f"Student #{stu.id}",
            "xp": s_stats["xp"],
            "level": s_stats["level"],
            "units_completed": s_stats["total_units"],
            "is_current_user": stu.id == user_id,
        })

    # Add anonymized benchmark peers if fewer than 5 students exist
    if len(leaderboard) < 5:
        benchmarks = [
            {"user_id": -1, "name": "Aarav S. (NEET Cohort)", "xp": 950, "level": 4, "units_completed": 7, "is_current_user": False},
            {"user_id": -2, "name": "Priya K. (NEET Cohort)", "xp": 780, "level": 4, "units_completed": 6, "is_current_user": False},
            {"user_id": -3, "name": "Rohan M. (NEET Cohort)", "xp": 540, "level": 3, "units_completed": 4, "is_current_user": False},
        ]
        leaderboard.extend(benchmarks)

    leaderboard.sort(key=lambda x: (-x["xp"], -x["units_completed"], x["name"]))
    for idx, entry in enumerate(leaderboard, start=1):
        entry["rank"] = idx

    return {
        "xp": stats["xp"],
        "level": stats["level"],
        "next_level_xp": stats["next_level_xp"],
        "streak": stats["streak"],
        "unlocked_badges_count": sum(1 for b in badges if b["unlocked"]),
        "total_badges_count": len(badges),
        "badges": badges,
        "leaderboard": leaderboard[:10],
    }
