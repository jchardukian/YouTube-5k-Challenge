#!/usr/bin/env python3
"""EYES1 'cells' shot: the retina's photoreceptor mosaic as a fluorescence-style micrograph (2D, numpy + cv2).

  python3 micro.py SHOTS.json OUTDIR [--frames A-B] [--scale 1.0]

Starts framed on the whole upside-down flame picture, which turns out to be made of tiny cells; the view zooms in
until single rods (small) and cones (larger, about 1 in 20) are visible. Cells light up in the flipped flame pattern
(the same flame model as the 3D shots, flicker included); bright pulses run from lit cells along nerve fibres that
sweep towards the optic disc (below frame). Honest label in the overlay: illustration, cells not to scale."""
import json
import math
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from flame import flame_state, retina_image  # noqa: E402

shots_path, odir = sys.argv[1:3]
opt = {sys.argv[i][2:]: sys.argv[i + 1] for i in range(3, len(sys.argv) - 1, 2)}
FR = [int(x) for x in opt["frames"].split("-")] if opt.get("frames") else None
SCALE = float(opt.get("scale", 1.0))
cfg = json.load(open(shots_path))
FPS = cfg["fps"]
os.makedirs(odir, exist_ok=True)
W, H = int(1080 * SCALE), int(1920 * SCALE)
MAG = -0.9
SPAN = 2.55 * 0.86

# mosaic in world units (1 unit ~ rod spacing)
rng = np.random.default_rng(7)
EXT = 150.0
pts = []
dy = math.sqrt(3) / 2
for j in range(int(-EXT * 1.8 / dy), int(EXT * 1.8 / dy)):
    for i in range(int(-EXT), int(EXT)):
        x = i + (j % 2) * 0.5 + rng.normal(0, 0.09)
        y = j * dy + rng.normal(0, 0.09)
        pts.append((x, y))
P = np.array(pts, np.float32)
CONE = rng.random(len(P)) < 0.05
HUE = rng.random(len(P))
PH = rng.random(len(P)) * 6.283
# fibres: a subset of cells sends a fibre that sweeps down towards the optic disc at (40, 420)
FIB = rng.choice(len(P), 500, replace=False)
DISC = np.array([40.0, 420.0], np.float32)


def flame_map(tg):
    """activation lookup: world (x, y) -> 0..1 from the projected flame picture (y down on screen)."""
    st = flame_state(tg)
    im = np.asarray(retina_image(st, MAG, False, SPAN, 512), np.float32) / 255.0
    lum = im.max(axis=2)
    return lum, im


def world_to_map(xy, size, half):
    u = (xy[:, 0] / half * 0.5 + 0.5) * (size - 1)
    v = (xy[:, 1] / half * 0.5 + 0.5) * (size - 1)
    return u, v


