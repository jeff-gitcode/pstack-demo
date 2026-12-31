"""Deterministic exact checks for evaluation cases."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from evals.adapter import EvaluationCase

_MISSING = object()


@dataclass(frozen=True)
class CheckResult:
    passed: bool
    score: float
    reason: str


def get_path(data: Any, path: str) -> Any:
    """Resolve a dotted path with numeric list indexes, or return _MISSING."""
    current = data
    for part in path.split("."):
        if isinstance(current, dict):
            if part not in current:
                return _MISSING
            current = current[part]
        elif isinstance(current, list):
            try:
                index = int(part)
            except ValueError:
                return _MISSING
            if index < 0 or index >= len(current):
                return _MISSING
            current = current[index]
        else:
            return _MISSING
    return current


def evaluate_case(case: EvaluationCase) -> CheckResult:
    reasons: list[str] = []
    if case.actual_outcome != case.expected_outcome:
        reasons.append(
            f"outcome mismatch: expected {case.expected_outcome!r}, got {case.actual_outcome!r}"
        )
    for path, expected in case.checks.items():
        actual = get_path(case.actual_data, path)
        if actual is _MISSING:
            reasons.append(f"missing check path {path!r}")
        elif actual != expected:
            reasons.append(f"{path}: expected {expected!r}, got {actual!r}")
    passed = not reasons
    return CheckResult(
        passed=passed,
        score=1.0 if passed else 0.0,
        reason="ok" if passed else "; ".join(reasons),
    )
