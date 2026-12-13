"""A busy main model must not fail the post when a fallback model answers."""

from newsbot import llm as llm_mod
from newsbot.config import DEFAULT_GEMINI_FALLBACK_MODELS, Settings


class FakeState:
    def __init__(self):
        self.used = {}

    def llm_used(self, date, model=None):
        return self.used.get(model, 0)

    def llm_add(self, date, model, count=1):
        self.used[model] = self.used.get(model, 0) + count


def test_default_fallbacks_when_env_is_empty(monkeypatch):
    monkeypatch.setenv("GEMINI_FALLBACK_MODELS", "")
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    settings = Settings.from_env()
    assert settings.gemini_fallback_models == DEFAULT_GEMINI_FALLBACK_MODELS
    assert settings.gemini_model not in settings.gemini_fallback_models


def test_env_overrides_fallbacks(monkeypatch):
    monkeypatch.setenv("GEMINI_FALLBACK_MODELS", "a, b")
    assert Settings.from_env().gemini_fallback_models == ("a", "b")


def test_overloaded_main_model_falls_back(monkeypatch):
    monkeypatch.setattr(llm_mod.time, "sleep", lambda _s: None)
    calls = []

    def fake_call(self, model, system, user):
        calls.append(model)
        if model == "main":
            raise llm_mod.TransientLLMError("503 UNAVAILABLE")
        return '{"headline": "ok"}'

    monkeypatch.setattr(llm_mod.LLMClient, "_call_gemini", fake_call)
    state = FakeState()
    client = llm_mod.LLMClient(
        Settings(gemini_model="main", gemini_fallback_models=("backup-a",)), state
    )
    assert client.generate_json("s", "u") == {"headline": "ok"}
    assert calls == ["main"] * (1 + len(llm_mod.RETRY_DELAYS)) + ["backup-a"]
    assert state.used == {"backup-a": 1}
