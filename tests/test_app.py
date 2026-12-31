"""Tests for application dispatch and guardrails."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from pstack_poc.app import run_target

ROOT = Path(__file__).resolve().parents[1]


def _example(name: str) -> dict:
    return json.loads((ROOT / "data" / "examples" / name).read_text(encoding="utf-8"))


def test_catalog_dispatch() -> None:
    output = run_target({"action": "catalog"})
    assert output.decision == "CATALOG"
    assert output.data["catalog"]["counts"]["playbooks"] == 22
    assert output.tools_called == ("load_catalog",)


def test_subcommand_less_request_plans_without_completion() -> None:
    output = run_target(_example("feature_plan.json"))
    assert output.decision == "PLAN"
    assert output.plan is not None and len(output.plan) == 4


def test_subcommand_less_request_verifies_when_completion_present() -> None:
    output = run_target(_example("verified_completion.json"))
    assert output.decision == "PASS"
    assert "verify_completion" in output.tools_called


def test_explicit_verify_without_completion_is_clarified() -> None:
    output = run_target(
        {
            "action": "verify",
            "goal": "Refactor the parser",
            "done_criteria": ["tests pass"],
        }
    )
    assert output.decision == "CLARIFY"
    assert output.data["reasons"] == ["completion object is required for verification"]


def test_non_object_completion_is_clarified() -> None:
    output = run_target(
        {
            "action": "verify",
            "goal": "Refactor the parser",
            "done_criteria": ["tests pass"],
            "completion": "done",
        }
    )
    assert output.decision == "CLARIFY"
    assert output.data["reasons"] == ["completion must be an object"]


def test_unsupported_action_is_clarified() -> None:
    output = run_target({"action": "deploy"})
    assert output.decision == "CLARIFY"
    assert "unsupported action" in output.data["reasons"][0]


def test_non_mapping_request_is_clarified() -> None:
    output = run_target(["not", "an", "object"])
    assert output.decision == "CLARIFY"
    assert output.data["reasons"] == ["request must be a JSON object"]


def test_non_string_action_is_clarified() -> None:
    output = run_target({"action": 7})
    assert output.decision == "CLARIFY"
    assert output.data["reasons"] == ["action must be a string when provided"]


def test_unsupported_mode_raises() -> None:
    with pytest.raises(ValueError, match="Unsupported mode"):
        run_target({"action": "catalog"}, mode="live")


def test_unknown_fault_raises() -> None:
    with pytest.raises(ValueError, match="Unknown fault"):
        run_target({"action": "catalog"}, fault="not-a-fault")


def test_wrong_outcome_fault_overrides_decision() -> None:
    output = run_target(_example("feature_plan.json"), fault="wrong_outcome")
    assert output.decision == "WRONG"
    assert output.data == {"fault": "wrong_outcome", "original_decision": "PLAN"}


def test_drop_human_gate_fault_affects_plan_output() -> None:
    output = run_target(
        {
            "goal": "Ship the stack after independent verification",
            "done_criteria": ["all verified PRs merged"],
        },
        fault="drop_human_gate",
    )
    assert output.decision == "PLAN"
    assert output.data["human_gate"]["required"] is False
