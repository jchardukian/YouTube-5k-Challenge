#!/usr/bin/env python3
"""ONION1 micro shots, rendered as a confocal-style fluorescence micrograph of onion epidermis (2D, numpy).

  python3 micro.py SHOTS.json OUTDIR [--frames A-B] [--scale 1.0]

Kinds handled: cells, cut, gas. Writes OUTDIR/f_####.png with global frame numbers (same numbering as scene.py).
Look: dark field; thin faint cell walls; the cytoplasm is a thin gold-glowing layer pressed against each wall; the big
central vacuole glows teal with drifting granules; one bright nucleus per cell. A knife edge (thin dark line with a
glint) sweeps across in 'cut'; cells it crosses burst and their gold and teal contents mix into a pale green flood. In
'gas', tiny bright bubbles form in the mixed juice and rise out of focus."""
import json
import math
import os
import sys

import cv2
import numpy as np
from scipy.spatial import cKDTree

shots_path, odir = sys.argv[1:3]
opt = {sys.argv[i][2:]: sys.argv[i + 1] for i in range(3, len(sys.argv) - 1, 2)}
FR = [int(x) for x in opt["frames"].split("-")] if opt.get("frames") else None
SCALE = float(opt.get("scale", 1.0))
cfg = json.load(open(shots_path))
FPS = cfg["fps"]
os.makedirs(odir, exist_ok=True)
W, H = int(1080 * SCALE), int(1920 * SCALE)

# ---------------------------------------------------------------- world maps (built once)
WW, WH = 2600, 4400
rng = np.random.default_rng(5)
Wc, Lc = 120.0, 470.0
seeds = []
for i in range(int(WW / Wc) + 3):
    off = (i % 2) * Lc * 0.5 + rng.uniform(-40, 40)
    for j in range(int(WH / Lc) + 3):
        seeds.append((i * Wc + rng.uniform(-14, 14) - Wc, j * Lc + off + rng.uniform(-60, 60) - Lc))
seeds = np.array(seeds)
SY = Wc / Lc * 1.15
tree = cKDTree(np.c_[seeds[:, 0], seeds[:, 1] * SY])
yy, xx = np.mgrid[0:WH, 0:WW].astype(np.float32)
d, idx = tree.query(np.c_[xx.ravel(), yy.ravel() * SY], k=2, workers=-1)
d = d.astype(np.float32)
# approximate distance to the cell boundary (in px): half the difference of the two nearest-seed distances,
# rescaled because the metric is squashed in y
B = ((d[:, 1] - d[:, 0]) * 0.5).reshape(WH, WW)
CID = idx[:, 0].reshape(WH, WW).astype(np.int32)
del d, idx, xx, yy
NC = len(seeds)
cell_rand = rng.random((NC, 4)).astype(np.float32)
# nucleus: one per cell, pressed against a side wall
nuc_pos = seeds + np.c_[(cell_rand[:, 0] - 0.5) * Wc * 0.55, (cell_rand[:, 1] - 0.5) * Lc * 0.6]


def smooth_noise(shape, sigma, seed):
    r = np.random.default_rng(seed).standard_normal(shape).astype(np.float32)
    r = cv2.GaussianBlur(r, (0, 0), sigma)
    return (r - r.mean()) / (r.std() + 1e-6)


