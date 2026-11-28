import os
from .llm_interface import LLMProvider
from .gemini_llm import GeminiLLMProvider
from .grok_llm import XaiLLMProvider, GrokLLMProvider, FRIENDLY_FALLBACK_MESSAGE
from .groq_llm import GroqLLMProvider


class DummyLLMProvider(LLMProvider):
    def __init__(self, message: str = None):
        self.message = message or FRIENDLY_FALLBACK_MESSAGE

    def generate(self, messages: list[dict], max_tokens: int = 1000) -> str:
        return self.message


def get_llm_provider(provider: str = None) -> LLMProvider:
    provider = (provider or os.getenv('LLM_PROVIDER', 'xai')).strip().lower()

    if provider in ('xai', 'grok'):
        api_key = os.getenv('XAI_API_KEY') or os.getenv('GROK_API_KEY') or os.getenv('LLM_API_KEY')
        if api_key and not api_key.startswith('your_'):
            return XaiLLMProvider(api_key=api_key)
        return DummyLLMProvider("xAI Grok API key is not configured. Set XAI_API_KEY (or GROK_API_KEY) in your environment.")

    if provider in ('groq', 'groq-cloud', 'groqcloud'):
        api_key = os.getenv('GROQ_API_KEY') or os.getenv('LLM_API_KEY')
        if api_key and not api_key.startswith('your_') and api_key != 'your_free_groq_api_key_here':
            if api_key.startswith('ygsk_'):
                api_key = api_key[1:]
            return GroqLLMProvider(api_key=api_key)
        return DummyLLMProvider("Groq API key is not configured. Set GROQ_API_KEY in your environment.")

    if provider == 'gemini':
        api_key = os.getenv('LLM_API_KEY') or os.getenv('GEMINI_API_KEY')
        if api_key:
            return GeminiLLMProvider(api_key=api_key)
        return DummyLLMProvider("Gemini API key is not configured. Set GEMINI_API_KEY in your environment.")

    raise ValueError(f"Unknown LLM provider: {provider}")
