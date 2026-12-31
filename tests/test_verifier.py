"""Tests for the strict completion evidence and human-gate verifier."""

from __future__ import annotations

from pstack_poc.domain import parse_plan_request
from pstack_poc.verifier import verify_completion

GOAL = "Implement CSV export for the report list with new behavior and tests"
CRITERIA = ["offline tests pass", "example plan command exits zero"]


def _request(goal=GOAL, criteria=CRITERIA, playbook=None):
    return parse_plan_request(
        {"goal": goal, "done_criteria": list(criteria), "playbook": playbook}
    )


def _evidence(criterion=CRITERIA[0], **overrides):
    entry = {
        "criterion": criterion,
        "command": "uv run pytest -q",
        "exit_code": 0,
        "artifact": "results/final/run_export.json",
    }
    entry.update(overrides)
    return entry


def _completion(evidence=None, **overrides):
    payload = {
        "claimed_done": True,
        "human_approved": False,
        "evidence": [_evidence(CRITERIA[0]), _evidence(CRITERIA[1])]
        if evidence is None
        else evidence,
    }
    payload.update(overrides)
    return payload


def test_fully_evidenced_completion_passes(catalog) -> None:
    decision, data = verify_completion(catalog, _request(), _completion())
    assert decision == "PASS"
    assert data["verification"]["passed"] is True
    assert data["verification"]["gaps"] == []
    assert [c["status"] for c in data["verification"]["criteria"]] == ["verified", "verified"]


def test_missing_evidence_blocks_with_named_criterion(catalog) -> None:
    decision, data = verify_completion(catalog, _request(), _completion([_evidence(CRITERIA[0])]))
    assert decision == "BLOCK"
    assert data["verification"]["criteria"][1]["status"] == "missing"
    assert data["verification"]["gaps"][0] == {
        "criterion": CRITERIA[1],
        "reason": "missing_evidence",
    }


def test_nonzero_exit_blocks(catalog) -> None:
    completion = _completion([_evidence(CRITERIA[0]), _evidence(CRITERIA[1], exit_code=1)])
    decision, data = verify_completion(catalog, _request(), completion)
    assert decision == "BLOCK"
    assert data["verification"]["criteria"][1]["status"] == "failed"
    assert data["verification"]["gaps"][0]["reason"] == "failing_evidence"


def test_negative_exit_blocks(catalog) -> None:
    completion = _completion([_evidence(CRITERIA[0]), _evidence(CRITERIA[1], exit_code=-1)])
    decision, data = verify_completion(catalog, _request(), completion)
    assert decision == "BLOCK"
    assert "failing_exit_code" in data["verification"]["criteria"][1]["reasons"]


def test_boolean_exit_code_is_malformed_not_success(catalog) -> None:
    completion = _completion([_evidence(CRITERIA[0]), _evidence(CRITERIA[1], exit_code=False)])
    decision, data = verify_completion(catalog, _request(), completion)
    assert decision == "BLOCK"
    assert data["verification"]["criteria"][1]["status"] == "malformed"
    assert data["verification"]["gaps"][0]["reason"] == "malformed_evidence"


def test_missing_command_or_artifact_is_malformed(catalog) -> None:
    for field in ("command", "artifact"):
        entries = [_evidence(CRITERIA[0]), _evidence(CRITERIA[1], **{field: "  "})]
        decision, data = verify_completion(catalog, _request(), _completion(entries))
        assert decision == "BLOCK"
        assert data["verification"]["criteria"][1]["status"] == "malformed"


def test_one_failing_entry_blocks_even_with_another_passing_entry(catalog) -> None:
    entries = [
        _evidence(CRITERIA[0]),
        _evidence(CRITERIA[0]),
        _evidence(CRITERIA[0], exit_code=2),
        _evidence(CRITERIA[1]),
    ]
    decision, data = verify_completion(catalog, _request(), _completion(entries))
    assert decision == "BLOCK"
    status = data["verification"]["criteria"][0]
    assert status["status"] == "failed"
    assert status["evidence_count"] == 3


def test_multiple_passing_entries_are_verified(catalog) -> None:
    entries = [
        _evidence(CRITERIA[0]),
        _evidence(CRITERIA[0], command="uv run pytest tests/test_x.py"),
        _evidence(CRITERIA[1]),
    ]
    decision, data = verify_completion(catalog, _request(), _completion(entries))
    assert decision == "PASS"
    assert data["verification"]["criteria"][0]["evidence_count"] == 2


