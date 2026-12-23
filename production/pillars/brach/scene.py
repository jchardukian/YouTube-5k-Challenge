#!/usr/bin/env python3
"""Brachistochrone Short renderer (Blender bpy, Cycles CPU). Exact kinematics from physics.py, no rigid-body solver.

  python3 scene.py SHOTS.json OUTDIR [--scale 0.75] [--samples 16] [--step 1] [--frames A-B]

SHOTS.json: {"fps":30, "shots":[{name, dur, kind, ...}]}; kinds:
  race   : sim_from, sim_to (seconds of the 3-track race), cam (A|B|C from CAMS, or two keys to ease between)
  wheel  : a wheel rolls under the top rail; a point on its rim traces the cycloid in light (0..1 progress)
  taut   : one cycloid valley, three balls released at different heights; sim_from, sim_to
Writes OUTDIR/f_####.png and OUTDIR/overlay.json (per-frame sim times for the 2D timer overlay)."""
import json
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics as P  # noqa: E402

args = sys.argv[1:]
shots_path, outdir = args[0], args[1]
opt = {args[i][2:]: args[i + 1] for i in range(2, len(args) - 1, 2)}
SC = float(opt.get("scale", 0.75))
STEP = int(opt.get("step", 1))
FR = opt.get("frames")
cfg = json.load(open(shots_path))
FPS = cfg.get("fps", 30)
os.makedirs(outdir, exist_ok=True)

# ---------------- physics (real metres; R = 10 m) ----------------
R = 10.0
K = 0.1                                   # metres -> blender units (track 31.4 m wide -> 3.14 bu)... scaled below
S = 1.0                                   # we model in metres directly, camera handles framing
cx, cy = P.cycloid(R, math.pi, 6000)
L, H = cx[-1], -cy[-1]
lx, ly = P.straight(L, H, 6000)
ax, ay = P.dip(L, H, 11.0, 6000)
TR = {"line": (lx, ly), "dip": (ax, ay), "cyc": (cx, cy)}
TT = {k: P.times(*v) for k, v in TR.items()}
X0, Z0 = -L / 2, H / 2                    # centre the race in x, top at +H/2
DEPTH = {"line": -2.4, "dip": 0.0, "cyc": 2.4}
COL = {"line": (1.0, 0.16, 0.12), "dip": (1.0, 0.62, 0.05), "cyc": (0.05, 0.75, 1.0)}
RB = 1.1                                 # ball radius (m)
RT = 0.34                                 # track tube radius (m)
FLOOR = -H / 2 - 6.0


def pos_at(track, t):
    x, y = TR[track]
    tt = TT[track]
    if t >= tt[-1]:                        # after finishing: keep rolling flat along the floor run-out at final speed
        v = math.sqrt(2 * P.G * H)
        return x[-1] + v * (t - tt[-1]), y[-1]
    i = np.searchsorted(tt, t)
    i = max(1, min(i, len(tt) - 1))
    f = (t - tt[i - 1]) / max(tt[i] - tt[i - 1], 1e-9)
    return x[i - 1] + f * (x[i] - x[i - 1]), y[i - 1] + f * (y[i] - y[i - 1])


def normal_at(track, px):
    x, y = TR[track]
    if px >= x[-1]:
        return 0.0, 1.0
    i = max(1, min(np.searchsorted(x, px), len(x) - 1))
    dx, dy = x[i] - x[i - 1], y[i] - y[i - 1]
    n = math.hypot(dx, dy)
    return -dy / n, dx / n                 # left normal (points up/out of the track)


def ball_world(track, t):
    px, py = pos_at(track, t)
    nx, ny = normal_at(track, px)
    off = RT + RB
    return (X0 + px + nx * off, DEPTH[track], Z0 + py + ny * off)


# tautochrone valley: full cycloid arch inverted (theta 0..2pi), bottom at theta = pi
TV_X0, TV_DEPTH = 0.0, {"a": -4.0, "b": 0.0, "c": 4.0}
TV_TH0 = {"a": 0.0, "b": math.pi / 2, "c": 2.5}    # release angles (0 = top of the left side)
TV_COL = {"a": (1.0, 0.08, 0.55), "b": (0.35, 1.0, 0.05), "c": (0.05, 0.75, 1.0)}
TV = {}
for k, th0 in TV_TH0.items():
    th = np.linspace(th0, 2 * math.pi - th0, 8000)   # symmetric: ball oscillates to the same height on the other side
    x, y = R * (th - np.sin(th)), -R * (1 - np.cos(th))
    half = len(th) // 2
    t1 = P.times(x[:half + 1], y[:half + 1])
    TV[k] = (x, y, t1, half)
T_BOTTOM = math.pi * math.sqrt(R / P.G)


