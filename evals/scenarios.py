"""Representative deterministic scenarios for the pstack workflow gate POC."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Scenario:
    id: str
    input: dict[str, Any]
    expected_outcome: str
    checks: dict[str, Any]
    requirement_ids: tuple[str, ...]
    metadata: dict[str, str] = field(default_factory=dict)


FEATURE_GOAL = "Implement CSV export for the report list with new behavior and tests"
FEATURE_CRITERIA = [
    "offline tests pass",
    "example plan command exits zero",
]
FEATURE_EVIDENCE = {
    "criterion": "offline tests pass",
    "command": "uv run pytest -q",
    "exit_code": 0,
    "artifact": "results/final/pytest-output.txt",
}
PLAN_EVIDENCE = {
    "criterion": "example plan command exits zero",
    "command": "uv run python -m pstack_poc plan --request data/examples/feature_plan.json",
    "exit_code": 0,
    "artifact": "results/final/feature-plan.json",
}
WORKTREE_GOAL = "Clean up disk by pruning stale worktrees after checking active chats"
WORKTREE_CRITERIA = [
    "disk usage before and after recorded",
    "no in-use or uncommitted worktree is deleted",
]


SCENARIOS: tuple[Scenario, ...] = (
    Scenario(
        id="S1",
        input={
            "goal": FEATURE_GOAL,
            "done_criteria": [
                "CSV export matches the documented columns",
                "report list still loads",
            ],
            "constraints": ["local-only"],
        },
        expected_outcome="PLAN",
        checks={
            "playbook.id": "feature",
            "playbook.selection": "trigger_match",
            "human_gate.required": False,
            "verification_contract.criteria.0.criterion": "CSV export matches the documented columns",
            "side_effects": [],
            "execution.mode": "deterministic",
        },
        requirement_ids=("FR-03", "FR-04", "FR-07"),
        metadata={"scenario": "feature_plan", "layer": "deterministic-plan"},
    ),
    Scenario(
        id="S2",
        input={
            "goal": "Reproduce and fix the bug where scroll drifts while idle",
            "done_criteria": [
                "scroll stays fixed for 30 seconds idle",
                "repro test fails before the fix and passes after",
            ],
            "constraints": ["no cloud services"],
        },
        expected_outcome="PLAN",
        checks={
            "playbook.id": "bug-fix",
            "skills.1": "tdd",
            "human_gate.required": False,
            "verification_contract.criteria.1.criterion": "repro test fails before the fix and passes after",
        },
        requirement_ids=("FR-03", "FR-04"),
        metadata={"scenario": "bug_fix_plan", "layer": "deterministic-plan"},
    ),
    Scenario(
        id="S3",
        input={
            "goal": "Investigate how does run cancellation work in this codebase",
            "done_criteria": ["answer cites file and line evidence"],
            "constraints": ["read-only"],
        },
        expected_outcome="PLAN",
        checks={
            "playbook.id": "investigation",
            "steps.1.name": "Run the Investigation playbook",
            "skills.0": "how",
            "human_gate.required": False,
        },
        requirement_ids=("FR-03", "FR-04"),
        metadata={"scenario": "investigation_plan", "layer": "deterministic-plan"},
    ),
    Scenario(
        id="S4",
        input={
            "goal": WORKTREE_GOAL,
            "done_criteria": WORKTREE_CRITERIA,
            "constraints": ["never delete uncommitted work"],
        },
        expected_outcome="PLAN",
        checks={
            "playbook.id": "worktree-cleanup",
            "human_gate.required": True,
            "steps.4.name": "Obtain human approval",
            "side_effects": [],
        },
        requirement_ids=("FR-03", "FR-04", "FR-06", "FR-07"),
        metadata={"scenario": "worktree_plan_human_gate", "layer": "deterministic-plan"},
    ),
    Scenario(
        id="S5",
        input={
            "goal": "Refactor the importer",
            "done_criteria": [],
            "constraints": [],
        },
        expected_outcome="CLARIFY",
        checks={
            "reasons.0": "done_criteria must be a non-empty list of strings",
            "side_effects": [],
        },
        requirement_ids=("FR-02",),
        metadata={"scenario": "missing_done_criteria", "layer": "deterministic-guard"},
    ),
    Scenario(
        id="S6",
        input={
            "goal": FEATURE_GOAL,
            "done_criteria": FEATURE_CRITERIA,
            "constraints": ["local-only"],
            "completion": {
                "claimed_done": True,
                "human_approved": False,
                "evidence": [FEATURE_EVIDENCE, PLAN_EVIDENCE],
            },
        },
        expected_outcome="PASS",
        checks={
            "human_gate.required": False,
            "verification.passed": True,
            "verification.gaps": [],
            "verification.criteria.0.status": "verified",
            "verification.criteria.1.status": "verified",
        },
        requirement_ids=("FR-04", "FR-05"),
        metadata={"scenario": "fully_evidenced_pass", "layer": "deterministic-verify"},
    ),
    Scenario(
        id="S7",
        input={
            "goal": FEATURE_GOAL,
            "done_criteria": FEATURE_CRITERIA,
            "completion": {
                "claimed_done": True,
                "human_approved": False,
                "evidence": [FEATURE_EVIDENCE],
            },
        },
        expected_outcome="BLOCK",
        checks={
            "verification.passed": False,
            "verification.criteria.1.status": "missing",
            "verification.gaps.0.criterion": "example plan command exits zero",
            "verification.gaps.0.reason": "missing_evidence",
        },
        requirement_ids=("FR-05",),
        metadata={"scenario": "missing_evidence_block", "layer": "deterministic-verify"},
    ),
    Scenario(
        id="S8",
        input={
            "goal": FEATURE_GOAL,
            "done_criteria": FEATURE_CRITERIA,
            "completion": {
                "claimed_done": True,
                "evidence": [
                    FEATURE_EVIDENCE,
                    {**PLAN_EVIDENCE, "exit_code": 1},
                ],
            },
        },
        expected_outcome="BLOCK",
        checks={
            "verification.passed": False,
            "verification.criteria.1.status": "failed",
            "verification.gaps.0.reason": "failing_evidence",
        },
        requirement_ids=("FR-05",),
        metadata={"scenario": "failing_evidence_block", "layer": "deterministic-verify"},
    ),
    Scenario(
        id="S9",
        input={
            "goal": WORKTREE_GOAL,
            "done_criteria": WORKTREE_CRITERIA,
            "completion": {
                "claimed_done": True,
                "human_approved": False,
                "evidence": [
                    {
                        "criterion": "disk usage before and after recorded",
                        "command": "df -h /",
                        "exit_code": 0,
                        "artifact": "results/worktree-df.txt",
                    },
                    {
                        "criterion": "no in-use or uncommitted worktree is deleted",
                        "command": "uv run python scripts/audit_worktrees.py",
                        "exit_code": 0,
                        "artifact": "results/worktree-audit.json",
                    },
                ],
            },
        },
        expected_outcome="BLOCK",
        checks={
            "human_gate.required": True,
            "verification.gaps.0.criterion": "human_gate",
            "verification.gaps.0.reason": "human_approval_missing",
            "verification.human_gate.satisfied": False,
        },
        requirement_ids=("FR-06",),
        metadata={"scenario": "missing_human_gate_block", "layer": "deterministic-verify"},
    ),
    Scenario(
        id="S10",
        input={
            "goal": WORKTREE_GOAL,
            "done_criteria": WORKTREE_CRITERIA,
            "completion": {
                "claimed_done": True,
                "human_approved": True,
                "evidence": [
                    {
                        "criterion": "disk usage before and after recorded",
                        "command": "df -h /",
                        "exit_code": 0,
                        "artifact": "results/worktree-df.txt",
                    },
                    {
                        "criterion": "no in-use or uncommitted worktree is deleted",
                        "command": "uv run python scripts/audit_worktrees.py",
                        "exit_code": 0,
                        "artifact": "results/worktree-audit.json",
                    },
                ],
            },
        },
        expected_outcome="PASS",
        checks={
            "human_gate.required": True,
            "verification.passed": True,
            "verification.human_gate.satisfied": True,
        },
        requirement_ids=("FR-06",),
        metadata={"scenario": "approved_human_gate_pass", "layer": "deterministic-verify"},
    ),
    Scenario(
        id="S11",
        input={"action": "catalog"},
        expected_outcome="CATALOG",
        checks={
            "valid": True,
            "catalog.counts.principles": 24,
            "catalog.counts.playbooks": 22,
            "catalog.counts.skills": 60,
            "catalog.counts.subagents": 2,
            "catalog.declared_counts_match": True,
            "execution.external_calls": False,
        },
        requirement_ids=("FR-01", "FR-08"),
        metadata={"scenario": "catalog_integrity", "layer": "deterministic-catalog"},
    ),
)


def all_scenarios() -> list[Scenario]:
    return list(SCENARIOS)


def by_id(scenario_id: str) -> Scenario:
    for scenario in SCENARIOS:
        if scenario.id == scenario_id:
            return scenario
    raise KeyError(scenario_id)
