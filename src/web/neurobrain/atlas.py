"""Register a local hard-label atlas as a separate, explicitly inferred layer."""
import json
import os
from pathlib import Path
import numpy as np
import nibabel as nib
from .imaging import load_volume, display_grid, align_labels, validate_coverage
from .segmentation import run_tool, check_cancel

def atlas_names(path):
    if path is None:
        return {}
    if Path(path).stat().st_size > 65536:
        raise ValueError("Słownik atlasu przekracza 64 KiB")
    obj = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(obj, dict) or len(obj) > 256:
        raise ValueError("Słownik atlasu musi mapować ID na nazwy")
    result = {}
    for key, name in obj.items():
        if not isinstance(key, str) or not key.isascii() or not key.isdecimal() or len(key) > 5:
            raise ValueError("Niepoprawne ID w słowniku")
        label = int(key)
        if str(label) != key or not 1 <= label <= 65535 or not isinstance(name, str) or not name.strip() or len(name) > 160 or not name.isprintable():
            raise ValueError("Niepoprawny wpis w słowniku atlasu")
        result[label] = name.strip()
    return result

def register_atlas(image, template, atlas, workspace, *, cancel=None, report=None):
    """Fixed=subject, moving=atlas template. No atlas distribution/download."""
    check_cancel(cancel)
    python = Path(os.environ.get("NEUROBRAIN_ANTS_PYTHON",
        str(Path.home() / ".local/share/neurobrain/ants-venv/bin/python"))).expanduser()
    if not python.is_absolute() or not python.is_file() or not os.access(python, os.X_OK):
        raise RuntimeError("Brak lokalnego środowiska ANTsPy")
    moving = load_volume(template)
    labels = load_volume(atlas, labels=True)
    if labels.shape != moving.shape or not np.allclose(labels.affine, moving.affine, atol=1e-4, rtol=0):
        raise ValueError("Atlas i jego obraz referencyjny muszą mieć identyczną siatkę")
    fixed_grid, moving_grid = display_grid(image), display_grid(moving)
    moving_labels = align_labels(labels, moving_grid, allow_resample=True)
    validate_coverage(labels, moving_grid, moving_labels)
    ids = set(map(int, np.unique(moving_labels))) - {0}
    if len(ids) > 256:
        raise ValueError("Atlas przekracza limit 256 etykiet")
    root = Path(workspace)
    inputs = [root / name for name in ("fixed.nii.gz", "moving.nii.gz", "atlas.nii.gz")]
    output = root / "registered.nii.gz"
    metadata = root / "registration.json"
    for path, array, affine in zip(inputs,
        (np.asarray(fixed_grid.dataobj), np.asarray(moving_grid.dataobj), moving_labels),
        (fixed_grid.affine, moving_grid.affine, moving_grid.affine)):
        obj = nib.Nifti1Image(array, affine)
        obj.header.set_xyzt_units("mm")
        nib.save(obj, path)
    worker = Path(__file__).with_name("atlas_worker.py")
    run_tool([str(python), str(worker), *map(str, inputs), str(output), str(metadata)], 7200, cancel)
    result = load_volume(output, labels=True)
    aligned = align_labels(result, fixed_grid)
    output_ids = set(map(int, np.unique(aligned))) - {0}
    if not output_ids <= ids:
        raise ValueError("Rejestracja wytworzyła nieznane ID atlasu")
    lost = sorted(ids - output_ids)
    details = json.loads(metadata.read_text(encoding="utf-8"))
    if details.get("engine") != "ANTsPy" or details.get("version") != "0.6.3":
        raise RuntimeError("Niezweryfikowana wersja adaptera ANTsPy")
    if report is not None:
        report.update(engine="ANTsPy 0.6.3 / SyN", qc={}, lost_labels=lost,
                      registration_status="requires_visual_qc")
    return fixed_grid, result
