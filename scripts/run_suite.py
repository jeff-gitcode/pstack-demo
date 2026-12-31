#!/usr/bin/env python3
"""Run all deterministic scenarios and optionally export the run record."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from evals.runner import run_suite  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Run deterministic pstack POC scenarios.")
    parser.add_argument("--export", help="Path to write the JSON run export")
    parser.add_argument(
        "--fault",
        default=os.getenv("DEMO_FAULT") or None,
        help="Optional opt-in fault name (defaults to DEMO_FAULT)",
    )
    args = parser.parse_args()

    record = run_suite(fault=args.fault, output_path=args.export)
    print(
        json.dumps(
            {
                "fault": record["fault"],
                "summary": record["summary"],
                "export": args.export,
            },
            indent=2,
        )
    )
    return 0 if record["summary"]["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
