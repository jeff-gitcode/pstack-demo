#!/usr/bin/env python3
"""Validate relative links, tables, code fences, and placeholders in Markdown."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {".git", ".venv", ".pytest_cache", "results", "__pycache__", "node_modules", ".gitnexus", ".codegraph", ".codegraph-wsl"}
GENERATED_SKILL_PREFIXES = {
    (".claude", "skills"),
    (".agents", "skills"),
    (".opencode", "skills"),
    (".copilot", "skills"),
}
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
PLACEHOLDER_RE = re.compile(r"\{\{|\}\}|\bTODO\b|\bTBD\b")
FENCE_RE = re.compile(r"^\s*(```|~~~)")


def _is_excluded(relative: Path) -> bool:
    if any(part in SKIP_DIRS for part in relative.parts):
        return True
    return len(relative.parts) >= 2 and tuple(relative.parts[:2]) in GENERATED_SKILL_PREFIXES


def markdown_files() -> list[Path]:
    files: list[Path] = []
    for path in ROOT.rglob("*.md"):
        if _is_excluded(path.relative_to(ROOT)):
            continue
        files.append(path)
    return sorted(files)


def split_cells(line: str) -> list[str]:
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", stripped)]


def validate_file(path: Path) -> list[str]:
    errors: list[str] = []
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    in_fence = False
    fence_start = 0

    for lineno, line in enumerate(lines, start=1):
        if FENCE_RE.match(line):
            if not in_fence:
                in_fence = True
                fence_start = lineno
            else:
                in_fence = False
            continue

        if not in_fence and PLACEHOLDER_RE.search(line):
            errors.append(f"{path.relative_to(ROOT)}:{lineno}: unresolved placeholder")

        if in_fence:
            continue

        for match in LINK_RE.finditer(line):
            raw_target = match.group(1).strip().split()[0].strip("<>")
            if (
                not raw_target
                or raw_target.startswith(("#", "http://", "https://", "mailto:", "tel:"))
                or raw_target.startswith("/")
            ):
                continue
            target = unquote(raw_target.split("#", 1)[0])
            if not target:
                continue
            resolved = (path.parent / target).resolve()
            if not resolved.exists():
                errors.append(
                    f"{path.relative_to(ROOT)}:{lineno}: broken link target {raw_target!r}"
                )

    if in_fence:
        errors.append(
            f"{path.relative_to(ROOT)}:{fence_start}: unclosed code fence"
        )

    table: list[tuple[int, str]] = []
    in_fence = False
    for lineno, line in enumerate(lines, start=1):
        if FENCE_RE.match(line):
            in_fence = not in_fence
            if table:
                errors.extend(_validate_table(path, table))
                table = []
            continue
        if in_fence:
            continue
        if line.strip().startswith("|") and "|" in line.strip()[1:]:
            table.append((lineno, line))
        else:
            if table:
                errors.extend(_validate_table(path, table))
                table = []
    if table:
        errors.extend(_validate_table(path, table))
    return errors


def _validate_table(path: Path, rows: list[tuple[int, str]]) -> list[str]:
    errors: list[str] = []
    header_lineno, header = rows[0]
    expected = len(split_cells(header))
    for lineno, row in rows[1:]:
        if len(split_cells(row)) != expected:
            errors.append(
                f"{path.relative_to(ROOT)}:{lineno}: table row has "
                f"{len(split_cells(row))} columns, expected {expected} "
                f"(table starts at line {header_lineno})"
            )
    return errors


def main() -> int:
    files = markdown_files()
    errors: list[str] = []
    for path in files:
        errors.extend(validate_file(path))
    if errors:
        for error in errors:
            print(f"FAIL {error}")
        print(f"markdown validation: {len(errors)} error(s) in {len(files)} files")
        return 1
    print(f"markdown validation: {len(files)} files passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
