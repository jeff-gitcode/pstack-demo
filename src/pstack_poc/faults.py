"""Opt-in fault registry used only by negative controls and regression demos."""

from __future__ import annotations

from .run_context import TargetOutput

FAULTS: tuple[str, ...] = ("wrong_outcome", "drop_human_gate", "accept_unverified")


def validate_fault(fault: str | None) -> None:
    if fault is not None and fault not in FAULTS:
        raise ValueError(f"Unknown fault {fault!r}; expected one of {FAULTS}")


def apply_terminal_fault(output: TargetOutput, fault: str | None) -> TargetOutput:
    """Apply a terminal output fault after normal computation."""
    if fault == "wrong_outcome":
        return TargetOutput(
            answer="WRONG: injected fault wrong_outcome.",
            decision="WRONG",
            data={"fault": fault, "original_decision": output.decision},
            tools_called=output.tools_called,
            plan=output.plan,
        )
    return output
