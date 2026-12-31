#!/usr/bin/env python3
"""Create baseline, faulted, and reverted regression exports."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from evals.runner import run_suite  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Prepare regression comparison exports.")
    parser.add_argument("--out-dir", default="results/regression-demo")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    candidates = (
        ("baseline", None),
        ("faulted", "wrong_outcome"),
        ("reverted", None),
    )
    for name, fault in candidates:
        record = run_suite(fault=fault, output_path=out_dir / f"{name}.json")
        summary = record["summary"]
        print(f"{name}: {summary['passed']}/{summary['total']} passed (fault={fault})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
