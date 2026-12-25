#!/usr/bin/env python3
"""Flooding insert v3: AI-generated stylised-3D plates animated by the flooding simulation in prog_flooding.py.

  python3 prog_flooding3d.py OUT.mp4 [--vertical] [--still T]

Plates (made with nano-banana-2/edit from exact-geometry references, so the ship art lines up with the simulation):
  plates/flood_ship_b_1.png  ship cutaway on flat grey (matted here)
  plates/flood_bg_a_1.png    night sky + sea cross-section (waterline matches the simulation's sea level)
Plate space ("Q") = the 1920x1080 reference frame: Q = ORIGIN + SCALE * ship_coords (flood_plate_inputs.py).
"""
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

import prog_flooding as F
from flood_plate_inputs import PLATE_ORIGIN, PLATE_SCALE

VERT = "--vertical" in sys.argv
W, H = (1080, 1920) if VERT else (1920, 1080)
FPS = F.FPS
PLATES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../pilots/P2-titanic/plates")
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
GOLD, CREAM, RED, GREEN = (255, 196, 58), (248, 240, 224), (255, 110, 90), (140, 230, 150)
WATER_HI = (150, 230, 245)
PADX, PADY_TOP, PADY_BOT = 700, 1100, 1300
BG_SHIFT = 747 - 578   # the generated plate's waterline sits at row 578; the simulation's sea is at Q y=747


def Q(p):
    return (PLATE_ORIGIN[0] + PLATE_SCALE * p[0], PLATE_ORIGIN[1] + PLATE_SCALE * p[1])


def load_plate(name):
    im = Image.open(os.path.join(PLATES, name)).convert("RGB").resize((1920, 1080), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=60, threshold=2))


def build_ship_sprite():
    im = load_plate("flood_ship_b_1.png")
    a = np.asarray(im).astype(np.int16)
    grey = np.array([103, 105, 109])
    dist = np.abs(a - grey).sum(axis=2)
    alpha = Image.fromarray(np.clip((dist - 14) * 9, 0, 255).astype(np.uint8))
    # restrict the matte to the ship's silhouette region (hull + everything above the deck between bow and stern)
    region = Image.new("L", im.size, 0)
    rd = ImageDraw.Draw(region)
    rd.polygon([Q(p) for p in F.HULL], fill=255)
    rd.rectangle([Q((40, -215)), Q((F.L - 20, 20))], fill=255)
    alpha = ImageChops.multiply(alpha, region.filter(ImageFilter.GaussianBlur(3)))
    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    # accuracy fix: the space above the bulkhead tops is one continuous open hall (no walls). Tile a wall-free slice.
    y0, y1 = int(Q((0, 9))[1]), int(Q((0, F.BULK_TOP - 3))[1])
    sx0 = int(Q((F.XS[8], 0))[0]) + 14
    sx1 = int(Q((F.XS[9], 0))[0]) - 14
    tile = im.crop((sx0, y0, sx1, y1))
    band = Image.new("RGB", (1920, y1 - y0))
    for x in range(0, 1920, tile.width):
        band.paste(tile if (x // tile.width) % 2 == 0 else tile.transpose(Image.FLIP_LEFT_RIGHT), (x, 0))
    bmask = Image.new("L", im.size, 0)
    inner = F.clip_convex([(F.XS[0], 0), (F.XS[N_LAST], 0), (F.XS[N_LAST], F.D), (F.XS[0], F.D)], F.HULL)
    ImageDraw.Draw(bmask).polygon([Q(p) for p in inner], fill=255)
    rowmask = Image.new("L", im.size, 0)
    ImageDraw.Draw(rowmask).rectangle([0, y0 + 2, 1920, y1 - 2], fill=255)
    bm = ImageChops.multiply(bmask, rowmask.filter(ImageFilter.GaussianBlur(2)))
    full = im.copy()
    full.paste(band, (0, y0))
    im = Image.composite(full, im, bm)
    im.putalpha(alpha)
    return im


N_LAST = F.N


def build_background():
    bg = load_plate("flood_bg_a_1.png")
    ext = Image.new("RGB", (1920 + 2 * PADX, 1080 + PADY_TOP + PADY_BOT + BG_SHIFT), (0, 0, 0))
    # sky above: mirrored copies of the pure-star region
    star = bg.crop((0, 0, 1920, 360))
    y = PADY_TOP + BG_SHIFT
    flip = True
    while y > 0:
        t = star.transpose(Image.FLIP_TOP_BOTTOM) if flip else star
        ext.paste(t, (PADX, y - 360))
        y -= 360
        flip = not flip
    ext.paste(bg, (PADX, PADY_TOP + BG_SHIFT))
    # deep water below: fade from the plate's last rows to black
    last = np.asarray(bg.crop((0, 1070, 1920, 1080))).mean(axis=0)
    a = np.zeros((PADY_BOT, 1920, 3))
    k = np.linspace(1, 0, PADY_BOT)[:, None, None] ** 1.5
    a[:] = last[None, :, :] * k
    ext.paste(Image.fromarray(a.astype(np.uint8)), (PADX, PADY_TOP + BG_SHIFT + 1080))
    # sides: mirror
    core = ext.crop((PADX, 0, PADX + 1920, ext.height))
    ext.paste(core.crop((0, 0, PADX, ext.height)).transpose(Image.FLIP_LEFT_RIGHT), (0, 0))
    ext.paste(core.crop((1920 - PADX, 0, 1920, ext.height)).transpose(Image.FLIP_LEFT_RIGHT), (PADX + 1920, 0))
    return ext


def mat_ship(th, sink):
    """3x3 matrix: rest-pose plate coords -> world plate coords for the ship at (th, sink)."""
    c, s = math.cos(th), math.sin(th)
    px, py = Q(F.PIVOT)
    T1 = np.array([[1, 0, -px], [0, 1, -py], [0, 0, 1.0]])
    R = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.0]])
    T2 = np.array([[1, 0, px], [0, 1, py + PLATE_SCALE * sink], [0, 0, 1.0]])
    return T2 @ R @ T1


