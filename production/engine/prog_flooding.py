#!/usr/bin/env python3
"""Programmatic cutaway: how the Titanic flooded (side cross-section), v2 with a physically ordered simulation.

  python3 prog_flooding.py OUT.mp4 [--vertical] [--still T]   (--still writes one PNG frame at time T for review)

The model is simplified but causal:
- 16 compartments; 15 bulkheads that stop below the top deck (BULK_TOP).
- The first 6 compartments are open to the sea. Inflow ~ sqrt(head), so the inside water rises to the outside sea level and
  never above it.
- Water mass makes the ship trim bow-down and sink (trim and sink are computed from the flooded volume each step).
- When the sea level at a bulkhead rises above that bulkhead's top, water spills over (weir flow ~ head^1.5) into the next
  compartment, which fills from the bottom. The cascade then repeats aft.
- Every water surface is world-horizontal. The camera is smooth; captions and the compartment tally read without narration.
"""
import math
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

VERT = "--vertical" in sys.argv
W, H = (1080, 1920) if VERT else (1920, 1080)
SS = 2                                    # supersampling
FPS, DUR = 30, 16.0
NAVY, GOLD, CREAM = (14, 20, 38), (255, 196, 58), (248, 240, 224)
RED, GREEN = (255, 110, 90), (140, 230, 150)
WATER, WATER_HI = (38, 160, 215), (130, 225, 255)
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"

# ship coordinates: x to the right (bow at x=0), y down from the top deck. Units = px at scale 1.
L, D = 1600, 300
BULK_TOP = 80                             # bulkheads end 80 below the deck
DRAFT_Y = 170                             # resting waterline (ship y)
N = 16
XS = np.linspace(60, L - 40, N + 1)       # compartment boundaries
DAMAGED = 6                               # compartments 0..5 opened by the iceberg (BWC: forepeak, holds 1-3, boiler rooms 6 and 5)
PIVOT = (980.0, DRAFT_Y)
HULL = [(0, 40), (60, 0), (L - 120, 0), (L, 30), (L - 10, 170), (L - 120, D), (90, D), (20, 200)]
T_HIT = 3.2                               # iceberg contact time


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def clip_poly(poly, keep):
    """Sutherland-Hodgman against one half-plane; keep(p) -> signed value, >=0 kept."""
    out = []
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        fp, fq = keep(p), keep(q)
        if fp >= 0:
            out.append(p)
        if (fp >= 0) != (fq >= 0):
            t = fp / (fp - fq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def clip_convex(poly, clip):
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        # hull is clockwise in y-down coordinates; keep the inner side
        poly = clip_poly(poly, lambda p, a=a, b=b: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]))
        if not poly:
            break
    return poly


COMP = [clip_convex([(XS[i], 0), (XS[i + 1], 0), (XS[i + 1], D), (XS[i], D)], HULL) for i in range(N)]


def xf(p, th, sink):
    """Ship -> world. th>0 = bow down."""
    x, y = p[0] - PIVOT[0], p[1] - PIVOT[1]
    c, s = math.cos(th), math.sin(th)
    return (PIVOT[0] + x * c + y * s, PIVOT[1] - x * s + y * c + sink)


# ---------------------------------------------------------------- simulation
SEA = DRAFT_Y                             # world sea level (y)
RATES = [1.15, 1.0, 0.95, 0.9, 0.8, 0.8]  # inflow coefficients; per-compartment inflow coefficients (simplified)
SPILL = 0.11
K_TH, K_SINK = math.radians(6.0) / 100000.0, 35.0 / 100000.0  # trim and sink per unit flooded area


