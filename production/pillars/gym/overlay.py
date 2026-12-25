#!/usr/bin/env python3
"""2D overlay pass for GYM1: frame-0 title, labels, cards, molecule/channel labels, credited photo shot.
Reads the rendered frames + overlay.json written by scene.py, writes OUT/f_####.png at 1080x1920.

  python3 overlay.py SHOTS.json FRAMES_DIR OUT_DIR [--step N]"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
shots_path, fdir, odir = sys.argv[1:4]
opt = {sys.argv[i][2:]: sys.argv[i + 1] for i in range(4, len(sys.argv) - 1, 2)}
STEP = int(opt.get("step", 1))
cfg = json.load(open(shots_path))
ov = json.load(open(os.path.join(fdir, "overlay.json")))
FPS = ov["fps"]
os.makedirs(odir, exist_ok=True)
FD = "/usr/share/fonts/opentype/inter/"
F = lambda w, s: ImageFont.truetype(FD + f"InterDisplay-{w}.otf", s)   # noqa: E731
W, H = 1080, 1920
shots = {s["name"]: s for s in cfg["shots"]}
GOLD = (255, 225, 80)


def outlined(d, xy, text, font, fill=(255, 255, 255), stroke=7, anchor="mm"):
    d.text(xy, text, font=font, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))


def panel(d, box, r=28, a=170):
    d.rounded_rectangle(box, r, fill=(6, 9, 18, a), outline=(255, 255, 255, 40), width=2)


def ease(u):
    return 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, u)))


def fade(ts, t0, dur=0.3):
    return max(0.0, min(1.0, (ts - t0) / dur))


def pill(d, xy, text, font, color, a=1.0, anchor="lm"):
    x, y = xy
    bb = d.textbbox((x, y), text, font=font, anchor=anchor)
    d.rounded_rectangle((bb[0] - 22, bb[1] - 14, bb[2] + 22, bb[3] + 14), 22, fill=(6, 9, 18, int(190 * a)))
    d.text((x, y), text, font=font, fill=(*color, int(255 * a)), anchor=anchor)


def tag_illustration(d):
    d.text((1040, 120), "illustration", font=F("Medium", 34), fill=(200, 205, 220, 200), anchor="rm")


# molecule screen y: camera eases between fold_a (dist 36) and fold_b (dist 31); lens 34, sensor 24
FOLD_D = {"fold_a": 36.0, "fold_b": 31.0}
MZ = [7.2, 0.0, -7.2]
MOLNAME = [("SPIDER VENOM", (200, 140, 255)), ("CONE SNAIL VENOM", (255, 170, 60)), ("GYMPIE-GYMPIE TOXIN", (110, 255, 130))]

PHOTO_CACHE = {}


def photo_frame(sh, u):
    p = os.path.join(HERE, sh["photo"])
    if p not in PHOTO_CACHE:
        PHOTO_CACHE[p] = Image.open(p).convert("RGB")
    im = PHOTO_CACHE[p]
    z = 1.0 + 0.10 * ease(u)
    sc = max(W / im.width, H / im.height) * z
    big = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    x0 = (big.width - W) // 2 + int(30 * (u - 0.5))
    y0 = (big.height - H) // 2 - int(40 * (u - 0.5))
    return big.crop((x0, y0, x0 + W, y0 + H)).convert("RGBA")


start_of, acc = {}, 0
for s in cfg["shots"]:
    start_of[s["name"]] = acc
    acc += int(round(s["dur"] * FPS))

for fr in ov["frames"]:
    fi = fr["f"]
    if fi % STEP:
        continue
    sh = shots[fr["shot"]]
    ts = (fi - start_of[sh["name"]]) / FPS
    u = ts / max(sh["dur"] - 1.0 / FPS, 1e-6)
    if sh["kind"] == "photo":
        im = photo_frame(sh, u)
    else:
        src = os.path.join(fdir, f"f_{fi:04d}.png")
        if not os.path.exists(src):
            continue
        im = Image.open(src).convert("RGBA").resize((W, H), Image.LANCZOS)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    if sh.get("title"):
        lines = sh["title"].split("|")
        for i, ln in enumerate(lines):
            outlined(d, (540, 660 + i * 130), ln, F("Black", 118), GOLD if i == len(lines) - 1 else (255, 255, 255), 9)
    if sh.get("label") and ts >= sh.get("label_from", 0.0):
        a = fade(ts, sh.get("label_from", 0.0))
        outlined(d, (540, 300), sh["label"], F("Black", 92), (*GOLD, int(255 * a)), 8)
        if sh["kind"] == "photo":
            d.text((540, 395), "Dendrocnide moroides", font=F("MediumItalic", 46), fill=(240, 240, 240, int(255 * a)),
                   anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0))
    if sh.get("credit"):
        d.text((540, 1865), sh["credit"], font=F("Medium", 30), fill=(235, 235, 235, 230), anchor="mm",
               stroke_width=2, stroke_fill=(0, 0, 0))
    if sh.get("card"):
        a = min(1.0, ts / 0.35)
        big, small = sh["card"]
        panel(d, (80, 170, 1000, 480), a=int(185 * a))
        d.text((540, 280), big, font=F("Black", 112 if len(big) > 6 else 140), fill=(*GOLD, int(255 * a)), anchor="mm")
        d.text((540, 400), small, font=F("Bold", 50), fill=(235, 240, 250, int(255 * a)), anchor="mm")
    if sh["kind"] == "fold":
        tag_illustration(d)
    if sh.get("mollabels"):
        cams = sh["cam"]
        e = ease(u)
        dist = FOLD_D[cams[0]] * (1 - e) + FOLD_D[cams[-1]] * e
        half = dist * 12.0 / 34.0
        for i, (nm, colr) in enumerate(MOLNAME):
            a = fade(ts, 0.6 + 0.35 * i)
            if a <= 0:
                continue
            y = 960 - MZ[i] / half * 960 - 250
            pill(d, (70, y), nm, F("Black", 50), colr, a)
    if sh.get("chlabels"):
        tag_illustration(d)
        a = fade(ts, 0.3)
        pill(d, (540, 250), "SODIUM CHANNEL", F("Black", 62), (120, 170, 255), a, anchor="mm")
        if u > 0.55:
            b = fade(ts, 0.55 * sh["dur"])
            pill(d, (540, 360), "TOXIN JAMS IT OPEN", F("Black", 56), (110, 255, 130), b, anchor="mm")
    Image.alpha_composite(im, lay).convert("RGB").save(os.path.join(odir, f"f_{fi:04d}.png"))
print("overlay done")
