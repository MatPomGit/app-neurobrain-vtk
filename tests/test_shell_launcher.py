"""Check executable launcher from a different working directory without installing packages."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipIf(os.name == "nt", "POSIX launcher")
class ShellLauncherTests(unittest.TestCase):
    def test_executable_and_arguments(self):
        self.assertTrue(os.access(ROOT / "run.sh", os.X_OK))
        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory)
            app = tmp / "app with spaces"
            app.mkdir()
            shutil.copy2(ROOT / "run.sh", app / "run.sh")
            fake = tmp / "python3"
            fake.write_text('#!/bin/sh\nprintf "%s\\n" "$PWD" "$@"\nexit 7\n')
            fake.chmod(0o755)
            result = subprocess.run([str(app / "run.sh"), "--demo", "two words"], cwd=tmp,
                                    env={**os.environ, "PATH": str(tmp) + os.pathsep + os.environ["PATH"]},
                                    text=True, capture_output=True, timeout=10)
            self.assertEqual(result.returncode, 7)
            self.assertEqual(result.stdout.splitlines(), [str(app), "./run.py", "--demo", "two words"])
