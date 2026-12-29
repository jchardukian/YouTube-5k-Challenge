#!/usr/bin/env python3
"""2D overlay pass for MANCH1: frame-0 title, the credited real photo segment (slow push-in), small labels,
vignette + grain. Reads rendered frames + overlay.json from scene.py, writes OUT/f_####.png (1080x1920) for every
global frame, including the photo shot (which scene.py does not render).

  python3 overlay.py SHOTS.json FRAMES_DIR OUT_DIR [--frames A-B]"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
shots_path, fdir, odir = sys.argv[1:4]
opt = {sys.argv[i][2:]: sys.argv[i + 1] for i in range(4, len(sys.argv) - 1, 2)}
FRANGE = [int(x) for x in opt["frames"].split("-")] if opt.get("frames") else None
cfg = json.load(open(shots_path))
FPS = cfg["fps"]
os.makedirs(odir, exist_ok=True)
FD = "/usr/share/fonts/opentype/inter/"
F = lambda w, s: ImageFont.truetype(FD + f"InterDisplay-{w}.otf", s)   # noqa: E731
W, H = 1080, 1920
GOLD = (255, 225, 80)
PHOTO = os.path.join(HERE, "photos", "manchineel_fruit_hillewaert.jpg")
PHOTO_CREDIT = "Photo: Hans Hillewaert, CC BY-SA 3.0"

yy, xx = np.mgrid[0:H, 0:W]
r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.46) / (H * 0.62)) ** 2)
VIG = np.clip(1.0 - 0.5 * np.clip(r - 0.55, 0, 1) ** 1.6, 0.4, 1.0)[..., None].astype(np.float32)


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


def pill(d, xy, text, font, color, a=1.0, anchor="mm", bg=185):
    x, y = xy
    bb = d.textbbox((x, y), text, font=font, anchor=anchor)
    d.rounded_rectangle((bb[0] - 24, bb[1] - 15, bb[2] + 24, bb[3] + 15), 24, fill=(6, 9, 18, int(bg * a)),
                        outline=(255, 255, 255, int(45 * a)), width=2)
    d.text((x, y), text, font=font, fill=(*color, int(255 * a)), anchor=anchor)


def small_tag(d, text, a=1.0, xy=(540, 1860), anchor="mm", size=30):
    d.text(xy, text, font=F("Medium", size), fill=(225, 228, 235, int(225 * a)), anchor=anchor,
           stroke_width=2, stroke_fill=(0, 0, 0))


_photo = None


def photo_frame(ts, dur):
    """Portrait crop of the real photo with a slow push-in toward the fruit."""
    global _photo
    if _photo is None:
        Image.MAX_IMAGE_PIXELS = None
        _photo = Image.open(PHOTO).convert("RGB")
    pw, ph = _photo.size
    # fruit sits around (0.52, 0.5) of the frame in the source photo
    cx, cy = 0.53 * pw, 0.51 * ph
    z = 1.0 + 0.10 * (ts / dur)
    ch = ph / z
    cw = ch * 9 / 16
    x0 = min(max(cx - cw / 2, 0), pw - cw)
    y0 = min(max(cy - ch / 2, 0), ph - ch)
    return _photo.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS).convert("RGBA")


fi = 0
for sh in cfg["shots"]:
    n = int(round(sh["dur"] * FPS))
    for i in range(n):
        g = fi + i
        if FRANGE and not (FRANGE[0] <= g <= FRANGE[1]):
            continue
        ts = i / FPS
        if sh["kind"] == "photo":
            im = photo_frame(ts, sh["dur"])
        else:
            src = os.path.join(fdir, f"f_{g:04d}.png")
            if not os.path.exists(src):
                continue
            im = Image.open(src).convert("RGBA")
            if im.size != (W, H):
                im = im.resize((W, H), Image.LANCZOS)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        if sh.get("title"):
            lines = sh["title"].split("|")
            for k, ln in enumerate(lines):
                outlined(d, (540, 300 + k * 112), ln, F("Black", 88), GOLD if k == len(lines) - 1 else (255, 255, 255))
        if sh["kind"] == "photo":
            a = fade(ts, 0.3)
            pill(d, (540, 250), "Manchineel", F("Black", 64), (255, 255, 255), a)
            pill(d, (540, 360), "Hippomane mancinella", F("BoldItalic", 44), GOLD, a)
            small_tag(d, PHOTO_CREDIT, 1.0, xy=(540, 1868), size=28)
        if sh["kind"] == "leafdrip" and ts > 0.8:
            a = fade(ts, 0.8)
            pill(d, (540, 250), "Guinness World Records:", F("Bold", 44), (240, 244, 252), a)
            pill(d, (540, 350), "MOST DANGEROUS TREE", F("Black", 60), GOLD, a)
        if sh["kind"] == "bite" and ts > 0.5:
            pill(d, (540, 250), "Tobago · reported in the BMJ, 2000", F("Bold", 42), (240, 244, 252), fade(ts, 0.5))
        if sh["kind"] == "trunk" and ts > 0.3:
            pill(d, (540, 250), "\u201cmanzanilla de la muerte\u201d", F("BoldItalic", 50), GOLD, fade(ts, 0.3))
            pill(d, (540, 350), "little apple of death", F("Bold", 42), (240, 244, 252), fade(ts, 0.6))
        out = Image.alpha_composite(im, lay)
        finish(out, g).save(os.path.join(odir, f"f_{g:04d}.png"))
    fi += n
print("overlay done")
