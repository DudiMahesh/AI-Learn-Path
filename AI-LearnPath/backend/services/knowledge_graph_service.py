"""
knowledge_graph_service.py
Knowledge Graph-based prerequisite reasoning for NEET (UG) Physics, Chemistry, and Biology.
"""
from collections import deque
from models import LearningActivity, LearningPath, LearningPathItem, Topic, TopicPrerequisite

# Curated NEET UG Knowledge Graph (node_id -> metadata + prerequisites)
NEET_KNOWLEDGE_GRAPH = {
    # Physics
    "phy_1": {"title": "Physics and Measurement", "subject": "Physics", "unit": 1, "prereqs": []},
    "phy_2": {"title": "Kinematics", "subject": "Physics", "unit": 2, "prereqs": ["phy_1"]},
    "phy_3": {"title": "Laws of Motion", "subject": "Physics", "unit": 3, "prereqs": ["phy_2"]},
    "phy_4": {"title": "Work, Energy and Power", "subject": "Physics", "unit": 4, "prereqs": ["phy_3"]},
    "phy_5": {"title": "Rotational Motion", "subject": "Physics", "unit": 5, "prereqs": ["phy_3", "phy_4"]},
    "phy_6": {"title": "Gravitation", "subject": "Physics", "unit": 6, "prereqs": ["phy_3", "phy_4"]},
    "phy_7": {"title": "Properties of Solids and Liquids", "subject": "Physics", "unit": 7, "prereqs": ["phy_3", "phy_4"]},
    "phy_8": {"title": "Thermodynamics", "subject": "Physics", "unit": 8, "prereqs": ["phy_4"]},
    "phy_9": {"title": "Kinetic Theory of Gases", "subject": "Physics", "unit": 9, "prereqs": ["phy_8"]},
    "phy_10": {"title": "Oscillations and Waves", "subject": "Physics", "unit": 10, "prereqs": ["phy_2", "phy_4"]},
    "phy_11": {"title": "Electrostatics", "subject": "Physics", "unit": 11, "prereqs": ["phy_4", "phy_6"]},
    "phy_12": {"title": "Current Electricity", "subject": "Physics", "unit": 12, "prereqs": ["phy_11"]},
    "phy_13": {"title": "Magnetic Effects of Current", "subject": "Physics", "unit": 13, "prereqs": ["phy_12"]},
    "phy_18": {"title": "Atoms and Nuclei", "subject": "Physics", "unit": 18, "prereqs": ["phy_11"]},
    "phy_19": {"title": "Electronic Devices", "subject": "Physics", "unit": 19, "prereqs": ["phy_12"]},
    "phy_20": {"title": "Experimental Skills", "subject": "Physics", "unit": 20, "prereqs": ["phy_1", "phy_12"]},

    # Chemistry
    "chem_1": {"title": "Some Basic Concepts in Chemistry", "subject": "Chemistry", "unit": 1, "prereqs": []},
    "chem_2": {"title": "Atomic Structure", "subject": "Chemistry", "unit": 2, "prereqs": ["chem_1"]},
    "chem_3": {"title": "Chemical Bonding", "subject": "Chemistry", "unit": 3, "prereqs": ["chem_2"]},
    "chem_4": {"title": "Chemical Thermodynamics", "subject": "Chemistry", "unit": 4, "prereqs": ["chem_1"]},
    "chem_5": {"title": "Solutions", "subject": "Chemistry", "unit": 5, "prereqs": ["chem_1", "chem_4"]},
    "chem_6": {"title": "Equilibrium", "subject": "Chemistry", "unit": 6, "prereqs": ["chem_4"]},
    "chem_7": {"title": "Redox & Electrochemistry", "subject": "Chemistry", "unit": 7, "prereqs": ["chem_6"]},
    "chem_8": {"title": "Chemical Kinetics", "subject": "Chemistry", "unit": 8, "prereqs": ["chem_4"]},
    "chem_9": {"title": "Periodicity in Properties", "subject": "Chemistry", "unit": 9, "prereqs": ["chem_2"]},
    "chem_10": {"title": "p-Block Elements", "subject": "Chemistry", "unit": 10, "prereqs": ["chem_3", "chem_9"]},
    "chem_11": {"title": "d- and f-Block Elements", "subject": "Chemistry", "unit": 11, "prereqs": ["chem_9"]},
    "chem_12": {"title": "Co-ordination Compounds", "subject": "Chemistry", "unit": 12, "prereqs": ["chem_3", "chem_11"]},
    "chem_14": {"title": "Basic Principles of Organic Chemistry", "subject": "Chemistry", "unit": 14, "prereqs": ["chem_3"]},
    "chem_15": {"title": "Hydrocarbons", "subject": "Chemistry", "unit": 15, "prereqs": ["chem_14"]},
    "chem_16": {"title": "Organic Halogens", "subject": "Chemistry", "unit": 16, "prereqs": ["chem_15"]},
    "chem_17": {"title": "Organic Oxygen Compounds", "subject": "Chemistry", "unit": 17, "prereqs": ["chem_16"]},
    "chem_18": {"title": "Organic Nitrogen Compounds", "subject": "Chemistry", "unit": 18, "prereqs": ["chem_17"]},
    "chem_19": {"title": "Biomolecules", "subject": "Chemistry", "unit": 19, "prereqs": ["chem_17"]},

    # Biology
    "bio_1": {"title": "Diversity in Living World", "subject": "Biology", "unit": 1, "prereqs": []},
    "bio_2": {"title": "Structural Organisation", "subject": "Biology", "unit": 2, "prereqs": ["bio_1"]},
    "bio_3": {"title": "Cell Structure and Function", "subject": "Biology", "unit": 3, "prereqs": []},
    "bio_4": {"title": "Plant Physiology", "subject": "Biology", "unit": 4, "prereqs": ["bio_3"]},
    "bio_5": {"title": "Human Physiology", "subject": "Biology", "unit": 5, "prereqs": ["bio_3"]},
    "bio_6": {"title": "Reproduction", "subject": "Biology", "unit": 6, "prereqs": ["bio_3"]},
    "bio_7": {"title": "Genetics and Evolution", "subject": "Biology", "unit": 7, "prereqs": ["bio_3", "bio_6"]},
    "bio_8": {"title": "Biology and Human Welfare", "subject": "Biology", "unit": 8, "prereqs": ["bio_5"]},
    "bio_9": {"title": "Biotechnology and Its Applications", "subject": "Biology", "unit": 9, "prereqs": ["bio_7"]},
    "bio_10": {"title": "Ecology and Environment", "subject": "Biology", "unit": 10, "prereqs": ["bio_1", "bio_4"]},
}

