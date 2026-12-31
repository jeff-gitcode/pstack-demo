"""Fast smoke checks for the pstack POC."""

from __future__ import annotations

from evals.adapter import make_case_for
from evals.checks import evaluate_case
from evals.scenarios import by_id


def test_smoke_plan() -> None:
    case, _ = make_case_for(by_id("S1"))
    assert evaluate_case(case).passed


def test_smoke_verify() -> None:
    case, _ = make_case_for(by_id("S6"))
    assert evaluate_case(case).passed


def test_smoke_catalog() -> None:
    case, _ = make_case_for(by_id("S11"))
    assert evaluate_case(case).passed
