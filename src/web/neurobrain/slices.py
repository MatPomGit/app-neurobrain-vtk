"""Orthogonal display slices with nearest-neighbour label overlay."""
import base64
from io import BytesIO
import numpy as np
from PIL import Image

def window_bounds(data):
    lo, hi = np.percentile(data, (1, 99))
    return float(lo), max(float(hi), float(lo)+1e-6)


def slice_png(data, labels, axis, index, colors, alpha=.35, *, bounds=None, spacing=None):
    lo, hi = window_bounds(data) if bounds is None else bounds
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
    image = Image.fromarray(rgb)
    if spacing is not None:
        horizontal, vertical = [float(spacing[i]) for i in range(3) if i != axis]
        width, height = image.width * horizontal, image.height * vertical
        factor = min(1 / min(horizontal, vertical), 1024 / max(width, height))
        image = image.resize((max(1, round(width * factor)), max(1, round(height * factor))),
                             Image.Resampling.NEAREST)
    image.save(out,format="PNG")
    return "data:image/png;base64,"+base64.b64encode(out.getvalue()).decode("ascii")
