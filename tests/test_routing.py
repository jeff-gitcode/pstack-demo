"""Tests for deterministic routing across all 22 pstack playbooks."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from pstack_poc.domain import RequestError
from pstack_poc.routing import route_playbook

ROUTE_PROBES = json.loads(
    (Path(__file__).resolve().parents[1] / "data" / "route_probes.json").read_text(
        encoding="utf-8"
    )
)


@pytest.mark.parametrize(("expected", "goal"), list(ROUTE_PROBES.items()))
def test_every_playbook_routes_from_an_unambiguous_goal(catalog, expected, goal) -> None:
    result = route_playbook(catalog, goal)
    assert result.playbook.id == expected
    assert result.selection == "trigger_match"
    assert result.matched_triggers


def test_manual_override_wins_without_trigger_match(catalog) -> None:
    result = route_playbook(catalog, "anything at all", override="bug-fix")
    assert result.playbook.id == "bug-fix"
    assert result.selection == "manual_override"
    assert result.matched_triggers == ()


def test_unknown_override_is_clarified(catalog) -> None:
    with pytest.raises(RequestError, match="unknown playbook"):
        route_playbook(catalog, "anything", override="does-not-exist")


def test_unmatched_goal_is_clarified(catalog) -> None:
    with pytest.raises(RequestError, match="no playbook matched"):
        route_playbook(catalog, "do something unspecified")


def test_tied_route_is_clarified(catalog) -> None:
    with pytest.raises(RequestError, match="ambiguous playbook match"):
        route_playbook(catalog, "bug refactor")


def test_specific_phrase_outranks_short_trigger(catalog) -> None:
    result = route_playbook(catalog, "Reproduce and fix the bug in retry logic")
    assert result.playbook.id == "bug-fix"
    assert result.matched_triggers[0] == "fix the bug"


def test_route_dict_exposes_playbook_metadata(catalog) -> None:
    payload = route_playbook(catalog, ROUTE_PROBES["feature"]).as_dict()
    assert payload["id"] == "feature"
    assert payload["title"]
    assert payload["checkpoints"]
    assert "matched_triggers" in payload
