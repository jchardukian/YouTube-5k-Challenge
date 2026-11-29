#!/usr/bin/env python3
"""Single-focal-point thumbnails for the D-0004 comparison (1280x720)."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pilots")
W, H = 1280, 720

def inter(size):
    import subprocess
    for pat in ("Inter:style=Black", "Inter:style=ExtraBold", "DejaVu Sans:style=Bold"):
        f = subprocess.run(["fc-match", "-f", "%{file}", pat], capture_output=True, text=True).stdout
        if f and os.path.exists(f):
            return ImageFont.truetype(f, size)

def p2():
    im = Image.open(os.path.join(ROOT, "P2-wwii-carrier/opening/assets/13_intrepid_hangar_firefighters_25nov1944.jpg")).convert("RGB")
    s = max(W / im.width, H / im.height) * 1.15
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    x, y = int((im.width - W) * 0.45), int((im.height - H) * 0.80)
    im = im.crop((x, y, x + W, y + H))
    g = ImageOps.autocontrast(ImageOps.grayscale(im), cutoff=1)
    a = np.asarray(g, np.float32)[..., None] / 255
    warm = np.array([255, 150, 60], np.float32)  # fire tint in highlights only
    out = a * 255 * (1 - a * 0.35) + warm * (a ** 2) * 0.35
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    f = inter(92)
    d.text((640, 40), "HANGAR", font=f, fill=(255, 238, 210), stroke_width=6, stroke_fill=(0, 0, 0))
    d.text((640, 135), "ON FIRE", font=f, fill=(255, 150, 50), stroke_width=6, stroke_fill=(0, 0, 0))
    return img

def a1():
    import a1_render as r
    big = r.s16(3.0, 4.0, [0.0, 2.0])  # glasses with the red page reflected
    big = big.crop((260, 0, 1920, 934))
    img = big.resize((W, H), Image.LANCZOS)
    d = ImageDraw.Draw(img)
    f = r.hand(150, True)
    d.text((40, 250), "Page", font=f, fill=r.rgb(r.RED))
    d.text((40, 420), "nine.", font=f, fill=r.rgb(r.RED))
    return img

if __name__ == "__main__":
    p2().save(os.path.join(ROOT, "P2-wwii-carrier/opening/thumbnail.png"))
    a1().save(os.path.join(ROOT, "A1-animated/opening/thumbnail.png"))
    print("ok")