def taut_world(k, t):
    x, y, t1, half = TV[k]
    T = t1[-1]
    tm = t % (4 * T)
    if tm <= T:
        idx = np.searchsorted(t1, tm)
    elif tm <= 2 * T:                       # rising on the right side (mirror in time)
        idx = len(x) - 1 - np.searchsorted(t1, 2 * T - tm)
    elif tm <= 3 * T:
        idx = len(x) - 1 - np.searchsorted(t1, tm - 2 * T)
    else:
        idx = np.searchsorted(t1, 4 * T - tm)
    idx = int(max(1, min(idx, len(x) - 1)))
    dx, dy = x[idx] - x[idx - 1], y[idx] - y[idx - 1]
    n = math.hypot(dx, dy) + 1e-12
    nx, ny = -dy / n, dx / n
    if ny < 0:
        nx, ny = -nx, -ny
    off = RT + RB
    return (TV_X0 - math.pi * R + x[idx] + nx * off, TV_DEPTH[k], R + y[idx] + ny * off - 0.0)


# ---------------- scene ----------------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = int(opt.get("samples", 16))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3
sc.cycles.diffuse_bounces = 1
sc.cycles.glossy_bounces = 2
sc.cycles.transmission_bounces = 2
sc.cycles.transparent_max_bounces = 4
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.03
sc.cycles.caustics_reflective = False
sc.cycles.caustics_refractive = False
sc.render.use_persistent_data = True
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.resolution_percentage = int(SC * 100)
sc.render.film_transparent = False
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "Medium High Contrast"
col = sc.collection

world = bpy.data.worlds.new("w")
sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.012, 0.016, 0.03, 1)
bg.inputs[1].default_value = 1.0


def mat(name, base=(0.5, 0.5, 0.5), metal=0.0, rough=0.4, emit=None, estr=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = estr
    return m


def link(o):
    col.objects.link(o)
    return o


# floor: dark glossy, reflects the glowing balls
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, FLOOR))
floor = bpy.context.active_object
floor.data.materials.append(mat("floor", (0.02, 0.025, 0.04), 0.0, 0.18))
# far backdrop wall with a faint vertical gradient feel
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 60, 60), rotation=(math.pi / 2, 0, 0))
bpy.context.active_object.data.materials.append(mat("wall", (0.015, 0.02, 0.035), 0.0, 0.9))


def poly_curve(name, pts, radius, material):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (*q, 1)
    o = link(bpy.data.objects.new(name, cu))
    o.data.materials.append(material)
    return o


race_objs, taut_objs = [], []
for k, (x, y) in TR.items():
    idx = np.linspace(0, len(x) - 1, 400).astype(int)
    pts = [(X0 + x[i], DEPTH[k], Z0 + y[i]) for i in idx] + [(X0 + x[-1] + 14, DEPTH[k], Z0 + y[-1])]
    race_objs.append(poly_curve("track_" + k, pts, RT, mat("tm_" + k, COL[k], 0.85, 0.22, COL[k], 0.6)))
    for xs in np.linspace(2, L + 12, 9):    # thin support posts
        i = min(np.searchsorted(x, xs), len(x) - 1)
        zt = Z0 + (y[i] if xs <= L else y[-1])
        bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=zt - FLOOR, location=(X0 + xs, DEPTH[k], (zt + FLOOR) / 2))
        o = bpy.context.active_object
        o.data.materials.append(mat("post", (0.35, 0.38, 0.45), 1.0, 0.3))
        race_objs.append(o)
# start gate and finish line (glowing bars across the three tracks)
for gx, gz, nm in [(X0, Z0, "start"), (X0 + L, Z0 - H, "finish")]:
    bpy.ops.mesh.primitive_cube_add(location=(gx, 0, gz + 0.05))
    o = bpy.context.active_object
    o.scale = (0.06, 3.6, 0.06) if nm == "start" else (0.08, 3.8, 0.08)
    o.data.materials.append(mat("g_" + nm, (1, 1, 1), 0, 0.5, (1, 1, 1), 6.0 if nm == "finish" else 2.0))
    race_objs.append(o)

balls = {}
for k in TR:
    bpy.ops.mesh.primitive_uv_sphere_add(radius=RB, segments=48, ring_count=24)
    b = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    b.data.materials.append(mat("ball_" + k, COL[k], 0.0, 0.15, COL[k], 1.2))
    balls[k] = b
    race_objs.append(b)

# tautochrone valley track(s)
for k in TV:
    th = np.linspace(0, 2 * math.pi, 500)
    x, y = R * (th - np.sin(th)), -R * (1 - np.cos(th))
    pts = [(TV_X0 - math.pi * R + a, TV_DEPTH[k], R + b) for a, b in zip(x, y)]
    taut_objs.append(poly_curve("tv_" + k, pts, RT, mat("tvm_" + k, TV_COL[k], 0.85, 0.22, TV_COL[k], 0.6)))
