#!/usr/bin/env python3
"""Programmatic cutaway: Titanic compartment flooding cross-section (draft).

  python3 prog_flooding.py OUT.mp4 [--vertical]

Side view of the hull with 16 compartments. The bulkheads stop short of the top deck. Water fills the first five
compartments, the bow tilts down, and water stays world-level while it spills over each bulkhead into the next one.
Palette: navy / gold / cream (channel identity), cyan water.
"""
import math
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

VERT = "--vertical" in sys.argv
W, H = (1080, 1920) if VERT else (1920, 1080)
FPS, DUR = 30, 15.0
NAVY, GOLD, CREAM = (14, 20, 38), (255, 196, 58), (248, 240, 224)
WATER, WATER_HI = (40, 170, 220), (120, 220, 255)
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"

# ship geometry in ship coordinates (x to the right = stern, y down); hull 1600 x 300
L, D = 1600, 300
DECK_TOP, BULK_TOP = 0, 80          # bulkheads end 80 px below the top deck
N = 16
xs = np.linspace(60, L - 40, N + 1)  # compartment boundaries (bow at x=60)


def hull_poly():
    return [(0, 40), (60, 0), (L - 120, 0), (L, 30), (L - 10, 170), (L - 120, D), (90, D), (20, 200)]


def clip_below(poly, a, b):
    """Keep the part of polygon with y >= a*x + b (below a tilted line, y down)."""
    out = []
    n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        fp, fq = p[1] - (a * p[0] + b), q[1] - (a * q[0] + b)
        if fp >= 0:
            out.append(p)
        if (fp >= 0) != (fq >= 0):
            t = fp / (fp - fq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def comp_fill(i, t):
    """Fraction (0..1 of the bulkhead height) of compartment i's water level at time t."""
    if i <= 4:   # damaged compartments flood first, the bow fastest
        return 0.92 * ease((t - 3.2 - 0.25 * i) / 4.5)
    start = 8.6 + (i - 5) * 1.7  # then spill-over cascades aft
    return 0.92 * ease((t - start) / 2.4) if i <= 8 else 0.0


def tilt(t):
    return 7.0 * ease((t - 4.0) / 10.0)  # degrees, bow down


def frame(t, font_big, font_small):
    ship = Image.new("RGBA", (L + 200, D + 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(ship)
    ox, oy = 100, 100
    hull = [(x + ox, y + oy) for x, y in hull_poly()]
    d.polygon(hull, fill=(32, 42, 70, 255))
    hl = Image.new("L", ship.size, 0); ImageDraw.Draw(hl).polygon(hull, fill=255)
    grad = Image.new("RGBA", ship.size)
    gd = ImageDraw.Draw(grad)
    for yy in range(ship.size[1]):
        k = yy / ship.size[1]
        gd.line([(0, yy), (ship.size[0], yy)], fill=(int(58 - 30 * k), int(70 - 34 * k), int(104 - 40 * k), 255))
    ship.paste(grad, (0, 0), hl)
    d = ImageDraw.Draw(ship)
    th = math.radians(tilt(t))
    a = -math.tan(th)  # world-horizontal water surface expressed in ship coordinates (ship rotated by th)
    for i in range(N):
        x0, x1 = xs[i] + ox, xs[i + 1] + ox
        y_top, y_bot = BULK_TOP + oy, D + oy - 6
        f = comp_fill(i, t)
        if f <= 0:
            continue
        xc = (x0 + x1) / 2
        level = y_bot - f * (y_bot - y_top)
        b = level - a * xc
        rect = [(x0 + 2, y_top - 40), (x1 - 2, y_top - 40), (x1 - 2, y_bot), (x0 + 2, y_bot)]
        poly = clip_below(rect, a, b)
        if len(poly) >= 3:
            d.polygon(poly, fill=WATER + (235,))
            d.line([(x0 + 2, a * (x0 + 2) + b), (x1 - 2, a * (x1 - 2) + b)], fill=WATER_HI + (255,), width=3)
        # spill-over stream into the next compartment while it fills
        if i >= 4 and i < 8 and 0.02 < comp_fill(i + 1, t) < 0.9:
            sx = x1
            sy = y_top
            wob = 3 * math.sin(t * 20)
            d.polygon([(sx - 6, sy - 4), (sx + 6, sy - 4), (sx + 16 + wob, y_bot - comp_fill(i + 1, t) * (y_bot - y_top)),
                       (sx + 4 + wob, y_bot - comp_fill(i + 1, t) * (y_bot - y_top))], fill=WATER_HI + (220,))
    # bulkheads (stop below the deck) and deck line
    for k, x in enumerate(xs):
        if 0 < k < N:
            d.line([(x + ox, BULK_TOP + oy), (x + ox, D + oy - 6)], fill=CREAM + (200,), width=4)
            d.ellipse((x + ox - 5, BULK_TOP + oy - 5, x + ox + 5, BULK_TOP + oy + 5), fill=GOLD + (255,))
    d.line([(60 + ox, oy + 2), (L - 120 + ox, oy + 2)], fill=CREAM + (255,), width=5)
    d.polygon(hull, outline=CREAM + (255,))
    # funnels
    for fx in (520, 760, 1000, 1240):
        d.polygon([(fx + ox, oy), (fx + 70 + ox, oy), (fx + 85 + ox, oy - 150), (fx + 15 + ox, oy - 150)], fill=GOLD + (255,))
        d.rectangle((fx + 15 + ox, oy - 150, fx + 85 + ox, oy - 125), fill=(20, 20, 20, 255))
    # damage glints along the first five compartments
    if t > 2.0:
        al = int(255 * min(1, (t - 2.0) / 0.6))
        for k in range(14):
            gx = xs[0] + ox + k * (xs[5] - xs[0]) / 14 + 8
            gy = D + oy - 70 + 18 * math.sin(k * 1.7)
            d.line([(gx, gy), (gx + 22, gy + 3)], fill=(255, 90, 70, al), width=5)
    rot = ship.rotate(-tilt(t), resample=Image.BICUBIC, center=(L * 0.75 + ox, D / 2 + oy), expand=False)

    bg = Image.new("RGB", (W, H), NAVY)
    g = ImageDraw.Draw(bg)
    sea_y = int(H * (0.52 if not VERT else 0.47))
    for y in range(sea_y, H):
        c = int(30 * (1 - (y - sea_y) / (H - sea_y)))
        g.line([(0, y), (W, y)], fill=(8, 30 + c, 60 + c))
    g.line([(0, sea_y), (W, sea_y)], fill=WATER_HI, width=2)
    scale = (W - 120) / rot.width
    rs = rot.resize((int(rot.width * scale), int(rot.height * scale)), Image.LANCZOS)
    flood = sum(comp_fill(i, t) for i in range(N)) / 8.0
    py = sea_y - int((D * 0.62 + 100) * scale) + int(flood * 45 * scale / 0.75)
    bg.paste(rs, ((W - rs.width) // 2, py), rs)

    uw = Image.new("RGBA", bg.size, (0, 0, 0, 0))
    ImageDraw.Draw(uw).rectangle((0, sea_y, W, H), fill=(10, 60, 110, 70))
    bg.paste(uw, (0, 0), uw)
    g = ImageDraw.Draw(bg)
    g.line([(0, sea_y), (W, sea_y)], fill=WATER_HI, width=3)
    rng = np.random.default_rng(int(t * FPS) // 3)
    if t > 3.5:
        bx0 = (W - rs.width) // 2 + int(80 * scale)
        for _ in range(int(min(40, (t - 3.5) * 8))):
            bx = bx0 + rng.uniform(0, (xs[6] + 100) * scale); by = sea_y + rng.uniform(10, 260 * scale)
            r = rng.uniform(2, 6); g.ellipse((bx - r, by - r, bx + r, by + r), outline=WATER_HI, width=2)
    # slow push-in
    z = 1.0 + 0.06 * ease(t / DUR)
    if z > 1.001:
        cw, ch = int(W / z), int(H / z)
        bg = bg.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H), Image.LANCZOS)
    # captions (fade in/out)
    def caption(text, t0, t1, y, col=CREAM, f=font_big):
        if t0 <= t <= t1:
            al = min(1, (t - t0) / 0.35, (t1 - t) / 0.35)
            layer = Image.new("RGBA", bg.size, (0, 0, 0, 0))
            ld = ImageDraw.Draw(layer)
            ld.text((W // 2, y), text, font=f, fill=col + (int(255 * al),), anchor="mm", stroke_width=6,
                    stroke_fill=(0, 0, 0, int(200 * al)))
            bg.paste(layer, (0, 0), layer)
    top = int(H * (0.14 if not VERT else 0.2))
    caption("16 WATERTIGHT COMPARTMENTS", 0.4, 3.2, top)
    caption("SAFE WITH 4 FLOODED", 3.6, 6.6, top, (140, 230, 150))
    caption("THE ICEBERG OPENED MORE", 6.8, 9.0, top, (255, 120, 100))
    caption("THE WALLS STOP SHORT OF THE TOP", 9.2, 12.0, top, GOLD)
    caption("ONE BY ONE, THEY SPILL OVER", 12.2, 14.8, top, WATER_HI)
    return bg


def main():
    out = sys.argv[1]
    fb = ImageFont.truetype(FONT, 58 if not VERT else 64)
    fs = ImageFont.truetype(FONT, 34)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", out],
                         stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)):
        p.stdin.write(frame(k / FPS, fb, fs).tobytes())
    p.stdin.close()
    p.wait()
    print(out)


if __name__ == "__main__":
    main()
