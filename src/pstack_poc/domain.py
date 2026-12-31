"""Typed domain model for the pstack catalog and task requests."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Mapping

EXPECTED_COUNTS: dict[str, int] = {
    "principles": 24,
    "playbooks": 22,
    "skills": 60,
    "subagents": 2,
}

REQUIRED_EVIDENCE_FIELDS: tuple[str, ...] = ("command", "exit_code", "artifact")
EVIDENCE_POLICY = (
    "PASS requires every done criterion to have at least one complete evidence entry "
    "(non-empty command, integer exit_code == 0, non-empty artifact), no failing or "
    "malformed evidence for that criterion, and approval for any required human gate."
)


class CatalogError(ValueError):
    """The local catalog is unreadable or violates the catalog contract."""


class RequestError(ValueError):
    """A request needs clarification before it can be planned or verified."""

    def __init__(self, reasons: list[str]) -> None:
        self.reasons = reasons
        super().__init__("; ".join(reasons))


@dataclass(frozen=True)
class Principle:
    id: str
    skill: str
    name: str
    apply_when: str


@dataclass(frozen=True)
class Playbook:
    id: str
    title: str
    purpose: str
    source_path: str
    triggers: tuple[str, ...]
    skills: tuple[str, ...]
    principles: tuple[str, ...]
    subagent: str
    checkpoints: tuple[str, ...]
    human_gate: bool


@dataclass(frozen=True)
class Subagent:
    id: str
    name: str
    role: str


@dataclass(frozen=True)
class Catalog:
    provenance: dict[str, str]
    counts: dict[str, int]
    principles: tuple[Principle, ...]
    playbooks: tuple[Playbook, ...]
    skills: tuple[str, ...]
    subagents: tuple[Subagent, ...]
    source_path: str

    def playbook(self, playbook_id: str) -> Playbook | None:
        return next((p for p in self.playbooks if p.id == playbook_id), None)

    def principle(self, principle_id: str) -> Principle | None:
        return next((p for p in self.principles if p.id == principle_id), None)

    def subagent(self, subagent_id: str) -> Subagent | None:
        return next((s for s in self.subagents if s.id == subagent_id), None)


@dataclass(frozen=True)
class PlanRequest:
    goal: str
    done_criteria: tuple[str, ...]
    constraints: tuple[str, ...]
    playbook_override: str | None


def normalize_text(value: object) -> str:
    """Collapse whitespace for boundary text values."""
    return re.sub(r"\s+", " ", value).strip() if isinstance(value, str) else ""


def normalize_criterion(value: object) -> str:
    """Normalize a done criterion for exact matching across request sections."""
    return normalize_text(value).casefold()


def parse_plan_request(request: Mapping[str, Any]) -> PlanRequest:
    """Validate the plan-facing portion of a request at the boundary."""
    reasons: list[str] = []

    goal = normalize_text(request.get("goal"))
    if not goal:
        reasons.append("goal must be a non-empty string")

    raw_criteria = request.get("done_criteria")
    criteria: list[str] = []
    seen: set[str] = set()
    if not isinstance(raw_criteria, list) or not raw_criteria:
        reasons.append("done_criteria must be a non-empty list of strings")
    else:
        for index, item in enumerate(raw_criteria):
            text = normalize_text(item)
            if not text:
                reasons.append(f"done_criteria[{index}] must be a non-empty string")
                continue
            key = normalize_criterion(text)
            if key not in seen:
                seen.add(key)
                criteria.append(text)

    raw_constraints = request.get("constraints", [])
    constraints: list[str] = []
    if raw_constraints is None:
        raw_constraints = []
    if not isinstance(raw_constraints, list):
        reasons.append("constraints must be a list of strings when provided")
    else:
        for index, item in enumerate(raw_constraints):
            text = normalize_text(item)
            if not text:
                reasons.append(f"constraints[{index}] must be a non-empty string")
            else:
                constraints.append(text)

    raw_override = request.get("playbook")
    override: str | None = None
    if raw_override is not None:
        override = normalize_text(raw_override)
        if not override:
            reasons.append("playbook override must be a non-empty string when provided")

    if reasons:
        raise RequestError(reasons)
    return PlanRequest(
        goal=goal,
        done_criteria=tuple(criteria),
        constraints=tuple(constraints),
        playbook_override=override,
    )
