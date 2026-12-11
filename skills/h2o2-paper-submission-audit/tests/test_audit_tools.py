import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from active_sources import classify  # noqa: E402
from hygiene import scan_tree  # noqa: E402
from report_shape import check  # noqa: E402

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "tex"


class TestActiveSources(unittest.TestCase):
    def test_chain_skips_comments_and_marks_conditionals(self):
        report = classify(FIXTURE, "main.tex")
        self.assertEqual(report["errors"], [])
        self.assertEqual(report["active"], ["main.tex", "intro.tex", "sections/body.tex", "missing.tex"])
        self.assertEqual(report["conditional"], ["maybe.tex"])
        self.assertEqual(report["missing"], ["missing.tex"])
        self.assertEqual(
            report["ignored"],
            ["dead.tex", "do_no_use/legacy.tex", "hidden.tex", "old.tex"],
        )


class TestHygiene(unittest.TestCase):
    def test_only_visible_markers_and_duplicate_labels(self):
        findings = scan_tree(FIXTURE)["findings"]
        kinds = [item["kind"] for item in findings]
        self.assertEqual(kinds.count("review_macro"), 1)
        self.assertEqual(kinds.count("unresolved_ref"), 1)
        self.assertIn("placeholder_sec", kinds)
        self.assertIn("anonymous_placeholder", kinds)
        self.assertIn("duplicate_label", kinds)
        self.assertNotIn("newcommand", "".join(item["match"] for item in findings))


class TestReportShape(unittest.TestCase):
    def test_template_has_every_heading_in_order(self):
        text = (ROOT / "references" / "report_template.md").read_text(encoding="utf-8")
        self.assertEqual(check(text), [])

    def test_missing_heading_fails(self):
        self.assertTrue(check("## 12. 最终评价\n## 0. 活跃文件清单（请作者先核对）\n"))


if __name__ == "__main__":
    unittest.main()
