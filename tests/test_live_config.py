"""Offline tests for local live-model configuration defaults and overrides."""

from __future__ import annotations

from pstack_poc.live import DEFAULT_LIVE_MODEL, DEFAULT_OLLAMA_URL, live_config


def test_live_config_defaults(monkeypatch) -> None:
    monkeypatch.delenv("PSTACK_OLLAMA_URL", raising=False)
    monkeypatch.delenv("PSTACK_LIVE_MODEL", raising=False)
    assert live_config() == {"url": DEFAULT_OLLAMA_URL, "model": DEFAULT_LIVE_MODEL}


def test_live_config_overrides_and_trailing_slash(monkeypatch) -> None:
    monkeypatch.setenv("PSTACK_OLLAMA_URL", "http://127.0.0.1:9999/")
    monkeypatch.setenv("PSTACK_LIVE_MODEL", "llama3.2:3b")
    assert live_config() == {"url": "http://127.0.0.1:9999", "model": "llama3.2:3b"}
