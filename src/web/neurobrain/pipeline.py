"""One local processing job. Temporary files never enter the repository."""
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from .imaging import load_volume, convert_dicom, display_grid, align_labels, label_volumes
from .segmentation import synthseg
from .geometry import mesh_for_label, render_mesh, surface_area
from .labels import structure

def prepare(source, mask="", *, cpu=True, robust=False, confirm_alignment=False, aseg=False):
    source = Path(source).expanduser().resolve(strict=True)
    with TemporaryDirectory(prefix="neurobrain-") as work:
        path = convert_dicom(source, work) if source.is_dir() else source
        image = load_volume(path)
        automatic = not bool(mask.strip())
        if automatic:
            # SynthSeg consumes original NIfTI, not the display-resampled volume.
            mask_path = synthseg(path, work, cpu=cpu, robust=robust)
        else:
            mask_path = Path(mask).expanduser().resolve(strict=True)
        labels = load_volume(mask_path, labels=True)
        # Native geometry is used for metrics. Explicit confirmation for imported masks.
        align_labels(labels, image, allow_resample=automatic or confirm_alignment)
        grid = display_grid(image)
        overlay = align_labels(labels, grid, allow_resample=True)
        data = np.asarray(labels.dataobj)
        volumes = label_volumes(labels)
        if len(volumes) > 256:
            raise ValueError("Maksymalnie 256 niezerowych etykiet")
        items, meshes = [], {}
        for label, volume in volumes.items():
            raw = mesh_for_label(data, labels.affine, label)
            item = structure(label, automatic or aseg)
            item.update(volume_mm3=volume, surface_mm2=surface_area(raw))
            items.append(item)
            meshes[label] = render_mesh(raw)
        return np.asarray(grid.dataobj), overlay, grid.affine, items, meshes
