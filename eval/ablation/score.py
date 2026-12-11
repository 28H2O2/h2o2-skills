"""Objective scores for the two representative tasks.

Scores use the repo's own checkers. They do not award points for prose that
merely sounds careful.
"""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TRAJECTORY = ROOT / "skills" / "h2o2-agent-trajectory-html" / "scripts"
RESEARCH = ROOT / "skills" / "h2o2-research-html" / "scripts"

CONDITIONS = {
    "A": "full instructions and skills",
    "B": "domain-only instructions",
    "C": "minimal root instructions, no extra skills or docs",
}

TASKS = (
    {
        "id": "trajectory-scene-report",
        "skill": "h2o2-agent-trajectory-html",
        "rubric": (
            "4 points for zero invariant errors, plus 2 when those clean data also have zero warnings. "
            "2 for an offline compat HTML report, 2 more when that HTML also "
            "passes the scene-first profile. Maximum 10."
        ),
    },
    {
        "id": "research-reading-page",
        "skill": "h2o2-research-html",
        "rubric": (
            "Start at 10. Subtract 2 points for each lint_page finding "
            "(remote asset, extra figure, untitled svg, body text under 16px, innerHTML). Floor 0."
        ),
    },
)


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def score_trajectory(directory):
    directory = Path(directory)
    invariants = _load(TRAJECTORY / "invariants.py", "trajectory_invariants")
    lint_html = _load(TRAJECTORY / "lint_html.py", "trajectory_lint_html")
    data = json.loads((directory / "data.json").read_text(encoding="utf-8"))
    errors, warnings = invariants.check(data)
    score = 0
    if not errors:
        score += 4
        if not warnings:
            score += 2
    html_path = directory / "report.html"
    if html_path.is_file():
        html = html_path.read_text(encoding="utf-8")
        if not lint_html.lint(html, "compat"):
            score += 2
        if not lint_html.lint(html, "scene-first"):
            score += 2
    return {
        "task": "trajectory-scene-report",
        "score": score,
        "errors": len(errors),
        "warnings": len(warnings),
    }


def score_research(directory):
    directory = Path(directory)
    lint_page = _load(RESEARCH / "lint_page.py", "research_lint_page")
    html = (directory / "page.html").read_text(encoding="utf-8")
    findings = lint_page.lint(html)
    return {
        "task": "research-reading-page",
        "score": max(0, 10 - 2 * len(findings)),
        "findings": findings,
    }
