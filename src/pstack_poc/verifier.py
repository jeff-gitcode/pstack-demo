"""Strict completion gate over local evidence attestations."""

from __future__ import annotations

from typing import Any, Mapping

from .domain import (
    EVIDENCE_POLICY,
    Catalog,
    PlanRequest,
    RequestError,
    normalize_criterion,
)
from .planner import build_plan


def _non_empty_text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def verify_completion(
    catalog: Catalog,
    request: PlanRequest,
    completion: Mapping[str, Any],
    *,
    fault: str | None = None,
) -> tuple[str, dict[str, object]]:
    """Return (decision, data) for a verification request."""
    plan = build_plan(catalog, request, fault=fault)
    planned_criteria = list(request.done_criteria)
    by_key = {normalize_criterion(criterion): criterion for criterion in planned_criteria}

    gaps: list[dict[str, object]] = []

    claimed_done = completion.get("claimed_done", True)
    if claimed_done is False:
        gaps.append({"criterion": "completion", "reason": "completion_not_claimed"})
    elif not isinstance(claimed_done, bool):
        gaps.append({"criterion": "completion", "reason": "malformed_claimed_done"})

    raw_evidence = completion.get("evidence")
    evidence_by_key: dict[str, list[tuple[int, Mapping[str, Any]]]] = {
        key: [] for key in by_key
    }
    ignored_extra = 0

    if not isinstance(raw_evidence, list):
        gaps.append({"criterion": "evidence", "reason": "evidence_not_list"})
    else:
        for index, entry in enumerate(raw_evidence):
            if not isinstance(entry, Mapping):
                gaps.append(
                    {
                        "criterion": "evidence",
                        "reason": "malformed_evidence_entry",
                        "index": index,
                    }
                )
                continue
            key = normalize_criterion(entry.get("criterion"))
            if not key:
                gaps.append(
                    {
                        "criterion": "evidence",
                        "reason": "malformed_evidence_entry",
                        "index": index,
                    }
                )
                continue
            if key not in by_key:
                ignored_extra += 1
                continue
            evidence_by_key[key].append((index, entry))

    criteria_status: list[dict[str, object]] = []
    for criterion in planned_criteria:
        key = normalize_criterion(criterion)
        entries = evidence_by_key[key]
        if not entries:
            reasons = ["missing_evidence"]
            criteria_status.append(
                {
                    "criterion": criterion,
                    "status": "missing",
                    "reasons": reasons,
                    "evidence_count": 0,
                }
            )
            gaps.append({"criterion": criterion, "reason": "missing_evidence"})
            continue

        reasons_set: set[str] = set()
        has_failing_exit = False
        for _, entry in entries:
            if not _non_empty_text(entry.get("command")):
                reasons_set.add("invalid_command")
            if not _non_empty_text(entry.get("artifact")):
                reasons_set.add("invalid_artifact")
            exit_code = entry.get("exit_code")
            if isinstance(exit_code, bool) or not isinstance(exit_code, int):
                reasons_set.add("invalid_exit_code")
            elif exit_code != 0:
                has_failing_exit = True
                reasons_set.add("failing_exit_code")

        if not reasons_set:
            criteria_status.append(
                {
                    "criterion": criterion,
                    "status": "verified",
                    "reasons": [],
                    "evidence_count": len(entries),
                }
            )
            continue

        status = "failed" if has_failing_exit else "malformed"
        reasons = sorted(reasons_set)
        criteria_status.append(
            {
                "criterion": criterion,
                "status": status,
                "reasons": reasons,
                "evidence_count": len(entries),
            }
        )
        gap_reason = "failing_evidence" if has_failing_exit else "malformed_evidence"
        gaps.append({"criterion": criterion, "reason": gap_reason, "details": reasons})

    gate = plan["human_gate"]
    assert isinstance(gate, dict)
    gate_required = bool(gate["required"])
    approved = completion.get("human_approved") is True
    if gate_required and not approved:
        gaps.append({"criterion": "human_gate", "reason": "human_approval_missing"})

    decision = "PASS" if not gaps else "BLOCK"
    if fault == "accept_unverified":
        decision = "PASS"

    verification: dict[str, object] = {
        "decision": decision,
        "passed": decision == "PASS",
        "policy": EVIDENCE_POLICY,
        "criteria": criteria_status,
        "gaps": gaps,
        "ignored_extra_evidence": ignored_extra,
        "human_gate": {
            "required": gate_required,
            "approved": approved,
            "satisfied": (not gate_required) or approved,
        },
    }
    if fault == "accept_unverified":
        verification["fault_override"] = "accept_unverified"

    data: dict[str, object] = {
        "action": "verify",
        "goal": request.goal,
        "done_criteria": list(request.done_criteria),
        "constraints": list(request.constraints),
        "playbook": plan["playbook"],
        "human_gate": gate,
        "verification": verification,
        "side_effects": [],
        "execution": {"mode": "deterministic", "external_calls": False},
    }
    return decision, data