GR1 = smooth_noise((WH, WW), 2.2, 1)        # fine granules
GR2 = smooth_noise((WH, WW), 9.0, 2)        # cloudy texture
FL = smooth_noise((WH // 4, WW // 4), 6.0, 3)  # flow field (low res)
FL2 = smooth_noise((WH // 4, WW // 4), 6.0, 4)
NUC = np.zeros((WH, WW), np.float32)
for (nx, ny) in nuc_pos:
    if -60 < nx < WW + 60 and -60 < ny < WH + 60:
        cv2.ellipse(NUC, (int(nx), int(ny)), (int(Wc * 0.17), int(Wc * 0.26)), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
NUC = cv2.GaussianBlur(NUC, (0, 0), 3.0)
NUC *= (B > 6).astype(np.float32)
GOLD = np.array([1.0, 0.62, 0.12], np.float32)
TEAL = np.array([0.10, 0.86, 0.80], np.float32)
MIX = np.array([0.80, 0.98, 0.55], np.float32)
WALL = np.array([0.55, 0.62, 0.75], np.float32)
seed_x = seeds[:, 0].astype(np.float32)
seed_y = seeds[:, 1].astype(np.float32)


def roll(a, dx, dy):
    return np.roll(np.roll(a, int(dy), 0), int(dx), 1)


def compose(t, cut=None, gas=None):
    """Full world image (float RGB, linear-ish) at time t. cut: dict(theta, pos(t)) for the knife line."""
    g1 = roll(GR1, 7 * t, -11 * t)
    g2 = roll(GR2, -3 * t, 4 * t)
    wall = np.clip(1.0 - B / 2.2, 0, 1)
    rim = np.clip(1.0 - np.abs(B - 6.0) / 4.5, 0, 1) * (0.75 + 0.25 * g2) * (0.8 + 0.35 * np.clip(g1, -1, 2))
    vac = np.clip((B - 9.0) / 8.0, 0, 1)
    gran = np.clip(g1 - 0.9, 0, 2.5) * 0.9
    m = np.zeros_like(B)
    if cut is not None:
        th, pos = cut["theta"], cut["pos"](t)
        n = np.array([math.cos(th), math.sin(th)], np.float32)
        ds_cell = seed_x * n[0] + seed_y * n[1] - pos           # <0 : already crossed
        age = np.clip(-ds_cell / cut["speed"], 0, 99).astype(np.float32)
        mc = np.clip(age / 0.7, 0, 1)
        m = mc[CID]
    sep_rgb = (wall[..., None] * WALL * 0.22 + rim[..., None] * GOLD * 1.15 +
               (vac * (0.09 + 0.05 * g2) + vac * gran * 0.8)[..., None] * TEAL + NUC[..., None] * GOLD * 1.4)
    if cut is None:
        img = sep_rgb
    else:
        # mixed juice: bright, turbulent, slightly displaced (smeared) along the blade normal
        fl = cv2.resize(roll(FL, 2 * t, -3 * t), (WW, WH), interpolation=cv2.INTER_LINEAR)
        fl2 = cv2.resize(roll(FL2, -2 * t, 2 * t), (WW, WH), interpolation=cv2.INTER_LINEAR)
        mix_i = (0.75 + 0.22 * np.clip(g2, -1, 1.5) + 0.18 * np.clip(fl, -1, 2)) * (0.9 + 0.2 * np.clip(g1, -1, 1))
        swirl = np.clip(0.5 + 0.5 * fl2, 0, 1)[..., None]
        mixed = mix_i[..., None] * (MIX * 0.75 + 0.25 * (swirl * GOLD + (1 - swirl) * TEAL)) * 0.9
        mm = m[..., None]
        img = sep_rgb * (1 - mm) + mixed * mm + wall[..., None] * WALL * 0.30 * mm
        # the knife edge: thin dark line with a bright glint, plus a soft shadow ahead of it
        th, pos = cut["theta"], cut["pos"](t)
        yy, xx = np.ogrid[0:WH, 0:WW]
        sd = (xx * math.cos(th) + yy * math.sin(th) - pos).astype(np.float32)
        edge = np.exp(-(sd / 5.0) ** 2)
        body = np.clip(sd / 25.0, 0, 1) * np.exp(-np.clip(sd, 0, None) / 120.0)
        shade = 1 - 0.85 * np.clip(sd / 60 + 1, 0, 1) * np.clip(1 - sd / 60, 0, 1) * 0
        img = img * (1 - 0.6 * body[..., None])
        img += edge[..., None] * np.array([0.9, 0.95, 1.0], np.float32) * 1.6
    if gas is not None:
        img = img + gas(t)
    return img


def view(img, cx, cy, zoom, blur=0.0, t=0.0, seed=0):
    """Crop/zoom the world image to the output frame; DOF blur, bloom, grain, tone map."""
    s = zoom * SCALE
    M = np.array([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]], np.float32)
    out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    if blur > 0.3:
        out = cv2.GaussianBlur(out, (0, 0), blur * SCALE)
    bloom = cv2.GaussianBlur(out, (0, 0), 14 * SCALE)
    bloom2 = cv2.GaussianBlur(out, (0, 0), 45 * SCALE)
    out = out + bloom * 0.35 + bloom2 * 0.25
    r = np.random.default_rng(1000 + seed)
    out += r.normal(0, 0.012, out.shape[:2])[..., None].astype(np.float32)
    out = out / (1 + out)        # soft tone curve
    out = np.clip(out * 1.35, 0, 1) ** (1 / 1.1)
    yy, xx = np.ogrid[0:H, 0:W]
    rr = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2)
    out *= np.clip(1.15 - 0.55 * rr ** 2, 0.3, 1)[..., None]
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, t):
    return a * (1 - t) + b * t


class Bubbles:
    """Gas bubbles born in the mixed juice; they grow, rise and drift out of focus (blur + fade)."""

    def __init__(self, n, region, t0, t1, seed=9):
        r = np.random.default_rng(seed)
        self.b = [(r.uniform(*region[0]), r.uniform(*region[1]), r.uniform(t0, t1), r.uniform(8, 20),
                   r.uniform(18, 40), r.normal(0, 8)) for _ in range(n)]

    def __call__(self, t):
        layer = np.zeros((WH, WW), np.float32)
        halo = np.zeros((WH, WW), np.float32)
        for (x, y, ts, rad, vy, vx) in self.b:
            a = t - ts
            if a < 0:
                continue
            rr = rad * min(1.0, a / 0.35)
            px, py = x + vx * a, y - vy * a * a * 1.4 - 6 * a
            fade = max(0.0, 1 - a / 2.6)
            if fade <= 0 or not (0 < px < WW and 0 < py < WH):
                continue
            cv2.circle(layer, (int(px), int(py)), max(1, int(rr)), fade, max(1, int(rr * 0.35)), cv2.LINE_AA)
            cv2.circle(halo, (int(px), int(py)), max(1, int(rr * 1.6)), fade * 0.5, -1, cv2.LINE_AA)
        layer = cv2.GaussianBlur(layer, (0, 0), 1.2)
        halo = cv2.GaussianBlur(halo, (0, 0), 9)
        return (layer * 2.6 + halo * 0.9)[..., None] * np.array([0.85, 0.97, 1.0], np.float32)


class CutBubbles(Bubbles):
    """Bubbles that appear only after the knife line has passed their spot (cross time + a short delay)."""

    def __init__(self, n, region, cut, delay=(0.25, 1.2), seed=10):
        r = np.random.default_rng(seed)
        th = cut["theta"]
        self.b = []
        for _ in range(n):
            x, y = r.uniform(*region[0]), r.uniform(*region[1])
            tc = (x * math.cos(th) + y * math.sin(th) - cut["pos"](0.0)) / cut["speed"]
            self.b.append((x, y, tc + r.uniform(*delay), r.uniform(7, 18), r.uniform(18, 40), r.normal(0, 8)))


class Enzymes:
    """Glowing magenta 'second enzyme' specks in the mixed juice, each giving off bubbles (for the 2002 beat)."""

    def __init__(self, n, region, seed=12):
        r = np.random.default_rng(seed)
        self.e = [(r.uniform(*region[0]), r.uniform(*region[1]), r.uniform(0, 6.28)) for _ in range(n)]
        self.bub = []
        for (x, y, ph) in self.e:
            for k in range(6):
                self.bub.append((x + r.normal(0, 6), y + r.normal(0, 6), r.uniform(-1.0, 7.0), r.uniform(5, 12),
                                 r.uniform(18, 34), r.normal(0, 6)))
        self.B = Bubbles(1, ((0, 1), (0, 1)), 0, 1)
        self.B.b = self.bub

    def __call__(self, t):
        lay = np.zeros((WH, WW), np.float32)
        for (x, y, ph) in self.e:
            px, py = x + 6 * math.sin(t * 0.8 + ph), y + 6 * math.cos(t * 0.6 + ph)
            cv2.circle(lay, (int(px), int(py)), 9, 1.0, -1, cv2.LINE_AA)
        lay = cv2.GaussianBlur(lay, (0, 0), 4)
        glow = cv2.GaussianBlur(lay, (0, 0), 16)
        return (lay * 1.6 + glow * 1.4)[..., None] * np.array([0.95, 0.35, 0.95], np.float32) + self.B(t)


CUT_H = {"theta": math.radians(28), "speed": 1000.0}
CUT_H["pos"] = lambda t: 2183 + CUT_H["speed"] * t
HB = CutBubbles(420, ((850, 1810), (1350, 2950)), CUT_H, delay=(0.05, 3.6))


def shot_hook(t, D, shift=0.0):
    tt = t + shift
    img = compose(tt, cut=CUT_H) + HB(tt)
    a = ease(max(0.0, tt) / 3.9)
    return img, lerp(1330, 1300, a), lerp(2150, 2080, a), lerp(1.25, 1.45, a), 0.0


def shot_ending(t, D):
    return shot_hook(t, D, shift=-D)


CUT_C = {"theta": math.radians(-24), "speed": 900.0}
CUT_C["pos"] = lambda t: (700 * math.cos(-0.419) + 3100 * math.sin(-0.419)) - 650 + CUT_C["speed"] * t


CB = None


def shot_calm(t, D):
    global CB
    if CB is None:
        CB = CutBubbles(14, ((250, 1150), (2300, 3900)), CUT_C, delay=(0.5, 3.0), seed=14)
    img = compose(t + 0.0, cut=CUT_C) + CB(t)
    a = ease(t / D)
    return img, lerp(700, 760, a), lerp(3100, 3020, a), lerp(1.2, 1.3, a), 0.0


ENZ = Enzymes(14, ((1950, 2450), (900, 1700)))
CUT_L = {"theta": math.radians(28), "speed": 1000.0}
CUT_L["pos"] = lambda t: 99999.0      # everything in view long since cut and mixed


def shot_lab(t, D):
    img = compose(t + 20.0, cut=CUT_L) * 0.55 + ENZ(t)
    a = ease(t / D)
    return img, lerp(2200, 2210, a), lerp(1300, 1260, a), lerp(1.3, 1.75, a), max(0.0, 3.0 * (1 - t / 0.5))


# ---------------------------------------------------------------- shots
def shot_cells(t, D):
    a = ease(t / D)
    img = compose(t)
    cx, cy = lerp(1250, 1330, a), lerp(2350, 2150, a)
    zoom = lerp(0.95, 1.25, a)
    blur = max(0.0, 6.0 * (1 - t / 0.9))
    return img, cx, cy, zoom, blur


CUT = {"theta": math.radians(152), "speed": 1000.0}
CUT["pos"] = lambda t: (1100 * math.cos(math.radians(152)) + 2500 * math.sin(math.radians(152))) - 700 + CUT["speed"] * t


def shot_cut(t, D):
    img = compose(t, cut=CUT)
    a = t / D
    return img, lerp(1100, 1140, a), lerp(2500, 2460, a), lerp(1.6, 1.5, a), 0.0


GAS = Bubbles(240, ((950, 1850), (1450, 2750)), -0.6, 3.6)


def shot_gas(t, D):
    tc = t + 4.0          # the cut is long finished: everything in view is mixed
    img = compose(tc, cut=CUT) * 0.6 + GAS(t)
    a = ease(t / D)
    return img, lerp(1380, 1400, a), lerp(2100, 1950, a), lerp(1.4, 1.75, a), 0.0



# ---------------------------------------------------------------- eye surface (in-vivo confocal look)
_EYE = {}


def eye_maps():
    if _EYE:
        return _EYE
    r = np.random.default_rng(21)
    ew, eh = 1400, 2400
    # epithelium mosaic: small polygonal cells, faint
    pts = r.uniform(0, 1, (5200, 2)) * [ew, eh]
    tr = cKDTree(pts)
    yy, xx = np.mgrid[0:eh, 0:ew].astype(np.float32)
    d, _ = tr.query(np.c_[xx.ravel(), yy.ravel()], k=2, workers=-1)
    mos = np.clip(1 - ((d[:, 1] - d[:, 0]) * 0.5).reshape(eh, ew) / 1.6, 0, 1).astype(np.float32)
    del d, xx, yy
    # nerve fibres: long wavy near-vertical lines with branches and beads
    nerv = np.zeros((eh, ew), np.float32)
    for k in range(16):
        x = r.uniform(-100, ew + 100)
        ph = r.uniform(0, 6.28, 3)
        ys = np.arange(-50, eh + 50, 6)
        xs = x + 40 * np.sin(ys / 260 + ph[0]) + 14 * np.sin(ys / 70 + ph[1]) + (ys - eh / 2) * r.uniform(-0.15, 0.15)
        pts_ = np.c_[xs, ys].astype(np.int32)
        cv2.polylines(nerv, [pts_], False, r.uniform(0.6, 1.0), int(r.integers(2, 4)), cv2.LINE_AA)
        for b in range(int(r.integers(1, 4))):    # branch
            i0 = int(r.integers(20, len(ys) - 60))
            bx = xs[i0:i0 + 60] + np.linspace(0, r.choice([-1, 1]) * r.uniform(60, 160), 60)
            cv2.polylines(nerv, [np.c_[bx, ys[i0:i0 + 60]].astype(np.int32)], False, 0.6, 2, cv2.LINE_AA)
        for _ in range(30):   # beads
            i = int(r.integers(0, len(ys)))
            cv2.circle(nerv, (int(xs[i]), int(ys[i])), int(r.integers(3, 5)), 1.0, -1, cv2.LINE_AA)
    nerv = cv2.GaussianBlur(nerv, (0, 0), 1.0)
    _EYE.update(mos=mos, nerv=nerv, ew=ew, eh=eh, n1=smooth_noise((eh, ew), 18, 31), n2=smooth_noise((eh, ew), 18, 32),
                specks=[(r.uniform(0, ew), r.uniform(-400, 200), r.uniform(0, 2.2), r.uniform(4, 9)) for _ in range(140)])
    return _EYE


def shot_eye(t, D):
    E = eye_maps()
    ew, eh = E["ew"], E["eh"]
    wave = (t - D * 0.55) / (D * 0.35)          # tear front position 0..1 (bottom -> top)
    yy = np.arange(eh, dtype=np.float32)[:, None]
    xx_ = np.arange(ew, dtype=np.float32)[None, :]
    front = eh * (1.05 - 1.1 * np.clip(wave, 0, 1.2)) + 70 * np.sin(xx_ / 190 + 1.3) + 35 * np.sin(xx_ / 61 + t * 3)
    wet = np.clip((yy - front) / 120.0, 0, 1)       # 1 below the front (washed)
    # gas specks drifting down onto the surface; nerves near them light up (until the tear washes them away)
    gas = np.zeros((eh, ew), np.float32)
    act = np.zeros((eh, ew), np.float32)
    for (x, y0, ts, rad) in E["specks"]:
        a = t - ts * 0.6
        if a < 0:
            continue
        y = y0 + 520 * a + 30 * math.sin(a * 2 + x)
        if y > eh + 50:
            continue
        if wave > 0 and y > float(eh * (1.05 - 1.1 * min(1.2, max(0, wave)))) - 60:
            continue
        cv2.circle(gas, (int(x), int(y)), int(rad), 1.0, -1, cv2.LINE_AA)
        cv2.circle(act, (int(x), int(y)), int(rad * 14), 1.0, -1, cv2.LINE_AA)
    gas = cv2.GaussianBlur(gas, (0, 0), 3)
    act = cv2.GaussianBlur(act, (0, 0), 40)
    act = np.clip(act * 1.4, 0, 1)
    calm_n = E["nerv"] * 0.55
    fire = E["nerv"] * act * (1.6 + 0.6 * math.sin(t * 25))
    base = (E["mos"] * 0.10 + 0.035)[..., None] * np.array([0.55, 0.65, 0.8], np.float32)
    img = base + calm_n[..., None] * np.array([0.75, 0.82, 0.95], np.float32) +         fire[..., None] * np.array([1.0, 0.55, 0.25], np.float32) + gas[..., None] * np.array([0.85, 1.0, 0.75], np.float32) * 1.2
    if wave > 0:
        # tear film: refractive displacement + sheen + slight blur below the front
        dx = (E["n1"] * 5.0 * wet).astype(np.float32)
        dy = (E["n2"] * 5.0 * wet).astype(np.float32)
        gx, gy = np.meshgrid(np.arange(ew, dtype=np.float32), np.arange(eh, dtype=np.float32))
        warped = cv2.remap(img, gx + dx, gy + dy, cv2.INTER_LINEAR)
        bl = cv2.GaussianBlur(warped, (0, 0), 1.4)
        w3 = wet[..., None] if wet.ndim == 2 else wet
        w3 = np.broadcast_to(wet, (eh, ew))[..., None]
        img = img * (1 - w3) + (bl * 0.85 + 0.03) * w3
        sheen = np.exp(-((yy - front) / 22.0) ** 2) * 0.7 * (0.7 + 0.3 * np.clip(E["n1"], -1, 1))
        img = img + np.broadcast_to(sheen, (eh, ew))[..., None] * np.array([0.8, 0.9, 1.0], np.float32) * 0.9
    a = ease(t / D)
    return img, lerp(700, 700, a), lerp(1250, 1150, a), lerp(1.0, 1.12, a), max(0.0, 4.0 * (1 - t / 0.6))


SHOTS = {"cells": shot_cells, "cut": shot_cut, "gas": shot_gas, "eye": shot_eye, "hook": shot_hook, "ending": shot_ending,
         "calm": shot_calm, "lab": shot_lab}

g = 0
for sh in cfg["shots"]:
    n = int(round(sh["dur"] * FPS))
    if sh["kind"] in SHOTS:
        local = sh.get("frames_local") or range(n)
        for i in local:
            gi = g + i
            if FR and not (FR[0] <= gi <= FR[1]):
                continue
            p = os.path.join(odir, "f_%04d.png" % gi)
            if os.path.exists(p):
                continue
            img, cx, cy, zoom, blur = SHOTS[sh["kind"]](i / FPS, sh["dur"])
            out = view(img, cx, cy, zoom, blur, i / FPS, gi)
            cv2.imwrite(p, cv2.cvtColor(out, cv2.COLOR_RGB2BGR))
            print("micro", gi, sh["name"], flush=True)
    g += n
