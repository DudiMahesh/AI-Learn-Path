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
    STRONG_PASSWORD_REQUIRED = True
    AUTH_RATE_LIMIT_ENABLED = False
    LOGIN_MAX_ATTEMPTS = 3
    LOGIN_LOCKOUT_SEC = 60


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
        users_resp = self.client.get('/api/admin/users', headers=headers)
        self.assertEqual(users_resp.status_code, 200)
        users_data = users_resp.get_json()['data']
        self.assertTrue(any(u['email'] == 'student@test.com' for u in users_data))
        self.assertTrue(all('password_hash' not in u for u in users_data))
        self.assertEqual(self.client.get('/api/rag/documents', headers=headers).status_code, 200)

    def test_admin_can_delete_student_account_and_not_self(self):
        student_headers = {'Authorization': f'Bearer {self.student_token}'}
        admin_headers = {'Authorization': f'Bearer {self.admin_token}'}

        # Student cannot delete any user -> 403
        self.assertEqual(self.client.delete(f'/api/admin/users/{self.student_id}', headers=student_headers).status_code, 403)

        # Admin cannot delete self -> 400
        self.assertEqual(self.client.delete(f'/api/admin/users/{self.admin_id}', headers=admin_headers).status_code, 400)

        # Admin can delete student -> 200
        del_resp = self.client.delete(f'/api/admin/users/{self.student_id}', headers=admin_headers)
        self.assertEqual(del_resp.status_code, 200)
        with self.app.app_context():
            self.assertIsNone(User.query.get(self.student_id))

    def test_profile_update_persists_name_and_preferred_language(self):
        headers = {'Authorization': f'Bearer {self.student_token}'}
        put_resp = self.client.put('/api/profile', headers=headers, json={
            "name": "Updated Student",
            "preferred_language": "Hindi",
        })
        self.assertEqual(put_resp.status_code, 200)
        put_data = put_resp.get_json()['data']
        self.assertEqual(put_data['name'], "Updated Student")
        self.assertEqual(put_data['preferred_language'], "Hindi")

        get_resp = self.client.get('/api/profile', headers=headers)
        self.assertEqual(get_resp.status_code, 200)
        get_data = get_resp.get_json()['data']
        self.assertEqual(get_data['name'], "Updated Student")
        self.assertEqual(get_data['preferred_language'], "Hindi")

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

    def test_strong_password_enforced_on_register_and_role_forced_student(self):
        # Weak password without special char / uppercase / common password rejected
        for weak in ["password123", "nouppercase1!", "NOLOWERCASE1!", "NoNumber!", "NoSpecial1"]:
            resp = self.client.post('/api/auth/register', json={
                "name": "Test User",
                "email": "weak@test.com",
                "password": weak,
            })
            self.assertEqual(resp.status_code, 400, f"Weak password '{weak}' should be rejected")

        # Strong password accepted and client-supplied role='admin' is ignored (forced 'student')
        ok_resp = self.client.post('/api/auth/register', json={
            "name": "Test User",
            "email": "strong@test.com",
            "password": "StrongUser!2026",
            "role": "admin",
        })
        self.assertEqual(ok_resp.status_code, 200)
        self.assertEqual(ok_resp.headers.get("Cache-Control"), "no-store")
        self.assertEqual(ok_resp.headers.get("X-Content-Type-Options"), "nosniff")
        self.assertEqual(ok_resp.headers.get("X-Frame-Options"), "DENY")
        user_data = ok_resp.get_json()["data"]["user"]
        self.assertEqual(user_data["role"], "student")
        self.assertFalse(user_data["is_admin"])

    def test_login_no_auto_register_no_admin_elevation_and_lockout(self):
        # Unknown email (even containing 'admin') must fail with 401 and NOT auto-register
        r_unknown = self.client.post('/api/auth/login', json={
            "email": "fake_admin@evil.com",
            "password": "SomePassword!1",
        })
        self.assertEqual(r_unknown.status_code, 401)
        with self.app.app_context():
            self.assertIsNone(User.query.filter_by(email="fake_admin@evil.com").first())

        # Empty password rejected with 400
        r_empty = self.client.post('/api/auth/login', json={"email": "locktest@test.com", "password": ""})
        self.assertEqual(r_empty.status_code, 400)

        # Register real user and test brute-force lockout after 3 failed attempts
        self.client.post('/api/auth/register', json={
            "name": "Lock User",
            "email": "locktest@test.com",
            "password": "ValidPass!2026",
        })
        for _ in range(2):
            r_fail = self.client.post('/api/auth/login', json={"email": "locktest@test.com", "password": "Wrong!1"})
            self.assertEqual(r_fail.status_code, 401)
        r_lock = self.client.post('/api/auth/login', json={"email": "locktest@test.com", "password": "Wrong!1"})
        self.assertEqual(r_lock.status_code, 429)

    def test_change_password_requires_current_and_strong_new_password(self):
        reg = self.client.post('/api/auth/register', json={
            "name": "Pw User",
            "email": "pwchange@test.com",
            "password": "OldPass!2026",
        })
        token = reg.get_json()["data"]["token"]
        headers = {"Authorization": f"Bearer {token}"}

        bad_cur = self.client.post('/api/auth/change-password', headers=headers, json={
            "current_password": "WrongOld!2026",
            "new_password": "NewPass!2026",
        })
        self.assertEqual(bad_cur.status_code, 401)

        weak_new = self.client.post('/api/auth/change-password', headers=headers, json={
            "current_password": "OldPass!2026",
            "new_password": "weak",
        })
        self.assertEqual(weak_new.status_code, 400)

        ok_change = self.client.post('/api/auth/change-password', headers=headers, json={
            "current_password": "OldPass!2026",
            "new_password": "NewStrong!2026",
        })
        self.assertEqual(ok_change.status_code, 200)

        login_new = self.client.post('/api/auth/login', json={
            "email": "pwchange@test.com",
            "password": "NewStrong!2026",
        })
        self.assertEqual(login_new.status_code, 200)


if __name__ == '__main__':
    unittest.main()