def mat_cam(scale, cx, cy, anchor):
    """plate -> screen."""
    return np.array([[scale, 0, anchor[0] - scale * cx], [0, scale, anchor[1] - scale * cy], [0, 0, 1.0]])


def warp(src, M, size, offset=(0, 0)):
    """Render src (whose pixel (i,j) sits at plate coords (i - offset)) through plate->screen matrix M."""
    S = np.array([[1, 0, -offset[0]], [0, 1, -offset[1]], [0, 0, 1.0]])
    inv = np.linalg.inv(M @ S)
    return src.transform(size, Image.AFFINE, tuple(inv[:2].flatten()), resample=Image.BICUBIC)


def apply(M, p):
    v = M @ np.array([p[0], p[1], 1.0])
    return (v[0], v[1])


def render(state, ship, bg, fonts):
    t, h, th, sink, spilling = state
    s, wx, wy = F.camera(t, th, sink)
    cxq, cyq = Q((wx, wy))
    anchor = (W / 2, H * (0.56 if VERT else 0.62))
    C = mat_cam(s / PLATE_SCALE, cxq, cyq, anchor)
    frame = warp(bg, C, (W, H), offset=(PADX, PADY_TOP))
    MS = C @ mat_ship(th, sink)
    spr = warp(ship, MS, (W, H))
    frame.paste(spr, (0, 0), spr)

    def scr(world_pt):  # world ship-simulation coords -> screen
        return apply(C, Q(world_pt))

    # water inside compartments (world-horizontal surfaces)
    wl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wl)
    for i in range(F.N):
        if h[i] <= 0.5:
            continue
        wp = [F.xf(p, th, sink) for p in F.COMP[i]]
        level = max(p[1] for p in wp) - h[i]
        wp = F.clip_poly(wp, lambda p, lv=level: p[1] - lv)
        if len(wp) >= 3:
            pts = [scr(p) for p in wp]
            wd.polygon(pts, fill=(22, 118, 140, 170))
            top = [scr(p) for p in wp if abs(p[1] - level) < 0.5]
            if len(top) >= 2:
                xa, xb = min(q[0] for q in top), max(q[0] for q in top)
                yv = top[0][1]
                wd.line([(xa, yv), (xb, yv)], fill=WATER_HI + (235,), width=3)
                # shimmer just under the surface
                for k in range(3):
                    off = 6 + 7 * k
                    ph = math.sin(t * 3 + i + k)
                    wd.line([(xa + 6, yv + off), (xb - 6, yv + off)], fill=WATER_HI + (int(40 + 25 * ph),), width=2)
    for j in range(1, F.N):
        if spilling[j]:
            top = F.xf((F.XS[j], F.BULK_TOP), th, sink)
            wp = [F.xf(p, th, sink) for p in F.COMP[j]]
            lv = max(p[1] for p in wp) - h[j]
            a = scr(top)
            b = scr((top[0] + 8 + 2 * math.sin(t * 20 + j), lv))
            wd.polygon([(a[0] - 4, a[1] - 2), (a[0] + 6, a[1] - 2), (b[0] + 9, b[1]), (b[0] - 3, b[1])],
                       fill=WATER_HI + (210,))
            wd.ellipse((b[0] - 14, b[1] - 5, b[0] + 18, b[1] + 5), fill=WATER_HI + (140,))
    # inflow jets through the iceberg openings while the inside is below the sea
    if t >= F.T_HIT:
        for k in range(12):
            x = F.XS[0] + 30 + k * (F.XS[F.DAMAGED] - F.XS[0] - 60) / 11
            i = min(F.DAMAGED - 1, int(np.searchsorted(F.XS, x)) - 1)
            wp = [F.xf(p, th, sink) for p in F.COMP[i]]
            level = max(p[1] for p in wp) - h[i]
            y = 230 + 12 * math.sin(k * 1.9)
            o = F.xf((x, y), th, sink)
            if o[1] > level + 4 and level > F.SEA + 3:     # opening above the inside water and below the sea: jet
                L_ = 26 + 8 * math.sin(t * 13 + k)
                a = scr(o)
                b = scr((o[0] + 4, o[1] - L_))
                wd.line([a, b], fill=WATER_HI + (150,), width=3)
            a = scr(o)
            wd.line([(a[0] - 9, a[1]), (a[0] + 9, a[1] + 1)], fill=(20, 12, 10, 230), width=4)  # the opening itself
    wl = wl.filter(ImageFilter.GaussianBlur(1.0))
    frame.paste(wl, (0, 0), wl)

    # the sea in front: everything below the waterline is seen through water
    sea_y = scr((0, F.SEA))[1]
    under = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ud = ImageDraw.Draw(under)
    ud.rectangle((0, sea_y, W, H), fill=(6, 40, 52, 95))
    frame.paste(under, (0, 0), under)
    d = ImageDraw.Draw(frame, "RGBA")
    d.line([(0, sea_y), (W, sea_y)], fill=WATER_HI + (170,), width=2)
    if t > F.T_HIT:
        rng = np.random.default_rng(int(t * FPS))
        for _ in range(int(min(40, (t - F.T_HIT) * 10))):
            x = rng.uniform(F.XS[0], F.XS[F.DAMAGED])
            p = scr(F.xf((x, 230), th, sink))
            yy = p[1] - rng.uniform(0, max(1, p[1] - sea_y))
            r = rng.uniform(1.5, 4.0)
            d.ellipse((p[0] - r, yy - r, p[0] + r, yy + r), outline=WATER_HI + (150,), width=1)

    # bulkhead caps pulse during the "walls stop short" beat
    if 8.0 <= t <= 11.2:
        pulse = 0.5 + 0.5 * math.sin((t - 8.0) * 6)
        for j in range(1, F.N):
            a = scr(F.xf((F.XS[j], F.BULK_TOP), th, sink))
            r = 5 + 6 * pulse
            d.ellipse((a[0] - r, a[1] - r, a[0] + r, a[1] + r), outline=GOLD + (230,), width=3)

    # tally and captions (same grammar as v2)
    flooded = [h[i] > 12 for i in range(F.N)]
    cw = (W - 160) / F.N if not VERT else (W - 80) / F.N
    cy = int(H * (0.17 if not VERT else 0.26))
    x0 = (W - cw * F.N) / 2
    for i in range(F.N):
        d.rounded_rectangle((x0 + i * cw + 3, cy, x0 + (i + 1) * cw - 3, cy + 24), radius=6,
                            fill=((40, 170, 205, 235) if flooded[i] else (20, 26, 42, 200)), outline=CREAM + (110,))
    lx = x0 + 4 * cw
    d.line([(lx, cy - 16), (lx, cy + 40)], fill=GREEN, width=4)
    d.text((lx + 8, cy - 18), "SAFE LIMIT", font=fonts[1], fill=GREEN, anchor="ls", stroke_width=3, stroke_fill=(0, 0, 0))
    nfl = sum(flooded)
    d.text((x0, cy + 60), f"FLOODED: {nfl}", font=fonts[1], fill=(RED if nfl > 4 else CREAM), anchor="ls",
           stroke_width=3, stroke_fill=(0, 0, 0))

    def caption(text, t0, t1, col):
        if t0 <= t <= t1:
            al = min(1, (t - t0) / 0.3, (t1 - t) / 0.3)
            y = int(H * (0.085 if not VERT else 0.13))
            for n, ln in enumerate(text.split("\n")):
                d.text((W // 2, y + n * fonts[0].size * 1.1), ln, font=fonts[0], fill=col + (int(255 * al),),
                       anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0, int(210 * al)))

    nl = "\n" if VERT else " "
    caption(f"16 WATERTIGHT{nl}COMPARTMENTS", 0.3, 2.9, CREAM)
    caption(f"THE ICEBERG{nl}OPENED 6", 3.1, 5.6, RED)
    caption(f"BUILT TO FLOAT{nl}WITH 4 FLOODED", 5.8, 8.0, GREEN)
    caption(f"THE WALLS STOP{nl}SHORT OF THE TOP", 8.2, 11.0, GOLD)
    caption(f"AS THE BOW SINKS,{nl}WATER SPILLS OVER", 11.2, 15.8, WATER_HI)
    return frame


_VIG = {}


def vignette(img):
    key = img.size
    if key not in _VIG:
        w, h = key
        y, x = np.ogrid[:h, :w]
        r = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2)
        _VIG[key] = np.clip(1.0 - 0.28 * np.clip(r - 0.55, 0, None) ** 1.4, 0.6, 1.0)[:, :, None]
    return Image.fromarray((np.asarray(img).astype(np.float32) * _VIG[key]).astype(np.uint8))


def main():
    out = sys.argv[1]
    fonts = (ImageFont.truetype(FONT, 58 if not VERT else 72), ImageFont.truetype(FONT, 26 if not VERT else 36))
    ship, bg = build_ship_sprite(), build_background()
    hist = F.simulate()
    if "--still" in sys.argv:
        t = float(sys.argv[sys.argv.index("--still") + 1])
        vignette(render(hist[min(len(hist) - 1, int(t * FPS))], ship, bg, fonts)).save(out)
        return
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", out],
                         stdin=subprocess.PIPE)
    for st in hist:
        p.stdin.write(vignette(render(st, ship, bg, fonts)).tobytes())
    p.stdin.close()
    p.wait()
    print(out)


if __name__ == "__main__":
    main()
