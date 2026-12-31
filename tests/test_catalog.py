"""Tests for catalog parsing, integrity, and provenance."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from pstack_poc.catalog import catalog_summary, load_catalog, parse_catalog
from pstack_poc.domain import EXPECTED_COUNTS, CatalogError

ROOT = Path(__file__).resolve().parents[1]


def test_repository_catalog_loads_and_matches_counts() -> None:
    catalog = load_catalog(ROOT / "data" / "pstack_catalog.json")
    assert catalog.counts == EXPECTED_COUNTS
    assert len(catalog.principles) == 24
    assert len(catalog.playbooks) == 22
    assert len(catalog.skills) == 60
    assert len(catalog.subagents) == 2


def test_catalog_contains_provenance_and_expected_human_gates(catalog) -> None:
    assert catalog.provenance["upstream_commit"] == "dc8edf6e5e0dcff3bfd5ab6e4390916df0ad0c44"
    assert "mp.weixin.qq.com" in catalog.provenance["article_url"]
    gates = {playbook.id for playbook in catalog.playbooks if playbook.human_gate}
    assert gates == {"autopilot-full", "autopilot-stack", "shipping", "worktree-cleanup"}


@pytest.mark.parametrize("key", list(EXPECTED_COUNTS))
def test_actual_count_mismatch_is_rejected(raw_catalog, key) -> None:
    broken = copy.deepcopy(raw_catalog)
    broken[key] = broken[key][:-1]
    with pytest.raises(CatalogError, match="do not match required counts"):
        parse_catalog(broken)


def test_declared_count_mismatch_is_rejected(raw_catalog) -> None:
    broken = copy.deepcopy(raw_catalog)
    broken["counts"]["skills"] = 59
    with pytest.raises(CatalogError, match="declared counts"):
        parse_catalog(broken)


@pytest.mark.parametrize(
    ("mutation", "message"),
    [
        (lambda raw: raw["playbooks"][0]["skills"].append("no-such-skill"), "unknown skill"),
        (lambda raw: raw["playbooks"][0]["principles"].append("no-such-principle"), "unknown principle"),
        (lambda raw: raw["playbooks"][0].__setitem__("subagent", "no-such-agent"), "unknown subagent"),
        (lambda raw: raw["principles"][0].__setitem__("skill", "no-such-skill"), "unknown skill"),
    ],
)
def test_unknown_references_are_rejected(raw_catalog, mutation, message) -> None:
    broken = copy.deepcopy(raw_catalog)
    mutation(broken)
    with pytest.raises(CatalogError, match=message):
        parse_catalog(broken)


@pytest.mark.parametrize(
    ("collection", "message"),
    [
        ("principles", "duplicate principle"),
        ("playbooks", "duplicate playbook"),
        ("skills", "duplicate skill"),
        ("subagents", "duplicate subagent"),
    ],
)
def test_duplicate_ids_are_rejected(raw_catalog, collection, message) -> None:
    broken = copy.deepcopy(raw_catalog)
    broken[collection][1]["id"] = broken[collection][0]["id"]
    with pytest.raises(CatalogError, match=message):
        parse_catalog(broken)


def test_missing_provenance_field_is_rejected(raw_catalog) -> None:
    broken = copy.deepcopy(raw_catalog)
    del broken["provenance"]["upstream_commit"]
    with pytest.raises(CatalogError, match="provenance.upstream_commit"):
        parse_catalog(broken)


def test_missing_catalog_file_is_rejected(tmp_path) -> None:
    with pytest.raises(CatalogError, match="cannot read catalog"):
        load_catalog(tmp_path / "missing.json")


def test_invalid_catalog_json_is_rejected(tmp_path) -> None:
    path = tmp_path / "bad.json"
    path.write_text("{not json", encoding="utf-8")
    with pytest.raises(CatalogError, match="not valid JSON"):
        load_catalog(path)


def test_catalog_summary_reports_counts_and_no_external_calls(catalog) -> None:
    summary = catalog_summary(catalog)
    assert summary["valid"] is True
    assert summary["catalog"]["counts"] == EXPECTED_COUNTS
    assert summary["execution"] == {"mode": "deterministic", "external_calls": False}
    assert sorted(summary["catalog"]["human_gate_playbooks"]) == [
        "autopilot-full",
        "autopilot-stack",
        "shipping",
        "worktree-cleanup",
    ]
