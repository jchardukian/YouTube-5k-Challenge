#!/usr/bin/env python3
"""Mariana pressure insert (vertical): a weighted balloon sinks to the Challenger Deep and shrinks with depth.

  python3 prog_mariana3d.py OUT.mp4 [--still T]

Physics: pressure P(d) = 1 + d / 10.06 atmospheres (seawater). By Boyle's law, gas volume is proportional to 1/P, so the
radius scales as P^(-1/3).
- 10 m: half the volume.
- 3,800 m (the Titanic wreck): about 1/380 of the volume.
- 10,935 m (Challenger Deep, NOAA 2021): about 1/1,090.
Depth zones are the standard oceanographic ones. Everest is 8,849 m.
Plates (nano-banana-2/edit): mar_balloon_a_1.png, mar_surface_a_1.png, mar_deep_a_1.png.
"""
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS, DUR = 1080, 1920, 30, 15.0
PLATES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../pilots/P2-titanic/plates")
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
GOLD, CREAM, CYAN, RED = (255, 196, 58), (248, 240, 224), (140, 225, 245), (255, 110, 90)
MAX_D = 10935.0
KEYS = [(0.0, 0.0), (2.2, 1.0), (4.6, 10.0), (6.6, 200.0), (8.6, 3800.0), (9.6, 3800.0), (11.0, 6500.0),
        (12.9, MAX_D), (15.0, MAX_D)]
ZONES = [(0, "SUNLIGHT ZONE"), (200, "TWILIGHT ZONE"), (1000, "MIDNIGHT ZONE"), (4000, "THE ABYSS"),
         (6000, "THE HADAL ZONE")]


def pressure(d):
    return 1.0 + d / 10.06


def depth_at(t):
    """Monotone interpolation in log(1 + depth) between keyframes (Fritsch-Carlson)."""
    ts = np.array([k[0] for k in KEYS])
    ys = np.log1p(np.array([k[1] for k in KEYS]))
    if t <= ts[0]:
        return 0.0
    if t >= ts[-1]:
        return KEYS[-1][1]
    h = np.diff(ts)
    dl = np.diff(ys) / h
    m = np.zeros_like(ys)
    m[1:-1] = np.where(dl[:-1] * dl[1:] > 0, 2 / (1 / np.where(dl[:-1] == 0, 1e-9, dl[:-1]) + 1 / np.where(dl[1:] == 0, 1e-9, dl[1:])), 0)
    i = int(np.searchsorted(ts, t) - 1)
    u = (t - ts[i]) / h[i]
    h00, h10, h01, h11 = 2 * u**3 - 3 * u**2 + 1, u**3 - 2 * u**2 + u, -2 * u**3 + 3 * u**2, u**3 - u**2
    y = h00 * ys[i] + h10 * h[i] * m[i] + h01 * ys[i + 1] + h11 * h[i] * m[i + 1]
    return float(np.expm1(y))


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def load():
    b = Image.open(os.path.join(PLATES, "mar_balloon_a_1.png")).convert("RGB")
    a = np.asarray(b).astype(np.int16)
    red = a[:, :, 0] - np.maximum(a[:, :, 1], a[:, :, 2])
    core = (red > 60)
    ys, xs = np.nonzero(core)
    # the balloon is convex: fill its convex hull so the bright highlight is kept
    pts = sorted(set(zip(xs.tolist(), ys.tolist())))
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for q in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], q) <= 0:
            lower.pop()
        lower.append(q)
    for q in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], q) <= 0:
            upper.pop()
        upper.append(q)
    hull = lower[:-1] + upper[:-1]
    al = Image.new("L", b.size, 0)
    ImageDraw.Draw(al).polygon(hull, fill=255)
    al = al.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    balloon = b.convert("RGBA")
    balloon.putalpha(al)
    balloon = balloon.crop((xs.min() - 4, ys.min() - 4, xs.max() + 5, ys.max() + 5))
    surf = Image.open(os.path.join(PLATES, "mar_surface_a_1.png")).convert("RGB").resize((W, int(W * 1376 / 768)), Image.LANCZOS)
    # extend the surface plate downward with a gradient into open water (no seam)
    last = np.asarray(surf)[-8:].mean(axis=(0, 1))
    ext = Image.new("RGB", (W, surf.height + 2400))
    ext.paste(surf, (0, 0))
    tgt = np.array(water_color(160))
    g = np.linspace(0, 1, 2400)[:, None, None] ** 0.7
    strip = (last[None, None, :] * (1 - g) + tgt[None, None, :] * g) * np.ones((1, W, 1))
    ext.paste(Image.fromarray(strip.astype(np.uint8)), (0, surf.height))
    surf = ext
    surf.info['h0'] = int(W * 1376 / 768)
    deep = Image.open(os.path.join(PLATES, "mar_deep_a_1.png")).convert("RGB").resize((W, int(W * 1376 / 768)), Image.LANCZOS)
    return balloon, surf, deep


