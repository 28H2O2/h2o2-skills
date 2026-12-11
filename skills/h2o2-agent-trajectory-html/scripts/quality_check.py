#!/usr/bin/env python3
"""CLI for scripts/invariants.py.

Errors block render_report.py. Warnings are editorial and do not, by
themselves, prove a translation or a trace is true.
"""
import argparse
import json
from pathlib import Path

from invariants import check


def main():
    parser = argparse.ArgumentParser(description="Check trajectory JSON against scripts/invariants.py")
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--strict-warnings", action="store_true")
    parser.add_argument("--json", action="store_true", help="machine-readable report")
    args = parser.parse_args()
    errors, warnings = check(json.loads(args.input.read_text(encoding="utf-8")))
    if args.json:
        print(json.dumps({"errors": errors, "warnings": warnings}, ensure_ascii=False, indent=2))
    else:
        print(f"Semantic QA: {len(errors)} errors, {len(warnings)} warnings")
        for item in errors[:30]:
            print("ERROR:", item)
        for item in warnings[:30]:
            print("WARN: ", item)
        if len(errors) > 30 or len(warnings) > 30:
            print("... truncated; use --json for all")
    raise SystemExit(1 if errors or (args.strict_warnings and warnings) else 0)


if __name__ == "__main__":
    main()