_SUBJECT_PREFIX = {"physics": "phy", "chemistry": "chem", "biology": "bio"}


def _get_completed_node_ids(user_id: int) -> set:
    completed = set()
    acts = LearningActivity.query.filter(
        LearningActivity.user_id == user_id,
        LearningActivity.activity_type.like("unit_completed:%"),
    ).all()
    for act in acts:
        parts = (act.activity_type or "").split(":")
        if len(parts) == 3:
            subj, uid = parts[1].lower(), parts[2]
            prefix = _SUBJECT_PREFIX.get(subj)
            if prefix:
                completed.add(f"{prefix}_{uid}")
    return completed


def _ancestors(node_id: str) -> list:
    visited = []
    q = deque(NEET_KNOWLEDGE_GRAPH.get(node_id, {}).get("prereqs", []))
    seen = set()
    while q:
        cur = q.popleft()
        if cur in seen:
            continue
        seen.add(cur)
        visited.append(cur)
        for p in NEET_KNOWLEDGE_GRAPH.get(cur, {}).get("prereqs", []):
            if p not in seen:
                q.append(p)
    return visited


def analyze_knowledge_graph(user_id: int) -> dict:
    """Return Knowledge Graph nodes, prerequisite edges, unlocked/blocked states, and recommended next units."""
    completed_ids = _get_completed_node_ids(user_id)

    nodes = []
    edges = []
    recommended_next = []

    for nid, meta in NEET_KNOWLEDGE_GRAPH.items():
        prereqs = meta["prereqs"]
        missing_prereqs = [p for p in prereqs if p not in completed_ids]
        if nid in completed_ids:
            status = "completed"
        elif not missing_prereqs:
            status = "ready"
        else:
            status = "locked"

        # Count how many downstream nodes depend on this node
        unlocks_count = sum(1 for other in NEET_KNOWLEDGE_GRAPH.values() if nid in other["prereqs"])

        node_obj = {
            "id": nid,
            "title": meta["title"],
            "subject": meta["subject"],
            "unit": meta["unit"],
            "status": status,
            "prereqs": prereqs,
            "missing_prereqs": [
                {"id": p, "title": NEET_KNOWLEDGE_GRAPH[p]["title"]}
                for p in missing_prereqs if p in NEET_KNOWLEDGE_GRAPH
            ],
            "unlocks_count": unlocks_count,
        }
        nodes.append(node_obj)

        for p in prereqs:
            edges.append({"from": p, "to": nid})

        if status == "ready":
            recommended_next.append({
                "id": nid,
                "title": f"{meta['subject']} Unit {meta['unit']}: {meta['title']}",
                "subject": meta["subject"],
                "unit": meta["unit"],
                "unlocks_count": unlocks_count,
                "reason": (
                    "Foundational entry unit with no unmet prerequisites"
                    if not prereqs
                    else f"Prerequisites satisfied ({', '.join(NEET_KNOWLEDGE_GRAPH[p]['title'] for p in prereqs)})"
                ),
            })

    # Prioritize ready units that unlock the most downstream concepts
    recommended_next.sort(key=lambda x: (-x["unlocks_count"], x["subject"], x["unit"]))

    return {
        "total_nodes": len(nodes),
        "completed_count": len(completed_ids),
        "ready_count": sum(1 for n in nodes if n["status"] == "ready"),
        "locked_count": sum(1 for n in nodes if n["status"] == "locked"),
        "nodes": nodes,
        "edges": edges,
        "recommended_next": recommended_next[:8],
    }
