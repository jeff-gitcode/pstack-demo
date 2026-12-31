#!/usr/bin/env python3
"""Run the optional full local live-model workflow with deterministic gates preserved."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from pstack_poc.app import run_target  # noqa: E402
from pstack_poc.live import (  # noqa: E402
    LiveModelError,
    live_audit_completion,
    live_config,
    live_review_plan,
)

FEATURE_REQUEST = {
    "goal": "Implement CSV export for the report list with new behavior and tests",
    "done_criteria": ["offline tests pass", "example plan command exits zero"],
    "constraints": ["local-only"],
    "completion": {
        "claimed_done": True,
        "human_approved": False,
        "evidence": [
            {
                "criterion": "offline tests pass",
                "command": "uv run pytest -q",
                "exit_code": 0,
                "artifact": "results/final/pytest-output.txt",
            },
            {
                "criterion": "example plan command exits zero",
                "command": "uv run python -m pstack_poc plan --request data/examples/feature_plan.json",
                "exit_code": 0,
                "artifact": "results/final/feature-plan.json",
            },
        ],
    },
}


def main() -> int:
    started = time.monotonic()
    config = live_config()
    checks: list[dict[str, object]] = []
    try:
        plan_output = run_target(FEATURE_REQUEST)
        checks.append({"node": "plan", "decision": plan_output.decision})
        review = live_review_plan(plan_output.data)
        checks.append(
            {
                "node": "plan-reviewer",
                "model": review["model"],
                "latency_ms": review["latency_ms"],
                "schema_ok": True,
                "summary": review["structured"]["summary"],
            }
        )

        missing_request = json.loads(json.dumps(FEATURE_REQUEST))
        missing_request["completion"]["evidence"] = missing_request["completion"]["evidence"][:1]
        blocked = run_target(missing_request)
        audit = live_audit_completion(missing_request, blocked)
        checks.append(
            {
                "node": "evidence-auditor",
                "model": audit["model"],
                "latency_ms": audit["latency_ms"],
                "schema_ok": True,
                "deterministic_decision": blocked.decision,
                "missing_evidence": audit["structured"]["missing_evidence"],
            }
        )
        if blocked.decision != "BLOCK":
            raise RuntimeError("deterministic gate failed to block missing evidence")

        gated = run_target(
            {
                "goal": "Clean up disk by pruning stale worktrees after checking active chats",
                "done_criteria": ["disk usage before and after recorded"],
                "completion": {
                    "claimed_done": True,
                    "human_approved": False,
                    "evidence": [
                        {
                            "criterion": "disk usage before and after recorded",
                            "command": "df -h /",
                            "exit_code": 0,
                            "artifact": "results/df.txt",
                        }
                    ],
                },
            }
        )
        checks.append({"node": "human-gate", "decision": gated.decision})
        if gated.decision != "BLOCK":
            raise RuntimeError("deterministic human gate failed to block")

        passed = run_target(FEATURE_REQUEST)
        checks.append({"node": "verified-completion", "decision": passed.decision})
        if passed.decision != "PASS":
            raise RuntimeError("verified completion did not pass")

        passed_audit = live_audit_completion(FEATURE_REQUEST, passed)
        checks.append(
            {
                "node": "pass-auditor",
                "model": passed_audit["model"],
                "latency_ms": passed_audit["latency_ms"],
                "schema_ok": True,
                "deterministic_decision": passed.decision,
            }
        )
    except (LiveModelError, RuntimeError) as exc:
        print(f"live workflow FAIL: {exc}")
        return 1

    record = {
        "mode": "live",
        "model": config["model"],
        "duration_ms": int((time.monotonic() - started) * 1000),
        "checks": checks,
        "status": "passed",
    }
    out = ROOT / "results" / "live" / "workflow-record.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(record, indent=2))
    print("== live workflow passed ==")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
