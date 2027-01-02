#!/usr/bin/env python3
"""Exact-geometry reference renders for the flooding insert (inputs to an image-edit restyle).
  python3 flood_plate_inputs.py OUTDIR
Writes ship_ref.png (level ship, empty compartments, flat grey background) and bg_ref.png (night sky + sea cross-section),
both 1920x1080, with the ship at PLATE_SCALE / PLATE_ORIGIN so the animation can map ship coordinates onto the plate."""
import sys
from PIL import Image, ImageDraw
import prog_flooding as F

W, H = 1920, 1080
PLATE_SCALE = 1.1
PLATE_ORIGIN = (80, 560)      # screen position of ship point (0, 0) = bow end of the top deck


def P(x, y):
    return (PLATE_ORIGIN[0] + x * PLATE_SCALE, PLATE_ORIGIN[1] + y * PLATE_SCALE)


def main(out):
    im = Image.new("RGB", (W, H), (70, 72, 78))
    d = ImageDraw.Draw(im)
    hull = [P(*p) for p in F.HULL]
    d.polygon(hull, fill=(28, 28, 32))
    d.polygon([P(*p) for p in clip_lower()], fill=(120, 34, 30))      # red anti-fouling below the waterline
    for i in range(F.N):
        poly = [P(*p) for p in F.COMP[i]]
        inner = [P(x, max(y, 10)) for x, y in F.COMP[i]]
        d.polygon(poly, fill=(52, 54, 60), outline=(20, 20, 22))
    for j in range(1, F.N):
        d.line([P(F.XS[j], F.BULK_TOP), P(F.XS[j], F.D - 4)], fill=(170, 170, 175), width=7)
    d.rectangle([P(60, -6), P(F.L - 120, 6)], fill=(200, 196, 186))
    d.polygon([P(300, 0), P(1380, 0), P(1360, -45), P(320, -45)], fill=(225, 220, 205))
    for fx in (520, 760, 1000, 1240):
        d.polygon([P(fx, -45), P(fx + 66, -45), P(fx + 80, -190), P(fx + 14, -190)], fill=(205, 150, 70))
        d.polygon([P(fx + 12, -165), P(fx + 82, -165), P(fx + 80, -190), P(fx + 14, -190)], fill=(15, 15, 15))
    im.save(f"{out}/ship_ref.png")

    bg = Image.new("RGB", (W, H))
    g = ImageDraw.Draw(bg)
    sea = int(P(0, F.SEA)[1])
    for y in range(H):
        if y < sea:
            k = y / sea
            g.line([(0, y), (W, y)], fill=(int(8 + 12 * k), int(12 + 20 * k), int(28 + 30 * k)))
        else:
            k = (y - sea) / (H - sea)
            g.line([(0, y), (W, y)], fill=(int(10 - 6 * k), int(52 - 34 * k), int(90 - 56 * k)))
    g.line([(0, sea), (W, sea)], fill=(150, 210, 240), width=3)
    bg.save(f"{out}/bg_ref.png")
    print("sea line y =", sea)


def clip_lower():
    return F.clip_convex([(0, F.DRAFT_Y), (F.L, F.DRAFT_Y), (F.L, F.D + 10), (0, F.D + 10)], F.HULL)


if __name__ == "__main__":
    main(sys.argv[1])