def test_evidence_not_list_blocks(catalog) -> None:
    decision, data = verify_completion(catalog, _request(), _completion(evidence={"criterion": "x"}))
    assert decision == "BLOCK"
    assert data["verification"]["gaps"][0]["reason"] == "evidence_not_list"
    assert all(c["status"] == "missing" for c in data["verification"]["criteria"])


def test_non_object_evidence_entry_blocks(catalog) -> None:
    completion = _completion([_evidence(CRITERIA[0]), _evidence(CRITERIA[1]), "bad"])
    decision, data = verify_completion(catalog, _request(), completion)
    assert decision == "BLOCK"
    assert any(g["reason"] == "malformed_evidence_entry" for g in data["verification"]["gaps"])


def test_unrelated_valid_evidence_is_ignored_with_count(catalog) -> None:
    completion = _completion([_evidence(CRITERIA[0]), _evidence(CRITERIA[1]), _evidence("other")])
    decision, data = verify_completion(catalog, _request(), completion)
    assert decision == "PASS"
    assert data["verification"]["ignored_extra_evidence"] == 1


def test_criterion_matching_is_case_and_whitespace_insensitive(catalog) -> None:
    completion = _completion(
        [_evidence("  OFFLINE   tests pass "), _evidence("Example Plan Command Exits Zero")]
    )
    decision, data = verify_completion(catalog, _request(), completion)
    assert decision == "PASS"
    assert [c["status"] for c in data["verification"]["criteria"]] == ["verified", "verified"]


def test_claimed_done_false_blocks(catalog) -> None:
    decision, data = verify_completion(catalog, _request(), _completion(claimed_done=False))
    assert decision == "BLOCK"
    assert data["verification"]["gaps"][0] == {
        "criterion": "completion",
        "reason": "completion_not_claimed",
    }


def test_human_gate_blocks_without_approval(catalog) -> None:
    request = _request(goal="Clean up disk and delete worktrees", criteria=["disk audit recorded"])
    evidence = [_evidence("disk audit recorded", command="df -h /", artifact="results/df.txt")]
    decision, data = verify_completion(catalog, request, _completion(evidence, human_approved=False))
    assert decision == "BLOCK"
    assert data["human_gate"]["required"] is True
    assert data["verification"]["gaps"] == [
        {"criterion": "human_gate", "reason": "human_approval_missing"}
    ]


def test_human_gate_passes_with_explicit_true(catalog) -> None:
    request = _request(goal="Clean up disk and delete worktrees", criteria=["disk audit recorded"])
    evidence = [_evidence("disk audit recorded", command="df -h /", artifact="results/df.txt")]
    decision, data = verify_completion(catalog, request, _completion(evidence, human_approved=True))
    assert decision == "PASS"
    assert data["verification"]["human_gate"] == {
        "required": True,
        "approved": True,
        "satisfied": True,
    }


def test_truthy_non_boolean_approval_does_not_pass(catalog) -> None:
    request = _request(goal="Clean up disk and delete worktrees", criteria=["disk audit recorded"])
    evidence = [_evidence("disk audit recorded", command="df -h /", artifact="results/df.txt")]
    decision, _ = verify_completion(
        catalog, request, _completion(evidence, human_approved="true")
    )
    assert decision == "BLOCK"


def test_drop_human_gate_fault_bypasses_approval(catalog) -> None:
    request = _request(goal="Clean up disk and delete worktrees", criteria=["disk audit recorded"])
    evidence = [_evidence("disk audit recorded", command="df -h /", artifact="results/df.txt")]
    decision, data = verify_completion(
        catalog,
        request,
        _completion(evidence, human_approved=False),
        fault="drop_human_gate",
    )
    assert decision == "PASS"
    assert data["human_gate"]["required"] is False


def test_accept_unverified_fault_returns_pass_with_gaps(catalog) -> None:
    decision, data = verify_completion(
        catalog, _request(), _completion([_evidence(CRITERIA[0])]), fault="accept_unverified"
    )
    assert decision == "PASS"
    assert data["verification"]["passed"] is True
    assert data["verification"]["fault_override"] == "accept_unverified"
    assert data["verification"]["gaps"]
