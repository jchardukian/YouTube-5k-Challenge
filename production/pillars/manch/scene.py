"""MANCH1 scene renderer (manchineel, "Never Stand Under This Tree When It Rains").

  python3 scene.py SHOTS.json OUTDIR [--samples 24] [--step 1] [--frames A-B] [--only name1,name2] [--scale 1.0]

Shot kinds (realistic macro, overcast rain unless noted):
  hook    : beach apple on wet sand under the canopy; rain drips onto it, milky sap streaks run down (frame-0 payoff)
  canopy  : looking up through glossy leaves; rain drips from leaf tips, some drops milky
  branch  : twig with leaves and two fruits (like the real photo), slow orbit, raindrops on leaves
  bite    : a fruit with one bite missing; milky sap beads well up on the cut
  snap    : snapped leaf stalk and scratched bark oozing white latex ("sap in every part")
  trunk   : trunk on the beach with a red painted warning band, rain
  wood    : sun-dried planks of the wood in warm sun (no rain)
  ending  : same set as hook (loops back to frame 0)
Writes OUTDIR/f_####.png (global frame numbers, skips existing) and OUTDIR/overlay.json."""
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402

bpy.ops.wm.read_factory_settings(use_empty=True)
import numpy as np  # noqa: E402
import look as L  # noqa: E402

argv = sys.argv
args = argv[argv.index("--") + 1:] if "--" in argv else argv[1:]
shots_path, outdir = args[0], args[1]
opt = {args[i][2:]: args[i + 1] for i in range(2, len(args) - 1, 2)}
SAMPLES = int(opt.get("samples", 24))
STEP = int(opt.get("step", 1))
SCALE = float(opt.get("scale", 1.0))
FR = [int(x) for x in opt["frames"].split("-")] if opt.get("frames") else None
ONLY = set(opt["only"].split(",")) if opt.get("only") else None
cfg = json.load(open(shots_path))
FPS = cfg["fps"]
os.makedirs(outdir, exist_ok=True)


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, t):
    return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t


def clear_scene():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.worlds):
        for d in list(coll):
            coll.remove(d)


# ---------------------------------------------------------------- shared pieces
class Rain:
    """Thin bright streaks re-scattered each frame inside a box (seeded per frame -> deterministic)."""

    def __init__(self, n, box_min, box_max, length=(0.05, 0.11), radius=0.00035, seed=0, tilt=(0.05, 0.02)):
        self.n, self.lo, self.hi = n, np.asarray(box_min, float), np.asarray(box_max, float)
        self.len, self.r, self.seed, self.tilt = length, radius, seed, np.asarray(tilt, float)
        self.mat = L.rain_material("rain%d" % seed)
        v, f = [], []
        for k in range(n):
            base = len(v)
            for zz in (0.0, 1.0):
                for i in range(6):
                    th = 2 * math.pi * i / 6
                    v.append((math.cos(th), math.sin(th), zz))
            for i in range(6):
                a, b = base + i, base + (i + 1) % 6
                f.append((a, b, b + 6, a + 6))
        self.unit = np.array(v, float)
        self.obj = L.mesh_obj("rain%d" % seed, self.unit, f, self.mat, smooth=True)

    def update(self, fi):
        if os.environ.get("NORAIN"):
            L.set_verts(self.obj, self.unit.reshape(-1, 3) * 1e-6 + [0, 0, -50])
            return
        rng = np.random.default_rng(self.seed * 100003 + fi)
        p = rng.uniform(self.lo, self.hi, (self.n, 3))
        ln = rng.uniform(*self.len, self.n)
        out = self.unit.copy().reshape(self.n, 12, 3)
        out[:, :, 0] *= self.r
        out[:, :, 1] *= self.r
        out[:, :, 2] *= ln[:, None]
        out[:, :, 0] += out[:, :, 2] * self.tilt[0]
        out[:, :, 1] += out[:, :, 2] * self.tilt[1]
        out += p[:, None, :]
        L.set_verts(self.obj, out.reshape(-1, 3))


class Dropper:
    """Drops that fall along z from (x,y,z0) to z1 over a fixed fall time, then vanish (moved far away)."""

    def __init__(self, name, mat, r):
        self.v0, self.f0 = L.ICO
        self.r = r
        self.obj = L.mesh_obj(name, self.v0 * r, self.f0, mat)

    def at(self, pos, stretch=1.0, squash=1.0, scale=1.0):
        v = self.v0 * self.r * scale
        v = v * np.array([squash, squash, stretch])
        L.set_verts(self.obj, v + np.asarray(pos))

    def hide(self):
        L.set_verts(self.obj, self.v0 * 1e-6 + np.array([0, 0, -50]))


