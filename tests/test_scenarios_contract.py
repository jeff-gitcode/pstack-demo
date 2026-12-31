"""Contract tests for the deterministic scenario set."""

from __future__ import annotations

import pytest

from evals.scenarios import all_scenarios, by_id


def test_scenario_ids_are_unique_and_complete() -> None:
    scenarios = all_scenarios()
    ids = [scenario.id for scenario in scenarios]
    assert len(ids) == len(set(ids))
    assert ids == [f"S{index}" for index in range(1, 12)]


def test_every_functional_requirement_maps_to_a_scenario() -> None:
    covered = {
        requirement
        for scenario in all_scenarios()
        for requirement in scenario.requirement_ids
    }
    required = {f"FR-0{index}" for index in range(1, 9)}
    assert required <= covered


@pytest.mark.parametrize("scenario", all_scenarios(), ids=lambda scenario: scenario.id)
def test_scenario_has_checks_and_metadata(scenario) -> None:
    assert scenario.expected_outcome in {"CATALOG", "PLAN", "CLARIFY", "PASS", "BLOCK"}
    assert scenario.checks
    assert scenario.metadata["layer"].startswith("deterministic")
    assert scenario.metadata["scenario"]


def test_unknown_scenario_id_raises_key_error() -> None:
    with pytest.raises(KeyError):
        by_id("S999")
