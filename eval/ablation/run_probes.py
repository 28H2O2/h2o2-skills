#!/usr/bin/env python3
"""Score the checked-in probe fixtures and state whether an LLM ablation ran.

This does not invent replicate scores. An external runner is required for the
3x3 agent ablation; set H2O2_AGENT_CMD only when that runner exists.
"""
import json
import os
import sys
from pathlib import Path

from score import score_research, score_trajectory

HERE = Path(__file__).resolve().parent
FIXTURES = HERE / "fixtures"


def probe_scorecard():
    return {
        "trajectory_good": score_trajectory(FIXTURES / "trajectory_good"),
        "trajectory_compat": score_trajectory(FIXTURES / "trajectory_compat"),
        "trajectory_bad": score_trajectory(FIXTURES / "trajectory_bad"),
        "research_good": score_research(FIXTURES / "research_good"),
        "research_bad": score_research(FIXTURES / "research_bad"),
    }


def llm_status():
    if os.environ.get("H2O2_AGENT_CMD"):
        return {
            "status": "not_started",
            "reason": "H2O2_AGENT_CMD is set, but this harness does not launch replicates itself.",
        }
    return {
        "status": "not_run",
        "reason": "No LLM CLI or API credential was available. Replicate scores were not fabricated.",
        "replicates_per_condition": 3,
        "conditions": ["A", "B", "C"],
    }


def main():
    card = {"probes": probe_scorecard(), "llm_ablation": llm_status()}
    good = card["probes"]["trajectory_good"]["score"]
    bad = card["probes"]["trajectory_bad"]["score"]
    research_gap = card["probes"]["research_good"]["score"] - card["probes"]["research_bad"]["score"]
    card["probe_gap_ok"] = good >= bad + 2 and research_gap >= 2
    print(json.dumps(card, ensure_ascii=False, indent=2))
    return 0 if card["probe_gap_ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
