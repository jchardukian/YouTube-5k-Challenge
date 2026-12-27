#!/usr/bin/env python3
"""Immortal jellyfish Short renderer (Blender bpy, Cycles CPU, full 1080x1920).

  python3 scene.py SHOTS.json OUTDIR [--samples 16] [--step 1] [--frames A-B] [--only f1,f2,...]

Shot kinds:
  hook     : close on a bell mid-collapse (frame-0 payoff), tentacles curling in
  swim     : healthy medusa pulsing in open water, slow push-in
  collapse : medusa sinks to the rock and balls up into a cyst
  polyp    : cyst spreads, stolons creep, a polyp rises and opens its tentacle crown
  cells    : illustration, a cluster of cells switching type in a wave
  colony   : polyp colony on the rock budding tiny medusae that swim off
  genome   : soft-focus drifting medusa (background for the 2D genome card)
  ending   : medusa drifting; a dark fish silhouette sweeps through and it is gone
Writes OUTDIR/f_####.png (skips existing) and OUTDIR/overlay.json."""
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
from look import (Medusa, Snow, area_light, core_material, floor_height, gel_material, glow_material,  # noqa: E402
                  icosphere, link, look_at, make_camera, make_mats, mesh_obj, sc, seafloor, set_verts,
                  setup_compositor, setup_render, setup_world, grid_faces)

argv = sys.argv
args = argv[argv.index("--") + 1:] if "--" in argv else argv[1:]
shots_path, outdir = args[0], args[1]
opt = {args[i][2:]: args[i + 1] for i in range(2, len(args) - 1, 2)}
SAMPLES = int(opt.get("samples", 16))
STEP = int(opt.get("step", 1))
FR = opt.get("frames")
ONLY = set(int(x) for x in opt["only"].split(",")) if opt.get("only") else None
cfg = json.load(open(shots_path))
FPS = cfg.get("fps", 24)
os.makedirs(outdir, exist_ok=True)
rng = np.random.default_rng(5)

setup_render(SAMPLES)
setup_world()
setup_compositor(glow=0.55)
M = make_mats()
FLOOR_C = (0.0, 0.4, -0.05)
floor, FD = seafloor(M["rock"], center=FLOOR_C)
GZ = floor_height(FD, 0, 0, FLOOR_C)
cam = make_camera(lens=70, fstop=0.6)
key = area_light("key", (0.6, 1.5, 3.5), (0, 0, GZ), 30, 2.5, (0.7, 0.85, 1.0))

med = Medusa("med", mats=M)
snow = Snow(n=650, size=(0.003, 0.009), box=((-2.5, 2.5), (-1.5, 6), (-1.5, 3.5)), material=M["snow"])


def ease(u):
    u = min(1.0, max(0.0, u))
    return 0.5 - 0.5 * math.cos(math.pi * u)


def lerp(a, b, u):
    return tuple(x + (y - x) * u for x, y in zip(a, b))


# ---------------------------------------------------------------- polyps / stolons
def tube_curve(name, npts, radius, material, res=3):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = res
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(npts - 1)
    o = link(bpy.data.objects.new(name, cu))
    cu.materials.append(material)
    return o


def set_curve(o, pts, radii=None):
    sp = o.data.splines[0]
    sp.points.foreach_set("co", np.hstack([pts, np.ones((len(pts), 1))]).astype(np.float32).ravel())
    if radii is not None:
        sp.points.foreach_set("radius", np.asarray(radii, np.float32))