def water_color(d):
    stops = [(0, (18, 92, 150)), (200, (8, 40, 80)), (1000, (4, 16, 34)), (4000, (2, 7, 15)), (11000, (1, 3, 7))]
    for (d0, c0), (d1, c1) in zip(stops, stops[1:]):
        if d <= d1:
            u = (d - d0) / (d1 - d0)
            return tuple(int(c0[k] + (c1[k] - c0[k]) * u) for k in range(3))
    return stops[-1][1]


def main():
    out = sys.argv[1]
    balloon, surf, deep = load()
    f_big = ImageFont.truetype(FONT, 70)
    f_mid = ImageFont.truetype(FONT, 46)
    f_small = ImageFont.truetype(FONT, 30)
    rng = np.random.default_rng(11)
    parts = np.column_stack([rng.uniform(0, W, 260), rng.uniform(0, H, 260), rng.uniform(1, 3.2, 260)])
    glow = np.column_stack([rng.uniform(0, W, 18), rng.uniform(0, H, 18), rng.uniform(0, 6.28, 18)])
    BX, BY = W * 0.42, H * 0.47
    R0 = 250.0
    state = {"prev_ld": 0.0}

    def frame(k):
        t = k / FPS
        d = depth_at(t)
        P = pressure(d)
        img = Image.new("RGB", (W, H), water_color(d))
        # surface plate scrolls up and away over the first ~120 m
        if d < 160:
            h0 = surf.info['h0']
            y = int(-h0 * 0.18 - (math.log1p(d) / math.log1p(160)) * h0 * 1.1)
            s = surf.copy()
            al = 1.0 - ease((d - 60) / 100)
            if al < 1:
                s = Image.blend(Image.new("RGB", s.size, water_color(d)), s, al)
            img.paste(s, (0, y + int(h0 * 0.18)))
        # deep trench plate fades in through the hadal zone and rises slightly as the floor approaches
        if d > 5500:
            al = ease((d - 5500) / 4000)
            y = int(H - deep.height + 260 * (1 - ease((d - 8000) / (MAX_D - 8000))))
            layer = img.copy()
            layer.paste(deep, (0, y))
            img = Image.blend(img, layer, al)
        d_ = ImageDraw.Draw(img, "RGBA")
        # marine snow drifts upward relative to the descent (speed ~ change in log-depth)
        ld = math.log1p(d)
        vy = (ld - state["prev_ld"]) * 2600 + 0.6
        state["prev_ld"] = ld
        parts[:, 1] -= vy * parts[:, 2] / 2
        parts[:, 1] %= H
        bright = 150 if d < 200 else 110
        for x, y, z in parts:
            d_.ellipse((x - z, y - z, x + z, y + z), fill=(200, 220, 230, int(bright * z / 3.2)))
        if 600 < d < 9000:
            glow[:, 1] -= vy * 0.8
            glow[:, 1] %= H
            for x, y, ph in glow:
                a = int(90 + 80 * math.sin(t * 2 + ph))
                d_.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(90, 200, 255, a))
        img = img.filter(ImageFilter.GaussianBlur(0.6)) if d > 1000 else img
        d_ = ImageDraw.Draw(img, "RGBA")

        # balloon on a string, pulled down by an iron weight
        r = R0 * P ** (-1 / 3)
        sway = 6 * math.sin(t * 1.3)
        bw = max(6, int(2 * r * balloon.width / max(balloon.width, balloon.height)))
        bh = max(6, int(2 * r * balloon.height / max(balloon.width, balloon.height)))
        bs = balloon.resize((bw, bh), Image.LANCZOS)
        cx, cy = BX + sway, BY - bh / 2
        # the light dims with depth
        if d > 50:
            arr = np.asarray(bs).astype(np.float32)
            arr[:, :, :3] *= max(0.55, 1 - 0.45 * math.log1p(d) / math.log1p(MAX_D))
            bs = Image.fromarray(arr.astype(np.uint8))
        knot = (cx, BY)
        wy = BY + 230
        pts = [(knot[0] + 4 * math.sin(t * 2 + q / 30.0) * (q / 230), BY + q) for q in range(0, 231, 10)]
        d_.line(pts, fill=(235, 235, 235, 220), width=3)
        d_.ellipse((cx - 26, wy - 4, cx + 26, wy + 48), fill=(38, 40, 44, 255), outline=(90, 95, 100, 255), width=3)
        d_.ellipse((cx - 14, wy + 6, cx - 2, wy + 16), fill=(120, 125, 130, 160))
        img.paste(bs, (int(cx - bw / 2), int(cy - bh / 2 + 2)), bs)
        # ghost outline of the surface size, for comparison
        if t > 2.0:
            gr = R0
            al = int(110 * ease((t - 2.0) / 0.6))
            d_.ellipse((cx - gr * 0.86, BY - 2 * gr * 0.98, cx + gr * 0.86, BY), outline=CREAM + (al,), width=3)
            d_.text((cx, BY - 2 * gr * 0.98 - 22), "SIZE AT THE SURFACE", font=f_small, fill=CREAM + (al,), anchor="mm",
                    stroke_width=3, stroke_fill=(0, 0, 0, al))

        # depth gauge (right)
        gx, gy0, gy1 = W - 120, int(H * 0.20), int(H * 0.86)

        def gy(dd):
            return gy0 + (gy1 - gy0) * dd / 11000.0

        d_.rounded_rectangle((gx - 10, gy0 - 10, gx + 10, gy1 + 10), radius=10, fill=(10, 16, 28, 200), outline=CREAM + (120,))
        d_.rectangle((gx - 6, gy0, gx + 6, gy(d)), fill=CYAN + (220,))
        for dd in range(0, 11001, 1000):
            d_.line([(gx - 22, gy(dd)), (gx - 12, gy(dd))], fill=CREAM + (160,), width=2)
            if dd % 2000 == 0 and dd != 4000:
                d_.text((gx - 28, gy(dd)), f"{dd:,} m", font=f_small, fill=CREAM + (170,), anchor="rm")
        d_.line([(gx - 40, gy(3800)), (gx + 18, gy(3800))], fill=GOLD + (230,), width=4)
        d_.text((gx + 22, gy(3800) - 22), "TITANIC", font=f_small, fill=GOLD, anchor="rm", stroke_width=3, stroke_fill=(0, 0, 0))
        # Everest bracket: 8,849 m stacked from the floor upward (fits with ~2 km to spare)
        if t > 11.6:
            al = int(255 * ease((t - 11.6) / 0.6))
            ex = gx + 34
            d_.line([(ex, gy(MAX_D)), (ex, gy(MAX_D - 8849))], fill=(255, 255, 255, al), width=4)
            d_.line([(ex - 8, gy(MAX_D - 8849)), (ex + 8, gy(MAX_D - 8849))], fill=(255, 255, 255, al), width=4)
            lab = Image.new("RGBA", (260, 44), (0, 0, 0, 0))
            ImageDraw.Draw(lab).text((130, 22), "EVEREST 8,849 m", font=f_small, fill=(255, 255, 255, al), anchor="mm",
                                     stroke_width=3, stroke_fill=(0, 0, 0, al))
            lab = lab.rotate(90, expand=True)
            img.paste(lab, (int(ex + 4), int((gy(MAX_D) + gy(MAX_D - 8849)) / 2 - 130)), lab)
        d_.polygon([(gx - 14, gy(d)), (gx - 34, gy(d) - 12), (gx - 34, gy(d) + 12)], fill=CYAN)
        zone = [z for z0, z in ZONES if d >= z0][-1]
        d_.text((50, int(H * (0.645 if "--no-captions" in sys.argv else 0.80)) - 70), zone, font=f_small, fill=CYAN + (230,), anchor="lm", stroke_width=3, stroke_fill=(0, 0, 0))

        # readouts
        ry = int(H * (0.645 if "--no-captions" in sys.argv else 0.80))
        d_.text((50, ry), f"DEPTH  {int(round(d)):,} m", font=f_mid, fill=CREAM, anchor="lm", stroke_width=5, stroke_fill=(0, 0, 0))
        d_.text((50, ry + 66), f"PRESSURE  {P:,.0f}×" if P >= 10 else f"PRESSURE  {P:.1f}×", font=f_mid, fill=GOLD,
                anchor="lm", stroke_width=5, stroke_fill=(0, 0, 0))
        frac = 1 / P
        d_.text((50, ry + 132), f"AIR SPACE  1/{P:,.0f}" if P >= 1.95 else f"AIR SPACE  {100 / P:.0f}%", font=f_mid, fill=CYAN,
                anchor="lm", stroke_width=5, stroke_fill=(0, 0, 0))

        def caption(text, t0, t1, col):
            if "--no-captions" in sys.argv:
                return
            if t0 <= t <= t1:
                al = min(1, (t - t0) / 0.3, (t1 - t) / 0.3)
                for n_, ln in enumerate(text.split("\n")):
                    d_.text((W // 2, int(H * 0.09) + n_ * 80), ln, font=f_big, fill=col + (int(255 * al),), anchor="mm",
                            stroke_width=7, stroke_fill=(0, 0, 0, int(210 * al)))

        caption("AIR AT THE\nSURFACE", 0.1, 2.2, CREAM)
        caption("JUST 10 M DOWN:\nSQUEEZED TO HALF", 2.4, 5.0, CYAN)
        caption("THE TITANIC\nLIES HERE", 7.9, 10.2, GOLD)
        caption("EVEREST WOULD FIT\nWITH 2 KM TO SPARE", 11.6, 12.9, CREAM)
        caption("10,935 M: ABOUT\n1,000× THE PRESSURE", 13.0, 15.0, RED)
        return img

    if "--still" in sys.argv:
        ts = float(sys.argv[sys.argv.index("--still") + 1])
        img = None
        for k in range(int(ts * FPS) + 1):
            img = frame(k)
        img.save(out)
        return
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", out],
                         stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)):
        p.stdin.write(frame(k).tobytes())
    p.stdin.close()
    p.wait()
    print(out)


if __name__ == "__main__":
    main()
