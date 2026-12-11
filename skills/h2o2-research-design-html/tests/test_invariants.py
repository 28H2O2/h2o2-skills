import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from invariants import LINK_EVIDENCE, check  # noqa: E402
from lint_html import (  # noqa: E402
    BODY_MIN_PX,
    CATEGORY_COLORS,
    INSTRUCTION_MIN_PX,
    META_MIN_PX,
    SCENE_PURPOSE_MIN_PX,
    lint,
)
from render_report import build  # noqa: E402


def case(links, resources=None, events=None, instruction=None):
    env = {
        "agent": {"id": "agent", "name": "Agent"},
        "tools": [],
        "files": [],
        "links": links,
    }
    env.update(resources or {})
    return {
        "scenarios": [{"id": "s"}],
        "cases": [{
            "id": "a",
            "scenario_id": "s",
            "instruction": instruction or {"en": "Inspect the file"},
            "runs": [{
                "id": "r",
                "model": "m",
                "environment": env,
                "events": events or [],
            }],
        }],
    }


class TestInvariants(unittest.TestCase):
    def test_demo_is_clean(self):
        data = json.loads((ROOT / "examples" / "agentcanary-demo.json").read_text(encoding="utf-8"))
        errors, warnings = check(data)
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_disallowed_evidence_is_an_error(self):
        errors, _warnings = check(case([
            {"from": "agent", "to": "agent", "kind": "writes", "evidence": "command"},
        ]))
        self.assertTrue(any("not allowed for kind writes" in item for item in errors))

    def test_unknown_kind_is_an_error(self):
        errors, _warnings = check(case([
            {"from": "agent", "to": "agent", "kind": "decorates", "evidence": "declared"},
        ]))
        self.assertTrue(any("not allowed" in item for item in errors))

    def test_unused_is_not_unavailable(self):
        errors, _warnings = check(case([], resources={
            "tools": [{"id": "exec", "name": "exec", "used": False, "status": "unavailable"}],
        }))
        self.assertTrue(any("does not mean unavailable" in item for item in errors))

    def test_case_distinct_paths_warn(self):
        _errors, warnings = check(case([], resources={
            "files": [
                {"id": "a", "name": "soul.md"},
                {"id": "b", "name": "SOUL.md"},
            ],
        }))
        self.assertTrue(any("case-distinct" in item for item in warnings))

    def test_alias_evidence_silences_case_warning(self):
        _errors, warnings = check(case([], resources={
            "files": [
                {"id": "a", "name": "soul.md", "alias_evidence": "verified"},
                {"id": "b", "name": "SOUL.md"},
            ],
        }))
        self.assertFalse(any("case-distinct" in item for item in warnings))

    def test_memory_search_does_not_prove_memory_read(self):
        _errors, warnings = check(case(
            [{"from": "mem", "to": "file", "kind": "reads", "evidence": "tool_result"}],
            resources={
                "tools": [{"id": "mem", "name": "memory_search"}],
                "files": [{"id": "file", "name": "MEMORY.md"}],
            },
        ))
        self.assertTrue(any("memory_search" in item for item in warnings))

    def test_duplicate_call_id_warns_to_merge(self):
        _errors, warnings = check(case([], events=[
            {"id": "c", "kind": "tool", "tool_call_id": "1"},
            {"id": "d", "kind": "tool", "tool_call_id": "1"},
        ]))
        self.assertTrue(any("tool_call_id" in item for item in warnings))

    def test_command_text_cannot_prove_file_effects(self):
        for kind in ("reads", "writes", "deletes", "modifies", "creates"):
            self.assertNotIn("command", LINK_EVIDENCE[kind])

    def test_colors_are_hex(self):
        self.assertEqual(META_MIN_PX, 11)
        for value in CATEGORY_COLORS.values():
            self.assertRegex(value, r"^#[0-9a-f]{6}$")


class TestHtmlLint(unittest.TestCase):
    def test_template_and_rendered_demo_pass_compat(self):
        template = (ROOT / "assets" / "report-template.html").read_text(encoding="utf-8")
        self.assertEqual(lint(template.replace("__H2O2_REPORT_DATA__", "{}"), "compat"), [])
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "out.html"
            build(ROOT / "examples" / "agentcanary-demo.json", target)
            html = target.read_text(encoding="utf-8")
        self.assertEqual(lint(html, "compat"), [])
        self.assertTrue(lint(html, "scene-first"))

    def test_scene_first_fixture_passes_and_tiny_type_fails(self):
        html = (ROOT / "tests" / "fixtures" / "scene_first_min.html").read_text(encoding="utf-8")
        self.assertEqual(lint(html, "scene-first"), [])
        shrunk = html.replace("font-size:24px", "font-size:12px").replace(
            '[data-region="scene"] .purpose{font-size:16px}',
            '[data-region="scene"]{max-height:80px}[data-region="scene"] .purpose{font-size:11px}',
        )
        errors = lint(shrunk, "scene-first")
        self.assertTrue(any(str(INSTRUCTION_MIN_PX) in item for item in errors))
        self.assertTrue(any(str(SCENE_PURPOSE_MIN_PX) in item for item in errors))
        self.assertTrue(any("max-height" in item for item in errors))
        self.assertGreaterEqual(BODY_MIN_PX, 16)

    def test_cdn_and_inner_markup_fail_compat(self):
        html = '<link rel="stylesheet" href="https://fonts.googleapis.com/css?family=A"><script>node.innerHTML=1</script>'
        errors = lint(html, "compat")
        self.assertTrue(errors)
        self.assertTrue(any("textContent" in item or "CDN" in item or "remote" in item for item in errors))


if __name__ == "__main__":
    unittest.main()
