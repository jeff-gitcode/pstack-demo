"""Tests for regression comparison semantics."""

from __future__ import annotations

from pstack_poc.compare import compare_records


def _record(mapping):
    return {
        "scenarios": [
            {"id": scenario_id, "passed": passed, "score": score}
            for scenario_id, (passed, score) in mapping.items()
        ]
    }


def test_no_regression() -> None:
    baseline = _record({"S1": (True, 1.0), "S2": (True, 1.0)})
    candidate = _record({"S1": (True, 1.0), "S2": (True, 1.0)})
    assert compare_records(baseline, candidate) == []


def test_pass_to_fail_is_regression() -> None:
    baseline = _record({"S1": (True, 1.0)})
    candidate = _record({"S1": (False, 0.0)})
    regressions = compare_records(baseline, candidate)
    assert len(regressions) == 1
    assert regressions[0]["kind"] == "pass_to_fail"


def test_score_drop_over_tolerance_is_regression() -> None:
    baseline = _record({"S1": (True, 1.0)})
    candidate = _record({"S1": (True, 0.8)})
    regressions = compare_records(baseline, candidate, tolerance=0.05)
    assert len(regressions) == 1
    assert regressions[0]["kind"] == "score_drop"


def test_score_drop_within_tolerance_is_not_regression() -> None:
    baseline = _record({"S1": (True, 1.0)})
    candidate = _record({"S1": (True, 0.96)})
    assert compare_records(baseline, candidate, tolerance=0.05) == []


def test_missing_candidate_scenario_is_regression() -> None:
    baseline = _record({"S1": (True, 1.0), "S2": (True, 1.0)})
    candidate = _record({"S1": (True, 1.0)})
    regressions = compare_records(baseline, candidate)
    assert len(regressions) == 1
    assert regressions[0]["id"] == "S2"
    assert regressions[0]["kind"] == "missing_candidate_scenario"


def test_failed_baseline_does_not_create_pass_to_fail() -> None:
    baseline = _record({"S1": (False, 0.0)})
    candidate = _record({"S1": (False, 0.0)})
    assert compare_records(baseline, candidate) == []