def simulate():
    steps = int(DUR * FPS)
    dt = 1.0 / FPS
    h = np.zeros(N)                       # water depth above each compartment's lowest point
    th = sink = 0.0
    hist = []
    for k in range(steps):
        t = k * dt
        bottoms = [max(xf(p, th, sink)[1] for p in COMP[i]) for i in range(N)]
        tops = [min(xf(p, th, sink)[1] for p in COMP[i]) for i in range(N)]
        surf = [bottoms[i] - h[i] for i in range(N)]
        btop = [xf((XS[j], BULK_TOP), th, sink)[1] for j in range(N + 1)]
        spilling = [False] * (N + 1)
        if t >= T_HIT:
            for i in range(DAMAGED):
                head = surf[i] - SEA       # >0 while the inside is below the sea
                if head > 0:
                    h[i] += min(head, RATES[i] * 6.0 * math.sqrt(head) * dt)
            for j in range(DAMAGED, N):
                up = surf[j - 1]
                over = btop[j] - up        # >0 when the upstream water stands above bulkhead j's top
                if over > 0 and surf[j] > up + 1:
                    h[j] += min(surf[j] - up, SPILL * 60.0 * over ** 1.5 * dt / 10.0 + 0.6)
                    spilling[j] = True
        for i in range(N):
            h[i] = min(h[i], bottoms[i] - tops[i])  # a compartment can't hold more than its full height
        area = sum(h[i] * (XS[i + 1] - XS[i]) for i in range(N))
        th_target, sink_target = K_TH * area, K_SINK * area
        th += (th_target - th) * 0.08      # the ship responds with inertia
        sink += (sink_target - sink) * 0.08
        hist.append((t, h.copy(), th, sink, spilling))
    return hist


# ---------------------------------------------------------------- camera
def camera(t, th, sink):
    """Smooth push-in that tracks a point on the ship, so the bow stays framed as it settles. Returns (scale, wx, wy)."""
    u = ease((t - 6.0) / 8.0)
    s0, s1 = (1.2, 1.4) if VERT else (1.05, 1.3)
    fx = (440 + (380 - 440) * u) if VERT else (820 + (660 - 820) * u)
    wx, wy = xf((fx, 120), th, sink)
    return s0 + (s1 - s0) * u, wx, wy


