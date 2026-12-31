#!/usr/bin/env python3
"""Compare two run exports; exit 1 when a regression is detected."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from pstack_poc.compare import compare_records  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Compare baseline and candidate runs.")
    parser.add_argument("baseline", help="Path to baseline run export JSON")
    parser.add_argument("candidate", help="Path to candidate run export JSON")
    parser.add_argument("--tolerance", type=float, default=0.05)
    args = parser.parse_args()

    baseline = json.loads(Path(args.baseline).read_text(encoding="utf-8"))
    candidate = json.loads(Path(args.candidate).read_text(encoding="utf-8"))
    regressions = compare_records(baseline, candidate, tolerance=args.tolerance)

    if regressions:
        print(
            f"REGRESSION: {len(regressions)} scenario(s) regressed "
            f"(tolerance={args.tolerance})"
        )
        for regression in regressions:
            print(f"  {json.dumps(regression, sort_keys=True)}")
        return 1

    print(f"OK: no regression (tolerance={args.tolerance})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
