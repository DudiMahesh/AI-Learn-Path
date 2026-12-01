import time
import threading
from collections import defaultdict, deque
from functools import wraps
from flask import request, jsonify, current_app

_LOCK = threading.Lock()
_BUCKETS = defaultdict(deque)
_FAILED_LOGINS = defaultdict(deque)
_LOCKOUTS = {}


def check_login_lockout(identifier: str) -> tuple[bool, int]:
    """Return (is_locked, retry_after_sec) for a login identifier."""
    now = time.time()
    with _LOCK:
        until = _LOCKOUTS.get(identifier, 0.0)
        if until > now:
            return True, max(1, int(until - now))
        if identifier in _LOCKOUTS:
            del _LOCKOUTS[identifier]
        return False, 0


def record_failed_login(identifier: str, max_attempts: int = 5, window_sec: int = 900, lockout_sec: int = 900) -> bool:
    """Record a failed login attempt; returns True if the identifier is now locked out."""
    now = time.time()
    cutoff = now - window_sec
    with _LOCK:
        dq = _FAILED_LOGINS[identifier]
        while dq and dq[0] < cutoff:
            dq.popleft()
        dq.append(now)
        if len(dq) >= max_attempts:
            _LOCKOUTS[identifier] = now + lockout_sec
            dq.clear()
            return True
        return False


def clear_failed_logins(identifier: str) -> None:
    """Clear failed login history after a successful authentication."""
    with _LOCK:
        _FAILED_LOGINS.pop(identifier, None)
        _LOCKOUTS.pop(identifier, None)


def check_rate_limit(key: str, limit: int, window_seconds: int = 60) -> tuple[bool, int]:
    """Sliding-window in-memory rate limiter. Returns (allowed, retry_after_sec)."""
    now = time.time()
    cutoff = now - window_seconds
    with _LOCK:
        dq = _BUCKETS[key]
        while dq and dq[0] < cutoff:
            dq.popleft()
        if len(dq) >= limit:
            retry_after = max(1, int(dq[0] + window_seconds - now))
            return False, retry_after
        dq.append(now)
        return True, 0


def rate_limit(limit_config_key: str, default_limit: int = 20, window_seconds: int = 60, enabled_key: str = None):
    """Decorator applying per-IP rate limiting when enabled in app config."""
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if enabled_key and not current_app.config.get(enabled_key, False):
                return fn(*args, **kwargs)
            limit = int(current_app.config.get(limit_config_key, default_limit))
            if limit <= 0:
                return fn(*args, **kwargs)
            ip = request.headers.get('X-Forwarded-For', request.remote_addr or 'unknown').split(',')[0].strip()
            key = f"{request.endpoint}:{ip}"
            allowed, retry_after = check_rate_limit(key, limit, window_seconds)
            if not allowed:
                return jsonify({
                    "success": False,
                    "message": f"Rate limit exceeded. Try again in {retry_after}s."
                }), 429
            return fn(*args, **kwargs)
        return wrapper
    return decorator
