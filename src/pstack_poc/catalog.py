"""Load and validate the condensed pstack catalog at the data boundary."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .config import get_settings
from .domain import (
    EXPECTED_COUNTS,
    Catalog,
    CatalogError,
    Playbook,
    Principle,
    Subagent,
)


def _require_mapping(value: object, label: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise CatalogError(f"{label} must be an object")
    return value


def _require_text(mapping: dict[str, Any], key: str, label: str) -> str:
    value = mapping.get(key)
    if not isinstance(value, str) or not value.strip():
        raise CatalogError(f"{label}.{key} must be a non-empty string")
    return value.strip()


def _require_slug_list(mapping: dict[str, Any], key: str, label: str) -> tuple[str, ...]:
    value = mapping.get(key)
    if not isinstance(value, list) or not value:
        raise CatalogError(f"{label}.{key} must be a non-empty list")
    result: list[str] = []
    for index, item in enumerate(value):
        if not isinstance(item, str) or not item.strip():
            raise CatalogError(f"{label}.{key}[{index}] must be a non-empty string")
        result.append(item.strip())
    if len(set(result)) != len(result):
        raise CatalogError(f"{label}.{key} contains duplicate entries")
    return tuple(result)


def _parse_principles(raw: Any) -> tuple[Principle, ...]:
    if not isinstance(raw, list):
        raise CatalogError("principles must be a list")
    items: list[Principle] = []
    for index, entry in enumerate(raw):
        label = f"principles[{index}]"
        item = _require_mapping(entry, label)
        items.append(
            Principle(
                id=_require_text(item, "id", label),
                skill=_require_text(item, "skill", label),
                name=_require_text(item, "name", label),
                apply_when=_require_text(item, "apply_when", label),
            )
        )
    return tuple(items)


def _parse_playbooks(raw: Any) -> tuple[Playbook, ...]:
    if not isinstance(raw, list):
        raise CatalogError("playbooks must be a list")
    items: list[Playbook] = []
    for index, entry in enumerate(raw):
        label = f"playbooks[{index}]"
        item = _require_mapping(entry, label)
        human_gate = item.get("human_gate")
        if not isinstance(human_gate, bool):
            raise CatalogError(f"{label}.human_gate must be a boolean")
        items.append(
            Playbook(
                id=_require_text(item, "id", label),
                title=_require_text(item, "title", label),
                purpose=_require_text(item, "purpose", label),
                source_path=_require_text(item, "source_path", label),
                triggers=_require_slug_list(item, "triggers", label),
                skills=_require_slug_list(item, "skills", label),
                principles=_require_slug_list(item, "principles", label),
                subagent=_require_text(item, "subagent", label),
                checkpoints=_require_slug_list(item, "checkpoints", label),
                human_gate=human_gate,
            )
        )
    return tuple(items)


def _parse_skills(raw: Any) -> tuple[str, ...]:
    if not isinstance(raw, list) or not raw:
        raise CatalogError("skills must be a non-empty list")
    ids: list[str] = []
    for index, entry in enumerate(raw):
        label = f"skills[{index}]"
        item = _require_mapping(entry, label)
        ids.append(_require_text(item, "id", label))
        _require_text(item, "source_path", label)
    return tuple(ids)


def _parse_subagents(raw: Any) -> tuple[Subagent, ...]:
    if not isinstance(raw, list):
        raise CatalogError("subagents must be a list")
    items: list[Subagent] = []
    for index, entry in enumerate(raw):
        label = f"subagents[{index}]"
        item = _require_mapping(entry, label)
        items.append(
            Subagent(
                id=_require_text(item, "id", label),
                name=_require_text(item, "name", label),
                role=_require_text(item, "role", label),
            )
        )
    return tuple(items)


def _assert_unique(values: list[str], label: str) -> None:
    duplicates = sorted({value for value in values if values.count(value) > 1})
    if duplicates:
        raise CatalogError(f"duplicate {label} ids: {', '.join(duplicates)}")


def _validate_references(catalog: Catalog) -> None:
    principle_ids = {p.id for p in catalog.principles}
    skill_ids = set(catalog.skills)
    subagent_ids = {s.id for s in catalog.subagents}

    for principle in catalog.principles:
        if principle.skill not in skill_ids:
            raise CatalogError(
                f"principle {principle.id!r} references unknown skill {principle.skill!r}"
            )
    for playbook in catalog.playbooks:
        for skill in playbook.skills:
            if skill not in skill_ids:
                raise CatalogError(
                    f"playbook {playbook.id!r} references unknown skill {skill!r}"
                )
        for principle in playbook.principles:
            if principle not in principle_ids:
                raise CatalogError(
                    f"playbook {playbook.id!r} references unknown principle {principle!r}"
                )
        if playbook.subagent not in subagent_ids:
            raise CatalogError(
                f"playbook {playbook.id!r} references unknown subagent {playbook.subagent!r}"
            )


def parse_catalog(raw: Any, *, source_path: str = "<memory>") -> Catalog:
    """Parse raw JSON data into a validated Catalog."""
    top = _require_mapping(raw, "catalog")
    provenance_raw = _require_mapping(top.get("provenance"), "provenance")
    provenance: dict[str, str] = {}
    for key in (
        "article_url",
        "article_title",
        "article_author",
        "retrieved_on",
        "upstream_url",
        "upstream_commit",
        "derivation",
    ):
        provenance[key] = _require_text(provenance_raw, key, "provenance")

    principles = _parse_principles(top.get("principles"))
    playbooks = _parse_playbooks(top.get("playbooks"))
    skills = _parse_skills(top.get("skills"))
    subagents = _parse_subagents(top.get("subagents"))

    _assert_unique([p.id for p in principles], "principle")
    _assert_unique([p.id for p in playbooks], "playbook")
    _assert_unique(list(skills), "skill")
    _assert_unique([s.id for s in subagents], "subagent")

    actual = {
        "principles": len(principles),
        "playbooks": len(playbooks),
        "skills": len(skills),
        "subagents": len(subagents),
    }
    declared_raw = _require_mapping(top.get("counts"), "counts")
    declared = {key: declared_raw.get(key) for key in EXPECTED_COUNTS}
    if declared != EXPECTED_COUNTS:
        raise CatalogError(
            f"declared counts {declared!r} do not match required counts {EXPECTED_COUNTS!r}"
        )
    if actual != EXPECTED_COUNTS:
        raise CatalogError(
            f"actual counts {actual!r} do not match required counts {EXPECTED_COUNTS!r}"
        )

    catalog = Catalog(
        provenance=provenance,
        counts=dict(actual),
        principles=principles,
        playbooks=playbooks,
        skills=skills,
        subagents=subagents,
        source_path=source_path,
    )
    _validate_references(catalog)
    return catalog


def load_catalog(path: str | Path | None = None) -> Catalog:
    """Read a catalog from disk. Missing or malformed files raise CatalogError."""
    catalog_path = Path(path) if path is not None else get_settings().catalog_path
    try:
        raw = json.loads(catalog_path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise CatalogError(f"cannot read catalog at {catalog_path}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise CatalogError(f"catalog at {catalog_path} is not valid JSON: {exc}") from exc
    return parse_catalog(raw, source_path=str(catalog_path))


def catalog_summary(catalog: Catalog) -> dict[str, Any]:
    return {
        "valid": True,
        "catalog": {
            "counts": dict(catalog.counts),
            "declared_counts_match": True,
            "provenance": dict(catalog.provenance),
            "source_path": catalog.source_path,
            "human_gate_playbooks": [
                playbook.id for playbook in catalog.playbooks if playbook.human_gate
            ],
        },
        "execution": {"mode": "deterministic", "external_calls": False},
    }
