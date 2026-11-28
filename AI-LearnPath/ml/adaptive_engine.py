"""
Adaptive Learning Engine.
Supports configurable rule thresholds (<50, 50-75, >75) and an optional
Thompson-sampling selector (OFF by default).
"""
import random
from ml.adaptive_config import ADAPTIVE_THRESHOLDS, USE_THOMPSON_SAMPLING


class AdaptiveLearningEngine:
    def __init__(self, use_thompson: bool = None, thresholds: dict = None):
        self.thresholds = thresholds or ADAPTIVE_THRESHOLDS
        self.use_thompson = USE_THOMPSON_SAMPLING if use_thompson is None else use_thompson
        # Beta priors per action: [alpha, beta]
        self.arm_priors = {
            'reinforce': [1.0, 1.0],
            'continue': [1.0, 1.0],
            'advance': [1.0, 1.0],
        }

    def update_arm(self, action: str, success: bool):
        if action in self.arm_priors:
            if success:
                self.arm_priors[action][0] += 1.0
            else:
                self.arm_priors[action][1] += 1.0

    def determine_action(self, score: float, previous_scores: list = None, attempts: int = 1) -> dict:
        low = float(self.thresholds["reinforce_below"])
        high = float(self.thresholds["advance_above"])

        if self.use_thompson:
            samples = {
                arm: random.betavariate(ab[0], ab[1])
                for arm, ab in self.arm_priors.items()
            }
            chosen = max(samples, key=samples.get)
            return {
                'action': chosen,
                'strategy': 'thompson_sampling',
                'message': f"Adaptive Thompson-sampling selected '{chosen}' (score={score}).",
                'add_prerequisites': chosen == 'reinforce',
                'unlock_next': chosen == 'advance',
            }

        if score < low:
            return {
                'action': 'reinforce',
                'strategy': 'threshold',
                'message': 'Looks like you are struggling. Let us review some foundational concepts.',
                'add_prerequisites': True,
                'unlock_next': False
            }
        elif score <= high:
            return {
                'action': 'continue',
                'strategy': 'threshold',
                'message': 'Good job! Keep practicing to master this topic.',
                'add_prerequisites': False,
                'unlock_next': False
            }
        else:
            return {
                'action': 'advance',
                'strategy': 'threshold',
                'message': 'Excellent work! You are ready for the next challenge.',
                'add_prerequisites': False,
                'unlock_next': True
            }

    def get_reinforcement_topics(self, skill_id, db_session) -> list:
        return [f"prereq_for_{skill_id}"]

    def check_prerequisites_met(self, topic_id, user_id, db_session) -> bool:
        return True