def render(state, fonts):
    t, h, th, sink, spilling = state
    s, wcx, wcy = camera(t, th, sink)
    S = s * SS
    Wp, Hp = W * SS, H * SS
    ox, oy = Wp / 2 - wcx * S, Hp * (0.56 if VERT else 0.62) - wcy * S

    def scr(p):
        return (ox + p[0] * S, oy + p[1] * S)

    def ship_pts(poly):
        return [scr(xf(p, th, sink)) for p in poly]

    img = Image.new("RGB", (Wp, Hp), NAVY)
    d = ImageDraw.Draw(img, "RGBA")
    sea_y = scr((0, SEA))[1]
    # sky: cold night gradient plus a few stars (fixed seed)
    for y in range(0, int(sea_y), 4):
        k = y / max(sea_y, 1)
        d.rectangle((0, y, Wp, y + 4), fill=(int(6 + 10 * k), int(10 + 16 * k), int(24 + 26 * k)))
    rng = np.random.default_rng(7)
    for _ in range(140):
        x, y = rng.uniform(0, Wp), rng.uniform(0, sea_y * 0.9)
        r = rng.uniform(1, 2.6) * SS / 2
        d.ellipse((x - r, y - r, x + r, y + r), fill=(220, 230, 255, int(rng.uniform(60, 190))))
    # sea body
    for y in range(int(sea_y), Hp, 4):
        k = (y - sea_y) / max(Hp - sea_y, 1)
        d.rectangle((0, y, Wp, y + 4), fill=(int(8 - 6 * k), int(36 - 24 * k), int(66 - 40 * k)))

    # hull
    hull = ship_pts(HULL)
    d.polygon(hull, fill=(30, 38, 60))
    # hull plating bands (stylised)
    for yy in (40, 110, 170, 235):
        a, b = ship_pts([(20, yy), (L - 10, yy)])
        d.line([a, b], fill=(46, 56, 84), width=2 * SS)
    # funnels and superstructure
    d.polygon(ship_pts([(300, 0), (1380, 0), (1360, -45), (320, -45)]), fill=(222, 214, 196))
    for fx in (520, 760, 1000, 1240):
        d.polygon(ship_pts([(fx, -45), (fx + 66, -45), (fx + 80, -190), (fx + 14, -190)]), fill=(214, 160, 70))
        d.polygon(ship_pts([(fx + 12, -165), (fx + 82, -165), (fx + 80, -190), (fx + 14, -190)]), fill=(18, 18, 20))
    # lit portholes (they go dark once below the sea)
    for x in np.arange(90, L - 120, 34):
        for yy in (60, 100):
            p = xf((x, yy), th, sink)
            if p[1] < SEA - 2:
                q = scr(p)
                d.ellipse((q[0] - 3 * SS, q[1] - 3 * SS, q[0] + 3 * SS, q[1] + 3 * SS), fill=(255, 214, 140, 230))

    # water inside compartments: world-horizontal surface at each compartment's own level
    for i in range(N):
        if h[i] <= 0.5:
            continue
        wpoly = [xf(p, th, sink) for p in COMP[i]]
        bottom = max(p[1] for p in wpoly)
        level = bottom - h[i]
        wpoly = clip_poly(wpoly, lambda p, lv=level: p[1] - lv)
        if len(wpoly) >= 3:
            d.polygon([scr(p) for p in wpoly], fill=WATER + (235,))
            xs_ = [p[0] for p in wpoly if abs(p[1] - level) < 0.5]
            if len(xs_) >= 2:
                d.line([scr((min(xs_), level)), scr((max(xs_), level))], fill=WATER_HI + (255,), width=2 * SS)

    # spill-over streams: from bulkhead j's top down to compartment j's surface
    for j in range(1, N):
        if spilling[j]:
            top = xf((XS[j], BULK_TOP), th, sink)
            wpoly = [xf(p, th, sink) for p in COMP[j]]
            lv = max(p[1] for p in wpoly) - h[j]
            wob = 2.5 * math.sin(t * 22 + j)
            a = scr(top)
            b = scr((top[0] + 10 + wob, lv))
            d.polygon([(a[0] - 3 * SS, a[1]), (a[0] + 5 * SS, a[1]), (b[0] + 8 * SS, b[1]), (b[0] - 2 * SS, b[1])],
                      fill=WATER_HI + (230,))
            # splash
            d.ellipse((b[0] - 10 * SS, b[1] - 4 * SS, b[0] + 14 * SS, b[1] + 4 * SS), fill=WATER_HI + (160,))

    # bulkheads (stop short of the deck); tops pulse gold during the "walls stop short" beat
    pulse = 0.5 + 0.5 * math.sin(t * 6) if 8.0 <= t <= 11.2 else 0.0
    for j in range(1, N):
        a, b = ship_pts([(XS[j], BULK_TOP), (XS[j], D - 4)])
        d.line([a, b], fill=CREAM + (210,), width=3 * SS)
        r = (5 + 4 * pulse) * SS
        d.ellipse((a[0] - r, a[1] - r, a[0] + r, a[1] + r), fill=GOLD + (255,))
    # deck and hull outline
    d.line(ship_pts([(60, 0), (L - 120, 0)]), fill=CREAM, width=3 * SS)
    d.line(hull + [hull[0]], fill=CREAM + (220,), width=2 * SS)

    # iceberg damage: short red openings along compartments 0..5, below the waterline
    if t >= T_HIT - 0.3:
        al = int(255 * min(1, (t - T_HIT + 0.3) / 0.5))
        rng2 = np.random.default_rng(3)
        for k in range(16):
            x = XS[0] + 20 + k * (XS[DAMAGED] - XS[0] - 40) / 15
            y = 215 + 14 * math.sin(k * 1.9)
            a, b = ship_pts([(x, y), (x + 18 + rng2.uniform(-4, 6), y + 2)])
            d.line([a, b], fill=RED + (al,), width=4 * SS)

    # sea surface over everything below: hull and interior read as underwater
    d.rectangle((0, sea_y, Wp, Hp), fill=(10, 70, 120, 72))
    d.line([(0, sea_y), (Wp, sea_y)], fill=WATER_HI + (255,), width=2 * SS)
    # bubbles rising from the openings while inflow continues
    if t > T_HIT:
        rngb = np.random.default_rng(int(t * FPS))
        for _ in range(int(min(34, (t - T_HIT) * 10))):
            x = rngb.uniform(XS[0], XS[DAMAGED])
            p = scr(xf((x, 240), th, sink))
            yy = p[1] - rngb.uniform(0, max(1, p[1] - sea_y))
            r = rngb.uniform(1.5, 4.5) * SS
            d.ellipse((p[0] - r, yy - r, p[0] + r, yy + r), outline=WATER_HI + (170,), width=SS)

    img = img.resize((W, H), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")

    # compartment tally (bottom): 16 cells, cyan when flooded; marker after 4 = design limit
    flooded = [h[i] > 12 for i in range(N)]
    cw = (W - 160) / N if not VERT else (W - 80) / N
    cy = int(H * (0.17 if not VERT else 0.26))
    x0 = (W - cw * N) / 2
    for i in range(N):
        fill = WATER if flooded[i] else (40, 48, 70)
        d.rounded_rectangle((x0 + i * cw + 3, cy, x0 + (i + 1) * cw - 3, cy + 26), radius=5, fill=fill,
                            outline=CREAM + (120,))
    lx = x0 + 4 * cw
    d.line([(lx, cy - 16), (lx, cy + 42)], fill=GREEN, width=4)
    d.text((lx + 8, cy - 18), "SAFE LIMIT", font=fonts[1], fill=GREEN, anchor="ls")
    nfl = sum(flooded)
    d.text((x0, cy + 62), f"FLOODED: {nfl}", font=fonts[1], fill=(RED if nfl > 4 else CREAM), anchor="ls")

    def caption(text, t0, t1, col):
        if t0 <= t <= t1:
            al = min(1, (t - t0) / 0.35, (t1 - t) / 0.35)
            y = int(H * (0.085 if not VERT else 0.13))
            lines = text.split("\n")
            for n, ln in enumerate(lines):
                d.text((W // 2, y + n * fonts[0].size * 1.1), ln, font=fonts[0], fill=col + (int(255 * al),),
                       anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0, int(200 * al)))

    nl = "\n" if VERT else " "
    caption(f"16 WATERTIGHT{nl}COMPARTMENTS", 0.3, 2.9, CREAM)
    caption(f"THE ICEBERG{nl}OPENED 6", 3.1, 5.6, RED)
    caption(f"BUILT TO FLOAT{nl}WITH 4 FLOODED", 5.8, 8.0, GREEN)
    caption(f"THE WALLS STOP{nl}SHORT OF THE TOP", 8.2, 11.0, GOLD)
    caption(f"AS THE BOW SINKS,{nl}WATER SPILLS OVER", 11.2, 15.8, WATER_HI)
    return img


def main():
    out = sys.argv[1]
    fonts = (ImageFont.truetype(FONT, 58 if not VERT else 72), ImageFont.truetype(FONT, 26 if not VERT else 36))
    hist = simulate()
    if "--still" in sys.argv:
        t = float(sys.argv[sys.argv.index("--still") + 1])
        render(hist[min(len(hist) - 1, int(t * FPS))], fonts).save(out)
        return
    spill_t = {}
    for st in hist:
        for j, sp in enumerate(st[4]):
            if sp and j not in spill_t:
                spill_t[j] = round(st[0], 2)
    print("first spill over bulkhead (index: time s):", spill_t, "final trim deg %.1f" % math.degrees(hist[-1][2]))
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", out],
                         stdin=subprocess.PIPE)
    for st in hist:
        p.stdin.write(render(st, fonts).tobytes())
    p.stdin.close()
    p.wait()
    print(out)


if __name__ == "__main__":
    main()
