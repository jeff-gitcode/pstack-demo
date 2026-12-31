"""Application dispatch for catalog, plan, and verification requests."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from .catalog import catalog_summary, load_catalog
from .config import ensure_supported_mode, get_settings
from .domain import RequestError, parse_plan_request
from .faults import apply_terminal_fault, validate_fault
from .planner import build_plan
from .run_context import TargetOutput
from .verifier import verify_completion

TOOLS_CATALOG = ("load_catalog",)
TOOLS_PLAN = ("load_catalog", "route_playbook", "build_plan")
TOOLS_VERIFY = ("load_catalog", "route_playbook", "build_plan", "verify_completion")


def _clarify(reasons: list[str], *, action: str | None = None, tools: tuple[str, ...] = ()) -> TargetOutput:
    data: dict[str, object] = {
        "action": "clarify" if action is None else action,
        "reasons": reasons,
        "side_effects": [],
        "execution": {"mode": "deterministic", "external_calls": False},
    }
    return TargetOutput(
        answer="CLARIFY: " + "; ".join(reasons),
        decision="CLARIFY",
        data=data,
        tools_called=tools,
    )


def _answer_for(decision: str, data: Mapping[str, Any]) -> str:
    if decision == "CATALOG":
        counts = data["catalog"]["counts"]
        return (
            f"CATALOG: {counts['principles']} principles, {counts['playbooks']} playbooks, "
            f"{counts['skills']} skills, {counts['subagents']} subagents; valid."
        )
    if decision == "PLAN":
        playbook = data["playbook"]
        criteria = data["verification_contract"]["criteria"]
        return (
            f"PLAN: use the {playbook['title']} playbook with {len(data['principles'])} "
            f"principles, {len(data['skills'])} skills, and {len(criteria)} evidence requirements."
        )
    if decision == "PASS":
        verification = data["verification"]
        gate_required = verification["human_gate"]["required"]
        gate_text = "human gate approved" if gate_required else "no human gate required"
        return (
            f"PASS: {len(verification['criteria'])} done criteria verified; {gate_text}."
        )
    if decision == "BLOCK":
        gaps = data["verification"]["gaps"]
        summary = "; ".join(f"{gap['criterion']}: {gap['reason']}" for gap in gaps)
        return f"BLOCK: {len(gaps)} gap(s): {summary}"
    return "CLARIFY: request could not be processed."


def run_target(
    request: object,
    *,
    expected_tools: tuple[str, ...] | list[str] | None = None,
    expected_output: str | None = None,
    fault: str | None = None,
    mode: str | None = None,
    span_metrics: object | None = None,
) -> TargetOutput:
    """Process a catalog, plan, or verification request without side effects."""
    settings = get_settings()
    active_mode = mode or settings.mode
    ensure_supported_mode(active_mode)
    validate_fault(fault)

    if not isinstance(request, Mapping):
        return apply_terminal_fault(
            _clarify(["request must be a JSON object"]), fault
        )

    raw_action = request.get("action")
    if raw_action is not None and not isinstance(raw_action, str):
        return apply_terminal_fault(
            _clarify(["action must be a string when provided"]), fault
        )
    action = raw_action.strip().casefold() if isinstance(raw_action, str) else None

    if action == "catalog":
        catalog = load_catalog(settings.catalog_path)
        data = catalog_summary(catalog)
        output = TargetOutput(
            answer=_answer_for("CATALOG", data),
            decision="CATALOG",
            data=data,
            tools_called=TOOLS_CATALOG,
        )
        return apply_terminal_fault(output, fault)

    if action not in (None, "plan", "verify"):
        return apply_terminal_fault(
            _clarify([f"unsupported action {raw_action!r}; use catalog, plan, or verify"]), fault
        )

    effective_action = action or ("verify" if "completion" in request else "plan")
    catalog = load_catalog(settings.catalog_path)

    try:
        plan_request = parse_plan_request(request)
        if effective_action == "plan":
            data = build_plan(catalog, plan_request, fault=fault)
            step_names = tuple(str(step["name"]) for step in data["steps"])
            output = TargetOutput(
                answer=_answer_for("PLAN", data),
                decision="PLAN",
                data=data,
                tools_called=TOOLS_PLAN,
                plan=step_names,
            )
        else:
            if "completion" not in request:
                raise RequestError(["completion object is required for verification"])
            completion = request.get("completion")
            if not isinstance(completion, Mapping):
                raise RequestError(["completion must be an object"])
            decision, data = verify_completion(
                catalog, plan_request, completion, fault=fault
            )
            output = TargetOutput(
                answer=_answer_for(decision, data),
                decision=decision,
                data=data,
                tools_called=TOOLS_VERIFY,
            )
    except RequestError as exc:
        tools = TOOLS_VERIFY if effective_action == "verify" else TOOLS_PLAN
        output = _clarify(exc.reasons, action=effective_action, tools=tools)

    return apply_terminal_fault(output, fault)
