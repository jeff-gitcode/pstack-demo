"""Tests for environment-driven settings and supported modes."""

from __future__ import annotations

from pathlib import Path

import pytest

from pstack_poc.config import ensure_supported_mode, get_settings, get_ui_port


def test_default_settings(monkeypatch) -> None:
    for name in ("PSTACK_MODE", "RESULTS_DIR", "PSTACK_CATALOG"):
        monkeypatch.delenv(name, raising=False)
    settings = get_settings()
    assert settings.mode == "deterministic"
    assert settings.results_dir.name == "results"
    assert settings.catalog_path.name == "pstack_catalog.json"
    assert settings.thresholds == {"scenario_score": 1.0, "regression_tolerance": 0.05}


def test_environment_overrides(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("PSTACK_MODE", "deterministic")
    monkeypatch.setenv("RESULTS_DIR", str(tmp_path / "out"))
    monkeypatch.setenv("PSTACK_CATALOG", str(tmp_path / "catalog.json"))
    settings = get_settings()
    assert settings.results_dir == tmp_path / "out"
    assert settings.catalog_path == tmp_path / "catalog.json"


def test_blank_mode_falls_back_to_deterministic(monkeypatch) -> None:
    monkeypatch.setenv("PSTACK_MODE", "  ")
    assert get_settings().mode == "deterministic"


def test_supported_mode_passes() -> None:
    ensure_supported_mode("deterministic")


def test_unsupported_mode_is_rejected() -> None:
    with pytest.raises(ValueError, match="Unsupported mode"):
        ensure_supported_mode("live")


def test_ui_port_default(monkeypatch) -> None:
    monkeypatch.delenv("PSTACK_UI_PORT", raising=False)
    assert get_ui_port() == 8765


def test_ui_port_override(monkeypatch) -> None:
    monkeypatch.setenv("PSTACK_UI_PORT", "9123")
    assert get_ui_port() == 9123


@pytest.mark.parametrize("value", ["abc", "0", "65536", "-1"])
def test_ui_port_rejects_invalid_values(monkeypatch, value) -> None:
    monkeypatch.setenv("PSTACK_UI_PORT", value)
    with pytest.raises(ValueError, match="PSTACK_UI_PORT"):
        get_ui_port()
