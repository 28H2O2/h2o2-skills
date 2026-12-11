import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from blind import blind_text, blind_tree  # noqa: E402
from prune import keep_larger, median  # noqa: E402
from run_probes import llm_status, probe_scorecard  # noqa: E402


class TestPruneRule(unittest.TestCase):
    def test_margin_is_two_points(self):
        self.assertFalse(keep_larger([8, 8, 8], [7, 7, 7]))
        self.assertTrue(keep_larger([9, 9, 9], [7, 7, 7]))
        self.assertEqual(median([8, 9, 10]), 9)

    def test_tie_drops_the_larger_set(self):
        self.assertFalse(keep_larger([8, 8, 8], [8, 8, 8]))


class TestBlind(unittest.TestCase):
    def test_strips_sha_branch_and_notes(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "src"
            source.mkdir()
            (source / "NOTES.md").write_text("secret agent note\n", encoding="utf-8")
            (source / "report.html").write_text(
                "<p>built from abcdef1 on cursor/agent-text-audit-8e42</p>",
                encoding="utf-8",
            )
            dest = blind_tree(source, Path(tmp) / "blind")
            self.assertFalse((dest / "NOTES.md").exists())
            text = (dest / "report.html").read_text(encoding="utf-8")
            self.assertNotIn("abcdef1", text)
            self.assertNotIn("cursor/", text)
            self.assertIn("[sha]", text)
            self.assertIn("[branch]", text)
        self.assertEqual(blind_text("feat/split-h2o2-html-skills"), "[branch]")


class TestProbes(unittest.TestCase):
    def test_good_beats_bad_by_the_prune_margin(self):
        card = probe_scorecard()
        self.assertGreaterEqual(
            card["trajectory_good"]["score"],
            card["trajectory_bad"]["score"] + 2,
        )
        self.assertGreaterEqual(
            card["research_good"]["score"],
            card["research_bad"]["score"] + 2,
        )
        self.assertGreater(card["trajectory_good"]["score"], card["trajectory_compat"]["score"])
        self.assertEqual(card["trajectory_good"]["score"], 10)
        self.assertGreater(card["trajectory_bad"]["errors"], 0)

    def test_llm_replicates_are_not_invented(self):
        status = llm_status()
        self.assertEqual(status["status"], "not_run")
        self.assertNotIn("scores", status)
        raw = json.dumps(status)
        self.assertNotIn("median", raw)


if __name__ == "__main__":
    unittest.main()
