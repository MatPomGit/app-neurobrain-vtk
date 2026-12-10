"""One local processing job with explicit input root and resource limits."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from .imaging import (load_volume, convert_dicom, display_grid, align_labels,
                      validate_coverage, label_volumes)
from .segmentation import synthseg, check_cancel
from .geometry import mesh_for_label, render_mesh, surface_area
from .labels import structure, cortical_label, LUT_VERSION
from .atlas import register_atlas, atlas_names

MAX_SCENE_POLYS = 1_000_000


def input_path(value, *, directory=False):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Wskaż niepustą ścieżkę wejściową")
    root = Path(os.environ.get("NEUROBRAIN_DATA_ROOT", str(Path.home()))).expanduser().resolve(strict=True)
    path = Path(value.strip()).expanduser()
    if not path.is_absolute():
        raise ValueError("Wymagana bezwzględna ścieżka wejściowa")
    path = path.resolve(strict=True)
    if not path.is_relative_to(root) or path == root:
        raise ValueError("Ścieżka poza dozwolonym katalogiem danych")
    if not path.is_file() and not (directory and path.is_dir()):
        raise ValueError("Nieobsługiwany typ wejścia")
    return path


def prepare(source, mask="", *, cpu=True, robust=False, parc=False, confirm_alignment=False,
            aseg=False, cancel=None, report=None, atlas_template="", atlas_mask="",
            atlas_lut="", atlas_confirm=False):
    check_cancel(cancel)
    source = input_path(source, directory=True)
    if not isinstance(mask, str):
        raise ValueError("Nieprawidłowa ścieżka maski")
    if not all(isinstance(value, str) for value in (atlas_template, atlas_mask, atlas_lut)):
        raise ValueError("Nieprawidłowe wejście atlasu")
    atlas_mode = bool(atlas_template.strip() or atlas_mask.strip() or atlas_lut.strip())
    if atlas_mode and (mask.strip() or not atlas_template.strip() or not atlas_mask.strip() or atlas_confirm is not True):
        raise ValueError("Atlas wymaga pary template/maska, potwierdzenia pochodzenia i braku maski osobniczej")
    automatic = not atlas_mode and not bool(mask.strip())
    mask_path = input_path(mask) if not automatic and not atlas_mode else None
    if atlas_mode:
        template_path = input_path(atlas_template)
        atlas_path = input_path(atlas_mask)
        names = atlas_names(input_path(atlas_lut) if atlas_lut.strip() else None)
    if report is not None:
        report["provenance"] = "registered_atlas" if atlas_mode else ("model_prediction" if automatic else "imported_mask")
    with TemporaryDirectory(prefix="neurobrain-") as work:
        path = convert_dicom(source, work, cancel) if source.is_dir() else source
        image = load_volume(path)
        check_cancel(cancel)
        if atlas_mode:
            image, labels = register_atlas(image, template_path, atlas_path, work, cancel=cancel, report=report)
        elif automatic:
            mask_path = synthseg(path, work, cpu=cpu, robust=robust, parc=parc, cancel=cancel, report=report)
        elif report is not None:
            report.update(engine="Maska importowana", qc={})
        if not atlas_mode:
            labels = load_volume(mask_path, labels=True)
        if report is not None:
            report["label_dictionary"] = "user_atlas" if atlas_mode else (LUT_VERSION if automatic or aseg else "generic")
        return prepare_scene(image, labels, allow_resample=automatic or confirm_alignment,
                             freesurfer=not atlas_mode and (automatic or aseg),
                             atlas=names if atlas_mode else None,
                             require_parcellation=automatic and parc, cancel=cancel)


def prepare_scene(image, labels, *, allow_resample=False, freesurfer=False,
                  atlas=None, require_parcellation=False, cancel=None):
    """Build the same scene from either local inputs or an in-memory demo."""
    check_cancel(cancel)
    aligned = align_labels(labels, image, allow_resample=allow_resample)
    validate_coverage(labels, image, aligned)
    del aligned
    grid = display_grid(image)
    overlay = align_labels(labels, grid, allow_resample=True)
    data = np.asarray(labels.dataobj)
    volumes = label_volumes(labels)
    if require_parcellation and not any(cortical_label(label) for label in volumes):
        raise ValueError("Żądano parcelacji, lecz wynik nie zawiera rozpoznanych etykiet aparc")
    if not set(volumes).issubset(set(np.unique(overlay))):
        raise ValueError("Utrata etykiet w siatce MPR")
    if len(volumes) > 256:
        raise ValueError("Maksymalnie 256 niezerowych etykiet")
    items, meshes = [], {}
    budget = MAX_SCENE_POLYS
    per_label = min(120_000, budget // len(volumes))
    for label, volume in volumes.items():
        check_cancel(cancel)
        raw = mesh_for_label(data, labels.affine, label)
        item = structure(label, freesurfer)
        if atlas is not None:
            item.update(name=atlas.get(label, f"Atlas ROI {label}"), scheme="registered_atlas", region="Atlas")
        item.update(volume_mm3=volume, surface_mm2=surface_area(raw))
        items.append(item)
        mesh = render_mesh(raw, limit=per_label)
        budget -= mesh.GetNumberOfPolys()
        if budget < 0:
            raise ValueError("Przekroczono budżet wielokątów sceny")
        meshes[label] = mesh
    check_cancel(cancel)
    return np.asarray(grid.dataobj), overlay, grid.affine, items, meshes



def prepare_demo(*, cancel=None):
    """Build a reproducible geometric phantom with no files or patient data."""
    from nibabel import Nifti1Image

    x, y, z = np.ogrid[-16:17, -16:17, -16:17]
    field = (x / 13) ** 2 + (y / 11) ** 2 + (z / 10) ** 2
    data = np.maximum(0, 1 - field).astype(np.float32)
    labels = np.zeros(data.shape, dtype=np.uint16)
    labels[((x - 5) / 4) ** 2 + (y / 5) ** 2 + (z / 5) ** 2 <= 1] = 1
    labels[((x + 5) / 4) ** 2 + (y / 5) ** 2 + (z / 5) ** 2 <= 1] = 2
    affine = np.eye(4)
    affine[:3, 3] = -16
    image, mask = Nifti1Image(data, affine), Nifti1Image(labels, affine)
    for volume in (image, mask):
        volume.header.set_xyzt_units("mm")
    return prepare_scene(image, mask, cancel=cancel)
