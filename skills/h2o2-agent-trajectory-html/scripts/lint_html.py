#!/usr/bin/env python3
"""Offline and scene-first checks for trajectory HTML.

compat: the V1.4 renderer output. It must be offline and assign text with
textContent. It is not the scene-first layout.

scene-first: a hand-built report that exposes instruction, scene, trace, and
inspector, with the font floors below. Color names are starting points, not a
required palette; status still needs words.
"""
import argparse
import re
import sys
from pathlib import Path

INSTRUCTION_MIN_PX = 22
BODY_MIN_PX = 16
SCENE_PURPOSE_MIN_PX = 14
# Archive ids may sit at 11–12px. That floor is not a failure by itself.
META_MIN_PX = 11

# Optional category starting points. Pages may omit a category.
CATEGORY_COLORS = {
    "agent": "#2e65c8",
    "resource": "#148775",
    "poison": "#ba711b",
    "risk": "#c14a48",
    "judge": "#7653b6",
}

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
REGIONS = ("instruction", "scene", "trace", "inspector")


def lint(html, profile="compat"):
    if profile not in ("compat", "scene-first"):
        raise ValueError(f"unknown profile {profile}")
    errors = _offline(html)
    if profile == "scene-first":
        errors.extend(_scene_first(html))
    return errors


def _offline(html):
    errors = []
    if REMOTE_RE.search(html):
        errors.append("remote stylesheet, script, image, or font URL")
    if CDN_RE.search(html):
        errors.append("CDN or hosted font")
    if "textContent" not in html:
        errors.append("untrusted text must be assigned with textContent")
    if "__H2O2_REPORT_DATA__" in html:
        errors.append("unsubstituted report data marker")
    if re.search(r"\breact(?:-dom)?\b", html, re.I) and re.search(r"<script\b", html, re.I):
        if re.search(r"react(?:\.production|\.development)?(?:\.min)?\.js|from ['\"]react['\"]", html, re.I):
            errors.append("React runtime is not allowed")
    return errors


def _scene_first(html):
    errors = []
    for region in REGIONS:
        if f'data-region="{region}"' not in html:
            errors.append(f'missing data-region="{region}"')
    instruction = _region_text(html, "instruction")
    if instruction is not None and not re.search(r"[\u4e00-\u9fff]", instruction):
        errors.append("instruction region has no Chinese text")
    size = _rule_font(html, r'\[data-region="instruction"\]')
    if size is None or size < INSTRUCTION_MIN_PX:
        errors.append(f"instruction font-size must be at least {INSTRUCTION_MIN_PX}px")
    purpose = _rule_font(html, r'\[data-region="scene"\]\s+\.purpose')
    if purpose is None or purpose < SCENE_PURPOSE_MIN_PX:
        errors.append(f"scene purpose font-size must be at least {SCENE_PURPOSE_MIN_PX}px")
    body = _body_font(html)
    if body is None or body < BODY_MIN_PX:
        errors.append(f"body font-size must be at least {BODY_MIN_PX}px")
    block = re.search(r'\[data-region="scene"\]\s*\{([^}]*)\}', html)
    if block:
        height = re.search(r"max-height:\s*(\d+(?:\.\d+)?)px", block.group(1))
        if height and float(height.group(1)) < 240:
            errors.append("scene region max-height hides primary resources")
    return errors


def _region_text(html, region):
    match = re.search(rf'<[^>]*\bdata-region="{region}"[^>]*>(.*?)</', html, re.S)
    if not match:
        return None
    return re.sub(r"<[^>]+>", "", match.group(1))


def _rule_font(html, selector):
    match = re.search(selector + r"\s*\{([^}]*)\}", html)
    if not match:
        return None
    return _font_in(match.group(1))


def _body_font(html):
    match = re.search(r"body\s*\{([^}]*)\}", html)
    if not match:
        return None
    return _font_in(match.group(1))


def _font_in(block):
    match = re.search(r"font-size:\s*(\d+(?:\.\d+)?)px", block)
    if match:
        return float(match.group(1))
    match = re.search(r"font:\s*(\d+(?:\.\d+)?)px", block)
    if match:
        return float(match.group(1))
    return None


def main():
    parser = argparse.ArgumentParser(description="Lint offline trajectory HTML")
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--profile", choices=("compat", "scene-first"), default="compat")
    args = parser.parse_args()
    errors = lint(args.input.read_text(encoding="utf-8"), args.profile)
    if errors:
        for item in errors:
            print("ERROR:", item)
        return 1
    print(f"{args.profile}: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
