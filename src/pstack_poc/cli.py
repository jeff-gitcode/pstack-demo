"""Command-line interface for the pstack workflow gate POC."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from .app import run_target
from .domain import CatalogError

EXIT_OK = 0
EXIT_ERROR = 1
EXIT_CLARIFY = 2
EXIT_BLOCK = 3


def _exit_code(decision: str) -> int:
    if decision in {"CATALOG", "PLAN", "PASS"}:
        return EXIT_OK
    if decision == "CLARIFY":
        return EXIT_CLARIFY
    if decision == "BLOCK":
        return EXIT_BLOCK
    return EXIT_ERROR


def _read_request(path: str) -> Any:
    request_path = Path(path)
    try:
        return json.loads(request_path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ValueError(f"cannot read request file {request_path}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"request file {request_path} is not valid JSON: {exc}") from exc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m pstack_poc",
        description="Deterministic pstack workflow planner and completion gate.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("catalog", help="validate and summarize the local pstack catalog")
    for name, help_text in (
        ("plan", "route a task request and produce a plan + evidence contract"),
        ("verify", "verify completion evidence and human gates"),
        ("run", "dispatch by request action or presence of completion"),
    ):
        sub = subparsers.add_parser(name, help=help_text)
        sub.add_argument("--request", required=True, help="path to a JSON request file")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "catalog":
            request: Any = {"action": "catalog"}
        else:
            request = _read_request(args.request)
            if args.command in {"plan", "verify"} and isinstance(request, dict):
                request = dict(request)
                request["action"] = args.command
        output = run_target(request)
    except (CatalogError, ValueError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return EXIT_ERROR

    print(json.dumps(output.to_dict(), ensure_ascii=False, indent=2, sort_keys=False))
    return _exit_code(output.decision)


if __name__ == "__main__":
    raise SystemExit(main())
