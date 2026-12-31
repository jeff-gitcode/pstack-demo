#!/usr/bin/env python3
"""Readiness probe for catalog integrity, all 22 routes, and gate guards."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from pstack_poc.app import run_target  # noqa: E402
from pstack_poc.domain import parse_plan_request  # noqa: E402


def _example(name: str) -> dict:
    return json.loads((ROOT / "data" / "examples" / name).read_text(encoding="utf-8"))


def main() -> int:
    failures: list[str] = []
    total = 0

    def expect(condition: bool, failure: str) -> None:
        nonlocal total
        total += 1
        if not condition:
            failures.append(failure)

    catalog_output = run_target({"action": "catalog"})
    counts = catalog_output.data.get("catalog", {}).get("counts", {})
    expect(
        catalog_output.decision == "CATALOG"
        and counts == {"principles": 24, "playbooks": 22, "skills": 60, "subagents": 2},
        f"catalog integrity: decision={catalog_output.decision!r}, counts={counts!r}",
    )
    expect(
        catalog_output.data.get("execution") == {"mode": "deterministic", "external_calls": False},
        f"catalog execution metadata: {catalog_output.data.get('execution')!r}",
    )

    probes = json.loads((ROOT / "data" / "route_probes.json").read_text(encoding="utf-8"))
    for expected, goal in probes.items():
        output = run_target({"goal": goal, "done_criteria": ["probe criterion is verified"]})
        actual = output.data.get("playbook", {}).get("id")
        expect(
            output.decision == "PLAN" and actual == expected,
            f"route {expected}: goal={goal!r} produced decision={output.decision!r}, playbook={actual!r}",
        )

    override = run_target(
        {"goal": "unmatched request", "done_criteria": ["override works"], "playbook": "feature"}
    )
    expect(
        override.decision == "PLAN" and override.data["playbook"]["id"] == "feature",
        f"manual override: decision={override.decision!r}, playbook={override.data.get('playbook', {}).get('id')!r}",
    )

    missing_criteria = run_target({"goal": "Refactor the importer", "done_criteria": []})
    expect(
        missing_criteria.decision == "CLARIFY"
        and "done_criteria must be a non-empty list of strings" in missing_criteria.data.get("reasons", []),
        f"missing done criteria guard: {missing_criteria.decision!r} / {missing_criteria.data.get('reasons')!r}",
    )

    unknown_override = run_target(
        {"goal": "anything", "done_criteria": ["x"], "playbook": "no-such-playbook"}
    )
    expect(
        unknown_override.decision == "CLARIFY"
        and any("unknown playbook" in reason for reason in unknown_override.data.get("reasons", [])),
        f"unknown playbook guard: {unknown_override.decision!r} / {unknown_override.data.get('reasons')!r}",
    )

    verified = run_target(_example("verified_completion.json"))
    expect(
        verified.decision == "PASS" and verified.data["verification"]["passed"] is True,
        f"verified completion: decision={verified.decision!r}",
    )

    unverified = run_target(_example("unverified_completion.json"))
    expect(
        unverified.decision == "BLOCK"
        and any(gap["reason"] == "missing_evidence" for gap in unverified.data["verification"]["gaps"]),
        f"unverified completion: decision={unverified.decision!r}",
    )

    generated = run_target(
        {
            "goal": "Clean up disk and delete worktrees",
            "done_criteria": ["disk audit recorded"],
            "completion": {
                "claimed_done": True,
                "human_approved": False,
                "evidence": [
                    {
                        "criterion": "disk audit recorded",
                        "command": "df -h /",
                        "exit_code": 0,
                        "artifact": "results/df.txt",
                    }
                ],
            },
        }
    )
    expect(
        generated.decision == "BLOCK"
        and any(gap["reason"] == "human_approval_missing" for gap in generated.data["verification"]["gaps"]),
        f"human gate guard: decision={generated.decision!r}",
    )

    plan = run_target(
        {"goal": "Implement CSV export", "done_criteria": ["tests pass"]},
    )
    expect(
        plan.decision == "PLAN" and plan.data.get("side_effects") == [],
        f"read-only plan: decision={plan.decision!r}, side_effects={plan.data.get('side_effects')!r}",
    )

    # Ensure the request-parser boundary remains importable and strict.
    try:
        parse_plan_request({"goal": "", "done_criteria": []})
        parser_ok = False
    except ValueError:
        parser_ok = True
    expect(parser_ok, "request parser accepted an invalid empty request")

    passed = total - len(failures)
    print(f"target probe: {passed}/{total} checks passed")
    for failure in failures:
        print(f"FAIL {failure}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
