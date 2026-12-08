"""
collaborative_filtering_service.py
User-based Collaborative Filtering for NEET (UG) course/unit recommendations.
Finds similar students by skill proficiency & completed-unit vectors and surfaces
high-yield units mastered by top-performing peers.
"""
import math
from models import User, UserSkill, LearningActivity, AssessmentAttempt
from services.knowledge_graph_service import NEET_KNOWLEDGE_GRAPH, _get_completed_node_ids

# Cold-start anonymized peer archetypes when fewer than 3 real peers have activity
SYNTHETIC_PEERS = [
    {
        "peer_label": "NEET Topper Cohort (Physics Focus)",
        "completed": {"phy_1", "phy_2", "phy_3", "phy_4", "phy_5", "phy_11", "phy_12", "chem_1", "chem_2", "bio_3"},
        "avg_score": 88.0,
    },
    {
        "peer_label": "Medical Ranker Cohort (Biology & Organic)",
        "completed": {"bio_1", "bio_3", "bio_5", "bio_7", "bio_9", "chem_14", "chem_15", "chem_17", "chem_19"},
        "avg_score": 85.0,
    },
    {
        "peer_label": "Balanced 650+ Aspirant Cohort",
        "completed": {"phy_1", "phy_2", "phy_18", "phy_19", "chem_1", "chem_3", "chem_6", "bio_3", "bio_5", "bio_7"},
        "avg_score": 82.0,
    },
]


def _cosine_similarity(vec_a: dict, vec_b: dict) -> float:
    keys = set(vec_a.keys()) | set(vec_b.keys())
    if not keys:
        return 0.0
    dot = sum(vec_a.get(k, 0.0) * vec_b.get(k, 0.0) for k in keys)
    norm_a = math.sqrt(sum(v * v for v in vec_a.values()))
    norm_b = math.sqrt(sum(v * v for v in vec_b.values()))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return dot / (norm_a * norm_b)


def _user_feature_vector(user_id: int) -> tuple[dict, set]:
    vec = {}
    completed = _get_completed_node_ids(user_id)
    for nid in completed:
        vec[f"unit:{nid}"] = 1.0

    for us in UserSkill.query.filter_by(user_id=user_id).all():
        vec[f"skill:{us.skill_id}"] = float(us.proficiency_score or 0.0) / 100.0

    return vec, completed


def get_collaborative_recommendations(user_id: int, top_k: int = 5) -> list:
    target_vec, target_completed = _user_feature_vector(user_id)

    other_users = User.query.filter(User.id != user_id, User.role == "student").limit(100).all()
    peer_candidates = []

    for peer in other_users:
        p_vec, p_completed = _user_feature_vector(peer.id)
        if not p_completed:
            continue
        attempts = AssessmentAttempt.query.filter_by(user_id=peer.id).all()
        avg_score = (
            sum(a.score or 0 for a in attempts) / len(attempts)
            if attempts else 70.0
        )
        sim = _cosine_similarity(target_vec, p_vec) if target_vec else 0.5
        peer_candidates.append({
            "peer_label": f"Peer #{peer.id}",
            "completed": p_completed,
            "avg_score": avg_score,
            "similarity": max(0.25, sim),
        })

    # Include synthetic cohorts if fewer than 3 real active peers exist
    if len(peer_candidates) < 3:
        for sp in SYNTHETIC_PEERS:
            sp_vec = {f"unit:{nid}": 1.0 for nid in sp["completed"]}
            sim = _cosine_similarity(target_vec, sp_vec) if target_vec else 0.65
            peer_candidates.append({
                "peer_label": sp["peer_label"],
                "completed": sp["completed"],
                "avg_score": sp["avg_score"],
                "similarity": max(0.35, sim),
            })

    # Score candidate units not yet completed by target user
    unit_scores = {}
    unit_peers = {}
    for pc in peer_candidates:
        weight = pc["similarity"] * (0.5 + pc["avg_score"] / 200.0)
        for nid in pc["completed"]:
            if nid in target_completed or nid not in NEET_KNOWLEDGE_GRAPH:
                continue
            unit_scores[nid] = unit_scores.get(nid, 0.0) + weight
            unit_peers.setdefault(nid, []).append((pc["similarity"], pc["peer_label"]))

    ranked = sorted(unit_scores.items(), key=lambda x: x[1], reverse=True)[:top_k]
    results = []
    for nid, score in ranked:
        meta = NEET_KNOWLEDGE_GRAPH[nid]
        top_peer = max(unit_peers[nid], key=lambda p: p[0])
        results.append({
            "id": nid,
            "title": f"{meta['subject']} Unit {meta['unit']}: {meta['title']}",
            "category": meta["subject"],
            "difficulty": "intermediate",
            "relevance_score": round(min(0.99, score / max(1.0, len(peer_candidates) * 0.45)), 3),
            "peer_similarity": round(top_peer[0] * 100, 1),
            "source": "collaborative_filtering",
            "reason": f"Recommended by {top_peer[1]} ({round(top_peer[0]*100)}% profile match)",
        })

    return results
