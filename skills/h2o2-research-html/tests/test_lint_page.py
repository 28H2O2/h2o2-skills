import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from lint_page import lint  # noqa: E402


class TestResearchLint(unittest.TestCase):
    def test_examples_pass(self):
        for name in ("openclaw-brief.html", "source-review.html"):
            html = (ROOT / "assets" / name).read_text(encoding="utf-8")
            self.assertEqual(lint(html), [], name)

    def test_second_figure_remote_font_and_untitled_svg_fail(self):
        html = """<!doctype html><style>body{font-size:12px}
        @import url(https://fonts.googleapis.com/css?family=A);</style>
        <figure></figure><figure></figure>
        <svg><rect width="1" height="1"/></svg>"""
        errors = lint(html)
        self.assertTrue(any("remote" in item or "font" in item for item in errors))
        self.assertTrue(any("figure" in item for item in errors))
        self.assertTrue(any("svg" in item for item in errors))
        self.assertTrue(any("16" in item for item in errors))


if __name__ == "__main__":
    unittest.main()
