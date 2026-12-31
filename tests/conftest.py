"""Shared fixtures for offline tests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from pstack_poc.catalog import parse_catalog
from pstack_poc.domain import Catalog

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def raw_catalog() -> dict:
    return json.loads((ROOT / "data" / "pstack_catalog.json").read_text(encoding="utf-8"))


@pytest.fixture
def catalog(raw_catalog: dict) -> Catalog:
    return parse_catalog(raw_catalog, source_path=str(ROOT / "data" / "pstack_catalog.json"))
