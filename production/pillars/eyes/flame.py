"""Shared flame model for EYES1: flicker/lean over time, and the flame's image on the retina (thin-lens projection)."""
import math

import numpy as np
from PIL import Image, ImageFilter

FLAME_BASE, FLAME_H, AX = 1.55, 1.15, 2.1


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def flame_state(tg, mode="calm", ts=0.0, D=1.0):
    lean = 0.045 * math.sin(1.1 * tg) + 0.02 * math.sin(3.3 * tg + 0.7) + 0.012 * math.sin(7.9 * tg)
    if mode == "wind":
        # a draught pushes the flame to the left (-x), holds, then to the right (+x)
        u = ts / max(1e-6, D)
        lean += 0.30 * (-ease((u - 0.05) / 0.2) + 2 * ease((u - 0.45) / 0.25) - ease((u - 0.85) / 0.15))
    h = 1.0 + 0.045 * math.sin(9.1 * tg) + 0.03 * math.sin(23.0 * tg + 1.3) + 0.02 * math.sin(4.2 * tg)
    w = 1.0 - 0.03 * math.sin(9.1 * tg + 0.4)
    b = 1.0 + 0.06 * math.sin(9.1 * tg) + 0.04 * math.sin(17.0 * tg)
    return {"lean": lean, "h": h, "w": w, "b": b, "t": tg}


def _prof(u):
    u = np.clip(u, 0, 1)
    return 2.35 * np.sqrt(u) * (1 - u) ** 0.85


def retina_image(st, mag, inverted_prism, span, size):
    """RGB image in retina UV space (u: x in [-span, span], v: z in [-span, span], v up)."""
    tipz = FLAME_H * st["h"] * 0.97 + FLAME_BASE - AX
    basez = FLAME_BASE + 0.06 - AX
    sz = -1.0 if inverted_prism else 1.0
    tip = np.array([st["lean"] * mag, tipz * sz * mag])
    base = np.array([0.0, basez * sz * mag])
    xs = np.linspace(-span, span, size)
    zs = np.linspace(span, -span, size)          # row 0 = top (v = 1)
    X, Z = np.meshgrid(xs, zs)
    ax = tip - base
    L = np.linalg.norm(ax)
    a = ax / L
    nrm = np.array([-a[1], a[0]])
    rel_x, rel_z = X - base[0], Z - base[1]
    u = (rel_x * a[0] + rel_z * a[1]) / L
    d = np.abs(rel_x * nrm[0] + rel_z * nrm[1])
    width = 0.30 * abs(mag) * st["w"]
    rimg = np.zeros((size, size, 3), np.float32)
    for q in np.linspace(0, 1, 8):
        rs, hu = 0.30 * (1 - 0.62 * q) / 0.30, 1.0 - 0.42 * q
        col = np.array((1.0, 0.40 + 0.55 * q, 0.08 + 0.72 * q ** 1.5), np.float32)
        uu = (u - (1 - hu) * 0.10 / 1.15) / hu
        w = _prof(uu) * width * rs
        inside = np.clip(1.0 - (d / np.maximum(w, 1e-4)) ** 2, 0, 1) * (uu >= 0) * (uu <= 1)
        rimg += (np.sqrt(inside) * (0.22 + 0.5 * q ** 2) * st["b"])[..., None] * col
    # blue base
    bd = np.sqrt(((X - base[0]) / (0.17 * abs(mag))) ** 2 + ((Z - base[1] - 0.03 * a[1]) / (0.09 * abs(mag))) ** 2)
    rimg += np.clip(1 - bd, 0, 1)[..., None] ** 0.8 * np.array((0.15, 0.35, 1.0), np.float32) * 0.5
    im = Image.fromarray((np.clip(rimg / 1.6, 0, 1) ** 0.9 * 255).astype(np.uint8))
    glow = im.filter(ImageFilter.GaussianBlur(size * 0.02))
    im = im.filter(ImageFilter.GaussianBlur(size * 0.003))
    out = np.clip(np.asarray(im, np.float32) + 0.6 * np.asarray(glow, np.float32), 0, 255).astype(np.uint8)
    return Image.fromarray(out)
