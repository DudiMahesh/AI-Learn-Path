"""
Tests for xAI Grok LLM Provider, circuit breaker, retries, model validation, and cost controls (Group 3).
All external API calls are mocked.
"""
import os
import sys
import unittest
from unittest.mock import MagicMock, patch

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKEND_DIR = os.path.join(PROJECT_ROOT, 'backend')
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from rag.llm.grok_llm import XaiLLMProvider, FRIENDLY_FALLBACK_MESSAGE
from services.rag_cost_control import (
    check_and_increment_daily_limit,
    estimate_tokens,
    get_cached_response,
    make_cache_key,
    record_token_usage,
    set_cached_response,
)


class TestXaiGrokProvider(unittest.TestCase):
    def test_generate_success_with_mocked_openai_client(self):
        mock_client = MagicMock()
        mock_msg = MagicMock()
        mock_msg.content = "Photosynthesis converts light energy into chemical energy."
        mock_choice = MagicMock()
        mock_choice.message = mock_msg
        mock_client.chat.completions.create.return_value = MagicMock(choices=[mock_choice])

        provider = XaiLLMProvider(api_key="xai-test", model="grok-3-mini", client=mock_client)
        out = provider.generate([{"role": "user", "content": "Explain photosynthesis"}])
        self.assertIn("Photosynthesis", out)

    def test_retries_and_circuit_breaker_return_friendly_fallback(self):
        mock_client = MagicMock()
        mock_client.chat.completions.create.side_effect = TimeoutError("xAI timeout")

        provider = XaiLLMProvider(api_key="xai-test", model="grok-3-mini", client=mock_client)
        provider.max_retries = 1
        provider.circuit_breaker.failure_threshold = 2

        out1 = provider.generate([{"role": "user", "content": "hi"}])
        self.assertEqual(out1, FRIENDLY_FALLBACK_MESSAGE)

        out2 = provider.generate([{"role": "user", "content": "hi"}])
        self.assertEqual(out2, FRIENDLY_FALLBACK_MESSAGE)
        self.assertEqual(provider.circuit_breaker.state, "open")

    @patch('rag.llm.grok_llm.requests.get')
    def test_check_model_available_queries_models_endpoint(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {"data": [{"id": "grok-3-mini"}, {"id": "grok-3"}]}
        mock_get.return_value = mock_resp

        provider = XaiLLMProvider(api_key="xai-test", model="grok-3-mini")
        status = provider.check_model_available()
        self.assertTrue(status["checked"])
        self.assertTrue(status["available"])

    def test_cost_controls_quota_and_cache(self):
        ok1, _ = check_and_increment_daily_limit(99991, 1)
        ok2, _ = check_and_increment_daily_limit(99991, 1)
        self.assertTrue(ok1)
        self.assertFalse(ok2)

        key = make_cache_key("What is Newton's second law?", {"subject": "Physics"})
        set_cached_response(key, {"answer": "F = ma"}, ttl_sec=60)
        self.assertEqual(get_cached_response(key)["answer"], "F = ma")

        record_token_usage("hello world", "hi there")
        self.assertGreater(estimate_tokens("hello world"), 0)


if __name__ == '__main__':
    unittest.main()
