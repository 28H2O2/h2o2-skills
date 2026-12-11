#!/usr/bin/env python3
"""Check that a submission-audit report keeps the template's section order.

What goes inside each section is a judgment. Missing or reordered headings
are not.
"""
import argparse
import sys
from pathlib import Path

HEADINGS = (
    "## 0. 活跃文件清单（请作者先核对）",
    "## 1. 投稿风险结论",
    "## 2. 问题等级与证据定义",
    "## 3. P0 — 阻断投稿",
    "## 4. P1 — 重大问题",
    "## 5. P2 — 一般问题",
    "## 6. P3 — 语言、术语与排版",
    "## 7. 论断对齐检查",
    "## 8. 外部事实与投稿合规核验",
    "## 9. 必须生成的数据复算包（建议作者执行）",
    "## 10. 投稿前验收清单",
    "## 11. 会议特定格式检查（请作者自行收口）",
    "## 12. 最终评价",
)


def check(text):
    found = [line.strip() for line in text.splitlines() if line.startswith("## ")]
    errors = []
    positions = []
    for heading in HEADINGS:
        if heading not in found:
            errors.append(f"missing heading: {heading}")
        else:
            positions.append(found.index(heading))
    if positions != sorted(positions):
        errors.append("headings are out of order")
    return errors


def main():
    parser = argparse.ArgumentParser(description="Check audit report section order")
    parser.add_argument("--input", required=True, type=Path)
    args = parser.parse_args()
    errors = check(args.input.read_text(encoding="utf-8"))
    if errors:
        for item in errors:
            print("ERROR:", item)
        return 1
    print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
