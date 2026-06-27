"""
Abstraction over the LLM backend so agent code never depends on a specific
provider's SDK. Swapping providers (Groq free tier <-> local Ollama <-> anything
else with a chat-completions-style API) means changing get_llm_provider() only.
"""
import time
from abc import ABC, abstractmethod

from openai import APIStatusError, OpenAI

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

ChatMessage = dict[str, str]  # {"role": "system"|"user"|"assistant", "content": "..."}


class LLMProvider(ABC):
    @abstractmethod
    def complete(self, messages: list[ChatMessage], temperature: float = 0.2, max_tokens: int = 1024) -> str:
        """Return the model's text response for a single-turn or multi-turn chat completion."""
        raise NotImplementedError


class GroqProvider(LLMProvider):
    """
    Groq's free tier exposes an OpenAI-compatible endpoint, so we reuse the
    official `openai` SDK pointed at Groq's base URL instead of writing a
    bespoke HTTP client.
    """

    def __init__(self) -> None:
        if not settings.GROQ_API_KEY:
            raise RuntimeError(
                "GROQ_API_KEY is not set. Get a free key at https://console.groq.com/keys "
                "and add it to backend/.env"
            )
        self._client = OpenAI(api_key=settings.GROQ_API_KEY, base_url=settings.GROQ_BASE_URL)
        self._model = settings.GROQ_MODEL

    def complete(self, messages: list[ChatMessage], temperature: float = 0.2, max_tokens: int = 1024) -> str:
        # Groq's free tier is rate-limited (30 RPM as of mid-2026) — a single
        # 429 shouldn't take down an agent call, so retry with backoff before
        # giving up. Anything other than a rate limit fails fast.
        max_retries = 3
        backoff_seconds = 2.0

        for attempt in range(1, max_retries + 1):
            try:
                response = self._client.chat.completions.create(
                    model=self._model,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
                return response.choices[0].message.content or ""
            except APIStatusError as exc:
                if exc.status_code == 429 and attempt < max_retries:
                    logger.warning("Groq rate limit hit (attempt %s/%s), backing off", attempt, max_retries)
                    time.sleep(backoff_seconds * attempt)
                    continue
                raise


class OllamaProvider(LLMProvider):
    """
    Local provider for fully offline development. Ollama exposes an
    OpenAI-compatible endpoint at /v1, so this mirrors GroqProvider closely.
    """

    def __init__(self) -> None:
        self._client = OpenAI(api_key="ollama", base_url=f"{settings.OLLAMA_BASE_URL}/v1")
        self._model = settings.OLLAMA_MODEL

    def complete(self, messages: list[ChatMessage], temperature: float = 0.2, max_tokens: int = 1024) -> str:
        response = self._client.chat.completions.create(
            model=self._model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return response.choices[0].message.content or ""


_provider_instance: LLMProvider | None = None


def get_llm_provider() -> LLMProvider:
    """Cached factory — agents call this, never instantiate a provider directly."""
    global _provider_instance
    if _provider_instance is None:
        if settings.LLM_PROVIDER == "ollama":
            _provider_instance = OllamaProvider()
        else:
            _provider_instance = GroqProvider()
    return _provider_instance
