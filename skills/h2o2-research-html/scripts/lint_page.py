#!/usr/bin/env python3
"""Mechanical checks for a research reading page.

Judgment that stays in SKILL.md: whether a diagram is warranted, whether a
relation is proposed or observed, and whether the first screen answers the
question. This script only checks what the file itself can prove.
"""
import argparse
import re
import sys
from pathlib import Path

BODY_MIN_PX = 16

REMOTE_RE = re.compile(
    r"<script\b[^>]*\bsrc\s*=\s*['\"]https?://"
    r"|<link\b[^>]*\bhref\s*=\s*['\"]https?://"
    r"|<img\b[^>]*\bsrc\s*=\s*['\"]https?://"
    r"|@import\s+(?:url\()?['\"]?https?://"
    r"|url\(\s*['\"]?https?://",
    re.I,
)
CDN_RE = re.compile(
    r"fonts\.googleapis|fonts\.gstatic|cdn\.jsdelivr|unpkg\.com|cdnjs\.cloudflare|ajax\.googleapis",
    re.I,
)


def lint(html):
    errors = []
    if REMOTE_RE.search(html) or CDN_RE.search(html):
        errors.append("page loads a remote stylesheet, script, image, or font")
    if re.search(r"\.innerHTML\s*=", html):
        errors.append("use textContent for untrusted text")
    figures = len(re.findall(r"<figure\b", html, re.I))
    if figures > 1:
        errors.append(f"{figures} figure elements; keep at most one primary visual")
    for index, svg in enumerate(re.findall(r"<svg\b.*?</svg>", html, re.I | re.S), start=1):
        if "<title" not in svg.lower() and "aria-labelledby" not in svg.lower():
            errors.append(f"svg {index} needs a title or aria-labelledby")
    body = _body_font(html)
    if body is None or body < BODY_MIN_PX:
        errors.append(f"body font-size must be at least {BODY_MIN_PX}px")
    return errors


def _body_font(html):
    match = re.search(r"body\s*\{([^}]*)\}", html)
    if not match:
        return None
    block = match.group(1)
    sized = re.search(r"font-size:\s*(\d+(?:\.\d+)?)px", block)
    if sized:
        return float(sized.group(1))
    shorthand = re.search(r"font:\s*(\d+(?:\.\d+)?)px", block)
    if shorthand:
        return float(shorthand.group(1))
    return None


def main():
    parser = argparse.ArgumentParser(description="Lint an offline research HTML page")
    parser.add_argument("--input", required=True, type=Path)
    args = parser.parse_args()
    errors = lint(args.input.read_text(encoding="utf-8"))
    if errors:
        for item in errors:
            print("ERROR:", item)
        return 1
    print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