def leaf_obj(name, mat, loc, yaw, pitch, roll=0.0, L_=0.09, W_=0.06, fold=0.25, curl=0.18, seed=0, petiole=None,
             pet_mat=None, twist=0.0):
    v, f, uv = L.leaf_geom(L_, W_, fold, curl, twist=twist, seed=seed)
    tip_local = v[-(len(v) // 36) // 2 - 1].copy() if False else v[(36 - 1) * 15 + 7].copy()
    vv = L.place(v, loc, yaw, pitch, roll)
    o = L.mesh_obj(name, vv, f, mat, uvs=uv)
    tip = L.place(tip_local[None], loc, yaw, pitch, roll)[0]
    if petiole is not None and pet_mat is not None:
        a = np.asarray(petiole, float)
        b = np.asarray(loc, float)
        mid = (a + b) / 2 + np.array([0, 0, 0.004])
        pts = [lerp(lerp(a, mid, s), lerp(mid, b, s), s) for s in np.linspace(0, 1, 8)]
        L.tube(name + "_pet", pts, 0.0011, pet_mat, nseg=8)
    return o, tip


def overcast_lights(key=(0.5, -0.6, 0.9), target=(0, 0, 0), energy=40.0, size=1.5):
    L.area_light("key", key, target, energy, size, color=(0.95, 0.97, 1.0))


def materials_common():
    return {
        "leaf": [L.leaf_material("leaf%d" % i, seed=i * 1.7, base=b, light=l, yellow=y)
                 for i, (b, l, y) in enumerate([((0.16, 0.36, 0.05), (0.38, 0.58, 0.12), 0.0),
                                                ((0.20, 0.42, 0.07), (0.45, 0.64, 0.16), 0.0),
                                                ((0.24, 0.45, 0.08), (0.52, 0.66, 0.18), 0.15),
                                                ((0.14, 0.32, 0.05), (0.34, 0.52, 0.10), 0.0)])],
        "dead": L.leaf_material("deadleaf", seed=9.0, base=(0.42, 0.30, 0.04), light=(0.62, 0.46, 0.08), back=0.0,
                                coat=0.15),
        "brown": L.leaf_material("brownleaf", seed=4.0, base=(0.16, 0.09, 0.04), light=(0.30, 0.18, 0.07), back=0.0,
                                 coat=0.15),
        "fruit": L.fruit_material("fruit", 0.0),
        "fruit2": L.fruit_material("fruit2", 3.7),
        "pet": L.leaf_material("petiole", seed=2.0, base=(0.55, 0.62, 0.18), light=(0.7, 0.72, 0.26), back=0.1),
        "water": L.water_material(),
        "glint": L.glint_material(),
        "twig": L.twig_material(),
        "mwater": L.milkywater_material(),
        "latex": L.latex_material(),
        "sand": L.sand_material("sand", wet=0.9),
        "bark": L.bark_material("bark"),
        "flesh": L.flesh_material(),
    }


def ground_litter(M, rng, n, span, z=0.0, avoid=None):
    for k in range(n):
        x, y = rng.uniform(-span, span), rng.uniform(-span * 0.3, span * 1.6)
        if avoid is not None and np.hypot(x - avoid[0], y - avoid[1]) < avoid[2]:
            continue
        m = M["dead"] if rng.random() < 0.6 else M["brown"]
        leaf_obj("lit%d" % k, m, (x, y, z + 0.0008), rng.uniform(0, 6.28), rng.uniform(-0.06, 0.06),
                 rng.uniform(-0.1, 0.1), L_=rng.uniform(0.06, 0.09), W_=rng.uniform(0.04, 0.06), fold=0.05,
                 curl=-0.02, seed=50 + k)


def backdrop(M, rng):
    """Under-tree beach context: trunk + roots behind, distant sand and a sea horizon slit."""
    L.sand_ground("farsand", L.sand_material("farsand", wet=0.6, scale=0.2), size=14.0, res=120, amp=0.02,
                  center=(0, 7.5, -0.005))
    L.mesh_obj("sea", [(-80, 14, -0.03), (80, 14, -0.03), (80, 300, -0.03), (-80, 300, -0.03)], [(0, 1, 2, 3)],
               L.sea_material())
    tp = [np.array([0.12, 0.75, 0.0]) + np.array([0.15 * s * s, 0.04 * s, s * 2.2]) for s in np.linspace(0, 1, 16)]
    L.tube("bgtrunk", tp, np.linspace(0.14, 0.1, 16), M["bark"], nseg=24)
    for k in range(4):
        a = k * 1.4 + 0.5
        L.tube("bgroot%d" % k, [np.array([0.12 + math.cos(a) * 0.08, 0.75 + math.sin(a) * 0.08, 0.1]),
                                 np.array([0.12 + math.cos(a) * 0.3, 0.75 + math.sin(a) * 0.3, -0.02])],
               [0.05, 0.02], M["bark"], nseg=10)
    for k in range(10):
        loc = (rng.uniform(-0.5, 0.6), rng.uniform(0.35, 1.3), rng.uniform(0.04, 0.3))
        leaf_obj("bgl%d" % k, M["leaf"][k % 4], loc, rng.uniform(0, 6.28), rng.uniform(-0.5, 0.2),
                 rng.uniform(-0.4, 0.4), L_=0.1, W_=0.07, seed=200 + k)
    for k in range(14):
        L.fruit("bgf%d" % k, (rng.uniform(-0.6, 0.7), rng.uniform(0.3, 1.6), 0.015), 0.018,
                M["fruit"] if k % 2 else M["fruit2"], rot=k * 0.7)


RIV_N, RIV_S = 40, 14


def rivulet_verts(pts, radii, C):
    """Flattened ribbon-tube hugging the fruit: wide across, thin along the surface normal."""
    out = []
    n_ = len(pts)
    for k in range(n_):
        p = pts[k]
        nrm = (p - C) / np.linalg.norm(p - C)
        t = pts[min(k + 1, n_ - 1)] - pts[max(k - 1, 0)]
        t = t - nrm * (t @ nrm)
        t /= np.linalg.norm(t) + 1e-12
        b = np.cross(nrm, t)
        w, h = radii[k] * 1.6, radii[k] * 0.55
        for i in range(RIV_S):
            th = 2 * math.pi * i / RIV_S
            out.append(p + b * w * math.cos(th) + nrm * h * (math.sin(th) * 0.9 + 0.2))
    out.append(pts[0])
    out.append(pts[-1])
    return np.array(out)


def rivulet_obj(name, mat):
    faces = []
    for k in range(RIV_N - 1):
        for i in range(RIV_S):
            a = k * RIV_S + i
            b = k * RIV_S + (i + 1) % RIV_S
            faces.append((a, b, b + RIV_S, a + RIV_S))
    c0 = RIV_N * RIV_S
    for i in range(RIV_S):
        faces.append((c0, (i + 1) % RIV_S, i))
        last = (RIV_N - 1) * RIV_S
        faces.append((c0 + 1, last + i, last + (i + 1) % RIV_S))
    v = np.zeros((RIV_N * RIV_S + 2, 3)) + [0, 0, -9]
    return L.mesh_obj(name, v, faces, mat)


def surface_path(center, r, phi, th0, th1, n, lift=1.03):
    """Points on the fruit surface along a meridian (phi) from polar angle th0 to th1."""
    out = []
    for th in np.linspace(th0, th1, n):
        wob = 0.05 * math.sin(th * 7 + phi * 3)
        p = np.array([math.sin(th) * math.cos(phi + wob), math.sin(th) * math.sin(phi + wob), math.cos(th) * 0.9])
        out.append(np.asarray(center) + p * r * lift)
    return np.array(out)


# ---------------------------------------------------------------- shots
def build_hook(shot, ending=False):
    M = materials_common()
    L.setup_world(zenith=(0.22, 0.26, 0.27), horizon=(0.45, 0.5, 0.53), strength=0.8)
    rng = np.random.default_rng(11)
    R = 0.018
    backdrop(M, rng)
    C = np.array([0.0, 0.0, R * 0.86])
    sand, _ = L.sand_ground("sand", M["sand"], size=1.2, res=220, amp=0.0012)
    L.fruit("fruit", C, R, M["fruit"], rot=0.6)
    L.fruit("fruitB", (-0.075, 0.16, R * 0.8), R * 0.95, M["fruit2"], rot=2.0)
    L.fruit("fruitC", (0.10, 0.26, R * 0.8), R * 1.05, M["fruit"], rot=4.0)
    ground_litter(M, rng, 26, 0.25, avoid=(0, 0, 0.035))
    # leaves overhead (out of focus, frame top) + a near leaf whose tip drips onto the fruit
    tips = []
    for k in range(9):
        loc = (rng.uniform(-0.14, 0.14), rng.uniform(-0.02, 0.18), rng.uniform(0.11, 0.16))
        o, tip = leaf_obj("ov%d" % k, M["leaf"][k % 4], loc, rng.uniform(0, 6.28), rng.uniform(-0.5, -0.2),
                          rng.uniform(-0.3, 0.3), L_=0.095, W_=0.065, seed=k)
    o, drip_tip = leaf_obj("drip", M["leaf"][1], (-0.03, 0.035, 0.125), -2.6, -0.55, 0.05, L_=0.1, W_=0.068,
                           seed=21)
    # milky sap trails (3), heads, puddle
    trails = []
    for k, (phi, t0) in enumerate([(-1.75, -1.4), (-1.25, 0.35), (-2.25, 1.9)]):
        trails.append({"phi": phi, "t0": t0, "dur": 2.6})
    tr_objs = []
    for k in range(len(trails)):
        tr_objs.append((rivulet_obj("trail%d" % k, M["latex"]),
                        Dropper("head%d" % k, M["latex"], 0.0019)))
    puddle = L.drop("puddle", (0.004, -0.019, 0.0003), 0.008, M["latex"], squash=0.08)
    pudv = np.array(puddle.data.vertices[i].co[:] for i in range(0)) if False else None
    falls = [Dropper("fall%d" % k, M["water"], 0.0024) for k in range(3)]
    splash = [Dropper("spl%d" % k, M["water"], 0.0007) for k in range(10)]
    beads = []
    for k in range(0):
        th, ph = rng.uniform(0.15, 1.7), rng.uniform(-3.2, 0.3)
        p = C + np.array([math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th) * 0.9]) * R
        n = (p - C) / np.linalg.norm(p - C)
        rb = rng.uniform(0.0003, 0.0008)
        beads.append(L.drop("bead%d" % k, p + n * rb * 0.35, rb, M["water"], squash=0.55, axis=n))
    rain = Rain(70, (-0.16, -0.12, 0.0), (0.16, 0.35, 0.35), length=(0.04, 0.09), seed=1)
    cam = L.make_camera(lens=70, fstop=6.3)
    L.area_light("key", (0.45, -0.3, 0.35), C, 6.0, 0.9, color=(0.9, 0.95, 1.0))
    L.area_light("rim", (-0.25, 0.5, 0.18), C, 9.0, 0.4, color=(0.9, 0.95, 1.0))
    hang = Dropper("hang", M["water"], 0.0026)
    falltime = 0.22

    def update(t, fi):
        k_ = ease(t / max(shot["dur"], 0.01))
        if ending:
            eye = lerp((0.05, -0.5, 0.075), (0.035, -0.38, 0.06), k_)
        else:
            eye = lerp((0.035, -0.38, 0.06), (0.03, -0.33, 0.055), k_)
        L.look_at(cam, eye, C + np.array([0, 0, 0.016]), focus=np.linalg.norm(np.asarray(eye) - C) - 0.012)
        rain.update(fi)
        hcyc = (t + 0.5) % 1.3
        hang.at(drip_tip + np.array([0, 0, -0.002 - 0.0015 * hcyc]), scale=0.6 + 0.4 * hcyc / 1.3,
                stretch=1.0 + 0.3 * hcyc)
        # trails
        for (tube_o, head), tr in zip(tr_objs, trails):
            a = (t - tr["t0"]) / tr["dur"]
            if a <= 0:
                L.set_verts(tube_o, np.zeros((len(tube_o.data.vertices), 3)) + [0, 0, -9] + np.arange(len(tube_o.data.vertices))[:, None] * 1e-5)
                head.hide()
                continue
            prog = min(1.0, a) ** 0.85
            th1 = 0.18 + prog * 1.72
            pts = surface_path(C, R, tr["phi"], 0.18, th1, 40, lift=1.012)
            radii = 0.0004 + 0.00035 * np.linspace(0.3, 1.0, 40)
            L.set_verts(tube_o, rivulet_verts(pts, radii, C))
            if a < 1.0:
                head.at(pts[-1], squash=0.75, stretch=1.2, scale=0.75)
            else:
                head.hide()
        # puddle grows
        g = 0.35 + 0.65 * ease((t + 1.4) / 6.0)
        puddle.scale = (g * 1.3, g, 1.0)
        # falling drops hitting the fruit top at trail starts; splash
        for k, (dd, tr) in enumerate(zip(falls, trails)):
            hit = tr["t0"]
            s = (t - (hit - falltime)) / falltime
            top = C + np.array([0.001, -0.001, R * 0.86])
            start = np.array([top[0], top[1], 0.12])
            if 0 <= s <= 1:
                dd.at(lerp(start, top + [0, 0, 0.002], s ** 2), stretch=1.6, squash=0.85)
            else:
                dd.hide()
        for j, sp in enumerate(splash):
            hits = [tr["t0"] for tr in trails if 0 <= t - tr["t0"] < 0.2]
            if hits:
                dt = t - hits[0]
                ang = j / len(splash) * 6.283 + 0.3
                vel = np.array([math.cos(ang) * 0.09, math.sin(ang) * 0.09, 0.35])
                p = C + np.array([0.001, -0.001, R * 0.9]) + vel * dt + np.array([0, 0, -4.9 * dt * dt])
                sp.at(p, scale=max(0.2, 1 - dt * 4))
            else:
                sp.hide()
    return update


def build_canopy(shot):
    M = materials_common()
    L.setup_world(zenith=(0.55, 0.6, 0.66), horizon=(0.75, 0.78, 0.8), strength=1.3)
    rng = np.random.default_rng(5)
    bark = M["bark"]
    # branches: a few tubes radiating overhead
    tips = []
    for b in range(7):
        a0 = np.array([rng.uniform(-0.35, 0.35), rng.uniform(-0.05, 0.35), rng.uniform(0.5, 0.62)])
        d = np.array([rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0.0, 0.25)])
        d /= np.linalg.norm(d)
        pts = [a0 + d * s * 0.6 + np.array([0, 0, -0.06 * s * s]) for s in np.linspace(0, 1, 12)]
        L.tube("br%d" % b, pts, np.linspace(0.012, 0.004, 12), bark, nseg=10)
        for k in range(13):
            s = rng.uniform(0.15, 1.0)
            p = a0 + d * s * 0.6 + np.array([0, 0, -0.06 * s * s])
            loc = p + rng.normal(0, 0.03, 3)
            o, tip = leaf_obj("cl%d_%d" % (b, k), M["leaf"][(b + k) % 4], loc, rng.uniform(0, 6.28),
                              rng.uniform(-0.7, 0.1), rng.uniform(-0.4, 0.4), L_=rng.uniform(0.08, 0.11),
                              W_=rng.uniform(0.055, 0.075), seed=b * 10 + k, petiole=p, pet_mat=M["pet"])
            tips.append(tip)
    tips = np.array(tips)
    # drops hanging at tips: grow, fall; some milky
    hang = []
    for k in range(18):
        i = rng.integers(len(tips))
        mat = M["latex"] if k % 3 == 0 else M["water"]
        hang.append((tips[i], rng.uniform(0, 3.0), Dropper("hd%d" % k, mat, 0.004)))
    rain = Rain(90, (-0.6, -0.4, -0.1), (0.6, 0.6, 0.5), length=(0.12, 0.25), radius=0.0012, seed=2)
    cam = L.make_camera(lens=35, fstop=4.0)
    L.sun_light("sky", (0.2, 0.3, -1), 0.6, color=(0.9, 0.95, 1.0), angle=0.4)

    def update(t, fi):
        k_ = ease(t / shot["dur"])
        eye = lerp((0.02, -0.25, 0.02), (0.0, -0.18, 0.06), k_)
        L.look_at(cam, eye, (0.02, 0.15, 0.55), roll=0.05 + 0.04 * k_, focus=0.42)
        rain.update(fi)
        for tip, ph, d in hang:
            cyc = (t + ph) % 1.6
            if cyc < 1.2:
                g = 0.35 + 0.65 * (cyc / 1.2)
                d.at(tip + np.array([0, 0, -0.004 * g]), scale=g, stretch=1.0 + 0.4 * g)
            else:
                s = (cyc - 1.2) / 0.4
                d.at(tip + np.array([0, 0, -0.004 - 2.5 * s * s]), stretch=1.8)
    return update


