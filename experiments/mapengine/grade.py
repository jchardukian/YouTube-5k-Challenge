#!/usr/bin/env python3
"""Even out tile-to-tile brightness/colour seams in a Sentinel-2 mosaic, then grade for video.
usage: grade.py in.png out.jpg [sigma_px] [strength]
Normalised convolution: the large-scale colour field is estimated from land pixels only (water and nodata excluded),
then each pixel is pulled toward the global land mean by `strength` (0..1). Small features (lakes, fields) are kept."""
import sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
Image.MAX_IMAGE_PIXELS = None
src, dst = sys.argv[1], sys.argv[2]
sig = float(sys.argv[3]) if len(sys.argv) > 3 else 120
k = float(sys.argv[4]) if len(sys.argv) > 4 else 0.8
a = np.asarray(Image.open(src).convert("RGB")).astype(np.float32) / 255
valid = a.sum(2) > 0.02
lum = a.mean(2)
land = valid & (lum > 0.06) & (lum < 0.6)          # excludes dark water, bright cloud
w = gaussian_filter(land.astype(np.float32), sig) + 1e-4
out = a.copy()
for c in range(3):
    field = gaussian_filter(np.where(land, a[..., c], 0), sig) / w
    tgt = a[..., c][land].mean()
    gain = (tgt / np.maximum(field, 1e-3)) ** k
    out[..., c] = a[..., c] * np.clip(gain, 0.5, 2.5)
# video grade: lift shadows, gentle contrast, a little saturation
out = np.clip(out, 0, 1) ** 0.8
m = out.mean(2, keepdims=True); out = m + (out - m) * 1.15
out = np.clip((out - 0.5) * 1.06 + 0.52, 0, 1)
out[~valid] = 0
Image.fromarray((out * 255).astype(np.uint8)).save(dst, quality=92)
print("graded", dst, a.shape)
