import pytest

from src import llm


def test_missing_key_raises_a_clear_error(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(llm.LLMNotConfigured):
        llm.ask_gemini("hello")


def test_model_name_can_be_changed_from_the_environment(monkeypatch):
    monkeypatch.setenv("GEMINI_MODEL", "my-test-model")
    assert llm.get_model_name() == "my-test-model"