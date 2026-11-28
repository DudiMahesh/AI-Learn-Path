"""
Skill gap analyzer.
Default formula: gap = max(0, required - current).
Optional enhanced mode adds importance weighting, time decay,
question-count confidence, and prerequisite awareness.
"""
import math


class SkillGapAnalyzer:
    def analyze(self, user_skills: dict, required_skills: dict, enhanced: bool = False) -> list:
        gaps = []
        for skill, req in required_skills.items():
            raw_cur = user_skills.get(skill, 0.0)
            if isinstance(raw_cur, dict):
                current = float(raw_cur.get('score', 0.0))
                days_since = float(raw_cur.get('days_since_assessed', 0.0))
                n_questions = int(raw_cur.get('question_count', 5))
                prereq_met = bool(raw_cur.get('prereq_met', True))
            else:
                current = float(raw_cur)
                days_since = 0.0
                n_questions = 5
                prereq_met = True

            target = float(req.get('target_score', 0.0))
            importance = float(req.get('importance', 1.0))

            base_gap = max(0.0, target - current)
            if enhanced and base_gap > 0:
                decay_factor = math.exp(0.005 * min(days_since, 180.0))
                confidence = min(1.0, n_questions / 5.0)
                prereq_boost = 1.2 if not prereq_met else 1.0
                weighted_gap = round(base_gap * importance * decay_factor * prereq_boost, 2)
                formula = "max(0, required - current) * importance * exp(0.005*days) * prereq_boost"
            else:
                weighted_gap = base_gap
                confidence = 1.0
                formula = "required - current"

            if base_gap > 0:
                gaps.append({
                    'skill': skill,
                    'required': target,
                    'current': current,
                    'gap': base_gap,
                    'weighted_gap': weighted_gap,
                    'importance': importance,
                    'confidence': round(confidence, 2),
                    'prereq_met': prereq_met,
                    'formula': formula,
                })

        sort_key = 'weighted_gap' if enhanced else 'gap'
        return sorted(gaps, key=lambda x: x[sort_key], reverse=True)

    def prioritize_gaps(self, gaps: list) -> list:
        return sorted(gaps, key=lambda x: x['gap'] * x['importance'], reverse=True)

    def get_top_gaps(self, gaps: list, n=3) -> list:
        return self.prioritize_gaps(gaps)[:n]
