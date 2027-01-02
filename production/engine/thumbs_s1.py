#!/usr/bin/env python3
"""S1 thumbnail candidates (1280x720). Our own character and type; never Day One's character or lettering.

  python3 production/engine/thumbs_s1.py SDXL_IMAGE OUTDIR
"""
import math
import os
import subprocess
import sys

import cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig2d as r  # noqa: E402

TW, TH = 1280, 720
FONT = subprocess.run(["fc-match", "-f", "%{file}", "Inter:style=Black"], capture_output=True, text=True).stdout or \
    subprocess.run(["fc-match", "-f", "%{file}", "Inter:style=ExtraBold"], capture_output=True, text=True).stdout


def headline(img, words, x, y, size=150, color=(255, 255, 255), bar=(245, 208, 74), strike=None):
    """Our type system: heavy grotesk caps, slight tilt, a yellow underline bar (not brush lettering)."""
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONT, size)
    margin = 40  # keep every word fully inside the frame (shrink, then shift left)
    widest = max(d.textlength(w, font=f) for w in words)
    while x + widest > img.width - margin and size > 60:
        if img.width - margin - widest >= margin:
            x = img.width - margin - widest
            break
        size -= 6
        f = ImageFont.truetype(FONT, size)
        widest = max(d.textlength(w, font=f) for w in words)
    yy = y
    for i, w in enumerate(words):
        d.text((x + 6, yy + 8), w, font=f, fill=(0, 0, 0))
        d.text((x, yy), w, font=f, fill=color)
        tw = d.textlength(w, font=f)
        if strike == i:
            d.line([(x - 10, yy + size * 0.62), (x + tw + 10, yy + size * 0.48)], fill=(229, 72, 77), width=int(size * 0.13))
        yy += int(size * 1.02)
    d.rectangle([x, yy + 8, x + 300, yy + 26], fill=bar)
    return img


def tears(ctx, x, y, s, n=2):
    for i in range(n):
        ctx.set_source_rgba(0.7, 0.88, 1.0, 0.9)
        cx, cy = x + i * 18 * s, y + i * 50 * s
        ctx.move_to(cx, cy - 22 * s)
        ctx.curve_to(cx + 14 * s, cy, cx + 12 * s, cy + 20 * s, cx, cy + 22 * s)
        ctx.curve_to(cx - 12 * s, cy + 20 * s, cx - 14 * s, cy, cx, cy - 22 * s)
        ctx.fill()


def rig_cry(path):
    W, H = 1920, 1080
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgba(*r.hexc("#0A121A"))
    ctx.paint()
    r.radial_light(ctx, 1500, 380, 1100, "#F2B35E", 0.55)
    rng = np.random.default_rng(2)
    for i in range(26):  # notes falling around him
        r.sticky(ctx, rng.uniform(900, 1900), rng.uniform(-40, 1100), rng.uniform(110, 190), rot=rng.uniform(-40, 40),
                 color="#F5D04A" if i % 4 else "#CDB774", alpha=0.95)
    pose = dict(x=1420, y=2640, s=3.3, brow=1.0, lid=0.3, mouth=-1.0, mouth_open=0.0, look_y=-0.4, look_x=-0.3, head_tilt=6)
    r.draw_lit(ctx, pose, t=0.3, key=(1, -0.6), key_color="#F2B35E", floor_shadow=False, shade=0.65, rim=0.9)
    tears(ctx, 1318, 500, 2.0)
    tears(ctx, 1524, 500, 2.0, n=1)
    r.vignette(ctx, 0.5)
    surf.write_to_png(path)


def rig_buried(path):
    W, H = 1920, 1080
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgba(*r.hexc("#0C1620"))
    ctx.paint()
    r.radial_light(ctx, 1380, 200, 1000, "#F2B35E", 0.5)
    pose = dict(x=1380, y=2050, s=2.6, brow=0.9, lid=0.45, mouth=-0.9, look_y=-0.6, head_tilt=-8)
    r.draw_lit(ctx, pose, t=0.3, key=(0, -1), key_color="#F2B35E", floor_shadow=False, shade=0.6, rim=0.8)
    rng = np.random.default_rng(6)
    for i in range(140):  # the pile of broken promises up to his chin
        x = rng.uniform(800, 1920)
        y = rng.uniform(620, 1150) + max(0, abs(x - 1380) - 250) * -0.25
        r.sticky(ctx, x, y, rng.uniform(110, 170), rot=rng.uniform(-50, 50),
                 color=["#F5D04A", "#E8C640", "#CDB774"][i % 3], alpha=1.0)
    # one hand reaching out of the pile
    ctx.set_source_rgba(*r.hexc(r.JONAH["skin"]))
    ctx.save()
    ctx.translate(1760, 520)
    ctx.rotate(-0.4)
    ctx.scale(70, 95)
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()
    ctx.fill()
    r.vignette(ctx, 0.5)
    surf.write_to_png(path)


def fit(path):
    im = Image.open(path).convert("RGB")
    return im.resize((TW, TH), Image.LANCZOS)


def main():
    sdxl, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    tmp = os.path.join(out, "_tmp.png")
    # T1: stylised illustration (free local SDXL, no reference) + "AGAIN."
    im = fit(sdxl)
    im = Image.blend(im, Image.new("RGB", im.size), 0.15)
    headline(im, ["AGAIN."], 690, 470, size=170).save(os.path.join(out, "T1-again-illustration.jpg"), quality=92)
    # T2: our rig Jonah crying in falling notes + "YOU LIED."
    rig_cry(tmp)
    im = fit(tmp)
    headline(im, ["YOU", "LIED."], 60, 300, size=165).save(os.path.join(out, "T2-you-lied-rig.jpg"), quality=92)
    # T3: our rig Jonah buried in notes + "STARTING MONDAY." with MONDAY struck
    rig_buried(tmp)
    im = fit(tmp)
    headline(im, ["STARTING", "MONDAY."], 50, 250, size=125, strike=1).save(os.path.join(out, "T3-starting-monday-rig.jpg"), quality=92)
    os.remove(tmp)


if __name__ == "__main__":
    main()
