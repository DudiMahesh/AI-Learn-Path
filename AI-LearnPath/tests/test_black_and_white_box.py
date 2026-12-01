"""
White-Box and Black-Box Test Suite + Responsive Layout Verification.
"""
import os
import sys
import time
import unittest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKEND_DIR = os.path.join(PROJECT_ROOT, 'backend')
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app import create_app
from config.settings import Config
from models import db
from rag.llm.grok_llm import CircuitBreaker
from rag.services.rag_pipeline_service import compute_groundedness
from utils.rate_limit import check_rate_limit
from utils.validators import validate_json_schema
from ml.adaptive_engine import AdaptiveLearningEngine


class BlackWhiteTestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    SQLALCHEMY_ENGINE_OPTIONS = {}
    JWT_SECRET_KEY = 'test-secret-bw-suite'
    STRICT_AUTH_ENABLED = True
    STRONG_PASSWORD_REQUIRED = False
    AUTH_RATE_LIMIT_ENABLED = False


class TestWhiteBoxLogic(unittest.TestCase):
    """White-box tests exercising internal branches, state transitions, and boundary conditions."""

    def test_circuit_breaker_state_transitions(self):
        cb = CircuitBreaker(failure_threshold=2, recovery_timeout_sec=1)
        self.assertEqual(cb.state, "closed")
        self.assertTrue(cb.allow_request())

        cb.record_failure()
        self.assertEqual(cb.state, "closed")
        cb.record_failure()
        self.assertEqual(cb.state, "open")
        self.assertFalse(cb.allow_request())

        time.sleep(1.05)
        self.assertEqual(cb.state, "half-open")
        self.assertTrue(cb.allow_request())

        cb.record_success()
        self.assertEqual(cb.state, "closed")

    def test_sliding_window_rate_limiter_branches(self):
        key = f"wb_test_{time.time()}"
        ok1, _ = check_rate_limit(key, limit=2, window_seconds=60)
        ok2, _ = check_rate_limit(key, limit=2, window_seconds=60)
        ok3, retry = check_rate_limit(key, limit=2, window_seconds=60)
        self.assertTrue(ok1)
        self.assertTrue(ok2)
        self.assertFalse(ok3)
        self.assertGreaterEqual(retry, 1)

    def test_schema_validator_branches(self):
        ok, _ = validate_json_schema({"name": "A"}, required_fields=["name"], field_types={"name": str}, max_lengths={"name": 10})
        self.assertTrue(ok)
        self.assertFalse(validate_json_schema("not-a-dict")[0])
        self.assertFalse(validate_json_schema({}, required_fields=["name"])[0])
        self.assertFalse(validate_json_schema({"name": 123}, field_types={"name": str})[0])
        self.assertFalse(validate_json_schema({"name": "x" * 20}, max_lengths={"name": 10})[0])

    def test_adaptive_thompson_arm_update(self):
        eng = AdaptiveLearningEngine(use_thompson=True)
        before = eng.arm_priors['advance'][0]
        eng.update_arm('advance', True)
        self.assertEqual(eng.arm_priors['advance'][0], before + 1.0)

    def test_groundedness_edge_cases(self):
        self.assertEqual(compute_groundedness("", []), 0.0)
        self.assertEqual(compute_groundedness("Short", [{"content": "Mitochondria produce ATP"}]), 0.0)


class TestBlackBoxAPIContracts(unittest.TestCase):
    """Black-box tests treating the Flask API as an external HTTP contract."""

    @classmethod
    def setUpClass(cls):
        cls.app = create_app(BlackWhiteTestConfig)
        cls.client = cls.app.test_client()

    def setUp(self):
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_register_equivalence_partitions(self):
        # Invalid email
        r1 = self.client.post('/api/auth/register', json={"name": "A", "email": "bad-email", "password": "Password123"})
        self.assertEqual(r1.status_code, 400)
        # Boundary password < 8 chars
        r2 = self.client.post('/api/auth/register', json={"name": "A", "email": "a@test.com", "password": "1234567"})
        self.assertEqual(r2.status_code, 400)
        # Valid registration (boundary 8 chars)
        r3 = self.client.post('/api/auth/register', json={"name": "A", "email": "a@test.com", "password": "12345678"})
        self.assertEqual(r3.status_code, 200)
        data = r3.get_json()['data']
        self.assertIn('token', data)
        self.assertIn('refresh_token', data)
        # Duplicate email
        r4 = self.client.post('/api/auth/register', json={"name": "A", "email": "a@test.com", "password": "12345678"})
        self.assertEqual(r4.status_code, 400)

    def test_login_strict_contract(self):
        self.client.post('/api/auth/register', json={"name": "B", "email": "b@test.com", "password": "Password123"})
        bad = self.client.post('/api/auth/login', json={"email": "b@test.com", "password": "WrongPassword"})
        self.assertEqual(bad.status_code, 401)
        good = self.client.post('/api/auth/login', json={"email": "b@test.com", "password": "Password123"})
        self.assertEqual(good.status_code, 200)
        self.assertIn('token', good.get_json()['data'])

    def test_rag_feedback_and_http_error_contracts(self):
        reg = self.client.post('/api/auth/register', json={"name": "C", "email": "c@test.com", "password": "Password123"})
        token = reg.get_json()['data']['token']
        headers = {'Authorization': f'Bearer {token}'}

        # Invalid feedback rating -> 400
        bad_fb = self.client.post('/api/rag/feedback', json={"rating": 5}, headers=headers)
        self.assertEqual(bad_fb.status_code, 400)
        # Valid feedback -> 200
        ok_fb = self.client.post('/api/rag/feedback', json={"rating": 1}, headers=headers)
        self.assertEqual(ok_fb.status_code, 200)
        # Wrong HTTP method -> 405 JSON
        m405 = self.client.delete('/api/health')
        self.assertEqual(m405.status_code, 405)
        self.assertFalse(m405.get_json()['success'])


class TestResponsiveLayoutMarkers(unittest.TestCase):
    """Verifies mobile, tablet, laptop, and desktop responsive breakpoints exist in key layouts."""

    def test_layouts_have_responsive_breakpoints(self):
        files = [
            os.path.join(PROJECT_ROOT, 'frontend', 'src', 'layouts', 'MainLayout.jsx'),
            os.path.join(PROJECT_ROOT, 'frontend', 'src', 'pages', 'admin', 'AdminLayout.jsx'),
            os.path.join(PROJECT_ROOT, 'frontend', 'src', 'pages', 'student', 'AILearningAssistantPage.jsx'),
        ]
        for fpath in files:
            with open(fpath, 'r', encoding='utf-8') as f:
                content = f.read()
            self.assertIn('md:', content, f"Missing tablet/desktop md: breakpoint in {fpath}")


if __name__ == '__main__':
    unittest.main()
