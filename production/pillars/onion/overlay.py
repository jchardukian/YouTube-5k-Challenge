#!/usr/bin/env python3
"""2D pass for ONION1: frame-0 title, the rising tear-gas vapour on the kitchen shots (hook/ending), labels, vignette
and grain. Reads per-shot source frames and writes OUT/f_####.png (1080x1920) with global numbering.

  python3 overlay.py SHOTS_FINAL.json OUT_DIR [--frames A-B]

Each shot in SHOTS_FINAL.json has "src" (a directory of f_####.png) and "src_start" (the local frame index that maps to
the shot's first frame; default 0). Blender shots use local numbering, micro shots global numbering."""
import json
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
shots_path, odir = sys.argv[1:3]
opt = {sys.argv[i][2:]: sys.argv[i + 1] for i in range(3, len(sys.argv) - 1, 2)}
FRANGE = [int(x) for x in opt["frames"].split("-")] if opt.get("frames") else None
cfg = json.load(open(shots_path))
FPS = cfg["fps"]
os.makedirs(odir, exist_ok=True)
FD = "/usr/share/fonts/opentype/inter/"
F = lambda w, s: ImageFont.truetype(FD + f"InterDisplay-{w}.otf", s)   # noqa: E731
W, H = 1080, 1920
GOLD = (255, 225, 80)
TEALC = (110, 235, 220)

yy, xx = np.mgrid[0:H, 0:W]
r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.46) / (H * 0.62)) ** 2)
VIG = np.clip(1.0 - 0.5 * np.clip(r - 0.55, 0, 1) ** 1.6, 0.4, 1.0)[..., None].astype(np.float32)

# ---------------------------------------------------------------- vapour (2D, fbm scrolled upward)
_rng = np.random.default_rng(77)


def _noise(sz, sigma):
    a = _rng.standard_normal(sz).astype(np.float32)
    a = cv2.GaussianBlur(a, (0, 0), sigma)
    return (a - a.mean()) / (a.std() + 1e-6)


N1 = _noise((1400, 900), 26)
N2 = _noise((1400, 900), 11)
N3 = _noise((1400, 900), 45)
VX = np.arange(W, dtype=np.float32)[None, :]
VY = np.arange(H, dtype=np.float32)[:, None]


def sample(Nm, x, y):
    h, w = Nm.shape
    return cv2.remap(Nm, (x % w).astype(np.float32), (y % h).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)


def vapor(tv, amount, src_y=830, x0=200, x1=900):
    """Alpha (H,W) for a plume rising from the cut line at screen y=src_y between x0..x1."""
    up = np.clip((src_y - VY) / 900.0, 0, 1)                    # 0 at source, 1 high up
    below = np.clip((VY - src_y) / 40.0, 0, 1)
    cx = (x0 + x1) / 2 + 60 * up * np.sin(tv * 0.6)
    half = (x1 - x0) / 2 * (0.55 + 0.9 * up)
    side = np.clip(1 - np.abs(VX - cx) / half, 0, 1) ** 0.8
    # domain warp + scroll upward
    gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    wx = sample(N3, gx * 0.35, gy * 0.35 + tv * 40) * 40
    sx = (gx + wx) * 0.5
    sy = (gy + tv * 230) * 0.5
    n = 0.65 * sample(N1, sx, sy) + 0.35 * sample(N2, sx * 1.6, sy * 1.6)
    wisp = np.clip(n * 0.6 + 0.35, 0, 1) ** 1.5
    a = wisp * side * (1 - below) * np.clip(1 - up * 1.05, 0, 1) ** 0.7 * np.clip((src_y - VY + 30) / 90.0, 0, 1)
    a = cv2.GaussianBlur(a.astype(np.float32), (0, 0), 6)
    return np.clip(a * 2.2 * amount, 0, 0.62).astype(np.float32)


def apply_vapor(im, a):
    arr = np.asarray(im.convert("RGB"), np.float32)
    col = np.array([218, 246, 236], np.float32)
    blur = cv2.GaussianBlur(arr, (0, 0), 6)
    a3 = a[..., None]
    arr = arr * (1 - a3) + (blur * 0.35 + col * 0.65) * a3
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")


