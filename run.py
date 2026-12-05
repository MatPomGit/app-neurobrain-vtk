"""One-command local launch; no global installation."""
from pathlib import Path
import hashlib
import os
import subprocess
import sys
import venv

ROOT = Path(__file__).resolve().parent
REQUIREMENTS = ()  # Add versioned runtime manifests, never requirements-ci.txt.
ENTRY = "src/desktop/example_cli.py"


def ensure_environment(root, manifests):
    if sys.version_info < (3, 11):
        raise RuntimeError("Python 3.11+ required")
    files = [root / name for name in manifests]
    fingerprint = hashlib.sha256()
    for path in files:
        fingerprint.update(path.name.encode() + b"\0" + path.read_bytes() + b"\0")
    expected = fingerprint.hexdigest()
    environment = root / ".venv"
    python = environment / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    marker = environment / ".runtime-requirements.sha256"
    if not python.is_file():
        venv.EnvBuilder(with_pip=bool(files)).create(environment)
    if not marker.is_file() or marker.read_text(encoding="ascii").strip() != expected:
        marker.unlink(missing_ok=True)
        if files:
            args = [str(python), "-m", "pip", "install", "--disable-pip-version-check"]
            for path in files:
                args.extend(["-r", str(path)])
            subprocess.run(args, cwd=root, check=True)
            subprocess.run([str(python), "-m", "pip", "check"], cwd=root, check=True)
        marker.write_text(expected + "\n", encoding="ascii")
    return python


def main():
    try:
        python = ensure_environment(ROOT, REQUIREMENTS)
        return subprocess.call([str(python), str(ROOT / ENTRY), *sys.argv[1:]], cwd=ROOT)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        print(f"Start failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
