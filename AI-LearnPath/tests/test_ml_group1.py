"""
Tests for Group 1: Adaptive Engine boundaries (50 & 75), Thompson sampling,
Skill Gap default vs enhanced formula, Item Analysis, Measured Study Time, and Career Readiness.
"""
import os
import sys
import unittest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKEND_DIR = os.path.join(PROJECT_ROOT, 'backend')
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from ml.adaptive_engine import AdaptiveLearningEngine
from ml.skill_gap.gap_analyzer import SkillGapAnalyzer
from ml.item_analysis import analyze_items
from app import create_app
from config.settings import Config
from models import db, User, LearningActivity
from utils.auth import generate_access_token


class MLTestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    SQLALCHEMY_ENGINE_OPTIONS = {}
    JWT_SECRET_KEY = 'test-secret-ml'


class TestMLGroup1(unittest.TestCase):
    def test_adaptive_engine_exact_boundaries_50_and_75(self):
        engine = AdaptiveLearningEngine(use_thompson=False)
        self.assertEqual(engine.determine_action(49.9)['action'], 'reinforce')
        self.assertEqual(engine.determine_action(50.0)['action'], 'continue')
        self.assertEqual(engine.determine_action(75.0)['action'], 'continue')
        self.assertEqual(engine.determine_action(75.1)['action'], 'advance')

    def test_adaptive_engine_thompson_sampling_mode(self):
        engine = AdaptiveLearningEngine(use_thompson=True)
        res = engine.determine_action(60.0)
        self.assertEqual(res['strategy'], 'thompson_sampling')
        self.assertIn(res['action'], ('reinforce', 'continue', 'advance'))

    def test_skill_gap_default_vs_enhanced_and_formula(self):
        analyzer = SkillGapAnalyzer()
        req = {'Python': {'target_score': 80, 'importance': 1.5}}
        default_gaps = analyzer.analyze({'Python': 50}, req, enhanced=False)
        self.assertEqual(default_gaps[0]['gap'], 30.0)
        self.assertEqual(default_gaps[0]['formula'], 'required - current')

        enh_gaps = analyzer.analyze(
            {'Python': {'score': 50, 'days_since_assessed': 30, 'question_count': 2, 'prereq_met': False}},
            req,
            enhanced=True,
        )
        self.assertGreater(enh_gaps[0]['weighted_gap'], 30.0)
        self.assertLess(enh_gaps[0]['confidence'], 1.0)
        self.assertIn('importance', enh_gaps[0]['formula'])

    def test_item_analysis_difficulty_discrimination_and_low_confidence(self):
        attempts = [
            {"total_score": 90, "answers": [{"question_id": "q1", "skill": "Physics", "is_correct": True}]},
            {"total_score": 80, "answers": [{"question_id": "q1", "skill": "Physics", "is_correct": True}]},
            {"total_score": 30, "answers": [{"question_id": "q1", "skill": "Physics", "is_correct": False}]},
            {"total_score": 20, "answers": [{"question_id": "q1", "skill": "Physics", "is_correct": False}]},
        ]
        res = analyze_items(attempts, min_questions_per_skill=3)
        self.assertEqual(res['items'][0]['difficulty_p'], 0.5)
        self.assertEqual(res['items'][0]['discrimination_d'], 1.0)
        self.assertTrue(res['skill_confidence']['Physics']['low_confidence'])

    def test_measured_study_time_and_career_readiness_endpoints(self):
        app = create_app(MLTestConfig)
        client = app.test_client()
        with app.app_context():
            db.create_all()
            u = User(name='Test', email='ml@test.com', password_hash='x', role='student')
            db.session.add(u)
            db.session.flush()
            db.session.add(LearningActivity(user_id=u.id, activity_type='study', duration_minutes=120))
            db.session.commit()
            token = generate_access_token(u.id)

            dash = client.get('/api/dashboard', headers={'Authorization': f'Bearer {token}'}).get_json()['data']
            self.assertEqual(dash['study_time_source'], 'measured')
            self.assertEqual(dash['daily_study_time_avg'], 2.0)

            cr = client.get('/api/career-readiness', headers={'Authorization': f'Bearer {token}'}).get_json()['data']
            self.assertIn('readiness_range', cr)
            self.assertIn('confidence_label', cr)
            self.assertIn('inputs_used', cr)
            self.assertIn('disclaimer', cr)
            db.session.remove()
            db.drop_all()


if __name__ == '__main__':
    unittest.main()
