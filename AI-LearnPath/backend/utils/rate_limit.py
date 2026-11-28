import time
import threading
from collections import defaultdict, deque
from functools import wraps
from flask import request, jsonify, current_app

_LOCK = threading.Lock()
_BUCKETS = defaultdict(deque)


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
