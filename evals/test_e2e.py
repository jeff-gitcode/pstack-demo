"""Deterministic end-to-end scenario tests and negative controls."""

from __future__ import annotations

import pytest

from evals.adapter import make_case_for
from evals.checks import evaluate_case
from evals.scenarios import all_scenarios, by_id


@pytest.mark.parametrize("scenario", all_scenarios(), ids=lambda scenario: scenario.id)
def test_scenario_passes(scenario) -> None:
    case, _ = make_case_for(scenario)
    result = evaluate_case(case)
    assert result.passed, f"{scenario.id}: {result.reason}"
    assert result.score == 1.0


def test_negative_control_wrong_outcome_fails() -> None:
    case, _ = make_case_for(by_id("S1"), fault="wrong_outcome")
    result = evaluate_case(case)
    assert result.passed is False
    assert result.score == 0.0
    assert "outcome mismatch" in result.reason


def test_negative_control_drop_human_gate_fails() -> None:
    case, _ = make_case_for(by_id("S4"), fault="drop_human_gate")
    result = evaluate_case(case)
    assert result.passed is False
    assert "human_gate.required" in result.reason


def test_negative_control_accept_unverified_fails() -> None:
    case, _ = make_case_for(by_id("S7"), fault="accept_unverified")
    result = evaluate_case(case)
    assert result.passed is False
    assert "outcome mismatch" in result.reason
