#!/usr/bin/env python3
"""Probe the optional local Ollama live path without weakening deterministic gates."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from pstack_poc.app import run_target  # noqa: E402
from pstack_poc.live import LiveModelError, list_local_models, live_config, live_review_plan  # noqa: E402

FEATURE_REQUEST = {
    "goal": "Implement CSV export for the report list with new behavior and tests",
    "done_criteria": ["CSV export matches the documented columns", "report list still loads"],
    "constraints": ["local-only"],
}


def main() -> int:
    failures: list[str] = []
    checks: list[str] = []

    def expect(condition: bool, message: str) -> None:
        (checks if condition else failures).append(message)

    config = live_config()
    try:
        models = list_local_models()
        expect(config["model"] in models, f"local model {config['model']!r} present in Ollama ({len(models)} models)")
    except LiveModelError as exc:
        print(f"live probe: 0 checks; {exc}")
        return 1

    plan_output = run_target(FEATURE_REQUEST)
    plan = plan_output.data
    try:
        review = live_review_plan(plan)
        expect(review["model"] == config["model"], f"model reported {review['model']}")
        expect(review["structured"]["proceed"] is bool(review["structured"]["proceed"]), "proceed is boolean")
        expect(len(review["structured"]["risks"]) >= 1, "risks array non-empty")
        expect(len(review["structured"]["verification_focus"]) >= 1, "verification_focus array non-empty")
        print(
            f"live review: model={review['model']} latency_ms={review['latency_ms']} "
            f"eval_count={review['eval_count']} summary={review['structured']['summary']!r}"
        )
    except LiveModelError as exc:
        expect(False, f"live review schema: {exc}")

    blocked = run_target(
        {
            **FEATURE_REQUEST,
            "completion": {
                "claimed_done": True,
                "human_approved": False,
                "evidence": [
                    {
                        "criterion": "CSV export matches the documented columns",
                        "command": "uv run pytest -q",
                        "exit_code": 0,
                        "artifact": "results/final/run_export.json",
                    }
                ],
            },
        }
    )
    expect(
        blocked.decision == "BLOCK"
        and blocked.data["verification"]["gaps"][0]["reason"] == "missing_evidence",
        "deterministic guard still BLOCKS missing evidence",
    )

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
    expect(
        gated.decision == "BLOCK"
        and gated.data["verification"]["gaps"][0]["reason"] == "human_approval_missing",
        "human gate still BLOCKS without explicit approval",
    )

    out = ROOT / "results" / "live" / "probe.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        json.dumps({"config": config, "passed": len(checks), "failed": len(failures), "failures": failures}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"live probe: {len(checks)}/{len(checks) + len(failures)} checks passed")
    for failure in failures:
        print(f"FAIL {failure}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
