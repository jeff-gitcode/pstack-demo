"""Regression comparison over deterministic run exports."""

from __future__ import annotations

from typing import Any


def compare_records(
    baseline: dict[str, Any],
    candidate: dict[str, Any],
    *,
    tolerance: float = 0.05,
) -> list[dict[str, Any]]:
    baseline_by_id = {s["id"]: s for s in baseline.get("scenarios", [])}
    candidate_by_id = {s["id"]: s for s in candidate.get("scenarios", [])}
    regressions: list[dict[str, Any]] = []

    for scenario_id, base in baseline_by_id.items():
        cand = candidate_by_id.get(scenario_id)
        if cand is None:
            regressions.append(
                {
                    "id": scenario_id,
                    "kind": "missing_candidate_scenario",
                    "baseline_passed": base.get("passed"),
                    "candidate_passed": None,
                    "baseline_score": base.get("score"),
                    "candidate_score": None,
                }
            )
            continue

        base_passed = bool(base.get("passed"))
        cand_passed = bool(cand.get("passed"))
        if base_passed and not cand_passed:
            regressions.append(
                {
                    "id": scenario_id,
                    "kind": "pass_to_fail",
                    "baseline_passed": base_passed,
                    "candidate_passed": cand_passed,
                    "baseline_score": base.get("score"),
                    "candidate_score": cand.get("score"),
                }
            )
            continue

        base_score = float(base.get("score") or 0.0)
        cand_score = float(cand.get("score") or 0.0)
        if base_score - cand_score > tolerance:
            regressions.append(
                {
                    "id": scenario_id,
                    "kind": "score_drop",
                    "baseline_passed": base_passed,
                    "candidate_passed": cand_passed,
                    "baseline_score": base_score,
                    "candidate_score": cand_score,
                }
            )
    return regressions