tballs = {}
for k in TV:
    bpy.ops.mesh.primitive_uv_sphere_add(radius=RB, segments=48, ring_count=24)
    b = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    b.data.materials.append(mat("tb_" + k, TV_COL[k], 0.0, 0.15, TV_COL[k], 1.2))
    tballs[k] = b
    taut_objs.append(b)
bpy.ops.mesh.primitive_cube_add(location=(TV_X0, 0, -R + 0.05))
o = bpy.context.active_object
o.scale = (0.08, 5.4, 0.08)
o.data.materials.append(mat("tv_fin", (1, 1, 1), 0, 0.5, (1, 1, 1), 6.0))
taut_objs.append(o)

# wheel for the cycloid construction (rolls along the underside of a top rail at the race's start height)
wheel_objs = []
bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=0.18, major_segments=128, minor_segments=12,
                                 rotation=(math.pi / 2, 0, 0))
wheel = bpy.context.active_object
wheel.data.materials.append(mat("wheel", (0.85, 0.88, 0.95), 1.0, 0.25))
spokes = []
for a in range(6):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.08, depth=2 * R)
    s = bpy.context.active_object
    s.data.materials.append(mat("spoke", (0.6, 0.65, 0.75), 1.0, 0.3))
    spokes.append(s)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.55)
pen = bpy.context.active_object
pen.data.materials.append(mat("pen", COL["cyc"], 0, 0.2, COL["cyc"], 14.0))
bpy.ops.mesh.primitive_cube_add(location=(0, 3.0, Z0 + 0.1))
rail = bpy.context.active_object
rail.scale = (L / 2 + 6, 0.12, 0.12)
rail.data.materials.append(mat("rail", (0.5, 0.55, 0.65), 1.0, 0.3))
wheel_objs = [wheel, pen, rail] + spokes

# lights
def area(loc, rot, size, energy, color=(1, 1, 1)):
    ld = bpy.data.lights.new("a", "AREA")
    ld.size = size
    ld.energy = energy
    ld.color = color
    o = link(bpy.data.objects.new("a", ld))
    o.location = loc
    o.rotation_euler = rot
    return o


area((0, -20, 40), (math.radians(30), 0, 0), 40, 60000, (0.85, 0.9, 1.0))
area((45, 45, 50), (math.radians(45), 0, math.radians(135)), 20, 20000, (0.6, 0.7, 1.0))

cam_d = bpy.data.cameras.new("cam")
cam = link(bpy.data.objects.new("cam", cam_d))
sc.camera = cam
cam_d.sensor_fit = "VERTICAL"
cam_d.sensor_height = 24
cam_d.clip_end = 2000
cam_d.dof.use_dof = False


def look_at(o, target):
    d = np.array(target) - np.array(o.location)
    rot = math.atan2(d[0], d[1])
    o.rotation_euler = (math.atan2(math.hypot(d[0], d[1]), -d[2]), 0, -rot)


CAMS = {
    # name: (location, target, lens)
    "wide":     ((0.0, -78.0, 6.0), (0.0, 0.0, -1.0), 30),
    "wide_in":  ((2.0, -66.0, 4.0), (1.0, 0.0, -1.5), 30),
    "finish":   ((X0 + L - 7.0, -44.0, Z0 - H + 9.0), (X0 + L - 8.0, 0.0, Z0 - H + 9.5), 30),
    "finish_t": ((X0 + L - 4.0, -38.0, Z0 - H + 7.0), (X0 + L - 5.0, 0.0, Z0 - H + 7.5), 30),
    "orbit_a":  ((-30.0, -55.0, 22.0), (0.0, 0.0, -2.0), 30),
    "orbit_b":  ((30.0, -55.0, 14.0), (0.0, 0.0, -2.0), 30),
    "wheel":    ((0.0, -80.0, 0.0), (0.0, 0.0, -1.0), 30),
    "taut":     ((-15.0, -94.0, 22.0), (-14.0, 0.0, 0.0), 30),
    "taut_in":  ((-5.0, -62.0, 12.0), (-4.0, 0.0, -4.0), 30),
}


def set_cam(a, b, u):
    u = 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, u)))   # ease in-out
    la, ta, fa = CAMS[a]
    lb, tb, fb = CAMS[b]
    cam.location = tuple(np.array(la) * (1 - u) + np.array(lb) * u)
    look_at(cam, tuple(np.array(ta) * (1 - u) + np.array(tb) * u))
    cam_d.lens = fa * (1 - u) + fb * u


def show(objs, on):
    for o in objs:
        o.hide_render = not on


trail_objs = []
TRAILS = {}
TRAIL_N = 24
_tmats = {}


