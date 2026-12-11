#!/usr/bin/env python3
"""Find the LaTeX files that are actually on the input chain.

Comments, comment environments, \\iffalse, and \\if0 are not active.
Other \\if... blocks stay in the chain and are marked conditional.
A file that exists but is never reached is ignored. This does not decide
whether an unknown conditional flag is true.
"""
import argparse
import json
import re
import sys
from pathlib import Path

TOKEN = re.compile(
    r"\\begin\{comment\}|\\end\{comment\}|\\iffalse\b|\\if0\b|\\fi\b|"
    r"\\if[a-zA-Z@]+|\\(?:input|include|subfile)\s*(?:\{([^}]*)\}|(\S+))"
)


def strip_comment(line):
    out = []
    for index, char in enumerate(line):
        if char == "%" and (index == 0 or line[index - 1] != "\\"):
            break
        out.append(char)
    return "".join(out)


def tex_name(raw):
    name = raw.strip().strip("{}")
    if not name.endswith(".tex"):
        name += ".tex"
    return name


def classify(root, entry="main.tex"):
    root = Path(root).resolve()
    active = []
    conditional = []
    missing = []
    errors = []
    seen = set()

    def walk(rel, inherited):
        rel = Path(rel).as_posix()
        if rel in seen:
            return
        path = (root / rel).resolve()
        try:
            path.relative_to(root)
        except ValueError:
            errors.append(f"{rel} escapes the paper root")
            return
        seen.add(rel)
        if inherited == "conditional":
            conditional.append(rel)
        else:
            active.append(rel)
        if not path.is_file():
            missing.append(rel)
            return
        stack = []
        for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
            line = strip_comment(raw)
            for match in TOKEN.finditer(line):
                token = match.group(0)
                if token == r"\begin{comment}":
                    stack.append("skip-comment")
                elif token == r"\end{comment}":
                    if stack and stack[-1] == "skip-comment":
                        stack.pop()
                    else:
                        errors.append(f"{rel}: unmatched end{{comment}}")
                elif token in (r"\iffalse", r"\if0"):
                    stack.append("skip-if")
                elif token == r"\fi":
                    if stack and stack[-1] in ("skip-if", "cond-if"):
                        stack.pop()
                    else:
                        errors.append(f"{rel}: unmatched fi")
                elif token.startswith(r"\if"):
                    stack.append("cond-if")
                else:
                    target = match.group(1) if match.group(1) is not None else match.group(2)
                    if target is None or _skipped(stack):
                        continue
                    child = str(Path(rel).parent / tex_name(target))
                    mode = "conditional" if inherited == "conditional" or _conditional(stack) else "active"
                    walk(child, mode)

    walk(entry, "active")
    reached = set(active) | set(conditional)
    ignored = []
    if root.is_dir():
        for path in sorted(root.rglob("*.tex")):
            rel = path.relative_to(root).as_posix()
            if rel not in reached:
                ignored.append(rel)
    return {
        "active": active,
        "conditional": conditional,
        "ignored": ignored,
        "missing": missing,
        "errors": errors,
    }


def _skipped(stack):
    return any(item.startswith("skip-") for item in stack)


def _conditional(stack):
    return any(item == "cond-if" for item in stack)


def active_text(text):
    """Return text that is neither commented nor inside a skipped block."""
    kept = []
    stack = []
    for raw in text.splitlines():
        line = strip_comment(raw)
        pieces = []
        cursor = 0
        for match in TOKEN.finditer(line):
            token = match.group(0)
            if not _skipped(stack):
                pieces.append(line[cursor:match.start()])
            cursor = match.end()
            if token == r"\begin{comment}":
                stack.append("skip-comment")
            elif token == r"\end{comment}" and stack and stack[-1] == "skip-comment":
                stack.pop()
            elif token in (r"\iffalse", r"\if0"):
                stack.append("skip-if")
            elif token == r"\fi" and stack and stack[-1] in ("skip-if", "cond-if"):
                stack.pop()
            elif token.startswith(r"\if"):
                stack.append("cond-if")
        if not _skipped(stack):
            pieces.append(line[cursor:])
        kept.append("".join(pieces))
    return "\n".join(kept)


def main():
    parser = argparse.ArgumentParser(description="List active LaTeX inputs")
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--entry", default="main.tex")
    args = parser.parse_args()
    report = classify(args.root, args.entry)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
