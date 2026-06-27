import pytest

from app.services.ai.provider import GroqProvider


def test_groq_provider_requires_api_key(monkeypatch):
    monkeypatch.setattr("app.services.ai.provider.settings.GROQ_API_KEY", "")
    with pytest.raises(RuntimeError, match="GROQ_API_KEY is not set"):
        GroqProvider()
