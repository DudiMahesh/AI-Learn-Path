"""
Item Analysis for Assessment Questions (Classical Test Theory).
Computes item difficulty (p-value) and discrimination index (D = p_top - p_bottom),
plus a low_confidence flag when a skill has too few questions.
"""
from collections import defaultdict


def analyze_items(attempts: list[dict], min_questions_per_skill: int = 3) -> dict:
    """
    attempts: list of {"total_score": float, "answers": [{"question_id": str, "skill": str, "is_correct": bool}]}
    """
    if not attempts:
        return {"items": [], "skill_confidence": {}}

    sorted_attempts = sorted(attempts, key=lambda a: float(a.get("total_score", 0.0)), reverse=True)
    n = len(sorted_attempts)
    group_size = max(1, int(round(n * 0.27)))
    top_group = sorted_attempts[:group_size]
    bottom_group = sorted_attempts[-group_size:]

    q_stats = defaultdict(lambda: {"total": 0, "correct": 0, "top_total": 0, "top_correct": 0, "bot_total": 0, "bot_correct": 0, "skill": "General"})
    skill_questions = defaultdict(set)

    top_ids = {id(a) for a in top_group}
    bot_ids = {id(a) for a in bottom_group}

    for att in sorted_attempts:
        is_top = id(att) in top_ids
        is_bot = id(att) in bot_ids
        for ans in att.get("answers", []):
            qid = str(ans.get("question_id"))
            skill = str(ans.get("skill", "General"))
            correct = 1 if ans.get("is_correct") else 0
            skill_questions[skill].add(qid)

            st = q_stats[qid]
            st["skill"] = skill
            st["total"] += 1
            st["correct"] += correct
            if is_top:
                st["top_total"] += 1
                st["top_correct"] += correct
            if is_bot:
                st["bot_total"] += 1
                st["bot_correct"] += correct

    items = []
    for qid, st in q_stats.items():
        p = st["correct"] / st["total"] if st["total"] else 0.0
        p_top = st["top_correct"] / st["top_total"] if st["top_total"] else p
        p_bot = st["bot_correct"] / st["bot_total"] if st["bot_total"] else p
        discrimination = p_top - p_bot
        items.append({
            "question_id": qid,
            "skill": st["skill"],
            "difficulty_p": round(p, 3),
            "discrimination_d": round(discrimination, 3),
            "responses": st["total"],
        })

    skill_confidence = {
        skill: {
            "question_count": len(qids),
            "low_confidence": len(qids) < min_questions_per_skill,
        }
        for skill, qids in skill_questions.items()
    }

    return {"items": items, "skill_confidence": skill_confidence}