def build_leafdrip(shot):
    """Macro of glossy leaves in the rain: raindrops run down the blade, pick up sap and drip milky from the tip."""
    M = materials_common()
    L.setup_world(zenith=(0.2, 0.24, 0.25), horizon=(0.55, 0.6, 0.62), strength=0.9)
    rng = np.random.default_rng(31)
    backdrop(M, rng)
    L.sand_ground("sand", M["sand"], size=1.4, res=160, amp=0.0012)
    for k in range(10):
        L.fruit("lf%d" % k, (rng.uniform(-0.3, 0.3), rng.uniform(0.0, 0.5), 0.016), 0.018,
                M["fruit"] if k % 2 else M["fruit2"], rot=k * 1.3)
    ground_litter(M, rng, 30, 0.35)
    # hero leaf, tip pointing toward camera-left and down; two companions
    hero, tip = leaf_obj("hero", M["leaf"][1], (0.03, 0.06, 0.2), -2.3, -0.42, 0.12, L_=0.115, W_=0.075, fold=0.3,
                         curl=0.22, seed=41)
    leaf_obj("c1", M["leaf"][0], (0.07, 0.09, 0.215), -1.6, -0.3, -0.2, L_=0.1, W_=0.07, seed=42)
    leaf_obj("c2", M["leaf"][3], (-0.04, 0.12, 0.23), -3.0, -0.25, 0.3, L_=0.105, W_=0.07, seed=43)
    pts = [np.array([0.06, 0.13, 0.24]) + np.array([-0.2 * s_, 0.05 * s_, 0.02 * math.sin(s_ * 3)])
           for s_ in np.linspace(0, 1, 10)]
    L.tube("twg", pts, np.linspace(0.004, 0.003, 10), M["twig"], nseg=10)
    # runner drops sliding along the hero midrib toward the tip, picking up white
    hv = np.array([v.co[:] for v in hero.data.vertices]).reshape(36, 15, 3)
    mid_line = hv[:, 7, :] + np.array([0, 0, 0.0012])
    runners = [(t0, Dropper("run%d" % k, M["water"] if k % 2 else M["mwater"], 0.0022)) for k, t0 in
               enumerate([-0.6, 0.9, 2.4, 3.9, 5.4])]
    tipdrop = Dropper("tipd", M["mwater"], 0.003)
    falls = Dropper("tipfall", M["mwater"], 0.003)
    for b in range(40):
        u, vv = rng.integers(6, 34), rng.integers(2, 13)
        p = hv[u, vv] + np.array([0, 0, 0.0008])
        L.drop("ld%d" % b, p, rng.uniform(0.0006, 0.0016), M["glint"], squash=0.5)
    rain = Rain(70, (-0.2, -0.15, 0.0), (0.25, 0.4, 0.4), length=(0.05, 0.1), seed=7)
    cam = L.make_camera(lens=80, fstop=5.0)
    L.area_light("key", (0.35, -0.3, 0.45), tip, 10.0, 0.9, color=(0.9, 0.95, 1.0))
    L.area_light("rim", (-0.2, 0.4, 0.35), tip, 14.0, 0.5, color=(0.9, 0.95, 1.0))

    def update(t, fi):
        k_ = ease(t / shot["dur"])
        foc = tip + np.array([0.0, 0.0, 0.01])
        eye = foc + lerp((0.09, -0.27, 0.0), (0.07, -0.22, -0.005), k_)
        L.look_at(cam, eye, foc + np.array([-0.012, 0.0, 0.012]), focus=np.linalg.norm(eye - foc))
        rain.update(fi)
        for t0, d in runners:
            a = (t - t0) / 1.5
            if 0 <= a <= 1:
                idx = min(35, int(8 + a * 27))
                d.at(mid_line[idx], squash=1.0, stretch=0.6, scale=0.7)
            else:
                d.hide()
        cyc = (t + 0.4) % 1.5
        if cyc < 1.15:
            g = 0.4 + 0.6 * cyc / 1.15
            tipdrop.at(tip + np.array([0, 0, -0.0025 * g]), scale=g, stretch=1.0 + 0.35 * g)
            falls.hide()
        else:
            s_ = (cyc - 1.15) / 0.35
            tipdrop.at(tip + np.array([0, 0, -0.001]), scale=0.35)
            falls.at(tip + np.array([0, 0, -0.003 - 1.2 * s_ * s_]), stretch=1.5)
    return update


