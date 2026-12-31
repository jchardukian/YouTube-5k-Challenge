#!/usr/bin/env python3
"""2D pass for MOON1: frame-0 title, labels that follow the moons (anchors from scene.py's overlay.json), pills,
synced spin/orbit rings, small honesty tags, vignette and grain.

  python3 overlay.py SHOTS_FINAL.json SRC_DIR OUT_DIR [--frames A-B]

Frames are global-numbered in SRC_DIR (scene.py output). Writes OUT_DIR/f_####.png (1080x1920)."""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

shots_path, sdir, odir = sys.argv[1:4]
opt = {sys.argv[i][2:]: sys.argv[i + 1] for i in range(4, len(sys.argv) - 1, 2)}
FRANGE = [int(x) for x in opt["frames"].split("-")] if opt.get("frames") else None
cfg = json.load(open(shots_path))
FPS = cfg["fps"]
os.makedirs(odir, exist_ok=True)
anchors = json.load(open(os.path.join(sdir, "overlay.json")))
FD = "/usr/share/fonts/opentype/inter/"
F = lambda w, s: ImageFont.truetype(FD + f"InterDisplay-{w}.otf", s)   # noqa: E731
W, H = 1080, 1920
GOLD = (255, 225, 80)
RED = (255, 95, 80)
CYAN = (130, 225, 255)
GREEN = (120, 255, 150)
WHITE = (240, 244, 252)

yy, xx = np.mgrid[0:H, 0:W]
r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.46) / (H * 0.62)) ** 2)
VIG = np.clip(1.0 - 0.45 * np.clip(r - 0.6, 0, 1) ** 1.6, 0.45, 1.0)[..., None].astype(np.float32)


def finish(im, fi):
    rng = np.random.default_rng(1000 + fi)
    a = np.asarray(im.convert("RGB"), dtype=np.float32)
    a *= VIG
    g = rng.normal(0, 2.4, (H // 2, W // 2, 1)).astype(np.float32)
    a += np.repeat(np.repeat(g, 2, 0), 2, 1)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def outlined(d, xy, text, font, fill=(255, 255, 255), stroke=9, anchor="mm"):
    d.text(xy, text, font=font, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))


def fade(ts, t0, dur=0.3):
    return max(0.0, min(1.0, (ts - t0) / dur))


def pill(d, xy, text, font, color, a=1.0, anchor="mm", dot=None):
    if a <= 0:
        return
    x, y = xy
    bb = d.textbbox((x, y), text, font=font, anchor=anchor)
    pad_l = 24 + (34 if dot else 0)
    d.rounded_rectangle((bb[0] - pad_l, bb[1] - 15, bb[2] + 24, bb[3] + 15), 24, fill=(6, 9, 18, int(190 * a)),
                        outline=(255, 255, 255, int(45 * a)), width=2)
    if dot:
        cy = (bb[1] + bb[3]) / 2
        d.ellipse((bb[0] - 44, cy - 11, bb[0] - 22, cy + 11), fill=(*dot, int(255 * a)))
    d.text((x, y), text, font=font, fill=(*color, int(255 * a)), anchor=anchor)


def tag(d, text, a=1.0, y=1862, size=28):
    d.text((540, y), text, font=F("Medium", size), fill=(225, 228, 235, int(215 * a)), anchor="mm",
           stroke_width=2, stroke_fill=(0, 0, 0))


def follow_label(d, gi, key, text, color, dx, dy, a=1.0, side=False):
    an = anchors.get(str(gi), {}).get(key)
    if not an or an[2] <= 0:
        return
    if side:
        dx = 200 if an[0] < 540 else -200
    x, y = an[0] + dx, an[1] + dy
    x = min(max(x, 170), W - 170)
    pill(d, (x, y), text, F("Black", 40), color, a)


def ring(d, cx, cy, rad, frac, color, a=1.0):
    d.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), outline=(255, 255, 255, int(60 * a)), width=8)
    if frac > 0:
        d.arc((cx - rad, cy - rad, cx + rad, cy + rad), -90, -90 + 360 * min(1.0, frac), fill=(*color, int(255 * a)),
              width=10)