class Polyp:
    """Hydroid polyp: stalk tube, translucent hydranth body, crown of tentacles."""
    NT = 12

    def __init__(self, name, scale=1.0):
        self.s = scale
        self.stalk = tube_curve(name + "_stalk", 16, 0.012 * scale, M["stolon"])
        self.hu, self.hv = 32, 16
        self.body = mesh_obj(name + "_body", np.zeros((self.hu * self.hv, 3)), grid_faces(self.hu, self.hv), M["polyp"])
        cu = bpy.data.curves.new(name + "_crown", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.0035 * scale
        cu.bevel_resolution = 2
        for _ in range(self.NT):
            sp = cu.splines.new("POLY")
            sp.points.add(9)
        self.crown = link(bpy.data.objects.new(name + "_crown", cu))
        cu.materials.append(M["tent"])
        self.ph = rng.uniform(0, 6.3, self.NT)
        self.objs = [self.stalk, self.body, self.crown]

    def hide(self, on):
        for o in self.objs:
            o.hide_render = on

    def update(self, base, g, t, lean=(0.0, 0.0), height=0.55):
        """g: 0..1 growth. base: xyz on the floor."""
        s = self.s
        if g <= 0.001:
            self.hide(True)
            return
        self.hide(False)
        gs = ease(min(1.0, g * 1.4))
        hcur = height * s * gs
        tt = np.linspace(0, 1, 16)
        sway = 0.03 * s * math.sin(t * 0.9 + self.ph[0])
        pts = np.column_stack([base[0] + (lean[0] * s + sway) * tt ** 2,
                               base[1] + lean[1] * s * tt ** 2,
                               base[2] + hcur * tt])
        set_curve(self.stalk, pts, np.linspace(1.2, 0.8, 16))
        top = pts[-1]
        # hydranth: vase shape
        bg = ease(min(1.0, max(0.0, (g - 0.25) / 0.45)))
        u = np.linspace(0, 2 * math.pi, self.hu, endpoint=False)
        v = np.linspace(0, 1, self.hv)
        U, V = np.meshgrid(u, v)
        prof = (0.25 + 0.75 * np.sin(V * math.pi * 0.9) ** 0.7) * (0.6 + 0.4 * V)
        r = 0.06 * s * prof * (0.25 + 0.75 * bg) * (1 + 0.06 * np.sin(5 * U + t))
        z = 0.14 * s * V * (0.3 + 0.7 * bg)
        body = np.stack([r * np.cos(U) + top[0], r * np.sin(U) + top[1], z + top[2]], -1).reshape(-1, 3)
        set_verts(self.body, body)
        # crown
        cg = ease(min(1.0, max(0.0, (g - 0.5) / 0.5)))
        ring_z = top[2] + 0.12 * s * (0.3 + 0.7 * bg)
        for k, sp in enumerate(self.crown.data.splines):
            a = k / self.NT * 2 * math.pi
            d = np.array([math.cos(a), math.sin(a), 0.0])
            tk = np.linspace(0, 1, 10)
            L = 0.22 * s * cg + 1e-4
            out = d[None, :] * (L * tk * (0.8 + 0.2 * np.sin(tk * 3 + t + self.ph[k])))[:, None]
            up = np.array([0, 0, 1.0])[None, :] * (L * (0.55 * tk - 0.35 * tk ** 2 + 0.04 * np.sin(4 * tk + 1.3 * t + self.ph[k])))[:, None]
            p0 = np.array([top[0], top[1], ring_z]) + d * 0.035 * s * (0.3 + 0.7 * bg)
            p = p0[None, :] + out + up
            sp.points.foreach_set("co", np.hstack([p, np.ones((10, 1))]).astype(np.float32).ravel())
            sp.points.foreach_set("radius", np.linspace(1.0, 0.35, 10).astype(np.float32))


class Stolon:
    """A creeping tube hugging the rock from a start point along a heading."""

    def __init__(self, name, start, heading, length, scale=1.0, wiggle=0.15):
        self.n = 30
        self.o = tube_curve(name, self.n, 0.010 * scale, M["stolon"])
        a = heading
        tt = np.linspace(0, 1, self.n)
        ph = rng.uniform(0, 6.3)
        xs = start[0] + length * tt * math.cos(a) + wiggle * np.sin(tt * 5 + ph) * tt * -math.sin(a)
        ys = start[1] + length * tt * math.sin(a) + wiggle * np.sin(tt * 5 + ph) * tt * math.cos(a)
        zs = np.array([floor_height(FD, x, y, FLOOR_C) + 0.008 for x, y in zip(xs, ys)])
        self.path = np.column_stack([xs, ys, zs])

    def update(self, g):
        if g <= 0.001:
            self.o.hide_render = True
            return
        self.o.hide_render = False
        n = self.n
        k = max(2.0, g * (n - 1))
        idx = np.linspace(0, k, n)
        i0 = np.floor(idx).astype(int).clip(0, n - 1)
        i1 = (i0 + 1).clip(0, n - 1)
        f = (idx - i0)[:, None]
        pts = self.path[i0] * (1 - f) + self.path[i1] * f
        set_curve(self.o, pts, np.concatenate([np.ones(n - 3), [0.8, 0.6, 0.4]]))

    def point(self, u):
        return self.path[int(u * (self.n - 1))]


# polyp-stage props
POLYP_MAIN = Polyp("pmain", 1.0)
STOLONS = [Stolon(f"st{k}", (0.0, 0.0, GZ), a, L, 1.0) for k, (a, L) in
           enumerate([(0.3, 0.9), (2.4, 0.75), (4.0, 0.8), (-1.2, 0.6)])]
# colony props: a few polyps along the stolons
COL_POLYPS = [Polyp(f"pc{k}", 0.85) for k in range(5)]
COL_SPOTS = [(0, 0.45), (0, 0.85), (1, 0.6), (2, 0.5), (3, 0.9)]
BUDS = [Medusa(f"bud{k}", n_tent=18, scale=0.16, mats=M) for k in range(3)]
for b in BUDS:
    b.hide(True)
    b.cyst.hide_render = True

# cells illustration: a lumpy tissue ball made of voronoi cells
from look import tissue_material  # noqa: E402
TISSUE_M, TISSUE_WAVE = tissue_material()
CELL_ROOT = (0.0, 8.0, 1.0)
_tu, _tv = 160, 90
_u = np.linspace(0, 2 * math.pi, _tu, endpoint=False)
_v = np.linspace(0.02, math.pi - 0.02, _tv)
_U, _V = np.meshgrid(_u, _v)
_r = 0.6 * (1 + 0.06 * np.sin(5 * _U) * np.sin(3 * _V) + 0.04 * np.cos(9 * _U + 1) * np.sin(_V))
TISSUE = mesh_obj("tissue", np.stack([_r * np.sin(_V) * np.cos(_U), _r * np.sin(_V) * np.sin(_U), _r * np.cos(_V)], -1).reshape(-1, 3)
                  + np.array(CELL_ROOT), grid_faces(_tu, _tv), TISSUE_M)
TISSUE.hide_render = True

# fish silhouette (rim-lit dark gel)
fish_mat, _, _ = gel_material("fishm", rim=(0.35, 0.5, 0.7), rim_str=0.6, body=(0.0, 0.0, 0.0), body_str=0.0)
fm = bpy.data.materials.new("fishblack")
fm.use_nodes = True
nt = fm.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
o_ = nt.nodes.new("ShaderNodeOutputMaterial")
em_ = nt.nodes.new("ShaderNodeEmission")
em_.inputs[0].default_value = (0.004, 0.008, 0.012, 1)
em_.inputs[1].default_value = 1.0
lw_ = nt.nodes.new("ShaderNodeLayerWeight")
lw_.inputs["Blend"].default_value = 0.15
em2 = nt.nodes.new("ShaderNodeEmission")
em2.inputs[0].default_value = (0.3, 0.45, 0.6, 1)
em2.inputs[1].default_value = 0.5
mx_ = nt.nodes.new("ShaderNodeMixShader")
nt.links.new(lw_.outputs["Facing"], mx_.inputs[0])
nt.links.new(em_.outputs[0], mx_.inputs[1])
nt.links.new(em2.outputs[0], mx_.inputs[2])
nt.links.new(mx_.outputs[0], o_.inputs["Surface"])


def fish_mesh():
    nu, nv = 40, 48
    u = np.linspace(0, 2 * math.pi, nu, endpoint=False)
    v = np.linspace(0, 1, nv)
    U, V = np.meshgrid(u, v)
    body = np.where(V < 0.78, np.sin(np.clip(V / 0.78, 0, 1) * math.pi) ** 0.7, 0.0)
    tail = np.where(V >= 0.78, ((V - 0.78) / 0.22) ** 1.2, 0.0)
    ry = 0.16 * body + 0.02
    dors = 0.16 * np.exp(-((V - 0.38) / 0.09) ** 2) * (np.sin(U) > 0)
    anal = 0.07 * np.exp(-((V - 0.6) / 0.06) ** 2) * (np.sin(U) < 0)
    rz = 0.30 * body + dors + anal + 0.38 * tail + 0.02
    x = -V * 1.6
    y = ry * np.cos(U) * np.where(V >= 0.78, 0.15, 1.0)
    z = rz * np.sin(U)
    return np.stack([x, y, z], -1).reshape(-1, 3), grid_faces(nu, nv)


fv, ff = fish_mesh()
FISH = mesh_obj("fish", fv, ff, fm)
FISH.hide_render = True


# ---------------------------------------------------------------- per-shot state
def hide_all():
    med.hide(False)
    for o in med.objs:
        o.hide_render = False
    POLYP_MAIN.hide(True)
    for st in STOLONS:
        st.o.hide_render = True
    for p in COL_POLYPS:
        p.hide(True)
    for b in BUDS:
        b.hide(True)
    TISSUE.hide_render = True
    FISH.hide_render = True
    floor.hide_render = False
    snow.obj.hide_render = False
    M["_gel_rim"].inputs[1].default_value = 2.6


def set_cam(eye, tgt, lens=70, fstop=0.6, focus_off=0.0):
    cam.data.lens = lens
    cam.data.dof.aperture_fstop = fstop
    look_at(cam, eye, tgt)
    cam.data.dof.focus_distance += focus_off


def shot_hook(t, u, sh):
    c = 0.30 + 0.36 * u
    oz = GZ + 0.9 * (1 - c) ** 1.5
    med.update(t + 3.0, origin=(0, 0, oz), collapse=c, tilt=(0.25 * (1 - c), 0.05))
    tz = oz + 0.30
    a = -0.25 + 0.35 * u
    d = 4.2 - 0.35 * u
    set_cam((d * math.sin(a), -d * math.cos(a), tz + 0.55), (0, 0, tz - 0.05), lens=70, fstop=0.9)
    snow.update(t, (0, 0, GZ))
    return {"collapse": c}


def shot_swim(t, u, sh):
    oz = GZ + 1.35 + 0.12 * u
    med.update(t, origin=(0, 0, oz), collapse=0.0, tilt=(0.28, 0.06 + 0.05 * u))
    tz = oz + 0.02
    a = 0.35 - 0.5 * u
    d = 7.2 - 1.6 * ease(u)
    set_cam((d * math.sin(a), -d * math.cos(a), tz + 0.9 - 0.3 * u), (0, 0, tz), lens=70, fstop=0.3)
    floor.hide_render = True
    snow.update(t, (0, 0, GZ + 0.5))
    return {}


def shot_collapse(t, u, sh):
    c = ease(min(1.0, u * 1.15))
    oz = GZ + 0.9 * (1 - c) ** 1.5
    med.update(t, origin=(0, 0, oz), collapse=c, tilt=(0.25 * (1 - c), 0.05))
    tz = GZ + 0.18 + 0.55 * (1 - c)
    a = 0.4 - 0.55 * u
    d = 5.6 - 2.2 * ease(u)
    set_cam((d * math.sin(a), -d * math.cos(a), tz + 0.7 + 0.25 * u), (0, 0, tz), lens=70, fstop=0.8)
    snow.update(t, (0, 0, GZ))
    return {"collapse": c}


def shot_polyp(t, u, sh):
    spread = min(1.0, u / 0.35)
    med.update(t, origin=(0, 0, GZ), collapse=1.0, tilt=(0, 0.05), cyst_spread=0.6 * ease(spread), cyst_shrink=ease(max(0.0, (u - 0.3) / 0.6)))
    fadeg = max(0.0, 1 - spread / 0.6)
    M["_gel_rim"].inputs[1].default_value = 2.6 * fadeg
    for o in (med.outer, med.inner, med.manu, med.bulbs, med.tent, med.can):
        o.hide_render = fadeg <= 0.02
    for k, st in enumerate(STOLONS):
        st.update(ease(min(1.0, max(0.0, (u - 0.12 - 0.05 * k) / 0.55))))
    POLYP_MAIN.update((0.0, 0.0, GZ + 0.1), (u - 0.3) / 0.65, t, lean=(0.04, 0.02), height=0.32)
    tz = GZ + 0.18 + 0.12 * u
    a = -0.6 + 0.6 * u
    d = 3.3 - 0.3 * u
    set_cam((d * math.sin(a), -d * math.cos(a), GZ + 0.95 - 0.1 * u), (0, 0, tz), lens=70, fstop=0.9)
    snow.update(t, (0, 0, GZ))
    return {"days": u}


def shot_cells(t, u, sh):
    med.hide(True)
    floor.hide_render = True
    TISSUE.hide_render = False
    TISSUE_WAVE.outputs[0].default_value = -0.75 + 1.6 * ease(u)
    TISSUE.rotation_euler = (0.0, 0.0, 0.0)
    root = np.array(CELL_ROOT)
    a = -0.15 + 0.3 * u
    d = 5.2 - 0.9 * ease(u)
    tgt = root + np.array([0.0, 0.0, 0.05])
    set_cam(tuple(tgt + np.array([d * math.sin(a), -d * math.cos(a), 0.35])), tuple(tgt), lens=70, fstop=1.4, focus_off=-0.5)
    snow.update(t, tuple(root - np.array([0, 0, 1])))
    return {}


def shot_colony(t, u, sh):
    med.hide(True)
    for st in STOLONS:
        st.update(1.0)
    POLYP_MAIN.update((0.0, 0.0, GZ + 0.0), 1.0, t, lean=(0.04, 0.02), height=0.32)
    for p, (si, su) in zip(COL_POLYPS, COL_SPOTS):
        base = STOLONS[si].point(su)
        p.update(tuple(base), 1.0, t, lean=(0.03, -0.02), height=0.28)
    # buds: detach from polyps 0,1,3 and swim up
    for k, b in enumerate(BUDS):
        pk = [0, 2, 3][k]
        base = np.array(STOLONS[COL_SPOTS[pk][0]].point(COL_SPOTS[pk][1]))
        t0 = 0.15 + 0.22 * k
        q = (u - t0) / (1 - t0)
        if q <= 0:
            b.hide(True)
            continue
        b.hide(False)
        b.cyst.hide_render = True
        rise = 0.28 * 0.85 + 0.12 + 0.9 * ease(q) * q
        b.update(t + k, origin=(base[0] + 0.05 * math.sin(t + k), base[1], base[2] + rise),
                 collapse=0.0, tilt=(0.2, 0.1 * k), tent_len=min(1.0, q * 3))
    tz = GZ + 0.22 + 0.38 * u
    a = 0.25 - 0.3 * u
    d = 3.5
    set_cam((d * math.sin(a), -d * math.cos(a), GZ + 1.15 + 0.2 * u), (0.1, 0.2, tz), lens=70, fstop=0.7)
    snow.update(t, (0, 0, GZ))
    return {}


def shot_genome(t, u, sh):
    oz = GZ + 1.4
    med.update(t + 7, origin=(0, 0, oz), collapse=0.0, tilt=(0.3, 0.2 - 0.1 * u))
    floor.hide_render = True
    tz = oz + 0.15
    set_cam((0.3, -6.4 + 0.4 * u, tz + 0.5), (0, 0, tz), lens=70, fstop=0.3, focus_off=-2.5)
    snow.update(t, (0, 0, GZ + 0.5))
    return {}


def shot_ending(t, u, sh):
    oz = GZ + 1.35 + 0.1 * u
    gone = u > 0.52
    med.update(t + 11, origin=(0, 0, oz), collapse=0.0, tilt=(0.3, 0.1))
    med.hide(gone)
    med.cyst.hide_render = True
    floor.hide_render = True
    tz = oz + 0.15
    set_cam((0.2, -6.6 + 0.5 * u, tz + 0.6), (0, 0, tz), lens=70, fstop=0.3)
    # fish sweeps right->left between camera and medusa at u 0.35..0.65
    q = (u - 0.36) / 0.24
    if 0 <= q <= 1:
        FISH.hide_render = False
        x = 4.2 - 8.4 * q
        FISH.location = (x, -2.6, tz + 0.30 - 0.06 * q)
        FISH.rotation_euler = (0.0, 0.05, math.pi + 0.08 * math.sin(q * 6))
        FISH.scale = (1.9, 1.9, 2.3)
    snow.update(t, (0, 0, GZ + 0.5))
    return {"gone": gone}


KIND = dict(hook=shot_hook, swim=shot_swim, collapse=shot_collapse, polyp=shot_polyp, cells=shot_cells,
            colony=shot_colony, genome=shot_genome, ending=shot_ending)

frames = []
acc = 0
for sh in cfg["shots"]:
    n = int(round(sh["dur"] * FPS))
    for i in range(n):
        frames.append((acc + i, sh, i))
    acc += n
lo, hi = 0, acc - 1
if FR:
    lo, hi = [int(x) for x in FR.split("-")]
ov = {"fps": FPS, "frames": []}
t_start = time.time()
done = 0
for fi, sh, i in frames:
    n = int(round(sh["dur"] * FPS))
    t = i / FPS + sh.get("t0", 0.0)
    u = i / max(n - 1, 1)
    hide_all()
    info = KIND[sh["kind"]](t, u, sh)
    ov["frames"].append({"f": fi, "shot": sh["name"], "i": i, **{k: (float(v) if not isinstance(v, bool) else v) for k, v in info.items()}})
    if fi < lo or fi > hi or (fi % STEP) or (ONLY is not None and fi not in ONLY):
        continue
    path = os.path.join(outdir, f"f_{fi:04d}.png")
    if os.path.exists(path):
        continue
    sc.render.filepath = path
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    done += 1
    print(f"FRAME {fi} {sh['name']} {time.time() - t0:.1f}s", flush=True)
json.dump(ov, open(os.path.join(outdir, "overlay.json"), "w"))
print("DONE", done, "frames", round(time.time() - t_start), "s")
