"""Isolated optional ANTsPy worker. Inputs are sanitized temporary NIfTI files."""
import os
os.environ["ITK_GLOBAL_DEFAULT_NUMBER_OF_THREADS"] = "2"
os.environ["OMP_NUM_THREADS"] = "2"

import json
import sys
from pathlib import Path
import numpy as np
import nibabel as nib
import ants

def to_ants(image):
    affine = np.asarray(image.affine, dtype=float)
    ras_to_lps = np.diag([-1., -1., 1.])
    spacing = np.linalg.norm(affine[:3, :3], axis=0)
    direction = ras_to_lps @ affine[:3, :3] / spacing
    if not np.allclose(direction.T @ direction, np.eye(3), atol=1e-5):
        raise ValueError("ANTs requires orthogonal voxel axes")
    return ants.from_numpy(np.asarray(image.dataobj, dtype=np.float32),
        origin=tuple(ras_to_lps @ affine[:3, 3]),
        spacing=tuple(spacing), direction=direction)

def main(fixed_path, moving_path, label_path, output_path, metadata_path):
    if ants.__version__ != "0.6.3":
        raise RuntimeError("ANTsPy version mismatch")
    fixed_nifti = nib.load(fixed_path)
    fixed, moving, labels = (to_ants(nib.load(p)) for p in (fixed_path, moving_path, label_path))
    result = ants.registration(fixed=fixed, moving=moving, type_of_transform="SyN",
        outprefix=str(Path(output_path).parent / "warp_"), reg_iterations=(40, 20, 0),
        aff_random_sampling_rate=1.0, verbose=False)
    warped = ants.apply_transforms(fixed=fixed, moving=labels, transformlist=result["fwdtransforms"],
                                   interpolator="genericLabel", defaultvalue=0)
    if (warped.shape != fixed.shape or not np.allclose(warped.origin, fixed.origin, atol=1e-4)
        or not np.allclose(warped.spacing, fixed.spacing, atol=1e-4)
        or not np.allclose(warped.direction, fixed.direction, atol=1e-5)):
        raise ValueError("Warped atlas geometry differs from fixed grid")
    data = warped.numpy()
    if not np.isfinite(data).all() or np.any(data < 0) or np.any(data > 65535) or np.any(data != np.floor(data)):
        raise ValueError("Invalid warped hard labels")
    output = nib.Nifti1Image(data.astype(np.uint16), fixed_nifti.affine)
    output.header.set_xyzt_units("mm")
    nib.save(output, output_path)
    Path(metadata_path).write_text(json.dumps({"engine":"ANTsPy", "version":ants.__version__}), encoding="utf-8")

if __name__ == "__main__":
    main(*sys.argv[1:])
