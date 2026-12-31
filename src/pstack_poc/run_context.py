"""Output and run-record contracts shared by the app, adapter, and runner."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class TargetOutput:
    answer: str
    decision: str
    data: dict[str, Any]
    tools_called: tuple[str, ...] = ()
    retrieval_context: tuple[str, ...] | None = None
    context: tuple[str, ...] | None = None
    plan: tuple[str, ...] | None = None
    run_id: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "answer": self.answer,
            "decision": self.decision,
            "data": self.data,
            "tools_called": list(self.tools_called),
            "retrieval_context": list(self.retrieval_context) if self.retrieval_context else None,
            "context": list(self.context) if self.context else None,
            "plan": list(self.plan) if self.plan else None,
            "run_id": self.run_id,
        }


@dataclass
class RunRecord:
    scenario_id: str
    input: dict[str, Any]
    output: TargetOutput
    passed: bool | None = None
    score: float | None = None
    reason: str = ""
    metadata: dict[str, str] = field(default_factory=dict)
