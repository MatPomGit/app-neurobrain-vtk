"""Local external process adapter; no shell or automatic model downloads."""
import csv
import math
import os
import shutil
import signal
import subprocess
import time
from pathlib import Path


class Cancelled(RuntimeError):
    """User requested cancellation."""


def check_cancel(cancel):
    if cancel is not None and cancel.is_set():
        raise Cancelled("Anulowano zadanie")


def run_tool(command, timeout, cancel=None):
    check_cancel(cancel)
    try:
        with subprocess.Popen(command, stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL, start_new_session=True) as process:
            deadline = time.monotonic() + timeout
            try:
                while process.poll() is None:
                    check_cancel(cancel)
                    if time.monotonic() >= deadline:
                        raise RuntimeError("Przekroczono limit czasu narzędzia")
                    time.sleep(.1)
            finally:
                if process.poll() is None:
                    try:
                        os.killpg(process.pid, signal.SIGTERM)
                        process.wait(timeout=3)
                    except ProcessLookupError:
                        pass
                    except subprocess.TimeoutExpired:
                        try:
                            os.killpg(process.pid, signal.SIGKILL)
                        except ProcessLookupError:
                            pass
                        process.wait()
            if process.returncode:
                raise RuntimeError("Narzędzie zewnętrzne zakończyło się błędem")
    except OSError:
        raise RuntimeError("Nie można uruchomić narzędzia zewnętrznego") from None
    check_cancel(cancel)


def read_qc(path):
    """Return scores only, never subject identifiers; no invented thresholds."""
    try:
        with Path(path).open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.reader(stream)
            headers = next(reader)
            row = next(reader)
            if len(headers) != len(row) or next(reader, None) is not None:
                return {}
            scores = {}
            for key, value in zip(headers[1:], row[1:]):
                score = float(value)
                if not math.isfinite(score) or not 0 <= score <= 1:
                    return {}
                scores[key] = score
            return scores
    except (OSError, ValueError, StopIteration, csv.Error):
        return {}


def synthseg(source, workspace, *, cpu=True, robust=False, parc=False, threads=4, cancel=None, report=None):
    exe = shutil.which("mri_synthseg")
    if not exe:
        raise RuntimeError("Brak mri_synthseg. Zainstaluj FreeSurfer i skonfiguruj środowisko.")
    workspace = Path(workspace)
    output = workspace / "segmentation.nii.gz"
    command = [exe, "--i", str(source), "--o", str(output),
               "--vol", str(workspace / "volumes.csv"), "--qc", str(workspace / "qc.csv"),
               "--threads", str(max(1, min(int(threads), 16)))]
    if cpu:
        command.append("--cpu")
    if robust:
        command.append("--robust")
    if parc:
        command.append("--parc")
    run_tool(command, 7200, cancel)
    if not output.is_file():
        raise RuntimeError("SynthSeg nie zwrócił maski")
    if report is not None:
        report.update(qc=read_qc(workspace / "qc.csv"), backend="CPU" if cpu else "GPU",
                      robust=bool(robust), parc=bool(parc), engine="SynthSeg (wersja niezweryfikowana)")
    return output
