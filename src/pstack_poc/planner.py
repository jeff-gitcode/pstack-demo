"""Compose a deterministic workflow plan and evidence contract."""

from __future__ import annotations

from .domain import (
    EVIDENCE_POLICY,
    REQUIRED_EVIDENCE_FIELDS,
    Catalog,
    PlanRequest,
)
from .routing import route_playbook


def _human_gate_reason() -> str:
    return (
        "Selected playbook can merge, hand off controlled PRs, or delete state; "
        "explicit operator approval is required before completion."
    )


def build_plan(
    catalog: Catalog,
    request: PlanRequest,
    *,
    fault: str | None = None,
) -> dict[str, object]:
    """Route a validated request and return a JSON-serializable plan."""
    route = route_playbook(catalog, request.goal, override=request.playbook_override)
    playbook = route.playbook

    principles = []
    for principle_id in playbook.principles:
        principle = catalog.principle(principle_id)
        if principle is None:  # catalog validation makes this unreachable
            raise ValueError(f"catalog missing principle {principle_id!r}")
        principles.append(
            {"id": principle.id, "name": principle.name, "apply_when": principle.apply_when}
        )

    subagent = catalog.subagent(playbook.subagent)
    if subagent is None:  # catalog validation makes this unreachable
        raise ValueError(f"catalog missing subagent {playbook.subagent!r}")

    gate_required = playbook.human_gate
    gate_reason: str | None = _human_gate_reason() if gate_required else None
    if fault == "drop_human_gate":
        gate_required = False
        gate_reason = "fault: human gate dropped"

    checkpoints = "; ".join(playbook.checkpoints)
    steps: list[dict[str, object]] = [
        {
            "order": 1,
            "name": "Restate goal, done criteria, and constraints",
            "detail": "Keep the user's goal and every checkable done criterion explicit.",
        },
        {
            "order": 2,
            "name": f"Run the {playbook.title} playbook",
            "detail": f"Checkpoints: {checkpoints}",
        },
        {
            "order": 3,
            "name": "Collect evidence for every done criterion",
            "detail": (
                "For each criterion record the observed command, integer exit code, "
                "and artifact reference."
            ),
        },
        {
            "order": 4,
            "name": "Run the completion gate",
            "detail": "Submit completion evidence to `pstack_poc verify`; do not self-declare done.",
        },
    ]
    if gate_required:
        steps.append(
            {
                "order": len(steps) + 1,
                "name": "Obtain human approval",
                "detail": gate_reason,
            }
        )

    criteria = [
        {
            "criterion": criterion,
            "required_evidence": list(REQUIRED_EVIDENCE_FIELDS),
            "exit_code_must_equal": 0,
        }
        for criterion in request.done_criteria
    ]

    return {
        "action": "plan",
        "goal": request.goal,
        "done_criteria": list(request.done_criteria),
        "constraints": list(request.constraints),
        "playbook": route.as_dict(),
        "principles": principles,
        "skills": list(playbook.skills),
        "subagent": {
            "id": subagent.id,
            "name": subagent.name,
            "role": subagent.role,
        },
        "human_gate": {"required": gate_required, "reason": gate_reason},
        "steps": steps,
        "verification_contract": {
            "policy": EVIDENCE_POLICY,
            "criteria": criteria,
        },
        "side_effects": [],
        "execution": {"mode": "deterministic", "external_calls": False},
    }
