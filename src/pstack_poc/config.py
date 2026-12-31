"""Environment-driven configuration with explicit local-only defaults."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

SUPPORTED_MODES = ("deterministic",)
DEFAULT_UI_PORT = 8765


@dataclass(frozen=True)
class Settings:
    mode: str
    results_dir: Path
    catalog_path: Path
    thresholds: dict[str, float] = field(default_factory=dict)


def get_settings() -> Settings:
    repo_root = Path(__file__).resolve().parents[2]
    results_env = os.getenv("RESULTS_DIR")
    catalog_env = os.getenv("PSTACK_CATALOG")
    return Settings(
        mode=(os.getenv("PSTACK_MODE") or "deterministic").strip() or "deterministic",
        results_dir=Path(results_env) if results_env else repo_root / "results",
        catalog_path=Path(catalog_env) if catalog_env else repo_root / "data" / "pstack_catalog.json",
        thresholds={"scenario_score": 1.0, "regression_tolerance": 0.05},
    )


def ensure_supported_mode(mode: str) -> None:
    if mode not in SUPPORTED_MODES:
        raise ValueError(
            f"Unsupported mode {mode!r}; supported modes: {', '.join(SUPPORTED_MODES)}"
        )


def get_ui_port() -> int:
    """Return the validated local dashboard port from PSTACK_UI_PORT."""
    raw = (os.getenv("PSTACK_UI_PORT") or "").strip()
    if not raw:
        return DEFAULT_UI_PORT
    try:
        port = int(raw)
    except ValueError as exc:
        raise ValueError(f"PSTACK_UI_PORT must be an integer, got {raw!r}") from exc
    if not 1 <= port <= 65535:
        raise ValueError(f"PSTACK_UI_PORT must be between 1 and 65535, got {port}")
    return port
