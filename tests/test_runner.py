"""Tests for deterministic suite runs, faults, and export records."""

from __future__ import annotations

import json

from evals.runner import run_suite
from evals.scenarios import all_scenarios


def _failed_ids(record: dict) -> set[str]:
    return {row["id"] for row in record["scenarios"] if not row["passed"]}


def test_baseline_suite_passes_all_scenarios() -> None:
    record = run_suite()
    assert record["summary"] == {
        "total": len(all_scenarios()),
        "passed": len(all_scenarios()),
        "failed": 0,
    }
    assert record["fault"] is None
    assert record["mode"] == "deterministic"


def test_wrong_outcome_fault_fails_all_scenarios() -> None:
    record = run_suite(fault="wrong_outcome")
    assert record["summary"]["passed"] == 0
    assert record["summary"]["failed"] == len(all_scenarios())


def test_drop_human_gate_fault_is_caught_by_gate_scenarios() -> None:
    record = run_suite(fault="drop_human_gate")
    assert _failed_ids(record) == {"S4", "S9", "S10"}


def test_accept_unverified_fault_is_caught_by_block_scenarios() -> None:
    record = run_suite(fault="accept_unverified")
    assert _failed_ids(record) == {"S7", "S8", "S9"}


def test_export_contains_required_run_record_fields(tmp_path) -> None:
    export = tmp_path / "run.json"
    record = run_suite(output_path=export)
    loaded = json.loads(export.read_text(encoding="utf-8"))
    assert loaded["summary"] == record["summary"]
    for key in ("run_id", "timestamp", "mode", "fault", "environment", "scenarios", "summary"):
        assert key in loaded
    first = loaded["scenarios"][0]
    for key in ("id", "input", "actual_outcome", "passed", "score", "requirement_ids"):
        assert key in first


def test_repeated_baseline_runs_have_identical_scenario_results() -> None:
    def signature(record: dict):
        return [
            (row["id"], row["passed"], row["score"], row["actual_outcome"])
            for row in record["scenarios"]
        ]

    assert signature(run_suite()) == signature(run_suite())
