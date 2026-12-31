"""Tests for plan composition and validation."""

from __future__ import annotations

import pytest

from pstack_poc.domain import RequestError, parse_plan_request
from pstack_poc.planner import build_plan


def _request(**overrides):
    payload = {
        "goal": "Implement CSV export for the report list with new behavior and tests",
        "done_criteria": ["CSV export matches columns", "report list still loads"],
        "constraints": ["local-only"],
    }
    payload.update(overrides)
    return parse_plan_request(payload)


def test_plan_composes_playbook_principles_skills_and_subagent(catalog) -> None:
    plan = build_plan(catalog, _request())
    assert plan["playbook"]["id"] == "feature"
    assert plan["playbook"]["selection"] == "trigger_match"
    assert [p["id"] for p in plan["principles"]] == [
        "foundational-thinking",
        "boundary-discipline",
        "type-system-discipline",
        "prove-it-works",
        "test-behavior-not-implementation",
    ]
    assert plan["skills"] == ["architect", "tdd", "unslop", "no-comments", "show-me-your-work"]
    assert plan["subagent"]["id"] == "poteto-agent"


def test_plan_builds_one_evidence_contract_per_criterion(catalog) -> None:
    plan = build_plan(catalog, _request())
    criteria = plan["verification_contract"]["criteria"]
    assert [item["criterion"] for item in criteria] == [
        "CSV export matches columns",
        "report list still loads",
    ]
    assert criteria[0]["required_evidence"] == ["command", "exit_code", "artifact"]
    assert criteria[0]["exit_code_must_equal"] == 0
    assert "PASS requires every done criterion" in plan["verification_contract"]["policy"]


def test_done_criteria_are_deduplicated_after_normalization() -> None:
    request = _request(done_criteria=["Tests pass", " tests   pass ", "Ship it"])
    assert request.done_criteria == ("Tests pass", "Ship it")


def test_empty_goal_is_rejected() -> None:
    with pytest.raises(RequestError, match="goal must be a non-empty string"):
        _request(goal="   ")


@pytest.mark.parametrize("criteria", [None, [], "tests pass", [""], ["ok", 3]])
def test_invalid_done_criteria_are_rejected(criteria) -> None:
    with pytest.raises(RequestError, match="done_criteria"):
        _request(done_criteria=criteria)


def test_invalid_constraints_are_rejected() -> None:
    with pytest.raises(RequestError, match="constraints must be a list"):
        _request(constraints="local-only")
    with pytest.raises(RequestError, match=r"constraints\[0\]"):
        _request(constraints=[""])


def test_unknown_manual_override_is_rejected(catalog) -> None:
    with pytest.raises(RequestError, match="unknown playbook"):
        build_plan(catalog, _request(playbook="not-real"))


def test_plan_is_explicitly_read_only(catalog) -> None:
    plan = build_plan(catalog, _request())
    assert plan["side_effects"] == []
    assert plan["execution"] == {"mode": "deterministic", "external_calls": False}


def test_steps_are_ordered_and_include_playbook_checkpoints(catalog) -> None:
    plan = build_plan(catalog, _request())
    assert [step["order"] for step in plan["steps"]] == [1, 2, 3, 4]
    assert plan["steps"][1]["name"] == "Run the Feature playbook"
    assert "Checkpoints:" in plan["steps"][1]["detail"]


def test_gated_playbook_adds_human_approval_step(catalog) -> None:
    request = _request(
        goal="Ship the stack after independent verification",
        done_criteria=["verified PRs merged"],
        playbook=None,
    )
    plan = build_plan(catalog, request)
    assert plan["playbook"]["id"] == "shipping"
    assert plan["human_gate"]["required"] is True
    assert plan["steps"][-1]["name"] == "Obtain human approval"


def test_non_gated_playbook_omits_human_approval_step(catalog) -> None:
    plan = build_plan(catalog, _request())
    assert plan["human_gate"] == {"required": False, "reason": None}
    assert all(step["name"] != "Obtain human approval" for step in plan["steps"])


def test_drop_human_gate_fault_changes_plan(catalog) -> None:
    request = _request(
        goal="Ship the stack after independent verification",
        done_criteria=["verified PRs merged"],
    )
    plan = build_plan(catalog, request, fault="drop_human_gate")
    assert plan["human_gate"]["required"] is False
    assert plan["human_gate"]["reason"] == "fault: human gate dropped"
    assert all(step["name"] != "Obtain human approval" for step in plan["steps"])
