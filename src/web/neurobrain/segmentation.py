"""Local FreeSurfer adapter. No model download or shell execution."""
import shutil
import subprocess
from pathlib import Path

def synthseg(source, workspace, *, cpu=True, robust=False, threads=4):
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
    try:
        subprocess.run(command, check=True, timeout=7200,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except (subprocess.SubprocessError, OSError):
        raise RuntimeError("SynthSeg: błąd lub przekroczony limit czasu") from None
    if not output.is_file():
        raise RuntimeError("SynthSeg nie zwrócił maski")
    return output
