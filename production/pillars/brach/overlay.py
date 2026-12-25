#!/usr/bin/env python3
"""2D overlay pass for the brachistochrone Short: live race timers, title cards, the frame-0 hook title.
Reads the rendered frames + overlay.json written by scene.py, writes OUT/f_####.png at 1080x1920.

  python3 overlay.py SHOTS.json FRAMES_DIR OUT_DIR [--step N]

Per-shot keys used (all optional): timers ("race"|"taut"), card [big, small], title (top outline title),
title_until (seconds into the shot), label (small tag under the timers)."""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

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
COL = {"line": (255, 60, 48), "dip": (255, 170, 20), "cyc": (20, 200, 255)}
NAME = {"line": "STRAIGHT", "dip": "DEEP DIP", "cyc": "CURVE"}
TCOL = {"a": (255, 40, 150), "b": (120, 255, 30), "c": (20, 200, 255)}
FIN = ov["finish"]
TB = ov["taut_bottom"]
shots = {s["name"]: s for s in cfg["shots"]}
start_of, acc = {}, 0
for s in cfg["shots"]:
    start_of[s["name"]] = acc
    acc += int(round(s["dur"] * FPS))


def outlined(d, xy, text, font, fill=(255, 255, 255), stroke=7, anchor="mm"):
    d.text(xy, text, font=font, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))


def panel(d, box, r=28, a=170):
    d.rounded_rectangle(box, r, fill=(6, 9, 18, a), outline=(255, 255, 255, 40), width=2)


def timers_race(d, t):
    order = sorted(FIN, key=FIN.get)
    panel(d, (50, 140, 1030, 560))
    outlined(d, (540, 195), "TIME TO FINISH", F("Bold", 34), (200, 210, 230), 0)
    for i, k in enumerate(["line", "dip", "cyc"]):
        y = 285 + i * 95
        done = t >= FIN[k]
        tv = min(t, FIN[k])
        d.ellipse((95, y - 26, 147, y + 26), fill=COL[k])
        d.text((170, y), NAME[k], font=F("ExtraBold", 60), fill=(255, 255, 255), anchor="lm")
        d.text((880, y), f"{tv:0.2f} s", font=F("Black", 72), fill=COL[k] if done else (255, 255, 255), anchor="rm")
        if done:
            place = order.index(k) + 1
            d.text((1005, y), ["1st", "2nd", "3rd"][place - 1], font=F("Black", 44),
                   fill=(255, 225, 80) if place == 1 else (190, 195, 210), anchor="rm")


def timers_taut(d, t):
    panel(d, (50, 140, 1030, 560))
    outlined(d, (540, 195), "TIME TO THE BOTTOM", F("Bold", 34), (200, 210, 230), 0)
    for i, (k, nm) in enumerate([("a", "FROM THE TOP"), ("b", "FROM HALFWAY DOWN"), ("c", "FROM NEAR THE BOTTOM")]):
        y = 285 + i * 95
        tv = min(t, TB)
        d.ellipse((95, y - 26, 147, y + 26), fill=TCOL[k])
        d.text((170, y), nm, font=F("ExtraBold", 46), fill=(255, 255, 255), anchor="lm")
        d.text((1005, y), f"{tv:0.2f} s", font=F("Black", 72), fill=TCOL[k] if t >= TB else (255, 255, 255), anchor="rm")


for fr in ov["frames"]:
    fi = fr["f"]
    if fi % STEP:
        continue
    src = os.path.join(fdir, f"f_{fi:04d}.png")
    if not os.path.exists(src):
        continue
    sh = shots[fr["shot"]]
    im = Image.open(src).convert("RGBA").resize((W, H), Image.LANCZOS)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    ts = (fi - start_of[sh["name"]]) / FPS
    if sh.get("timers") == "race":
        timers_race(d, fr["t"])
    elif sh.get("timers") == "taut":
        timers_taut(d, fr["t"])
    if sh.get("timers"):
        d.text((540, 588), "frictionless simulation · real physics", font=F("Medium", 30), fill=(170, 180, 200), anchor="mm")
    if sh.get("title") and ts <= sh.get("title_until", 99):
        lines = sh["title"].split("|")
        for i, ln in enumerate(lines):
            outlined(d, (540, 660 + i * 130), ln, F("Black", 118), (255, 225, 80) if i == len(lines) - 1 else (255, 255, 255), 9)
    if sh.get("card"):
        a = min(1.0, ts / 0.35)
        big, small = sh["card"]
        panel(d, (90, 170, 990, 520), a=int(185 * a))
        outlined(d, (540, 290), big, F("Black", 130), (255, 225, 80), 0)
        for i, ln in enumerate(small.split("|")):
            d.text((540, 400 + i * 62), ln, font=F("Bold", 48), fill=(235, 240, 250), anchor="mm")
    if sh.get("label"):
        outlined(d, (540, 250), sh["label"], F("Black", 96), (20, 200, 255), 8)
    Image.alpha_composite(im, lay).convert("RGB").save(os.path.join(odir, f"f_{fi:04d}.png"))
print("overlay done")
