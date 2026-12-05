from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

class LayoutTests(unittest.TestCase):
    def test_no_redundant_root_directories(self):
        for name in ("pages", "profiles", "reviews", "contracts"):
            self.assertFalse((ROOT / name).exists(), name)
        if (ROOT / "examples").exists():
            self.assertTrue(any(p.is_file() and p.name not in {"README.md", ".gitkeep"} for p in (ROOT / "examples").rglob("*")))
        self.assertTrue((ROOT / "site/index.md").is_file())
        self.assertTrue((ROOT / "config/events.schema.json").is_file())
        self.assertIn("site_dir: build/site", (ROOT / "mkdocs.yml").read_text())

if __name__ == "__main__":
    unittest.main()