fi = 0
for sh in cfg["shots"]:
    n = int(round(sh["dur"] * FPS))
    for i in range(n):
        g = fi + i
        if FRANGE and not (FRANGE[0] <= g <= FRANGE[1]):
            continue
        ts, D, k = i / FPS, sh["dur"], sh["kind"]
        src = os.path.join(sdir, f"f_{g:04d}.png")
        if not os.path.exists(src):
            print("missing", src)
            continue
        im = Image.open(src).convert("RGBA")
        if im.size != (W, H):
            im = im.resize((W, H), Image.LANCZOS)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        if sh.get("title"):
            lines = sh["title"].split("|")
            for kk, ln in enumerate(lines):
                outlined(d, (540, 215 + kk * 88), ln, F("Black", 72), GOLD if kk == len(lines) - 1 else (255, 255, 255))
        if k in ("hook", "ending"):
            a = 1.0 if k == "hook" else fade(ts, 0.2)
            follow_label(d, g, "moon", "SPINS", RED, 0, 10, a, side=True)
            follow_label(d, g, "ghost", "NO SPIN", CYAN, 0, -82, a)
            tag(d, "Not to scale", a)
        if k == "nospin":
            pill(d, (540, 250), "IF THE MOON DIDN'T SPIN", F("Black", 50), CYAN, fade(ts, 0.15))
            tag(d, "Seen from Earth \u00b7 model, not to scale")
        if k == "sync":
            fr = ts / D
            pill(d, (540, 230), "1 TURN = 1 ORBIT", F("Black", 52), WHITE, fade(ts, 0.1))
            a = fade(ts, 0.3)
            ry = 1640
            ring(d, 330, ry, 56, fr, RED, a)
            ring(d, 750, ry, 56, fr, GOLD, a)
            d.text((330, ry), "TURN", font=F("Black", 28), fill=(*RED, int(255 * a)), anchor="mm")
            d.text((750, ry), "ORBIT", font=F("Black", 28), fill=(*GOLD, int(255 * a)), anchor="mm")
            days = f"{27.3 * fr:4.1f} DAYS"
            outlined(d, (330, ry + 92), days, F("Black", 36), (255, 255, 255, int(255 * a)), stroke=6)
            outlined(d, (750, ry + 92), days, F("Black", 36), (255, 255, 255, int(255 * a)), stroke=6)
            tag(d, "Not to scale")
        if k == "tides":
            pill(d, (540, 250), "THE YOUNG MOON", F("Black", 52), (255, 170, 90), fade(ts, 0.15))
            pill(d, (540, 355), "EARTH'S PULL BRAKES ITS SPIN", F("Bold", 40), WHITE, fade(ts, D * 0.4))
            tag(d, "Illustration")
        if k == "farside":
            pill(d, (540, 250), "THE FAR SIDE", F("Black", 52), WHITE, fade(ts, D * 0.6))
            pill(d, (540, 355), "FIRST SEEN 1959 \u00b7 LUNA 3", F("Bold", 40), GOLD, fade(ts, D * 0.72))
            tag(d, "Surface map: Solar System Scope (CC BY 4.0), from NASA data")
        if k == "laser":
            pill(d, (268, 860), "+3.8 CM A YEAR", F("Black", 46), GREEN, fade(ts, D * 0.45))
            pill(d, (268, 760), "LASER \u2192 APOLLO MIRROR", F("Bold", 32), WHITE, fade(ts, 0.2))
            tag(d, "Not to scale")
        out = Image.alpha_composite(im, lay)
        finish(out, g).save(os.path.join(odir, f"f_{g:04d}.png"))
    fi += n
print("overlay done")
