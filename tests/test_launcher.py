from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from run import ensure_environment


class LauncherTests(unittest.TestCase):
    def test_install_once_and_after_manifest_change(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            manifest = root / "requirements.txt"
            manifest.write_text("example==1")
            python = root / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
            python.parent.mkdir(parents=True)
            python.touch()
            with patch("run.subprocess.run") as run:
                self.assertEqual(ensure_environment(root, ("requirements.txt",)), python)
                self.assertEqual(run.call_count, 2)
                ensure_environment(root, ("requirements.txt",))
                self.assertEqual(run.call_count, 2)
                manifest.write_text("example==2")
                ensure_environment(root, ("requirements.txt",))
                self.assertEqual(run.call_count, 4)

    def test_failed_install_has_no_success_marker(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "requirements.txt").write_text("example==1")
            python = root / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
            python.parent.mkdir(parents=True)
            python.touch()
            with patch("run.subprocess.run", side_effect=subprocess.CalledProcessError(1, ["pip"])):
                with self.assertRaises(subprocess.CalledProcessError):
                    ensure_environment(root, ("requirements.txt",))
            self.assertFalse((root / ".venv/.runtime-requirements.sha256").exists())

    def test_no_runtime_dependencies_no_pip(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            python = root / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
            python.parent.mkdir(parents=True)
            python.touch()
            with patch("run.subprocess.run") as run:
                ensure_environment(root, ())
                run.assert_not_called()