def build_branch(shot):
    M = materials_common()
    L.setup_world(strength=1.0)
    rng = np.random.default_rng(8)
    # background: blurred sand + sea far below/behind
    sand, _ = L.sand_ground("sand", M["sand"], size=4.0, res=120, amp=0.01, center=(0, 0.8, -0.45))
    sea = L.mesh_obj("sea", [(-20, 3, -0.47), (20, 3, -0.47), (20, 40, -0.47), (-20, 40, -0.47)],
                     [(0, 1, 2, 3)], L.sea_material())
    pts = [np.array([-0.14, -0.02, 0.02]) + np.array([s * 0.3, s * 0.05, -0.02 * s + 0.03 * math.sin(s * 3)])
           for s in np.linspace(0, 1, 16)]
    L.tube("twig", pts, np.linspace(0.0055, 0.0032, 16), M["bark"], nseg=12)
    nodes = [pts[5], pts[9], pts[13]]
    k = 0
    for ni, nd in enumerate(nodes):
        for j in range(4):
            yaw = j * 1.6 + ni * 0.7
            loc = nd + np.array([math.cos(yaw) * 0.03, math.sin(yaw) * 0.03, 0.012 + 0.01 * j])
            leaf_obj("bl%d" % k, M["leaf"][k % 4], loc, yaw - 1.57, rng.uniform(-0.35, 0.15), rng.uniform(-0.3, 0.3),
                     L_=rng.uniform(0.085, 0.11), W_=rng.uniform(0.06, 0.075), seed=30 + k, petiole=nd,
                     pet_mat=M["pet"])
            k += 1
    f1 = pts[7] + np.array([0.0, -0.012, -0.024])
    L.fruit("fr1", f1, 0.017, M["fruit"], rot=1.0)
    L.tube("stk1", [pts[7], (pts[7] + f1) / 2 + [0, 0, 0.003], f1 + [0, 0, 0.015]], 0.0012, M["pet"], nseg=8)
    f2 = pts[11] + np.array([0.01, 0.01, -0.028])
    L.fruit("fr2", f2, 0.015, M["fruit2"], rot=2.5)
    L.tube("stk2", [pts[11], (pts[11] + f2) / 2 + [0, 0, 0.003], f2 + [0, 0, 0.013]], 0.0011, M["pet"], nseg=8)
    for b in range(30):
        o = bpy.data.objects["bl%d" % (b % k)]
        vs = o.data.vertices
        vi = rng.integers(len(vs))
        L.drop("wd%d" % b, np.array(vs[vi].co[:]) + [0, 0, 0.0012], rng.uniform(0.0008, 0.0018), M["water"],
               squash=0.55)
    rain = Rain(60, (-0.3, -0.2, -0.2), (0.3, 0.4, 0.3), length=(0.06, 0.14), radius=0.0005, seed=3)
    cam = L.make_camera(lens=85, fstop=3.5)
    L.area_light("key", (0.3, -0.4, 0.6), f1, 30.0, 1.0)
    L.area_light("rim", (-0.3, 0.5, 0.2), f1, 18.0, 0.8)
    center = (pts[8] + f1) / 2

    def update(t, fi):
        a = -1.85 + 0.35 * ease(t / shot["dur"])
        eye = center + np.array([math.cos(a) * 0.42, math.sin(a) * 0.42, 0.05])
        L.look_at(cam, eye, center, focus=np.linalg.norm(eye - f1))
        rain.update(fi)
    return update


