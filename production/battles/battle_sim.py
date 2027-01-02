#!/usr/bin/env python3
"""Free battle-simulation renderer (own code, no game engine).

Agent-based crowd sim (numpy + scipy KD-tree) rendered from an angled aerial camera
with Pillow, multi-process. 1 agent = `per_agent` soldiers; counters show soldiers.
Usage: battle_sim.py out.mp4 [--seconds 22] [--seed 3]
Test scenario: Cannae, 216 BC (positions and phases simplified; numbers per Polybius/Livy ranges).
"""
import argparse, os, sys, subprocess, shutil, math
import numpy as np
from scipy.spatial import cKDTree
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "barrace"))
from barrace2 import font  # noqa: E402

W, H, FPS = 1080, 1920, 30
ROME, CARTH = 0, 1
# unit types: 0 Roman infantry, 1 Gauls/Spaniards (centre), 2 Africans (flanks), 3 cavalry
COL = {0: (196, 38, 38), 1: (214, 160, 92), 2: (52, 70, 110), 3: (235, 235, 240)}
HEAD = {0: (120, 20, 20), 1: (120, 88, 55), 2: (30, 36, 52), 3: (90, 90, 100)}


def build(rng, per_agent):
    pos, typ = [], []
    def block(n, x0, x1, y0, y1, t):
        pos.append(np.c_[rng.uniform(x0, x1, n), rng.uniform(y0, y1, n)]); typ.append(np.full(n, t))
    block(int(80000 / per_agent), -55, 55, 25, 95, 0)        # Roman infantry: deep, narrow
    # Carthaginian centre: convex crescent bulging toward Rome
    n = int(22000 / per_agent); x = rng.uniform(-75, 75, n)
    y = 4 + 14 * (1 - (x / 75) ** 2) + rng.uniform(0, 7, n)
    pos.append(np.c_[x, y]); typ.append(np.full(n, 1))
    n = int(10000 / per_agent)                                 # African veterans, both flanks
    block(n // 2, -108, -82, -6, 14, 2); block(n - n // 2, 82, 108, -6, 14, 2)
    n = int(10000 / per_agent)                                 # cavalry, both wings
    block(n // 2, -165, -140, 0, 30, 3); block(n - n // 2, 140, 165, 0, 30, 3)
    pos, typ = np.vstack(pos), np.concatenate(typ)
    side = np.where(typ == 0, ROME, CARTH)
    return pos.astype(np.float32), typ, side


def target(p, typ, tt, rome_box, slot, dep):
    """Desired velocity per agent at video time tt. rome_box = (xmin, xmax, ymin, ymax) of living Romans."""
    v = np.zeros_like(p)
    xmin, xmax, ymin, ymax = rome_box
    r = typ == 0
    v[r] = [0, -3.0]                                           # Romans press into the centre
    c = typ == 1                                               # centre gives ground slowly: crescent turns concave
    v[c, 1] = -1.3 if tt < 9 else -0.2
    a = typ == 2                                               # Africans march up the Roman flanks, spread along them
    if tt > 4.5:
        sx = np.sign(p[a, 0]); u = slot[a]
        tx = np.where(sx < 0, xmin - 1.5 - 4 * dep[a], xmax + 1.5 + 4 * dep[a])
        ty = ymin + u * (ymax - ymin)
        d = np.c_[tx, ty] - p[a]; nrm = np.linalg.norm(d, axis=1, keepdims=True) + 1e-6
        v[a] = d / nrm * np.minimum(4.5, nrm * 0.8)
    cav = typ == 3                                             # cavalry swings wide, then closes the Roman rear
    if tt > 3:
        sx = np.sign(p[cav, 0])
        wide = p[cav, 1] < ymax + 6
        goal = np.where(wide[:, None], np.c_[sx * (abs(xmin) + 45), np.full(cav.sum(), ymax + 14)],
                        np.c_[xmin + slot[cav] * (xmax - xmin), ymax + 1.5 + 5 * dep[cav]])
        d = goal - p[cav]; nrm = np.linalg.norm(d, axis=1, keepdims=True) + 1e-6
        v[cav] = d / nrm * np.minimum(8.0, nrm)
    return v


def simulate(seconds, seed, per_agent):
    rng = np.random.default_rng(seed)
    p, typ, side = build(rng, per_agent)
    global SLOT, DEP
    SLOT = rng.random(len(p)); DEP = rng.random(len(p))
    alive = np.ones(len(p), bool)
    frames = int(seconds * FPS)
    dt = 1.0 / FPS * 2.2
    hist_p, hist_a = [], []
    for f in range(frames):
        tt = f / FPS
        idx = np.where(alive)[0]
        q = p[idx]
        rq = q[typ[idx] == 0]
        box = (rq[:, 0].min(), rq[:, 0].max(), rq[:, 1].min(), rq[:, 1].max()) if len(rq) else (0, 0, 0, 0)
        v = target(q, typ[idx], tt, box, SLOT[idx], DEP[idx])
        tree = cKDTree(q)
        pairs = tree.query_pairs(1.15, output_type="ndarray")
        if len(pairs):
            i, j = pairs[:, 0], pairs[:, 1]
            d = q[i] - q[j]; dist = np.linalg.norm(d, axis=1, keepdims=True) + 1e-3
            push = d / dist * (1.15 - dist) * 6.0
            np.add.at(v, i, push); np.add.at(v, j, -push)
            enemy = side[idx[i]] != side[idx[j]]
            # contact with enemies stops forward movement
            stop = np.zeros(len(q), bool); stop[i[enemy]] = True; stop[j[enemy]] = True
            v[stop] *= 0.15
            # combat: deaths scale with how many enemies touch you (encirclement kills)
            cnt = np.zeros(len(q)); np.add.at(cnt, i[enemy], 1); np.add.at(cnt, j[enemy], 1)
            rate = np.where(side[idx] == ROME, 0.0022, 0.00035) * cnt
            if tt > 12:  # once surrounded, the packed Romans are cut down
                rate = np.where(side[idx] == ROME, rate * 3.0, rate)
            dead = rng.random(len(q)) < rate * (1 if tt > 2 else 0)
            alive[idx[dead]] = False
        p[idx] = q + v * dt + rng.normal(0, 0.03, q.shape).astype(np.float32)
        hist_p.append(p.copy()); hist_a.append(alive.copy())
    return np.array(hist_p), np.array(hist_a), typ, side


# ---- camera ---------------------------------------------------------------------------
def camera(f, frames):
    k = f / max(1, frames - 1)
    cam = np.array([0.0, -120 + 20 * k, 275 - 40 * k])      # slow push-in
    look = np.array([0.0, 0.0, 0.0])
    return cam, look


def project(xy, cam, look, focal=1500):
    fwd = look - cam; fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, [0, 0, 1.0]); right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    P = np.c_[xy, np.zeros(len(xy))] - cam
    z = P @ fwd; x = P @ right; y = P @ up
    sx = W / 2 + focal * x / z; sy = H * 0.55 - focal * y / z
    return sx, sy, z


def background(cam, look):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    # sky
    for yy in range(H):
        t = yy / H
        d.line([(0, yy), (W, yy)], fill=(int(150 + 60 * t), int(175 + 40 * t), int(205 + 20 * t)))
    # ground: project a coarse grid of the field, shaded by distance, with noise patches
    rng = np.random.default_rng(1)
    gx, gy = np.meshgrid(np.linspace(-400, 400, 321), np.linspace(-150, 700, 341))
    sx, sy, z = project(np.c_[gx.ravel(), gy.ravel()], cam, look)
    horizon = sy[z > 0].min() if (z > 0).any() else 0
    d.rectangle([0, int(horizon), W, H], fill=(118, 132, 72))
    noise = rng.normal(0, 1, len(sx))
    for X, Y, Z, nz in zip(sx, sy, z, noise):
        if Z <= 0 or not (0 <= X < W and horizon <= Y < H):
            continue
        r = max(1.5, 1500 / Z)
        g = int(128 + 12 * nz - min(30, Z / 25)); col = (int(g * 0.78), g, int(g * 0.5))
        d.ellipse([X - r * 1.6, Y - r * 0.7, X + r * 1.6, Y + r * 0.7], fill=col)
    img = img.filter(ImageFilter.GaussianBlur(1.6))
    # distant hills band at the horizon
    hz = int(horizon)
    hill = Image.new("RGBA", (W, 140), (0, 0, 0, 0)); hd = ImageDraw.Draw(hill)
    pts = [(0, 140)] + [(x, 70 + 35 * math.sin(x / 90) + 18 * math.sin(x / 37)) for x in range(0, W + 20, 20)] + [(W, 140)]
    hd.polygon(pts, fill=(96, 112, 120, 255))
    img.paste(hill, (0, hz - 120), hill)
    return img


_G = {}


def render(args):
    f, frames, P, A, typ, side, work, counts, events = args
    cam, look = camera(f, frames)
    img = background(cam, look) if f % 15 == 0 or "bg" not in _G or _G["bgf"] // 15 != f // 15 else _G["bg"]
    if f % 15 == 0 or "bg" not in _G:
        _G["bg"], _G["bgf"] = img, f
    img = img.copy()
    d = ImageDraw.Draw(img, "RGBA")
    xy = np.c_[P[:, 1] - 45, -P[:, 0]]   # rotate: battle frontage runs along the tall screen axis
    sx, sy, z = project(xy, cam, look)
    order = np.argsort(-z)
    for k in order:
        if z[k] <= 1:
            continue
        s = 1500 / z[k]
        X, Y = sx[k], sy[k]
        if X < -20 or X > W + 20 or Y < -20 or Y > H + 20:
            continue
        if not A[k]:     # fallen: a flat dark mark on the ground
            d.ellipse([X - 0.6 * s, Y - 0.18 * s, X + 0.6 * s, Y + 0.18 * s], fill=(70, 45, 35, 80))
            continue
        t = typ[k]
        h = (2.6 if t == 3 else 1.8) * s; w = (1.2 if t == 3 else 0.55) * s
        d.ellipse([X - w, Y - 0.25 * s, X + w, Y + 0.25 * s], fill=(0, 0, 0, 70))            # shadow
        d.rectangle([X - w * 0.8, Y - h, X + w * 0.8, Y], fill=COL[t])                         # body
        hr = 0.32 * s
        d.ellipse([X - hr, Y - h - hr * 1.6, X + hr, Y - h + hr * 0.4], fill=HEAD[t])          # head/helmet
    # overlays
    d.rounded_rectangle([40, 50, W - 40, 190], radius=30, fill=(10, 14, 32, 200))
    d.text((W // 2, 100), "CANNAE · 216 BC", font=font(66), fill="white", anchor="mm")
    d.text((W // 2, 158), "Who wins: 86,000 or 50,000?", font=font(40, False), fill=(245, 158, 11), anchor="mm")
    rc, cc = counts
    for i, (lab, val, colr) in enumerate([("ROME", rc, (220, 60, 60)), ("CARTHAGE", cc, (120, 160, 230))]):
        x0 = 60 + i * 500
        d.rounded_rectangle([x0, H - 170, x0 + 460, H - 50], radius=26, fill=(10, 14, 32, 210))
        d.text((x0 + 230, H - 138), lab, font=font(38), fill=colr, anchor="mm")
        d.text((x0 + 230, H - 85), f"{val:,}", font=font(56), fill="white", anchor="mm")
    msg = None
    for t0, t1, m in events:
        if t0 <= f / FPS < t1:
            msg = m
    if msg:
        tw = d.textlength(msg, font=font(50))
        d.rounded_rectangle([W // 2 - tw / 2 - 40, 215, W // 2 + tw / 2 + 40, 305], radius=26, fill=(245, 158, 11, 235))
        d.text((W // 2, 260), msg, font=font(50), fill=(17, 24, 39), anchor="mm")
    img.save(f"{work}/f{f:05d}.png")
    return f


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out"); ap.add_argument("--seconds", type=float, default=22); ap.add_argument("--seed", type=int, default=3)
    ap.add_argument("--per-agent", type=int, default=10)
    a = ap.parse_args()
    P, A, typ, side = simulate(a.seconds, a.seed, a.per_agent)
    frames = len(P)
    rome0 = (side == ROME).sum(); carth0 = (side == CARTH).sum()
    # displayed counters start at the historical army sizes and fall with sim losses
    def counts(f):
        r = 86000 * (A[f] & (side == ROME)).sum() / rome0
        c = 50000 * (A[f] & (side == CARTH)).sum() / carth0
        return int(round(r, -2)), int(round(c, -2))
    events = [(1.5, 5, "Rome charges the centre"), (5, 9, "Hannibal's centre bends back"), (9, 13, "African veterans close the flanks"),
              (13, 17, "Cavalry seals the rear"), (17, 30, "Surrounded")]
    work = os.path.join(os.path.dirname(os.path.abspath(a.out)), "_battle_work"); os.makedirs(work, exist_ok=True)
    jobs = [(f, frames, P[f], A[f], typ, side, work, counts(f), events) for f in range(frames)]
    with Pool(4) as pool:
        for _ in pool.imap_unordered(render, jobs, chunksize=8):
            pass
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{work}/f%05d.png", "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-crf", "18", f"{work}/silent.mp4"], check=True)
    subprocess.run([sys.executable, os.path.join(HERE, "..", "engine", "score.py"), f"{work}/score.wav", str(int(a.seconds) + 2), "--seed", "71"],
                   check=True, capture_output=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{work}/silent.mp4", "-i", f"{work}/score.wav", "-filter_complex",
                    "[1:a]loudnorm=I=-16:TP=-1.5[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-t", f"{frames / FPS:.2f}", a.out], check=True)
    shutil.rmtree(work)
    print(a.out, frames / FPS, "s; final", counts(frames - 1))


if __name__ == "__main__":
    main()
