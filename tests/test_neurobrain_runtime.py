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
            from unittest.mock import patch
            with patch.dict("os.environ", {"NEUROBRAIN_DATA_ROOT": work}):
                image,overlay,affine,items,meshes=prepare(str(paths[0]),str(paths[1]),aseg=True)
            self.assertEqual(items[0]["volume_mm3"],27.)
            self.assertEqual(set(meshes),{17})
            self.assertEqual(image.shape,overlay.shape)

    def test_demo_end_to_end_has_two_visible_labels(self):
        import numpy as np
        from neurobrain.pipeline import prepare_demo
        from neurobrain.slices import slice_png
        data, overlay, affine, items, meshes = prepare_demo()
        self.assertEqual(data.shape, overlay.shape)
        self.assertEqual(set(np.unique(overlay)), {0, 1, 2})
        self.assertEqual(set(meshes), {1, 2})
        self.assertTrue(all(mesh.GetNumberOfPolys() > 0 for mesh in meshes.values()))
        self.assertAlmostEqual(items[0]["volume_mm3"], items[1]["volume_mm3"])
        self.assertTrue(slice_png(data, overlay, 2, data.shape[2] // 2, {}).startswith("data:image/png;base64,"))
        np.testing.assert_array_equal(np.diag(affine), np.ones(4))

    def test_construct_trame_ui(self):
        from unittest.mock import patch
        from app import main
        with patch("sys.argv", ["app.py"]), patch("trame_server.core.Server.start") as start:
            main()
        self.assertEqual(start.call_args.kwargs["host"], "127.0.0.1")

    def test_empty_and_outside_input(self):
        from unittest.mock import patch
        from neurobrain.pipeline import input_path, prepare
        with TemporaryDirectory() as work, patch.dict("os.environ", {"NEUROBRAIN_DATA_ROOT": work}):
            with self.assertRaises(ValueError):
                prepare(" ")
            with self.assertRaises(ValueError):
                input_path(work, directory=True)
            with self.assertRaises(ValueError):
                input_path("/etc/passwd")

    def test_partial_coverage_rejected(self):
        import numpy as np
        import nibabel as nib
        from neurobrain.imaging import align_labels, validate_coverage
        data = np.ones((4,4,4), dtype=np.uint16)
        affine = np.eye(4)
        affine[0,3] = 2
        mask = nib.Nifti1Image(data, affine)
        image = nib.Nifti1Image(data, np.eye(4))
        aligned = align_labels(mask,image,allow_resample=True)
        self.assertTrue(aligned.any())
        with self.assertRaisesRegex(ValueError, "wykracza"):
            validate_coverage(mask,image,aligned)

    def test_anisotropic_slice_physical_aspect(self):
        import base64
        from io import BytesIO
        import numpy as np
        from PIL import Image
        from neurobrain.slices import slice_png
        data = np.arange(64).reshape(4,4,4)
        encoded = slice_png(data,None,2,1,{},spacing=(2,3,4))
        image = Image.open(BytesIO(base64.b64decode(encoded.split(",")[1])))
        self.assertEqual(image.width / image.height, 2/3)

    def test_qc_and_cancel(self):
        from threading import Event
        from neurobrain.segmentation import read_qc, run_tool, Cancelled
        with TemporaryDirectory() as work:
            path = Path(work)/"qc.csv"
            path.write_text("subject,hippocampus\nprivate-id,0.8\n")
            self.assertEqual(read_qc(path), {"hippocampus": .8})
            path.write_text("subject,hippocampus\nprivate-id,nan\n")
            self.assertEqual(read_qc(path), {})
        event = Event()
        event.set()
        with self.assertRaises(Cancelled):
            run_tool(["never-execute"], 1, event)

    def test_synthseg_argv_and_missing_output(self):
        from unittest.mock import patch
        from neurobrain.segmentation import synthseg
        with TemporaryDirectory() as work, patch("neurobrain.segmentation.shutil.which", return_value="/tool"), patch("neurobrain.segmentation.run_tool") as run:
            with self.assertRaisesRegex(RuntimeError, "maski"):
                synthseg("/input.nii.gz", work, cpu=True, robust=True)
            command = run.call_args.args[0]
            self.assertIn("--cpu", command)
            self.assertIn("--robust", command)
            self.assertEqual(command[0], "/tool")

    def test_invalid_gui_values(self):
        from app import bounded
        self.assertEqual(bounded("nan",0,10,5),5)
        self.assertEqual(bounded(-1,0,10,5),0)
        self.assertEqual(bounded(99,0,10,5),10)

    def test_dicom_rejects_recursive_links_before_converter(self):
        from unittest.mock import patch
        from neurobrain.imaging import convert_dicom, validate_dicom_directory
        with TemporaryDirectory() as work:
            root = Path(work)
            source = root / "series"
            nested = source / "nested"
            nested.mkdir(parents=True)
            regular = nested / "slice.dcm"
            regular.write_bytes(b"synthetic fixture")
            validate_dicom_directory(source)
            outside = root / "outside.dcm"
            outside.write_bytes(b"not part of series")
            with patch("neurobrain.imaging.run_tool") as run:
                for target in (outside, root, root / "missing"):
                    link = nested / "link"
                    link.symlink_to(target)
                    with self.assertRaisesRegex(ValueError, "dowiązanie"):
                        convert_dicom(source, root)
                    link.unlink()
                run.assert_not_called()

    def test_dicom_rejects_special_file_and_hardlink(self):
        import os
        from neurobrain.imaging import validate_dicom_directory
        with TemporaryDirectory() as work:
            root = Path(work)
            original = root / "slice.dcm"
            original.write_bytes(b"synthetic")
            hard = root / "hard.dcm"
            os.link(original, hard)
            with self.assertRaises(ValueError):
                validate_dicom_directory(root)
            hard.unlink()
            os.mkfifo(root / "fifo")
            with self.assertRaises(ValueError):
                validate_dicom_directory(root)

    def test_cancel_running_process(self):
        import os
        import time
        from concurrent.futures import ThreadPoolExecutor
        from threading import Event
        from neurobrain.segmentation import run_tool, Cancelled
        with TemporaryDirectory() as work:
            marker = Path(work) / "ready"
            code = ("import os,sys,time; from pathlib import Path; "
                    "Path(sys.argv[1]).write_text(str(os.getpid())); time.sleep(60)")
            event = Event()
            with ThreadPoolExecutor(max_workers=1) as pool:
                future = pool.submit(run_tool, [sys.executable, "-c", code, str(marker)], 12, event)
                try:
                    deadline = time.monotonic() + 5
                    while time.monotonic() < deadline:
                        if marker.exists() and marker.stat().st_size:
                            break
                        time.sleep(.05)
                    self.assertTrue(marker.exists() and marker.stat().st_size)
                    pid = int(marker.read_text())
                    os.kill(pid, 0)
                    event.set()
                    with self.assertRaises(Cancelled):
                        future.result(timeout=6)
                    with self.assertRaises(ProcessLookupError):
                        os.kill(pid, 0)
                finally:
                    event.set()

    def test_cortical_dictionary_and_hierarchy(self):
        from neurobrain.labels import structure, hierarchy, CORTEX
        self.assertEqual(len(CORTEX), 34)
        items = [structure(label, True) for label in (17, 1024, 2024, 1035, 1004, 65535)]
        self.assertEqual(items[1]["group"], "Lewa")
        self.assertEqual(items[2]["group"], "Prawa")
        self.assertEqual(items[1]["region"], "Czołowy")
        self.assertEqual(items[3]["region"], "Wyspa")
        self.assertEqual(items[4]["scheme"], "unknown")
        self.assertEqual(structure(1024)["scheme"], "unknown")
        groups = hierarchy(items)
        self.assertEqual(sorted(i for g in groups for i in g["ids"]), sorted(s["id"] for s in items))
        self.assertEqual(sorted(i for g in groups for r in g["regions"] for i in r["ids"]),
                         sorted(s["id"] for s in items))

    def test_synthseg_parc_flag(self):
        from unittest.mock import patch
        from neurobrain.segmentation import synthseg
        with TemporaryDirectory() as work, patch("neurobrain.segmentation.shutil.which", return_value="/tool"), patch("neurobrain.segmentation.run_tool") as run:
            with self.assertRaises(RuntimeError):
                synthseg("/input.nii.gz", work, parc=True)
            self.assertIn("--parc", run.call_args.args[0])
            with self.assertRaises(RuntimeError):
                synthseg("/input.nii.gz", work)
            self.assertNotIn("--parc", run.call_args.args[0])

    def test_atlas_lut_and_explicit_mode(self):
        import os
        from unittest.mock import patch
        from neurobrain.atlas import atlas_names
        from neurobrain.pipeline import prepare
        with TemporaryDirectory() as work, patch.dict(os.environ, {"NEUROBRAIN_DATA_ROOT":work}):
            root=Path(work)
            source=root/"source.nii.gz"
            source.touch()
            lut=root/"lut.json"
            lut.write_text('{"17":"ROI A"}')
            self.assertEqual(atlas_names(lut), {17:"ROI A"})
            for bad in ('{"0":"background"}','{"017":"wrong"}','{"17":42}','[]'):
                lut.write_text(bad)
                with self.assertRaises(ValueError):
                    atlas_names(lut)
            with self.assertRaisesRegex(ValueError, "Atlas wymaga"):
                prepare(str(source), atlas_template=str(source))
            with self.assertRaisesRegex(ValueError, "Atlas wymaga"):
                prepare(str(source), str(source), atlas_template=str(source),
                        atlas_mask=str(source), atlas_confirm=True)

    def test_atlas_rejects_mismatched_template_before_worker(self):
        import os
        import numpy as np
        import nibabel as nib
        from unittest.mock import patch
        from neurobrain.atlas import register_atlas
        with TemporaryDirectory() as work, patch.dict(os.environ, {"NEUROBRAIN_ANTS_PYTHON":sys.executable}), patch("neurobrain.atlas.run_tool") as run:
            root=Path(work)
            image=nib.Nifti1Image(np.arange(64,dtype=np.float32).reshape(4,4,4),np.eye(4))
            image.header.set_xyzt_units("mm")
            nib.save(image,root/"template.nii.gz")
            mask=nib.Nifti1Image(np.ones((4,4,4),dtype=np.uint16),np.diag([2.,2.,2.,1.]))
            mask.header.set_xyzt_units("mm")
            nib.save(mask,root/"atlas.nii.gz")
            with self.assertRaisesRegex(ValueError, "identyczną siatkę"):
                register_atlas(image,root/"template.nii.gz",root/"atlas.nii.gz",root)
            run.assert_not_called()
