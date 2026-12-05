"""Real optional ANTsPy integration on an asymmetric synthetic phantom."""
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import nibabel as nib
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src/web"))
from neurobrain.pipeline import prepare

def main():
    with TemporaryDirectory(prefix="atlas-smoke-") as work:
        root = Path(work)
        os.environ["NEUROBRAIN_DATA_ROOT"] = work
        xyz = np.indices((32,32,32))
        a = sum(((xyz[i]-c)/r)**2 for i,c,r in zip(range(3),(11,14,17),(5,7,6)))
        b = sum(((xyz[i]-c)/r)**2 for i,c,r in zip(range(3),(23,19,10),(4,5,4)))
        volume = (np.exp(-2*a)+.7*np.exp(-2*b)).astype(np.float32)
        atlas = np.zeros(volume.shape, dtype=np.uint16)
        atlas[a < 1] = 17
        atlas[b < 1] = 53
        moving = np.eye(4)
        moving[:3,3] = (5,-3,4)
        for name,data,affine in (("subject",volume,np.eye(4)),("template",volume,moving),("atlas",atlas,moving)):
            img = nib.Nifti1Image(data, affine)
            img.header.set_xyzt_units("mm")
            nib.save(img, root / (name+".nii.gz"))
        lut = root / "names.json"
        lut.write_text('{"17":"Synthetic ROI A","53":"Synthetic ROI B"}')
        report = {}
        _, result, affine, items, meshes = prepare(str(root/"subject.nii.gz"),
            atlas_template=str(root/"template.nii.gz"), atlas_mask=str(root/"atlas.nii.gz"),
            atlas_lut=str(lut), atlas_confirm=True, report=report)
        assert np.allclose(affine,np.eye(4))
        assert report["provenance"] == "registered_atlas" and not report["lost_labels"], report
        assert {i["scheme"] for i in items} == {"registered_atlas"}
        assert {i["name"] for i in items} == {"Synthetic ROI A","Synthetic ROI B"}
        assert set(meshes) == {17,53}
        scores = []
        for label in (17,53):
            pred, truth = result==label, atlas==label
            score = 2*np.count_nonzero(pred & truth)/(np.count_nonzero(pred)+np.count_nonzero(truth))
            assert score >= .80, (label,score)
            scores.append(score)
        print("ATLAS_SMOKE_PASS: synthetic translation, RAS, IDs, Dice", scores)

if __name__ == "__main__":
    main()
