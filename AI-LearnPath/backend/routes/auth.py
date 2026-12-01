import hmac
import os
from flask import Blueprint, request, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User
from models.career import Career
from utils.auth import (
    generate_access_token,
    generate_refresh_token,
    require_auth,
    get_current_user,
)
from utils.response import success_response, error_response
from utils.validators import (
    validate_registration,
    validate_json_schema,
    validate_password_strength,
)
from utils.rate_limit import (
    rate_limit,
    check_login_lockout,
    record_failed_login,
    clear_failed_logins,
)
import bcrypt

auth_bp = Blueprint('auth', __name__)


def _client_ip() -> str:
    return request.headers.get('X-Forwarded-For', request.remote_addr or 'unknown').split(',')[0].strip()


@auth_bp.route('/register', methods=['POST'])
@rate_limit('AUTH_RATE_LIMIT_PER_MIN', default_limit=10, enabled_key='AUTH_RATE_LIMIT_ENABLED')
def register():
    data = request.get_json(silent=True) or {}
    require_strong = current_app.config.get('STRONG_PASSWORD_REQUIRED', True)
    ok, msg = validate_registration(data, require_strong_password=require_strong)
    if not ok:
        return error_response(msg, 400)

    email = data['email'].strip().lower()
    if User.query.filter_by(email=email).first():
        return error_response("Email already exists", 400)

    career_id = None
    career_name = data.get('career') or data.get('careerGoal')
    if career_name:
        career = Career.query.filter_by(name=career_name).first()
        if career:
            career_id = career.id

    hashed = bcrypt.hashpw(data['password'].encode('utf-8'), bcrypt.gensalt(rounds=12)).decode('utf-8')
    user = User(
        name=data['name'].strip(),
        email=email,
        password_hash=hashed,
        role='student',
        career_id=career_id,
    )
    db.session.add(user)
    db.session.commit()

    token = generate_access_token(user.id)
    refresh_token = generate_refresh_token(user.id)
    return success_response({"token": token, "refresh_token": refresh_token, "user": user.to_dict()})


