#!/usr/bin/env python3
"""2D overlay pass for JELLY1: frame-0 title, life-cycle tracker, labels, genome card, vignette + grain.
Reads rendered frames + overlay.json from scene.py, writes OUT/f_####.png (1080x1920).

  python3 overlay.py SHOTS.json FRAMES_DIR OUT_DIR [--step N]"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

shots_path, fdir, odir = sys.argv[1:4]
opt = {sys.argv[i][2:]: sys.argv[i + 1] for i in range(4, len(sys.argv) - 1, 2)}
STEP = int(opt.get("step", 1))
FRANGE = [int(x) for x in opt["frames"].split("-")] if opt.get("frames") else None
cfg = json.load(open(shots_path))
ov = json.load(open(os.path.join(fdir, "overlay.json")))
FPS = ov["fps"]
os.makedirs(odir, exist_ok=True)
FD = "/usr/share/fonts/opentype/inter/"
F = lambda w, s: ImageFont.truetype(FD + f"InterDisplay-{w}.otf", s)   # noqa: E731
W, H = 1080, 1920
shots = {s["name"]: s for s in cfg["shots"]}
GOLD = (255, 225, 80)
RED = (255, 95, 80)
TEAL = (90, 210, 255)

# vignette + grain (static vignette, per-frame grain)
yy, xx = np.mgrid[0:H, 0:W]
r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.46) / (H * 0.62)) ** 2)
VIG = np.clip(1.0 - 0.55 * np.clip(r - 0.55, 0, 1) ** 1.6, 0.35, 1.0)[..., None].astype(np.float32)
rng = np.random.default_rng(3)


def finish(im, fi):
    a = np.asarray(im.convert("RGB"), dtype=np.float32)
    a *= VIG
    g = rng.normal(0, 3.2, (H // 2, W // 2, 1)).astype(np.float32)
    g = np.repeat(np.repeat(g, 2, 0), 2, 1)
    a += g
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def outlined(d, xy, text, font, fill=(255, 255, 255), stroke=8, anchor="mm"):
    d.text(xy, text, font=font, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))


def fade(ts, t0, dur=0.35):
    return max(0.0, min(1.0, (ts - t0) / dur))


def pill(d, xy, text, font, color, a=1.0, anchor="mm", bg=190):
    x, y = xy
    bb = d.textbbox((x, y), text, font=font, anchor=anchor)
    d.rounded_rectangle((bb[0] - 24, bb[1] - 15, bb[2] + 24, bb[3] + 15), 24, fill=(6, 9, 18, int(bg * a)),
                        outline=(255, 255, 255, int(45 * a)), width=2)
    d.text((x, y), text, font=font, fill=(*color, int(255 * a)), anchor=anchor)


def small_tag(d, text, a=1.0, xy=(1040, 120), anchor="rm"):
    d.text(xy, text, font=F("Medium", 34), fill=(205, 212, 228, int(210 * a)), anchor=anchor,
           stroke_width=2, stroke_fill=(0, 0, 0))


STAGES = ["MEDUSA", "CYST", "POLYP"]


def tracker(d, stage_f, a=1.0, reverse_arrow=True):
    """Life-cycle tracker at the top: MEDUSA -> CYST -> POLYP, current stage highlighted."""
    y = 200
    xs = [205, 540, 875]
    d.rounded_rectangle((70, y - 72, 1010, y + 72), 36, fill=(6, 9, 18, int(175 * a)), outline=(255, 255, 255, int(40 * a)), width=2)
    for i in range(2):
        x0, x1 = xs[i] + 128, xs[i + 1] - 118
        d.line((x0, y, x1, y), fill=(255, 255, 255, int(110 * a)), width=4)
        d.polygon([(x1, y), (x1 - 16, y - 10), (x1 - 16, y + 10)], fill=(255, 255, 255, int(140 * a)))
    for i, nm in enumerate(STAGES):
        on = max(0.0, 1 - abs(stage_f - i))
        col = tuple(int(c0 + (c1 - c0) * on) for c0, c1 in zip((150, 160, 180), GOLD))
        d.text((xs[i], y), nm, font=F("Black", 48 if on > 0.5 else 42), fill=(*col, int(255 * a)), anchor="mm")


def genome_card(d, ts, a):
    small_tag(d, "illustration", a)
    d.rounded_rectangle((70, 230, 1010, 900), 40, fill=(6, 9, 18, int(200 * a)), outline=(255, 255, 255, int(50 * a)), width=2)
    d.text((540, 320), "2022", font=F("Black", 120), fill=(*GOLD, int(255 * a)), anchor="mm")
    d.text((540, 420), "Its genome, read", font=F("Bold", 54), fill=(240, 244, 252, int(255 * a)), anchor="mm")
    rows = [("T. dohrnii", "reverses its life cycle", 9, 3), ("T. rubra", "close relative, can't", 9, 0)]
    for k, (nm, sub, n, extra) in enumerate(rows):
        y = 545 + k * 165
        d.text((120, y - 30), nm, font=F("BoldItalic", 46), fill=(255, 255, 255, int(255 * a)), anchor="lm")
        d.text((120, y + 18), sub, font=F("Medium", 32), fill=(190, 198, 215, int(230 * a)), anchor="lm")
        x = 486
        for j in range(n):
            col = (120, 140, 170)
            if j in (2, 5, 7):
                col = TEAL
            d.rounded_rectangle((x, y - 26, x + 30, y + 26), 7, fill=(*col, int(235 * a)))
            x += 37
            if extra and j in (2, 5, 7):
                b = fade(ts, 0.9 + 0.35 * [2, 5, 7].index(j), 0.3) * a
                d.rounded_rectangle((x, y - 26, x + 30, y + 26), 7, fill=(*TEAL, int(255 * b)), outline=(255, 255, 255, int(200 * b)), width=3)
                x += 37 * b
    b = fade(ts, 2.2) * a
    d.text((540, 860), "Extra copies of DNA-repair & protection genes", font=F("Bold", 40), fill=(*TEAL, int(255 * b)), anchor="mm")
    d.text((540, 960), "Pascual-Torner et al., PNAS (2022)", font=F("Medium", 32), fill=(215, 220, 232, int(220 * a)), anchor="mm",
           stroke_width=2, stroke_fill=(0, 0, 0))


start_of, acc = {}, 0
for s in cfg["shots"]:
    start_of[s["name"]] = acc
    acc += int(round(s["dur"] * FPS))

for fr in ov["frames"]:
    fi = fr["f"]
    if fi % STEP or (FRANGE and not (FRANGE[0] <= fi <= FRANGE[1])):
        continue
    src = os.path.join(fdir, f"f_{fi:04d}.png")
    if not os.path.exists(src):
        continue
    sh = shots[fr["shot"]]
    ts = fr["i"] / FPS
    k = sh["kind"]
    im = Image.open(src).convert("RGBA")
    if im.size != (W, H):
        im = im.resize((W, H), Image.LANCZOS)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    if sh.get("title"):
        lines = sh["title"].split("|")
        for i, ln in enumerate(lines):
            outlined(d, (540, 330 + i * 125), ln, F("Black", 112), GOLD if i == len(lines) - 1 else (255, 255, 255), 9)
    if k == "swim" and ts > 0.6:
        a = fade(ts, 0.6)
        pill(d, (540, 230), "Turritopsis dohrnii", F("BoldItalic", 56), (255, 255, 255), a)
        pill(d, (540, 340), "about 4.5 mm across", F("Bold", 44), GOLD, a)
    if k == "collapse":
        a = fade(ts, 0.2)
        tracker(d, min(1.0, fr.get("collapse", 0.0) * 1.1), a)
    if k == "polyp":
        a = 1.0
        tracker(d, 1.0 + min(1.0, max(0.0, (fr.get("days", 0.0) - 0.08) / 0.3)), a)
        small_tag(d, "timeline sped up", fade(ts, 0.5), xy=(540, 320), anchor="mm")
    if k == "cells":
        small_tag(d, "illustration", 1.0)
        a = fade(ts, 0.4)
        pill(d, (540, 250), "CELLS SWITCH TYPE", F("Black", 60), TEAL, a)
    if k == "colony" and ts > 1.2:
        a = fade(ts, 1.2)
        pill(d, (540, 250), "CLONES", F("Black", 72), GOLD, a)
        pill(d, (540, 360), "genetically identical", F("Bold", 44), (240, 244, 252), a)
    if k == "genome":
        genome_card(d, ts, fade(ts, 0.0, 0.4))
    out = Image.alpha_composite(im, lay)
    finish(out, fi).save(os.path.join(odir, f"f_{fi:04d}.png"))
print("overlay done")
