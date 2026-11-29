#!/usr/bin/env python3
"""Thumbnail mockups for the documentary pilots (1280x720, code-drawn, no external assets).

  python3 production/pilots/make_thumbs.py

Mockups only: final thumbnails may add licence-checked public-domain photos.
"""
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 720
NAVY, PAPER, ORANGE, SEA, ROCK = (14, 22, 36), (240, 232, 214), (236, 128, 36), (30, 58, 88), (112, 102, 90)
HERE = os.path.dirname(os.path.abspath(__file__))


def font(size):
    for root, _, files in os.walk("/usr/share/fonts"):
        for n in ("Inter-Black.ttf", "Inter-ExtraBold.ttf", "DejaVuSans-Bold.ttf"):
            if n in files:
                return ImageFont.truetype(os.path.join(root, n), size)
    return ImageFont.load_default()


def label(d, xy, text, size, fill=PAPER, bg=None):
    f = font(size)
    if bg:
        x, y = xy
        d.rectangle([x - 14, y - 8, x + d.textlength(text, font=f) + 14, y + size + 14], fill=bg)
    d.text(xy, text, font=f, fill=fill)


def alcatraz():
    im = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(im)
    # cell block cutaway: 3 tiers x 14 cells, one lit
    for tier in range(3):
        for c in range(14):
            x, y = 70 + c * 62, 250 + tier * 130
            lit = (tier, c) == (1, 9)
            d.rectangle([x, y, x + 52, y + 110], fill=(255, 196, 92) if lit else (28, 38, 56), outline=(70, 84, 104), width=3)
            for b in range(5):
                d.line([x + 8 + b * 9, y, x + 8 + b * 9, y + 110], fill=(70, 84, 104), width=3)
    label(d, (60, 40), "HOW ALCATRAZ", 92)
    label(d, (60, 140), "ACTUALLY WORKED", 72, fill=ORANGE)
    label(d, (960, 640), "1934–1963", 40, fill=NAVY, bg=PAPER)
    return im


def carrier():
    im = Image.new("RGB", (W, H), (22, 44, 70))
    d = ImageDraw.Draw(im)
    # hull side cutaway
    d.polygon([(60, 330), (1220, 330), (1150, 560), (140, 560)], fill=(96, 104, 112))
    d.rectangle([60, 300, 1220, 330], fill=(140, 120, 90))  # flight deck
    d.rectangle([780, 220, 860, 300], fill=(110, 118, 126))  # island
    for deck in range(3):
        y = 350 + deck * 65
        d.line([150 + deck * 20, y + 55, 1150 - deck * 20, y + 55], fill=(70, 76, 84), width=3)
        for k in range(16):
            x = 180 + k * 58 + deck * 10
            hi = deck == 1 and 5 <= k <= 9
            d.rectangle([x, y + 18, x + 40, y + 30], fill=ORANGE if hi else (150, 156, 162))
            d.rectangle([x, y + 38, x + 40, y + 50], fill=ORANGE if hi else (150, 156, 162))
    label(d, (60, 40), "5,000 SAILORS.", 88)
    label(d, (60, 140), "ONE SHIP.", 72, fill=ORANGE)
    label(d, (840, 620), "HOW DID THEY LIVE?", 36, fill=NAVY, bg=PAPER)
    return im


def antwerp():
    im = Image.new("RGB", (W, H), (16, 16, 20))
    d = ImageDraw.Draw(im)
    cx, cy, r = 1030, 470, 190
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(120, 126, 134), outline=(190, 196, 204), width=10)
    d.ellipse([cx - 70, cy - 70, cx + 70, cy + 70], fill=(80, 86, 94), outline=(190, 196, 204), width=6)
    for i, (x, y) in enumerate([(cx - 160, cy - 120), (cx + 130, cy - 140), (cx + 150, cy + 100), (cx - 150, cy + 120)]):
        d.ellipse([x - 32, y - 32, x + 32, y + 32], fill=ORANGE)
        label(d, (x - 13, y - 26), str(i + 1), 42, fill=NAVY)
    label(d, (60, 60), "ANATOMY OF", 56, fill=ORANGE)
    label(d, (60, 130), "THE ANTWERP", 80)
    label(d, (60, 225), "DIAMOND HEIST", 80)
    label(d, (60, 600), "10 LAYERS OF SECURITY?", 36, fill=NAVY, bg=PAPER)
    return im


if __name__ == "__main__":
    for name, fn in [("P1-alcatraz", alcatraz), ("P2-wwii-carrier", carrier), ("P3-antwerp-heist", antwerp)]:
        out = os.path.join(HERE, name, "thumbnail-mock.png")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        fn().save(out, optimize=True)
        print(out)
