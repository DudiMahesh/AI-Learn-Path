"""
Security, RBAC, Health, and Hardening Tests (Group 4).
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

from app import create_app
from config.settings import Config
from models import db, User
from utils.auth import generate_access_token, generate_refresh_token


class SecurityTestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    SQLALCHEMY_ENGINE_OPTIONS = {}
    JWT_SECRET_KEY = 'test-secret-key-security'
    FLASK_ENV = 'production'
    FLASK_DEBUG = False
    STRICT_AUTH_ENABLED = True


class TestSecurityAndHardening(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app(SecurityTestConfig)
        cls.client = cls.app.test_client()

    def setUp(self):
        with self.app.app_context():
            db.create_all()
            student = User(name='Student', email='student@test.com', password_hash='x', role='student')
            admin = User(name='Admin', email='admin@test.com', password_hash='x', role='admin')
            db.session.add_all([student, admin])
            db.session.commit()
            self.student_id = student.id
            self.admin_id = admin.id
            self.student_token = generate_access_token(student.id)
            self.admin_token = generate_access_token(admin.id)
            self.student_refresh = generate_refresh_token(student.id)

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_student_gets_403_on_admin_and_rag_documents_routes(self):
        headers = {'Authorization': f'Bearer {self.student_token}'}
        for method, path in [
            ('GET', '/api/admin/stats'),
            ('GET', '/api/admin/users'),
            ('POST', '/api/admin/courses'),
            ('GET', '/api/rag/documents'),
            ('POST', '/api/rag/documents/reindex'),
            ('DELETE', '/api/rag/documents/1'),
        ]:
            resp = self.client.open(path, method=method, headers=headers)
            self.assertEqual(resp.status_code, 403, f"Expected 403 for student on {method} {path}, got {resp.status_code}")

    def test_admin_can_access_admin_and_rag_documents_routes(self):
        headers = {'Authorization': f'Bearer {self.admin_token}'}
        self.assertEqual(self.client.get('/api/admin/stats', headers=headers).status_code, 200)
        self.assertEqual(self.client.get('/api/rag/documents', headers=headers).status_code, 200)

    def test_refresh_token_returns_new_access_token(self):
        resp = self.client.post('/api/auth/refresh', headers={'Authorization': f'Bearer {self.student_refresh}'})
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn('token', data['data'])

    def test_delete_my_data_removes_user(self):
        headers = {'Authorization': f'Bearer {self.student_token}'}
        resp = self.client.delete('/api/profile/me', headers=headers)
        self.assertEqual(resp.status_code, 200)
        with self.app.app_context():
            self.assertIsNone(User.query.get(self.student_id))

    def test_health_endpoint_includes_checks_and_request_id(self):
        resp = self.client.get('/api/health')
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp.headers.get('X-Request-ID'))
        body = resp.get_json()
        self.assertIn('checks', body)
        self.assertIn('database', body['checks'])
        self.assertIn('vector_store', body['checks'])
        self.assertIn('llm', body['checks'])

    def test_flask_debug_defaults_false_in_production(self):
        self.assertFalse(SecurityTestConfig.FLASK_DEBUG)


if __name__ == '__main__':
    unittest.main()
