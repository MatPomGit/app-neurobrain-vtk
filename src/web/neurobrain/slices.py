"""Orthogonal display slices with nearest-neighbour label overlay."""
import base64
from io import BytesIO
import numpy as np
from PIL import Image

def slice_png(data, labels, axis, index, colors, alpha=.35):
    lo, hi = np.percentile(data, (1,99))
    hi = max(hi, lo+1e-6)
    plane = np.take(data, index, axis=axis).T[::-1]
    gray = np.clip((plane-lo)/(hi-lo)*255,0,255).astype(np.uint8)
    rgb = np.repeat(gray[...,None],3,axis=-1)
    if labels is not None:
        layer = np.take(labels,index,axis=axis).T[::-1]
        for label,color in colors.items():
            selected = layer == label
            tint = np.array([int(color[i:i+2],16) for i in (1,3,5)])
            rgb[selected] = (1-alpha)*rgb[selected] + alpha*tint
    out = BytesIO()
    Image.fromarray(rgb).save(out,format="PNG")
    return "data:image/png;base64,"+base64.b64encode(out.getvalue()).decode("ascii")
