"""Volume geometry and explicit label alignment; all physical coordinates are RAS mm."""
from pathlib import Path
import os
import stat
import shutil
from .segmentation import run_tool, check_cancel
from scipy.ndimage import affine_transform
import numpy as np
import nibabel as nib
from nibabel.processing import resample_from_to, resample_to_output

MAX_VOXELS = 256**3
MAX_AXIS = 512

def load_volume(path, *, labels=False):
    path = Path(path)
    if not path.name.lower().endswith((".nii", ".nii.gz")):
        raise ValueError("Wymagany NIfTI .nii lub .nii.gz")
    img = nib.load(str(path))
    if len(img.shape) != 3 or min(img.shape) < 2 or max(img.shape) > MAX_AXIS or np.prod(img.shape, dtype=np.int64) > MAX_VOXELS:
        raise ValueError("Nieobsługiwany rozmiar lub wymiar obrazu")
    if img.header.get_xyzt_units()[0] != "mm":
        raise ValueError("Jednostka przestrzenna NIfTI musi być mm")
    q, qc = img.get_qform(coded=True)
    s, sc = img.get_sform(coded=True)
    if not (qc or sc) or (qc and sc and not np.allclose(q, s, atol=1e-3, rtol=0)):
        raise ValueError("Brak lub sprzeczność qform/sform")
    affine = img.affine
    if not np.isfinite(affine).all() or abs(np.linalg.det(affine[:3, :3])) < 1e-8:
        raise ValueError("Niepoprawna geometria przestrzenna")
    data = img.get_fdata(dtype=np.float64 if labels else np.float32)
    if not np.isfinite(data).all():
        raise ValueError("NaN lub Inf w danych")
    if labels and (np.any(data < 0) or np.any(data > 65535) or np.any(data != np.floor(data))):
        raise ValueError("Maska musi zawierać całkowite etykiety 0–65535")
    if labels and not np.any(data):
        raise ValueError("Pusta maska")
    if not labels and np.max(data) == np.min(data):
        raise ValueError("Jednorodny obraz MRI")
    result = nib.Nifti1Image(data.astype(np.uint16 if labels else np.float32), affine)
    result.header.set_xyzt_units("mm")
    return result

def validate_dicom_directory(directory, cancel=None):
    """Reject links, special files and excessive input before invoking dcm2niix."""
    count = 0
    size = 0

    def walk_error(_):
        raise ValueError("Nie można odczytać katalogu DICOM")

    for root, dirs, files in os.walk(directory, followlinks=False, onerror=walk_error):
        check_cancel(cancel)
        for name in dirs + files:
            path = Path(root) / name
            info = path.lstat()
            count += 1
            if count > 20_000:
                raise ValueError("Zbyt wiele wpisów w katalogu DICOM")
            if stat.S_ISDIR(info.st_mode):
                continue
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise ValueError("DICOM: dowiązanie lub niedozwolony typ pliku")
            size += info.st_size
            if size > 4 * 1024**3:
                raise ValueError("Zbyt duży katalog DICOM")
    if size == 0:
        raise ValueError("Pusty katalog DICOM")


def convert_dicom(directory, workspace, cancel=None):
    """Only one converted volume is accepted; no implicit selection."""
    validate_dicom_directory(directory, cancel)
    exe = shutil.which("dcm2niix")
    if not exe:
        raise RuntimeError("Zainstaluj lokalnie dcm2niix")
    target = Path(workspace) / "dicom"
    target.mkdir(mode=0o700)
    run_tool([exe, "-b", "n", "-z", "y", "-f", "image_%s",
              "-o", str(target), str(directory)], 600, cancel)
    outputs = list(target.glob("*.nii*"))
    if len(outputs) != 1:
        raise ValueError("Wskaż katalog zawierający dokładnie jedną serię MRI")
    return outputs[0]

def display_grid(image):
    """Orthogonal RAS grid; oblique inputs are resampled only for display."""
    canonical = nib.as_closest_canonical(image)
    a = canonical.affine[:3, :3]
    if np.allclose(a, np.diag(np.diag(a)), atol=1e-5, rtol=0):
        return canonical
    zooms = np.linalg.norm(a, axis=0)
    corners = np.array(np.meshgrid(*[(0, n-1) for n in image.shape], indexing="ij")).reshape(3,-1).T
    world = nib.affines.apply_affine(image.affine, corners)
    extent = np.ceil(np.ptp(world, axis=0) / zooms) + 2
    if np.max(extent) > MAX_AXIS or np.prod(extent) > MAX_VOXELS:
        raise ValueError("Zbyt duża siatka wyświetlania")
    return resample_to_output(image, voxel_sizes=zooms, order=1)

def align_labels(labels, image, *, allow_resample=False):
    if labels.shape == image.shape and np.allclose(labels.affine, image.affine, atol=1e-4, rtol=0):
        return np.asarray(labels.dataobj, dtype=np.uint16)
    if not allow_resample:
        raise ValueError("Maska ma inną siatkę; potwierdź zgodność przestrzeni RAS")
    result = np.asarray(resample_from_to(labels, image, order=0).dataobj, dtype=np.uint16)
    if not np.any(result):
        raise ValueError("Brak pokrycia maski z MRI")
    return result

def label_volumes(labels):
    values, counts = np.unique(np.asarray(labels.dataobj), return_counts=True)
    voxel_mm3 = abs(float(np.linalg.det(labels.affine[:3, :3])))
    return {int(v): float(c * voxel_mm3) for v, c in zip(values, counts) if v}

def validate_coverage(labels, image, aligned):
    """Reject foreground outside MRI voxel support and labels lost on resampling."""
    data = np.asarray(labels.dataobj)
    if labels.shape != image.shape or not np.allclose(labels.affine, image.affine, atol=1e-4, rtol=0):
        mapping = np.linalg.solve(image.affine, labels.affine)
        support = affine_transform(np.ones(image.shape, dtype=np.uint8),
                                   mapping[:3, :3], offset=mapping[:3, 3],
                                   output_shape=labels.shape, order=0,
                                   mode="grid-constant", cval=0, prefilter=False)
        foreground = data != 0
        if np.any(foreground & (support == 0)):
            raise ValueError("Maska wykracza poza pole MRI; sprawdź rejestrację")
    native_ids = set(np.unique(data)) - {0}
    if not native_ids.issubset(set(np.unique(aligned))):
        raise ValueError("Utrata etykiet podczas dopasowania maski")