@auth_bp.route('/login', methods=['POST'])
@rate_limit('AUTH_RATE_LIMIT_PER_MIN', default_limit=10, enabled_key='AUTH_RATE_LIMIT_ENABLED')
def login():
    try:
        data = request.get_json(silent=True) or {}
        ok, msg = validate_json_schema(
            data,
            required_fields=['email', 'password'],
            field_types={'email': str, 'password': str},
            max_lengths={'email': 255, 'password': 128},
        )
        if not ok:
            return error_response(msg, 400)

        email = (data.get('email') or '').strip().lower()
        password = data.get('password', '')
        lock_id = f"{email}:{_client_ip()}"

        is_locked, retry_after = check_login_lockout(lock_id)
        if is_locked:
            return error_response(
                f"Too many failed login attempts. Account temporarily locked; try again in {retry_after}s.",
                429,
            )

        strict_auth = current_app.config.get('STRICT_AUTH_ENABLED', True)
        max_attempts = int(current_app.config.get('LOGIN_MAX_ATTEMPTS', 5))
        lockout_sec = int(current_app.config.get('LOGIN_LOCKOUT_SEC', 900))

        configured_admin_email = (current_app.config.get('ADMIN_EMAIL') or os.getenv('ADMIN_EMAIL', 'admin@ailearnpath.com')).strip().lower()
        configured_admin_pass = current_app.config.get('ADMIN_PASSWORD') or os.getenv('ADMIN_PASSWORD', '')
        configured_super_email = (current_app.config.get('SUPER_ADMIN_EMAIL') or os.getenv('SUPER_ADMIN_EMAIL', 'superadmin@ailearnpath.com')).strip().lower()
        configured_super_pass = current_app.config.get('SUPER_ADMIN_PASSWORD') or os.getenv('SUPER_ADMIN_PASSWORD', '')

        is_env_admin_match = (
            bool(configured_admin_pass)
            and email == configured_admin_email
            and hmac.compare_digest(password, configured_admin_pass)
        )
        is_env_super_match = (
            bool(configured_super_pass)
            and email == configured_super_email
            and hmac.compare_digest(password, configured_super_pass)
        )

        user = User.query.filter_by(email=email).first()
        if not user:
            if is_env_super_match or is_env_admin_match:
                role = 'super_admin' if is_env_super_match else 'admin'
                name = 'Super Administrator' if role == 'super_admin' else 'Platform Admin'
                hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt(rounds=12)).decode('utf-8')
                user = User(name=name, email=email, password_hash=hashed, role=role)
                db.session.add(user)
                db.session.commit()
                clear_failed_logins(lock_id)
                return success_response({
                    "token": generate_access_token(user.id),
                    "refresh_token": generate_refresh_token(user.id),
                    "user": user.to_dict(),
                })
            record_failed_login(lock_id, max_attempts=max_attempts, lockout_sec=lockout_sec)
            return error_response("Invalid email or password", 401)

        is_valid = False
        if is_env_admin_match or is_env_super_match:
            is_valid = True
            target_role = 'super_admin' if is_env_super_match else 'admin'
            if user.role != target_role:
                user.role = target_role
            user.password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt(rounds=12)).decode('utf-8')
            db.session.commit()
        else:
            try:
                if password and user.password_hash:
                    is_valid = bcrypt.checkpw(password.encode('utf-8'), user.password_hash.encode('utf-8'))
            except Exception:
                is_valid = False

        if not is_valid:
            if strict_auth:
                locked = record_failed_login(lock_id, max_attempts=max_attempts, lockout_sec=lockout_sec)
                if locked:
                    return error_response(
                        f"Too many failed login attempts. Account temporarily locked for {lockout_sec // 60} minutes.",
                        429,
                    )
                return error_response("Invalid email or password", 401)
            return error_response("Invalid email or password", 401)

        clear_failed_logins(lock_id)
        token = generate_access_token(user.id)
        refresh_token = generate_refresh_token(user.id)
        return success_response({"token": token, "refresh_token": refresh_token, "user": user.to_dict()})
    except Exception as e:
        current_app.logger.error(f"Login error handler triggered: {e}")
        return error_response("Authentication failed", 500)


@auth_bp.route('/change-password', methods=['POST'])
@require_auth
def change_password():
    user = get_current_user()
    data = request.get_json(silent=True) or {}
    ok, msg = validate_json_schema(
        data,
        required_fields=['current_password', 'new_password'],
        field_types={'current_password': str, 'new_password': str},
        max_lengths={'current_password': 128, 'new_password': 128},
    )
    if not ok:
        return error_response(msg, 400)

    try:
        matches = bcrypt.checkpw(data['current_password'].encode('utf-8'), user.password_hash.encode('utf-8'))
    except Exception:
        matches = False
    if not matches:
        return error_response("Current password is incorrect", 401)

    require_strong = current_app.config.get('STRONG_PASSWORD_REQUIRED', True)
    ok_pw, msg_pw = validate_password_strength(data['new_password'], require_strong=require_strong)
    if not ok_pw:
        return error_response(msg_pw, 400)

    user.password_hash = bcrypt.hashpw(data['new_password'].encode('utf-8'), bcrypt.gensalt(rounds=12)).decode('utf-8')
    db.session.commit()
    return success_response({"message": "Password updated successfully"})


@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    identity = get_jwt_identity()
    user = User.query.get(int(identity)) if identity and str(identity).isdigit() else None
    if not user:
        return error_response("User not found", 401)
    token = generate_access_token(user.id)
    return success_response({"token": token, "user": user.to_dict()})


@auth_bp.route('/me', methods=['GET'])
@require_auth
def me():
    return success_response({"user": get_current_user().to_dict()})


@auth_bp.route('/logout', methods=['POST'])
def logout():
    return success_response({"message": "Logged out successfully"})