def _trail_mat(color):
    key = tuple(round(c, 3) for c in color)
    if key in _tmats:
        return _tmats[key]
    m = bpy.data.materials.new("trail")
    m.use_nodes = True
    nt = m.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    em.inputs[0].default_value = (*color, 1)
    em.inputs[1].default_value = 2.5
    mix.inputs[0].default_value = 0.55
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    _tmats[key] = m
    return m


def make_trail(name, pts, color, n=TRAIL_N, taper=True):
    """Reuses one curve object per name; resamples pts to a fixed count so geometry updates in place."""
    if len(pts) < 2:
        return
    P_ = np.array(pts, dtype=float)
    idx = np.linspace(0, len(P_) - 1, n)
    P_ = np.array([np.interp(idx, np.arange(len(P_)), P_[:, c]) for c in range(3)]).T
    if name not in TRAILS:
        cu = bpy.data.curves.new(name, "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = RB * 0.45
        cu.bevel_resolution = 3
        sp = cu.splines.new("POLY")
        sp.points.add(n - 1)
        o = link(bpy.data.objects.new(name, cu))
        o.data.materials.append(_trail_mat(color))
        TRAILS[name] = o
    o = TRAILS[name]
    o.hide_render = False
    for i, (p, q) in enumerate(zip(o.data.splines[0].points, P_)):
        p.co = (*q, 1)
        p.radius = (i + 1) / n if taper else 0.5
    trail_objs.append(o)


def clear_trails():
    for o in TRAILS.values():
        o.hide_render = True
    trail_objs.clear()


pen_trace = []


# ---------------- timeline ----------------
frames, overlay = [], []
f = 0
for sh in cfg["shots"]:
    n = int(round(sh["dur"] * FPS))
    for j in range(n):
        u = j / max(n - 1, 1)
        frames.append((f, sh, u))
        f += 1
TOTAL = f
lo, hi = 0, TOTAL - 1
if FR:
    lo, hi = map(int, FR.split("-"))

for fi, sh, u in frames:
    k = sh["kind"]
    t_sim = sh.get("sim_from", 0) + (sh.get("sim_to", 0) - sh.get("sim_from", 0)) * u
    overlay.append({"f": fi, "shot": sh["name"], "kind": k, "t": t_sim, "u": u})
    if fi < lo or fi > hi or (fi - lo) % STEP:
        continue
    out = os.path.join(outdir, f"f_{fi:04d}.png")
    if os.path.exists(out):
        continue
    clear_trails()
    show(race_objs, k == "race")
    show(taut_objs, k == "taut")
    show(wheel_objs, k == "wheel")
    cams = sh.get("cam", ["wide", "wide"])
    set_cam(cams[0], cams[-1], u)
    if k == "race":
        for tk, b in balls.items():
            b.location = ball_world(tk, t_sim)
            ts = np.linspace(max(0.0, t_sim - 0.35), t_sim, 14)
            if t_sim > 0.05:
                make_trail("tr_" + tk, [ball_world(tk, s) for s in ts], COL[tk])
    elif k == "taut":
        for tk, b in tballs.items():
            b.location = taut_world(tk, t_sim)
            ts = np.linspace(max(0.0, t_sim - 0.3), t_sim, 12)
            if t_sim > 0.05:
                make_trail("tt_" + tk, [taut_world(tk, s) for s in ts], TV_COL[tk])
    elif k == "wheel":
        th = math.pi * min(1.0, u * 1.08)                 # finish slightly early and hold
        cxw = X0 + R * th
        cam.location = (cxw - 5.0, -62.0, Z0 - R + 1.0)
        look_at(cam, (cxw - 5.0, 0.0, Z0 - R - 1.0))
        wheel.location = (cxw, 3.0, Z0 - R)
        wheel.rotation_euler = (math.pi / 2, -th, 0)
        for a, sp_ in enumerate(spokes):
            sp_.location = (cxw, 3.0, Z0 - R)
            sp_.rotation_euler = (0, a * math.pi / 6 - th, 0)
        px, py = X0 + R * (th - math.sin(th)), Z0 - R * (1 - math.cos(th))
        pen.location = (px, 3.0, py)
        tt = np.linspace(0, th, max(2, int(th * 60)))
        pts = [(X0 + R * (a - math.sin(a)), 3.0, Z0 - R * (1 - math.cos(a))) for a in tt]
        make_trail("pen", pts, COL["cyc"], n=160, taper=False)
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)

json.dump({"fps": FPS, "total": TOTAL, "frames": overlay,
           "finish": {k: float(TT[k][-1]) for k in TT}, "taut_bottom": T_BOTTOM}, open(os.path.join(outdir, "overlay.json"), "w"))
print("done", TOTAL, "frames")
