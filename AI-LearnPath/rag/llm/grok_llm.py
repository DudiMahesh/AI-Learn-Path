import os
import time
import logging
import threading
import requests
from .llm_interface import LLMProvider

logger = logging.getLogger(__name__)

FRIENDLY_FALLBACK_MESSAGE = (
    "The AI assistant is temporarily unavailable. Your quizzes, learning paths, "
    "and recommendations continue to work normally—please try asking again shortly."
)


class CircuitBreaker:
    """Simple thread-safe circuit breaker for external LLM calls."""

    def __init__(self, failure_threshold: int = 3, recovery_timeout_sec: int = 60):
        self.failure_threshold = failure_threshold
        self.recovery_timeout_sec = recovery_timeout_sec
        self._failures = 0
        self._opened_at = None
        self._lock = threading.Lock()

    def allow_request(self) -> bool:
        with self._lock:
            if self._opened_at is None:
                return True
            if time.time() - self._opened_at >= self.recovery_timeout_sec:
                # Half-open: allow one probe
                return True
            return False

    def record_success(self):
        with self._lock:
            self._failures = 0
            self._opened_at = None

    def record_failure(self):
        with self._lock:
            self._failures += 1
            if self._failures >= self.failure_threshold:
                self._opened_at = time.time()

    @property
    def state(self) -> str:
        with self._lock:
            if self._opened_at is None:
                return "closed"
            if time.time() - self._opened_at >= self.recovery_timeout_sec:
                return "half-open"
            return "open"


class XaiLLMProvider(LLMProvider):
    """
    xAI Grok LLM Provider using the OpenAI-compatible SDK (`openai.OpenAI`)
    with timeout, exponential-backoff retries, circuit breaker, and model validation.
    """

    def __init__(self, api_key: str, model: str = None, base_url: str = None, client=None):
        if not api_key:
            raise ValueError("XAI_API_KEY is required for XaiLLMProvider")
        self.api_key = api_key.strip()
        raw_base = (base_url or os.getenv('XAI_BASE_URL') or os.getenv('GROK_BASE_URL') or 'https://api.x.ai/v1').strip()
        if raw_base.endswith('/chat/completions'):
            raw_base = raw_base[:-len('/chat/completions')]
        self.base_url = raw_base.rstrip('/')
        self.model = (model or os.getenv('LLM_MODEL') or os.getenv('GROK_MODEL') or '').strip()
        self.candidate_models = list(dict.fromkeys(([self.model] if self.model else []) + ['grok-2-latest']))
        self.timeout_sec = float(os.getenv('LLM_TIMEOUT_SEC', '30'))
        self.max_retries = int(os.getenv('LLM_MAX_RETRIES', '2'))
        self.circuit_breaker = CircuitBreaker(
            failure_threshold=int(os.getenv('LLM_CB_FAILURE_THRESHOLD', '3')),
            recovery_timeout_sec=int(os.getenv('LLM_CB_RECOVERY_SEC', '60')),
        )
        self._client = client

    def _get_client(self):
        if self._client is None:
            from openai import OpenAI
            self._client = OpenAI(
                api_key=self.api_key,
                base_url=self.base_url,
                timeout=self.timeout_sec,
            )
        return self._client

    def list_available_models(self) -> list[str]:
        """Query GET /v1/models without generating tokens."""
        try:
            resp = requests.get(
                f"{self.base_url}/models",
                headers={"Authorization": f"Bearer {self.api_key}"},
                timeout=min(10.0, self.timeout_sec),
            )
            if resp.status_code == 200:
                data = resp.json().get("data", [])
                return [m.get("id") for m in data if isinstance(m, dict) and m.get("id")]
            logger.warning(f"xAI GET /models returned status {resp.status_code}")
        except Exception as exc:
            logger.warning(f"Failed to query xAI /models: {exc}")
        return []

    def check_model_available(self) -> dict:
        """Check whether configured LLM_MODEL is listed by GET /v1/models."""
        if not self.model:
            return {"model": None, "checked": False, "available": False, "warning": "LLM_MODEL is not set"}
        models = self.list_available_models()
        if not models:
            return {"model": self.model, "checked": False, "available": None}
        available = self.model in models
        if not available:
            logger.warning(f"Configured LLM_MODEL '{self.model}' was not found in xAI /v1/models: {models}")
        return {"model": self.model, "checked": True, "available": available, "available_models": models}

    def _format_messages(self, messages: list[dict]) -> list[dict]:
        formatted = []
        for msg in messages or []:
            role = msg.get("role", "user")
            if role in ("assistant", "model"):
                role = "assistant"
            elif role == "system":
                role = "system"
            else:
                role = "user"
            formatted.append({"role": role, "content": str(msg.get("content", ""))})
        return formatted or [{"role": "user", "content": "Hello"}]

    def generate(self, messages: list[dict], max_tokens: int = 1500) -> str:
        if not self.model:
            logger.error("LLM_MODEL is not configured for XaiLLMProvider.")
            return FRIENDLY_FALLBACK_MESSAGE

        if not self.circuit_breaker.allow_request():
            logger.warning("xAI circuit breaker is OPEN; returning friendly fallback.")
            return FRIENDLY_FALLBACK_MESSAGE

        formatted_messages = self._format_messages(messages)
        client = self._get_client()
        max_cap = int(os.getenv('LLM_MAX_TOKENS', '2500'))
        effective_max_tokens = min(int(max_tokens), max_cap)

        last_error = None
        for attempt in range(self.max_retries + 1):
            try:
                response = client.chat.completions.create(
                    model=self.model,
                    messages=formatted_messages,
                    max_tokens=effective_max_tokens,
                    temperature=0.7,
                )
                choices = getattr(response, "choices", None) or []
                if choices and getattr(choices[0], "message", None):
                    self.circuit_breaker.record_success()
                    return choices[0].message.content or ""
            except Exception as exc:
                last_error = exc
                logger.warning(f"xAI Grok attempt {attempt + 1} failed: {exc}")
                if attempt < self.max_retries:
                    time.sleep(0.5 * (2 ** attempt))

        self.circuit_breaker.record_failure()
        logger.error(f"xAI Grok failed after {self.max_retries + 1} attempts: {last_error}")
        return FRIENDLY_FALLBACK_MESSAGE


# Backward-compatible alias
GrokLLMProvider = XaiLLMProvider
