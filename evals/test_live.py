"""Marker-live tests for the optional local Ollama layer (excluded by default)."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.live
def test_live_probe_passes() -> None:
    completed = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "probe_live_model.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert completed.returncode == 0, completed.stdout + completed.stderr
    assert "checks passed" in completed.stdout


@pytest.mark.live
def test_live_workflow_passes() -> None:
    completed = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "run_live_workflow.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=420,
    )
    assert completed.returncode == 0, completed.stdout + completed.stderr
    assert "== live workflow passed ==" in completed.stdout
