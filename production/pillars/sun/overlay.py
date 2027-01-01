#!/usr/bin/env python3
"""2D pass for SUN1: bloom on bright light, frame-0 title, pills and labels, honesty tags, vignette and grain.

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
BLOOM = {"hook": 0.55, "ending": 0.55, "sunset": 0.6, "split": 1.0, "scatter": 1.0, "curve": 0.9, "stars": 1.1}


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


def title(d, text, a=1.0):
    lines = text.split("|")
    for kk, ln in enumerate(lines):
        col = GOLD if kk == len(lines) - 1 else (255, 255, 255)
        outlined(d, (540, 215 + kk * 92), ln, F("Black", 80), (*col, int(255 * a)))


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
        im = Image.open(src).convert("RGB")
        if im.size != (W, H):
            im = im.resize((W, H), Image.LANCZOS)
        im = bloom(im, BLOOM.get(k, 0.0)).convert("RGBA")
        an = anchors.get(str(g), {})
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        if k == "hook":
            title(d, sh.get("title", ""), 1.0)
            alt = an.get("alt_km", 0.0)
            txt = f"ALTITUDE {alt:,.0f} KM" if alt >= 1 else f"ALTITUDE {alt * 1000:,.0f} M"
            pill(d, (540, 1650), txt, F("Black", 40), WHITE, 1.0)
            tag(d, "Physically based sky \u00b7 Sun enlarged, not to scale")
        if k == "ending":
            a = fade(ts, D - 0.6, 0.45)
            title(d, cfg["shots"][0].get("title", ""), a)
            alt = an.get("alt_km", 0.0)
            txt = f"ALTITUDE {alt:,.0f} KM" if alt >= 1 else f"ALTITUDE {alt * 1000:,.0f} M"
            pill(d, (540, 1650), txt, F("Black", 40), WHITE, fade(ts, 0.1))
            tag(d, "Physically based sky \u00b7 Sun enlarged, not to scale")
        if k == "split":
            pill(d, (540, 250), "SUNLIGHT = EVERY COLOR", F("Black", 50), WHITE, fade(ts, 0.5) * (1 - fade(ts, D * 0.62)))
            pill(d, (540, 250), "ALL TOGETHER = WHITE", F("Black", 50), GOLD, fade(ts, D * 0.66))
            tag(d, "Illustration")
        if k == "scatter":
            pill(d, (540, 250), "AIR SCATTERS BLUE MOST", F("Black", 50), CYAN, fade(ts, 0.3))
            pill(d, (540, 355), "SCATTERED BLUE = BLUE SKY", F("Bold", 40), WHITE, fade(ts, D * 0.5))
            tag(d, "Illustration \u00b7 molecules and light not to scale")
        if k == "sunset":
            pill(d, (540, 250), "MORE AIR = MORE BLUE LOST", F("Black", 48), ORANGE, fade(ts, 0.4))
            tag(d, "Physically based sky \u00b7 Sun enlarged, not to scale")
        if k == "curve":
            pill(d, (540, 250), "THE SUN'S LIGHT, COLOR BY COLOR", F("Black", 44), WHITE, fade(ts, 0.15))
            pk = an.get("peak")
            if pk and an.get("reveal_x", -9) > -0.3:
                a = fade(ts, D * 0.5)
                x = min(max(pk[0], 260), W - 260)
                pill(d, (x, pk[1] - 150), "BRIGHTEST: BLUE-GREEN", F("Black", 40), BLUEGREEN, a)
                pill(d, (x, pk[1] - 75), "\u2248 500 NM", F("Bold", 34), WHITE, a)
            pill(d, (540, 1650), "SURFACE \u2248 5,772 K", F("Bold", 36), WHITE, fade(ts, D * 0.7))
            tag(d, "Measured per wavelength \u00b7 illustration")
        if k == "stars":
            st = an.get("star")
            gu = an.get("green_u", 0.0)
            if st and st[2] > 0:
                x, y = min(max(st[0], 200), W - 200), st[1]
                pill(d, (x, y - 150), "A GREEN STAR?", F("Black", 42), (120, 255, 140), fade(ts, 0.3) * (1 - gu))
                pill(d, (x, y - 150), "LOOKS WHITE", F("Black", 42), WHITE, gu)
            pill(d, (540, 250), "NO STAR LOOKS GREEN", F("Black", 50), GOLD, fade(ts, D * 0.72))
            tag(d, "Illustration \u00b7 star colors simplified")
        out = Image.alpha_composite(im, lay)
        finish(out, g).save(os.path.join(odir, f"f_{g:04d}.png"))
    fi += n
print("overlay done")
