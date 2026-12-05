"""Synthetic tests, not medical validation."""
import importlib.util
import sys
from pathlib import Path
import unittest
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src/web"))
RUNTIME=all(importlib.util.find_spec(m) for m in ("numpy","nibabel","vtk","PIL","scipy"))

@unittest.skipUnless(RUNTIME,"runtime dependencies absent")
class NeuroBrainTests(unittest.TestCase):
    def test_anisotropic_reflected_affine_and_native_volume(self):
        import numpy as np
        import nibabel as nib
        from neurobrain.imaging import load_volume,label_volumes
        from neurobrain.geometry import mesh_for_label,surface_area
        data=np.zeros((8,8,8),dtype=np.int16)
        data[2:4,2:4,2:4]=17
        affine=np.diag([-2.,3.,4.,1.])
        with TemporaryDirectory() as work:
            path=Path(work)/"mask.nii.gz"
            image=nib.Nifti1Image(data,affine)
            image.header.set_xyzt_units("mm")
            nib.save(image,path)
            labels=load_volume(path,labels=True)
            self.assertAlmostEqual(label_volumes(labels)[17],192.)
            mesh=mesh_for_label(data,affine,17)
            self.assertEqual(mesh.GetBounds(),(-7.,-3.,4.5,10.5,6.,14.))
            self.assertGreater(surface_area(mesh),0)
    def test_label_alignment_requires_confirmation(self):
        import numpy as np
        import nibabel as nib
        from neurobrain.imaging import align_labels
        data=np.ones((4,4,4),dtype=np.uint16)
        first=nib.Nifti1Image(data,np.eye(4))
        second=nib.Nifti1Image(data,np.diag([2.,2.,2.,1.]))
        with self.assertRaises(ValueError):
            align_labels(first,second)
        self.assertEqual(align_labels(first,second,allow_resample=True).shape,second.shape)
    def test_slice_and_unknown_label(self):
        import numpy as np
        from neurobrain.slices import slice_png
        from neurobrain.labels import structure
        data=np.arange(64).reshape(4,4,4)
        self.assertTrue(slice_png(data,np.ones_like(data),2,1,{1:"#FF0000"}).startswith("data:image/png;base64,"))
        self.assertEqual(structure(17)["name"],"Etykieta 17 / Label 17")
        self.assertIn("Hipokamp",structure(17,True)["name"])
    def test_imported_mask_end_to_end(self):
        import numpy as np
        import nibabel as nib
        from neurobrain.pipeline import prepare
        with TemporaryDirectory() as work:
            paths=[Path(work)/name for name in ("image.nii.gz","mask.nii.gz")]
            labels=np.zeros((8,8,8),dtype=np.uint16)
            labels[2:5,2:5,2:5]=17
            for path,data in zip(paths,[np.arange(512,dtype=np.float32).reshape(8,8,8),labels]):
                image=nib.Nifti1Image(data,np.eye(4))
                image.header.set_xyzt_units("mm")
                nib.save(image,path)
            image,overlay,affine,items,meshes=prepare(str(paths[0]),str(paths[1]),aseg=True)
            self.assertEqual(items[0]["volume_mm3"],27.)
            self.assertEqual(set(meshes),{17})
            self.assertEqual(image.shape,overlay.shape)

    def test_construct_trame_ui(self):
        from unittest.mock import patch
        from app import main
        with patch("sys.argv", ["app.py"]), patch("trame_server.core.Server.start") as start:
            main()
        self.assertEqual(start.call_args.kwargs["host"], "127.0.0.1")
