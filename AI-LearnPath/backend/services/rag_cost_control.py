import hashlib
import threading
import time
from collections import defaultdict
from datetime import date

_LOCK = threading.Lock()
_DAILY_USAGE = defaultdict(int)  # (user_id, YYYY-MM-DD) -> count
_TOKEN_TOTALS = {"prompt_tokens_est": 0, "completion_tokens_est": 0, "total_requests": 0}
_RESPONSE_CACHE = {}  # cache_key -> (expires_at, payload)


def estimate_tokens(text: str) -> int:
    if not text:
        return 0
    return max(1, len(str(text)) // 4)


def check_and_increment_daily_limit(user_id: int, limit: int) -> tuple[bool, int]:
    if limit <= 0:
        return True, 0
    today = date.today().isoformat()
    key = (int(user_id), today)
    with _LOCK:
        used = _DAILY_USAGE[key]
        if used >= limit:
            return False, 0
        _DAILY_USAGE[key] = used + 1
        return True, limit - (used + 1)


def record_token_usage(prompt_text: str, answer_text: str):
    p_tok = estimate_tokens(prompt_text)
    c_tok = estimate_tokens(answer_text)
    with _LOCK:
        _TOKEN_TOTALS["prompt_tokens_est"] += p_tok
        _TOKEN_TOTALS["completion_tokens_est"] += c_tok
        _TOKEN_TOTALS["total_requests"] += 1


def get_usage_stats() -> dict:
    with _LOCK:
        today = date.today().isoformat()
        today_requests = sum(cnt for (_, day), cnt in _DAILY_USAGE.items() if day == today)
        return {
            **_TOKEN_TOTALS,
            "today_requests": today_requests,
            "cache_entries": len(_RESPONSE_CACHE),
        }


def make_cache_key(message: str, user_context: dict) -> str:
    raw = f"{(message or '').strip().lower()}|{(user_context or {}).get('subject', '')}|{(user_context or {}).get('depth', 'comprehensive')}"
    return hashlib.sha256(raw.encode('utf-8')).hexdigest()


def get_cached_response(key: str):
    now = time.time()
    with _LOCK:
        entry = _RESPONSE_CACHE.get(key)
        if entry and entry[0] > now:
            return entry[1]
        if entry:
            _RESPONSE_CACHE.pop(key, None)
    return None


def set_cached_response(key: str, payload: dict, ttl_sec: int):
    if ttl_sec <= 0:
        return
    with _LOCK:
        _RESPONSE_CACHE[key] = (time.time() + ttl_sec, payload)