# ---------------------------------------------------------------- 2D helpers
def finish(im, fi):
    rng = np.random.default_rng(1000 + fi)
    a = np.asarray(im.convert("RGB"), dtype=np.float32)
    a *= VIG
    g = rng.normal(0, 3.0, (H // 2, W // 2, 1)).astype(np.float32)
    a += np.repeat(np.repeat(g, 2, 0), 2, 1)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def outlined(d, xy, text, font, fill=(255, 255, 255), stroke=9, anchor="mm"):
    d.text(xy, text, font=font, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))


def fade(ts, t0, dur=0.35):
    return max(0.0, min(1.0, (ts - t0) / dur))


def pill(d, xy, text, font, color, a=1.0, anchor="mm", bg=185, dot=None):
    x, y = xy
    bb = d.textbbox((x, y), text, font=font, anchor=anchor)
    pad_l = 24 + (34 if dot else 0)
    d.rounded_rectangle((bb[0] - pad_l, bb[1] - 15, bb[2] + 24, bb[3] + 15), 24, fill=(6, 9, 18, int(bg * a)),
                        outline=(255, 255, 255, int(45 * a)), width=2)
    if dot:
        cy = (bb[1] + bb[3]) / 2
        d.ellipse((bb[0] - 44, cy - 11, bb[0] - 22, cy + 11), fill=(*dot, int(255 * a)))
    d.text((x, y), text, font=font, fill=(*color, int(255 * a)), anchor=anchor)


def small_tag(d, text, a=1.0, xy=(540, 1860), anchor="mm", size=30):
    d.text(xy, text, font=F("Medium", size), fill=(225, 228, 235, int(225 * a)), anchor=anchor,
           stroke_width=2, stroke_fill=(0, 0, 0))


fi = 0
for sh in cfg["shots"]:
    n = int(round(sh["dur"] * FPS))
    s0 = sh.get("src_start", 0)
    for i in range(n):
        g = fi + i
        if FRANGE and not (FRANGE[0] <= g <= FRANGE[1]):
            continue
        ts = i / FPS
        li = (g if sh.get("global") else s0 + i)
        src = os.path.join(HERE, sh["src"], f"f_{li:04d}.png")
        if not os.path.exists(src):
            print("missing", src)
            continue
        im = Image.open(src).convert("RGBA")
        if im.size != (W, H):
            im = im.resize((W, H), Image.LANCZOS)
        k = sh["kind"]
        if k == "hook" and not sh.get("novapor"):
            im = apply_vapor(im, vapor(ts + 2.0, 1.0))
        elif k == "ending" and not sh.get("novapor"):
            D = sh["dur"]
            im = apply_vapor(im, vapor(ts - D + 2.0, 0.35 + 0.65 * min(1.0, ts / D)))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        if sh.get("title"):
            lines = sh["title"].split("|")
            for kk, ln in enumerate(lines):
                outlined(d, (540, 300 + kk * 112), ln, F("Black", 88), GOLD if kk == len(lines) - 1 else (255, 255, 255))
        if sh.get("novapor") and k in ("hook", "ending", "lab", "calm"):
            small_tag(d, "Illustration", 1.0, xy=(540, 1820) if k in ("calm",) else (540, 1860), size=28)
        if k == "cells":
            pill(d, (540, 250), "SULFUR COMPOUND", F("Black", 54), GOLD, fade(ts, 2.8), dot=(255, 170, 40))
            pill(d, (540, 350), "ENZYME", F("Black", 54), TEALC, fade(ts, 4.3), dot=(40, 220, 200))
            small_tag(d, "Illustration in the style of a fluorescence micrograph", 1.0, size=28)
        if k == "gas" and ts > 0.4:
            pill(d, (540, 250), "SECOND ENZYME \u2192 TEAR GAS", F("Black", 52), (240, 244, 252), fade(ts, 0.4))
            pill(d, (540, 350), "syn-propanethial-S-oxide", F("BoldItalic", 40), GOLD, fade(ts, 0.9))
            small_tag(d, "Illustration", 1.0, size=28)
        if k == "eye" and ts > 0.3:
            pill(d, (540, 250), "NERVE ENDINGS ON YOUR EYE", F("Black", 50), (240, 244, 252), fade(ts, 0.3))
            small_tag(d, "Illustration", 1.0, size=28)
        if k == "lab":
            pill(d, (540, 250), "2002 \u00b7 House Foods, Japan", F("Black", 52), (240, 244, 252), fade(ts, 0.3))
            pill(d, (540, 350), "Published in Nature", F("Bold", 42), GOLD, fade(ts, 0.8))
            if ts > sh.get("ig_at", 3.0):
                pill(d, (540, 470), "2013 Ig Nobel Prize, Chemistry", F("Black", 48), GOLD, fade(ts, sh.get("ig_at", 3.0)))
        if k == "calm" and ts > 0.3:
            pill(d, (540, 250), "LAB ONIONS \u00b7 GENE SWITCHED OFF", F("Black", 48), (240, 244, 252), fade(ts, 0.3))
            small_tag(d, "Eady et al., Plant Physiology, 2008", 1.0, size=28)
        out = Image.alpha_composite(im, lay)
        finish(out, g).save(os.path.join(odir, f"f_{g:04d}.png"))
    fi += n
print("overlay done")
