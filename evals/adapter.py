"""Adapter seam: scenario -> real target call -> deterministic evaluation case."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from evals.scenarios import Scenario
from pstack_poc.app import run_target
from pstack_poc.run_context import TargetOutput


@dataclass(frozen=True)
class EvaluationCase:
    input: dict[str, Any]
    actual_outcome: str
    expected_outcome: str
    actual_data: dict[str, Any]
    checks: dict[str, Any]
    tools_called: tuple[str, ...]
    requirement_ids: tuple[str, ...]


def make_case_for(
    scenario: Scenario, *, fault: str | None = None
) -> tuple[EvaluationCase, TargetOutput]:
    output = run_target(scenario.input, fault=fault)
    case = EvaluationCase(
        input=scenario.input,
        actual_outcome=output.decision,
        expected_outcome=scenario.expected_outcome,
        actual_data=output.data,
        checks=scenario.checks,
        tools_called=output.tools_called,
        requirement_ids=scenario.requirement_ids,
    )
    return case, output
