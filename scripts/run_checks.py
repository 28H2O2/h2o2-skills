#!/usr/bin/env python3
"""Run the mechanical checks. Browser and LLM ablations are not included."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUITES = (
    "skills/h2o2-agent-trajectory-html/tests",
    "skills/h2o2-research-design-html/tests",
    "skills/h2o2-research-html/tests",
    "skills/h2o2-paper-submission-audit/tests",
    "eval/ablation",
)


def main():
    for suite in SUITES:
        print(f"== {suite}")
        result = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", suite, "-q"],
            cwd=ROOT,
        )
        if result.returncode != 0:
            return result.returncode
    print("== eval/ablation/run_probes.py")
    result = subprocess.run([sys.executable, "eval/ablation/run_probes.py"], cwd=ROOT)
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