def render(ts, tg, D):
    lum, im = flame_map(tg)
    size = lum.shape[0]
    # the flame picture occupies the retina map; centre the view on the flame
    half = 125.0                                     # world half-width covered by the whole map
    cx, cy = 0.0, -2.0
    zoom = math.exp(math.log(1.0) + (math.log(5.5) - math.log(1.0)) * min(1.0, (ts / (D * 0.8))) ** 1.4)
    view_w = 120.0 / zoom                            # world units across the frame
    ppu = W / view_w
    tx = cx + 0.0 * ts
    ty = cy + 16.0 * (min(1.0, ts / D) ** 1.5)                # drift towards the nerve side
    sx = (P[:, 0] - tx) * ppu + W / 2
    sy = (P[:, 1] - ty) * ppu + H / 2
    vis = (sx > -20) & (sx < W + 20) & (sy > -20) & (sy < H + 20)
    u, v = world_to_map(P[vis], size, half)
    ui = np.clip(u.astype(int), 0, size - 1)
    vi = np.clip(v.astype(int), 0, size - 1)
    act = lum[vi, ui]
    colm = im[vi, ui]
    canvas = np.zeros((H, W, 3), np.float32)
    rad_px = np.where(CONE[vis], 0.62, 0.36) * ppu
    hue = HUE[vis]
    base = np.stack([0.05 + 0.10 * hue, 0.20 + 0.10 * hue, 0.30 + 0.05 * (1 - hue)], 1) * 0.22
    cone_base = np.array([0.35, 0.10, 0.40]) * 0.35
    base[CONE[vis]] = cone_base
    tw = 0.72 + 0.28 * np.sin(PH[vis] + ts * 11.0)
    c = base * (1 - act[:, None]) + (colm * 0.62 * tw[:, None] + 0.06 * act[:, None]) * act[:, None]
    X, Y = sx[vis], sy[vis]
    if ppu < 3.5:
        # far: splat as points (cells smaller than pixels blend into the picture)
        xi = np.clip(X.astype(int), 0, W - 1)
        yi = np.clip(Y.astype(int), 0, H - 1)
        np.add.at(canvas, (yi, xi), c * min(1.0, ppu * ppu * 0.35))
        canvas = cv2.GaussianBlur(canvas, (0, 0), max(0.6, ppu * 0.35))
    else:
        for x, y, r, cc in zip(X, Y, rad_px, c):
            cv2.circle(canvas, (int(x * 4), int(y * 4)), max(1, int(r * 4)), tuple(float(k) for k in cc), -1,
                       lineType=cv2.LINE_AA, shift=2)
        # inner bright spot (outer segment seen end-on)
        canvas = cv2.GaussianBlur(canvas, (0, 0), max(0.5, ppu * 0.08))
    # fibres and pulses (appear once cells are resolvable)
    fib_u = min(1.0, max(0.0, (ppu - 18.0) / 12.0))
    if fib_u > 0:
        lay = np.zeros_like(canvas)
        fp = P[FIB]
        uu, vv = world_to_map(fp, size, half)
        fa = lum[np.clip(vv.astype(int), 0, size - 1), np.clip(uu.astype(int), 0, size - 1)]
        for k, (p0, a) in enumerate(zip(fp, fa)):
            # quadratic curve from cell to optic disc
            ctrl = np.array([p0[0] * 0.6 + DISC[0] * 0.4, p0[1] + 60.0])
            tt = np.linspace(0, 1, 40)[:, None]
            curve = (1 - tt) ** 2 * p0 + 2 * (1 - tt) * tt * ctrl + tt ** 2 * DISC
            cs = np.stack([(curve[:, 0] - tx) * ppu + W / 2, (curve[:, 1] - ty) * ppu + H / 2], 1)
            if not ((cs[:, 0] > 0) & (cs[:, 0] < W) & (cs[:, 1] > 0) & (cs[:, 1] < H)).any():
                continue
            cv2.polylines(lay, [np.int32(cs * 4)], False, (0.05, 0.11, 0.20), 1, cv2.LINE_AA, shift=2)
            if a > 0.25:
                ph = ((ts * 0.9 + k * 0.137) % 1.0)
                for dph in (0.0, 0.5):
                    q = (ph + dph) % 1.0
                    j = int(q * 39)
                    seg = cs[max(0, j - 3):j + 1]
                    if len(seg) > 1:
                        cv2.polylines(lay, [np.int32(seg * 4)], False, (float(a), float(0.85 * a), float(0.45 * a)), 2,
                                      cv2.LINE_AA, shift=2)
        lay = lay + cv2.GaussianBlur(lay, (0, 0), 3.0) * 1.2
        canvas = canvas * 1.0 + lay * fib_u
    glow = cv2.GaussianBlur(canvas, (0, 0), 14 * SCALE)
    out = canvas + glow * 0.45
    return np.clip(out, 0, 1)


if __name__ == "__main__":
    gi0 = 0
    for sh in cfg["shots"]:
        n = int(round(sh["dur"] * FPS))
        if sh["kind"] == "cells":
            for i in range(n):
                gi = gi0 + i
                if FR and not (FR[0] <= gi <= FR[1]):
                    continue
                p = os.path.join(odir, f"f_{gi:04d}.png")
                if os.path.exists(p):
                    continue
                img = render(i / FPS, gi / FPS, sh["dur"])
                cv2.imwrite(p, (img[..., ::-1] * 255).astype(np.uint8))
                print("frame", gi, flush=True)
        gi0 += n