def build_bite(shot):
    M = materials_common()
    L.setup_world(strength=0.9)
    rng = np.random.default_rng(13)
    R = 0.019
    C = np.array([0.0, 0.0, R * 0.86])
    L.sand_ground("sand", M["sand"], size=1.0, res=200, amp=0.0012)
    fo, mask = L.fruit("fruit", C, R, None, rot=0.0, bite=((-0.7, -0.6, 0.4), 0.38))
    me = fo.data
    me.materials.append(M["fruit"])
    me.materials.append(M["flesh"])
    vi = np.zeros(len(me.polygons) * 4, np.int64)
    for p in me.polygons:
        p.material_index = 1 if sum(mask[v] for v in p.vertices) >= 3 else 0
    ground_litter(M, rng, 18, 0.22, avoid=(0, 0, 0.035))
    # sap beads on the cut surface
    cut_pts = [np.array(me.vertices[i].co[:]) for i in range(len(me.vertices)) if mask[i]]
    cut_pts = np.array(cut_pts)
    hh = cut_pts @ (np.array([-0.7, -0.6, 0.4]) / np.linalg.norm([-0.7, -0.6, 0.4]))
    rimsel = cut_pts[np.argsort(hh)[:max(30, len(hh) // 4)]]
    rim = rimsel[rng.choice(len(rimsel), 18, replace=False)]
    beads = []
    for k, p in enumerate(rim):
        n = p - (C + np.array([-0.7, -0.6, 0.4]) / np.linalg.norm([-0.7, -0.6, 0.4]) * R * 1.03)
        n = -n / np.linalg.norm(n)
        beads.append((p, n, rng.uniform(0.0004, 0.0011), rng.uniform(0.0, 2.5), Dropper("sb%d" % k, M["latex"], 1.0)))
    rain = Rain(50, (-0.16, -0.12, 0.0), (0.16, 0.35, 0.3), length=(0.04, 0.09), seed=4)
    cam = L.make_camera(lens=90, fstop=5.6)
    L.area_light("key", (-0.15, -0.45, 0.4), C, 12.0, 0.8, color=(0.95, 0.97, 1.0))
    L.area_light("rim", (0.3, 0.35, 0.25), C, 12.0, 0.6)
    bd = np.array([-0.7, -0.6, 0.4]) / np.linalg.norm([-0.7, -0.6, 0.4])

    def update(t, fi):
        k_ = ease(t / shot["dur"])
        side = np.array([0.55, -0.83, 0.0])
        dirc = (bd * 0.55 + side * 0.8)
        dirc = dirc / np.linalg.norm(dirc)
        eye = C + dirc * lerp(0.36, 0.29, k_) + np.array([0, 0, 0.05])
        L.look_at(cam, eye, C + bd * R * 0.3 + np.array([0, 0, 0.002]), focus=np.linalg.norm(eye - (C + bd * R * 0.5)))
        rain.update(fi)
        for p, n, rmax, t0, d in beads:
            g = ease((t - t0) / 2.2)
            if g <= 0.02:
                d.hide()
                continue
            d.r = rmax * g
            d.at(p + n * d.r * 0.4, squash=0.85)
    return update


def build_snap(shot):
    """Freshly cut twig, end-on: white latex wells up from the ring just under the bark and drips."""
    M = materials_common()
    L.setup_world(zenith=(0.2, 0.24, 0.25), horizon=(0.55, 0.6, 0.62), strength=0.9)
    rng = np.random.default_rng(17)
    backdrop(M, rng)
    L.sand_ground("sand", M["sand"], size=1.4, res=140, amp=0.0012)
    ground_litter(M, rng, 20, 0.35)
    R = 0.007
    end = np.array([0.0, 0.0, 0.16])
    pts = [end + np.array([0.0, 0.18 * s_, 0.03 * s_ * s_]) for s_ in np.linspace(0, 1, 14)]
    L.tube("twig", pts, R, M["twig"], nseg=40, cap=False)
    # cut face disc (sapwood) facing -Y
    disc_v, disc_f = [np.array([0, -0.0003, 0])], []
    for i in range(40):
        th = 2 * math.pi * i / 40
        disc_v.append(np.array([R * 0.99 * math.cos(th), -0.0003, R * 0.99 * math.sin(th)]))
    for i in range(40):
        disc_f.append((0, 1 + (i + 1) % 40, 1 + i))
    d = L.mesh_obj("cut", disc_v, disc_f, L.sapwood_material())
    d.location = end
    for k, (yaw, pitch, sd) in enumerate([(0.6, -0.3, 1), (2.8, -0.2, 2), (1.7, 0.1, 3)]):
        nd = pts[5 + k * 3]
        leaf_obj("sl%d" % k, M["leaf"][k], nd + np.array([0.02 * math.cos(yaw), 0.0, 0.02]), yaw, pitch, 0.2,
                 L_=0.1, W_=0.068, seed=70 + k, petiole=nd, pet_mat=M["pet"])
    # latex beads around the ring (just inside the bark) growing, merging into a drip from the bottom
    beads = []
    for k in range(16):
        th = 2 * math.pi * k / 16 + rng.uniform(-0.1, 0.1)
        p = end + np.array([R * 0.86 * math.cos(th), -0.0004, R * 0.86 * math.sin(th)])
        beads.append((p, rng.uniform(0.0006, 0.0011), rng.uniform(0.0, 1.6), Dropper("lb%d" % k, M["latex"], 1.0)))
    big = Dropper("lbig", M["mwater"], 1.0)
    rain = Rain(40, (-0.16, -0.25, 0.0), (0.16, 0.3, 0.35), length=(0.04, 0.09), seed=5)
    cam = L.make_camera(lens=100, fstop=5.6)
    L.area_light("key", (0.25, -0.35, 0.35), end, 10.0, 0.8, color=(0.9, 0.95, 1.0))
    L.area_light("rim", (-0.25, 0.25, 0.3), end, 12.0, 0.5)

    def update(t, fi):
        k_ = ease(t / shot["dur"])
        eye = end + lerp((0.06, -0.2, 0.035), (0.045, -0.165, 0.025), k_)
        L.look_at(cam, eye, end + np.array([0, 0, -0.004]), focus=np.linalg.norm(eye - end))
        rain.update(fi)
        for p, r, t0, dd in beads:
            g = ease((t - t0) / 1.8)
            if g <= 0.02:
                dd.hide()
                continue
            dd.r = r * g
            dd.at(p + np.array([0, -dd.r * 0.5, 0]), squash=1.0)
        gb = ease((t - 1.2) / 2.8)
        if gb > 0.02:
            big.r = 0.0019 * gb
            big.at(end + np.array([0, -0.0012, -R * 0.95 - big.r * 0.8]), stretch=1.0 + 0.5 * gb)
        else:
            big.hide()
    return update


def build_trunk(shot):
    M = materials_common()
    L.setup_world(strength=1.0)
    rng = np.random.default_rng(23)
    sandm = L.sand_material("sandT", wet=0.7, scale=0.15)
    L.sand_ground("sand", sandm, size=30.0, res=160, amp=0.03, center=(0, 5, 0))
    L.mesh_obj("sea", [(-60, 9, -0.02), (60, 9, -0.02), (60, 200, -0.02), (-60, 200, -0.02)], [(0, 1, 2, 3)],
               L.sea_material())
    bark = L.paleBark_material("barkR", paint_band=(0.85, 1.12))
    pb2 = L.paleBark_material("barkP")
    # multi-stemmed, leaning trunk: main stem (with the red band) + two secondary stems
    tp = [np.array([0.0, 0.0, 0.0]) + np.array([0.25 * s * s + 0.02 * math.sin(s * 7), 0.06 * s, s * 2.6])
          for s in np.linspace(0, 1, 32)]
    rad = [0.17 - 0.06 * s + 0.01 * math.sin(s * 11) for s in np.linspace(0, 1, 32)]
    L.tube("trunk", tp, rad, bark, nseg=48)
    for k, (dx, dy, lean) in enumerate([(-0.22, 0.25, -0.5), (0.3, 0.35, 0.6)]):
        sp = [np.array([dx * 0.4, dy * 0.4, 0.0]) + np.array([lean * s * s + dx * s, dy * s * 0.5, s * 2.4])
              for s in np.linspace(0, 1, 24)]
        L.tube("stem%d" % k, sp, np.linspace(0.12, 0.06, 24), pb2, nseg=36)
    # canopy leaves at the top of frame
    tops = [tp[-1], np.array([-0.22 * 0.4 - 0.5 - 0.22, 0.25 * 0.4 + 0.125, 2.4]),
            np.array([0.3 * 0.4 + 0.6 + 0.3, 0.35 * 0.4 + 0.175, 2.4])]
    kk = 0
    for ti, top in enumerate(tops):
        for br in range(6):
            d = np.array([rng.uniform(-1, 1), rng.uniform(-0.6, 0.6), rng.uniform(0.1, 0.6)])
            d /= np.linalg.norm(d)
            bp_ = [top + d * s_ * 0.7 + np.array([0, 0, -0.1 * s_ * s_]) for s_ in np.linspace(0, 1, 8)]
            L.tube("cb%d_%d" % (ti, br), bp_, np.linspace(0.04, 0.012, 8), pb2, nseg=10)
            for k in range(14):
                s_ = rng.uniform(0.3, 1.0)
                p = top + d * s_ * 0.7 + np.array([0, 0, -0.1 * s_ * s_]) + rng.normal(0, 0.06, 3)
                leaf_obj("tc%d" % kk, M["leaf"][kk % 4], p, rng.uniform(0, 6.28), rng.uniform(-0.7, 0.1),
                         rng.uniform(-0.4, 0.4), L_=0.1, W_=0.07, seed=80 + kk)
                kk += 1
    for k in range(10):
        L.fruit("gf%d" % k, (rng.uniform(-0.9, 0.9), rng.uniform(-0.6, 0.6), 0.015), 0.018,
                M["fruit"] if k % 2 else M["fruit2"], rot=k)
    ground_litter(M, rng, 30, 0.9, avoid=(0, 0, 0.25))
    rain = Rain(160, (-1.4, -1.2, 0.0), (1.4, 2.0, 3.2), length=(0.25, 0.5), radius=0.0018, seed=6)
    cam = L.make_camera(lens=35, fstop=4.0)
    L.sun_light("sky", (0.3, 0.2, -1), 0.8, color=(0.9, 0.95, 1.0), angle=0.5)

    def update(t, fi):
        k_ = ease(t / shot["dur"])
        eye = lerp((0.7, -3.0, 0.9), (0.5, -2.4, 0.95), k_)
        L.look_at(cam, eye, (0.08, 0.0, 1.55), focus=np.linalg.norm(np.asarray(eye) - [0.04, 0, 1.0]) - 0.15)
        rain.update(fi)
    return update


def build_wood(shot):
    """Sun-dried planks: low macro across the sawn grain in raking evening sun."""
    M = materials_common()
    L.setup_world(zenith=(0.25, 0.45, 0.8), horizon=(0.8, 0.78, 0.7), strength=0.7)
    rng = np.random.default_rng(29)
    sandm = L.sand_material("sandD", wet=0.0, scale=1.0)
    L.sand_ground("sand", sandm, size=6.0, res=200, amp=0.004, center=(0, 1.5, 0))
    wood = L.wood_material()
    for b, x in enumerate((-0.4, 0.4)):
        L.mesh_obj("bearer%d" % b, *box((x, 0.3, 0.04), (0.07, 1.2, 0.08)), M["bark"])
    for k in range(7):
        y = -0.2 + k * 0.125
        v, f = box((rng.uniform(-0.03, 0.03), y, 0.0975 + rng.uniform(0, 0.003)), (1.3, 0.118, 0.035))
        o = L.mesh_obj("plank%d" % k, v, f, wood, smooth=False)
        o.rotation_euler[2] = rng.uniform(-0.015, 0.015)
        bev = o.modifiers.new("bev", "BEVEL")
        bev.width = 0.003
        bev.segments = 2
    for k in range(6):
        leaf_obj("wl%d" % k, M["dead"], (rng.uniform(-0.8, 0.8), rng.uniform(-0.6, 0.9), 0.002), rng.uniform(0, 6.28),
                 0.0, 0.0, L_=0.09, W_=0.06, fold=0.05, curl=-0.02, seed=90 + k)
    cam = L.make_camera(lens=60, fstop=5.6)
    L.sun_light("sun", (-0.9, 0.25, -0.35), 5.0, color=(1.0, 0.86, 0.66), angle=0.01)

    def update(t, fi):
        k_ = ease(t / shot["dur"])
        eye = lerp((0.42, -0.62, 0.34), (0.26, -0.52, 0.3), k_)
        tgt = lerp((0.05, 0.0, 0.11), (-0.05, 0.05, 0.11), k_)
        L.look_at(cam, eye, tgt, focus=np.linalg.norm(np.asarray(eye) - tgt))
    return update


def box(center, size):
    cx, cy, cz = center
    sx, sy, sz = (s / 2 for s in size)
    v = [(cx + x * sx, cy + y * sy, cz + z * sz) for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return v, f


BUILD = {"leafdrip": build_leafdrip, "hook": build_hook, "canopy": build_canopy, "branch": build_branch, "bite": build_bite,
         "snap": build_snap, "trunk": build_trunk, "wood": build_wood,
         "ending": lambda s: build_hook(s, ending=True)}

# ---------------------------------------------------------------- main
starts, acc = [], 0
for s in cfg["shots"]:
    starts.append(acc)
    acc += int(round(s["dur"] * FPS))
json.dump({"fps": FPS, "shots": [{"name": s["name"], "start": st, "n": int(round(s["dur"] * FPS))}
                                 for s, st in zip(cfg["shots"], starts)]},
          open(os.path.join(outdir, "overlay.json"), "w"), indent=1)
L.setup_render(SAMPLES, SCALE)
for s, st in zip(cfg["shots"], starts):
    if (ONLY and s["name"] not in ONLY) or s["kind"] not in BUILD:
        continue
    n = int(round(s["dur"] * FPS))
    todo = [st + i for i in range(0, n, STEP)]
    if FR:
        todo = [f for f in todo if FR[0] <= f <= FR[1]]
    if s.get("frames_local"):
        todo = [st + i for i in s["frames_local"]]
    todo = [f for f in todo if not os.path.exists(os.path.join(outdir, "f_%04d.png" % f))]
    if not todo:
        continue
    clear_scene()
    upd = BUILD[s["kind"]](s)
    for f in todo:
        t0 = time.time()
        upd((f - st) / FPS, f)
        sc = bpy.context.scene
        sc.render.filepath = os.path.join(outdir, "f_%04d.png" % f)
        bpy.ops.render.render(write_still=True)
        print("frame", f, s["name"], "%.1fs" % (time.time() - t0), flush=True)
