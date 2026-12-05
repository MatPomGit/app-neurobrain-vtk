import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from roadmap_progress import summarize, check_roadmap


class RoadmapTests(unittest.TestCase):
    def setUp(self):
        self.body = "\n".join(f"## M{i} Stage\n- [ ] M{i}.1 A\n- [ ] M{i}.2 B" for i in range(8))

    def test_current_roadmap_valid(self):
        self.assertEqual([], check_roadmap(ROOT))

    def test_progress(self):
        self.assertEqual(("PRE-M0", 0, 16), summarize(self.body)[:3])
        body = self.body.replace("- [ ] M2.1 A", "- [x] M2.1 A | evidence: https://github.com/example/lib/pull/1")
        self.assertEqual(("PRE-M0", 1, 16), summarize(body)[:3])
        for number, desc in ((1, "A"), (2, "B")):
            body = body.replace(f"- [ ] M0.{number} {desc}", f"- [x] M0.{number} {desc} | evidence: https://github.com/example/lib/issues/1")
        self.assertEqual(("M0", 3, 16), summarize(body)[:3])

    def test_missing_evidence(self):
        with self.assertRaises(ValueError):
            summarize(self.body.replace("- [ ] M0.1", "- [x] M0.1"))

    def test_missing_stage(self):
        with self.assertRaises(ValueError):
            summarize(self.body.replace("## M7 ", "## M6 "))

    def test_duplicate_criterion(self):
        with self.assertRaises(ValueError):
            summarize(self.body.replace("M0.2 ", "M0.1 "))

    def test_layout(self):
        for name in (".github", "docs", "scripts", "site", "src", "tests"):
            self.assertTrue((ROOT / name).is_dir(), name)
        for name in ("AGENTS.md", "ROADMAP.md", "CHANGELOG.md", "README.md", "LICENSE"):
            self.assertTrue((ROOT / name).is_file(), name)
        for name in ("BACKLOG.md", "TODO.md"):
            self.assertFalse((ROOT / name).exists(), name)
