"""Run all deterministic scenarios and optionally export a comparable run record."""

from __future__ import annotations

import json
import platform
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from evals.adapter import make_case_for
from evals.checks import evaluate_case
from evals.scenarios import all_scenarios


def run_suite(
    *,
    fault: str | None = None,
    output_path: str | Path | None = None,
) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    for scenario in all_scenarios():
        case, _ = make_case_for(scenario, fault=fault)
        result = evaluate_case(case)
        rows.append(
            {
                "id": scenario.id,
                "input": case.input,
                "expected_outcome": case.expected_outcome,
                "actual_outcome": case.actual_outcome,
                "checks": case.checks,
                "actual_data": case.actual_data,
                "tools_called": list(case.tools_called),
                "passed": result.passed,
                "score": result.score,
                "reason": result.reason,
                "requirement_ids": list(case.requirement_ids),
            }
        )

    passed_count = sum(1 for row in rows if row["passed"])
    record: dict[str, Any] = {
        "run_id": uuid.uuid4().hex[:12],
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "mode": "deterministic",
        "fault": fault,
        "environment": {
            "python": platform.python_version(),
            "platform": platform.system(),
        },
        "scenarios": rows,
        "summary": {
            "total": len(rows),
            "passed": passed_count,
            "failed": len(rows) - passed_count,
        },
    }

    if output_path is not None:
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    return record
