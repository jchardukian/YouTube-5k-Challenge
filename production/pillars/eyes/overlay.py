#!/usr/bin/env python3
"""2D pass for EYES1: bloom on bright light, frame-0 title, pills and labels, honesty tags, vignette and grain.

  python3 overlay.py SHOTS_FINAL.json SRC_DIR OUT_DIR [--frames A-B]

Frames are global-numbered in SRC_DIR (scene.py output, with overlay.json anchors). Writes OUT_DIR/f_####.png."""
import json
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
CYAN = (130, 225, 255)
BLUEGREEN = (90, 255, 200)
ORANGE = (255, 170, 90)
WHITE = (240, 244, 252)

yy, xx = np.mgrid[0:H, 0:W]
r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.46) / (H * 0.62)) ** 2)
VIG = np.clip(1.0 - 0.40 * np.clip(r - 0.6, 0, 1) ** 1.6, 0.5, 1.0)[..., None].astype(np.float32)
BLOOM = {"bench": 0.75, "cells": 0.55}
RED = (255, 120, 110)
GREEN = (120, 255, 150)


def bloom(im, amt):
    if amt <= 0:
        return im
    a = np.asarray(im.convert("RGB"), dtype=np.float32) / 255.0
    hi = np.clip((a - 0.55) / 0.45, 0, 1) ** 1.5
    small = Image.fromarray((hi * 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BILINEAR)
    acc = np.zeros_like(a)
    for rad, wgt in ((3, 0.55), (10, 0.45), (28, 0.35)):
        b = small.filter(ImageFilter.GaussianBlur(rad)).resize((W, H), Image.BILINEAR)
        acc += np.asarray(b, dtype=np.float32) / 255.0 * wgt
    out = 1 - (1 - a) * (1 - np.clip(acc * amt, 0, 1))      # screen blend
    return Image.fromarray(np.clip(out * 255, 0, 255).astype(np.uint8))


def finish(im, fi):
    rng = np.random.default_rng(1000 + fi)
    a = np.asarray(im.convert("RGB"), dtype=np.float32)
    a *= VIG
    g = rng.normal(0, 2.2, (H // 2, W // 2, 1)).astype(np.float32)
    a += np.repeat(np.repeat(g, 2, 0), 2, 1)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def outlined(d, xy, text, font, fill=(255, 255, 255), stroke=9, anchor="mm"):
    al = fill[3] if len(fill) == 4 else 255
    d.text(xy, text, font=font, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0, al))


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


def title(d, text, a=1.0):
    if a <= 0.02:
        return
    lines = text.split("|")
    for kk, ln in enumerate(lines):
        col = GOLD if kk == len(lines) - 1 else (255, 255, 255)
        outlined(d, (540, 215 + kk * 92), ln, F("Black", 80), (*col, int(255 * a)))


def flame_labels(d, an, a):
    tp, it = an.get("tip"), an.get("itip")
    if tp and tp[2] > 0:
        pill(d, (min(max(tp[0], 190), W - 190), tp[1] - 95), "REAL FLAME", F("Black", 36), WHITE, a)
    ib = an.get("ibase")
    if it and ib and it[2] > 0:
        pill(d, (min(max(it[0], 230), W - 230), max(it[1], ib[1]) + 90), "WHAT YOUR EYE GETS", F("Black", 36), GOLD, a)


TAG3D = "Illustration \u00b7 eye not to scale"
fi = 0
for sh in cfg["shots"]:
    n = int(round(sh["dur"] * FPS))
    for i in range(n):
        g = fi + i
        if FRANGE and not (FRANGE[0] <= g <= FRANGE[1]):
            continue
        ts, D, k, nm = i / FPS, sh["dur"], sh["kind"], sh["name"]
        src = os.path.join(sdir, f"f_{g:04d}.png")
        if not os.path.exists(src):
            print("missing", src)
            continue
        im = Image.open(src).convert("RGB")
        if im.size != (W, H):
            im = im.resize((W, H), Image.LANCZOS)
        im = bloom(im, BLOOM.get(k, 0.0)).convert("RGBA")
        an = anchors.get(str(g), {})
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        ov = sh.get("ov", {})
        def at(key, dflt):
            return ov.get(key, dflt) * D if ov.get(key, dflt) <= 1.0 else ov.get(key, dflt)
        if nm == "hook":
            title(d, sh.get("title", ""), 1.0)
            flame_labels(d, an, 1.0)
            tag(d, TAG3D)
        if nm == "invert":
            pill(d, (540, 250), "TOP \u2192 BOTTOM", F("Black", 52), GOLD, fade(ts, at("tb", 0.08)))
            pill(d, (540, 355), "LEFT \u2192 RIGHT", F("Black", 52), CYAN, fade(ts, at("lr", 0.5)))
            ln = an.get("lens")
            if ln and ln[2] > 0:
                pill(d, (ln[0], ln[1] - 70), "LENS", F("Bold", 34), WHITE, fade(ts, 0.3) * (1 - fade(ts, D * 0.45)))
            rt = an.get("ret")
            if rt and rt[2] > 0:
                pill(d, (min(max(rt[0], 170), W - 170), rt[1] - 90), "RETINA", F("Bold", 34), WHITE,
                     fade(ts, 0.6) * (1 - fade(ts, D * 0.45)))
            tag(d, TAG3D)
        if k == "cells":
            pill(d, (540, 250), "\u2248 100 MILLION LIGHT CELLS", F("Black", 48), GOLD, fade(ts, at("cnt", 0.15)))
            pill(d, (540, 355), "ALL FIRING UPSIDE DOWN", F("Bold", 40), WHITE, fade(ts, at("up", 0.55)))
            tag(d, "Illustration \u00b7 rods and cones, not to scale")
        if nm == "goggles":
            outlined(d, (540, 250), "1999", F("Black", 120), (*GOLD, int(255 * fade(ts, 0.1))))
            pr = an.get("prism")
            pill(d, (540, 390), "GOGGLES THAT FLIP IT BACK", F("Black", 44), WHITE, fade(ts, at("gg", 0.25)))
            pill(d, (540, 1650), "4 VOLUNTEERS \u00b7 UP TO 10 DAYS", F("Bold", 38), WHITE, fade(ts, at("vol", 0.6)))
            tag(d, "Illustration \u00b7 Linden et al., Perception, 1999")
            _ = pr
        if nm == "days":
            t0, t1 = at("d0", 0.02), at("d1", 0.75)
            day = 1 + int(9 * min(1.0, max(0.0, (ts - t0) / max(1e-6, t1 - t0))))
            outlined(d, (540, 250), f"DAY {day}", F("Black", 110), (*WHITE, 255))
            pill(d, (540, 1560), "MOVING NORMALLY:  YES", F("Black", 42), GREEN, fade(ts, at("mv", 0.2)))
            pill(d, (540, 1660), "WORLD TURNS UPRIGHT:  NO", F("Black", 42), RED, fade(ts, at("up", 0.6)))
            tag(d, "Illustration \u00b7 Linden et al., Perception, 1999")
        if nm == "ending":
            a = fade(ts, D - 0.6, 0.45)
            title(d, cfg["shots"][0].get("title", ""), a)
            flame_labels(d, an, a)
            pill(d, (540, 280), "YOUR BRAIN NEVER FLIPS IT", F("Black", 46), GOLD,
                 fade(ts, at("nf", 0.25)) * (1 - fade(ts, D - 1.2, 0.3)))
            tag(d, TAG3D)
        out = Image.alpha_composite(im, lay)
        finish(out, g).save(os.path.join(odir, f"f_{g:04d}.png"))
    fi += n
print("overlay done")
