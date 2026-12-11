#!/usr/bin/env python3
"""Desk-check active LaTeX for markers a regex can actually see.

Identity leaks in prose, self-citations, and log font warnings are not
decided here. \\newcommand is not treated as a review macro.
"""
import argparse
import json
import sys
from pathlib import Path

from active_sources import active_text, classify

PATTERNS = (
    ("unresolved_ref", r"\?\?"),
    ("placeholder_sec", r"Sec\.(?:xx|XX)\b"),
    ("review_macro", r"\\(?:TODO|sout|revise)\b"),
    ("anonymous_placeholder", r"Anonymous Authors"),
)
LABEL = r"\\label\{([^}]+)\}"


def scan_text(text, filename="<text>"):
    import re

    cleaned = active_text(text)
    findings = []
    for name, pattern in PATTERNS:
        for match in re.finditer(pattern, cleaned):
            findings.append({"file": filename, "kind": name, "match": match.group(0)})
    return findings


def scan_tree(root, entry="main.tex"):
    import re

    report = classify(root, entry)
    findings = []
    labels = {}
    root = Path(root)
    for rel in report["active"] + report["conditional"]:
        path = root / rel
        if not path.is_file():
            continue
        text = active_text(path.read_text(encoding="utf-8", errors="replace"))
        findings.extend(scan_text(text, rel))
        for match in re.finditer(LABEL, text):
            labels.setdefault(match.group(1), []).append(rel)
    for label, files in sorted(labels.items()):
        if len(files) > 1:
            findings.append({"file": ", ".join(files), "kind": "duplicate_label", "match": label})
    return {"findings": findings, "sources": report}


def main():
    parser = argparse.ArgumentParser(description="Scan active LaTeX for mechanical hygiene issues")
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--entry", default="main.tex")
    args = parser.parse_args()
    report = scan_tree(args.root, args.entry)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if report["findings"] or report["sources"]["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
