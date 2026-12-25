#!/usr/bin/env python3
"""Gympie-gympie Short renderer (Blender bpy, Cycles CPU). Stylized macro biology, no gore.

  blender -b -P scene.py -- SHOTS.json OUTDIR [--scale 0.75] [--samples 12] [--step 1] [--frames A-B]
  (or python3 scene.py ... where bpy is importable)

Shot kinds (see shots_*.json):
  hook    : hairs already in the skin, toxin pulsing, nerve flaring (frame-0 payoff)
  pierce  : leaf comes down, hairs pierce, tips snap off, leaf lifts, toxin spreads, nerve lights
  surface : camera glides low over a forest of glassy silica-tipped hairs on the leaf
  nerve   : close on the nerve, pain arriving in waves
  fold    : three ribbon "molecules" (illustration) morph into the same knotted fold
  channel : sodium channel in a membrane; gate tries to close, toxin wedges it, ions keep flowing
  plant   : heart-shaped leaves in a dark rainforest, camera pulls back
  photo   : not rendered here (overlay.py builds credited-photo frames)
Writes OUTDIR/f_####.png and OUTDIR/overlay.json."""
import json
import math
import os
import sys

import bpy
import numpy as np

argv = sys.argv
args = argv[argv.index("--") + 1:] if "--" in argv else argv[1:]
shots_path, outdir = args[0], args[1]
opt = {args[i][2:]: args[i + 1] for i in range(2, len(args) - 1, 2)}
SC = float(opt.get("scale", 0.75))
STEP = int(opt.get("step", 1))
FR = opt.get("frames")
cfg = json.load(open(shots_path))
FPS = cfg.get("fps", 30)
os.makedirs(outdir, exist_ok=True)
rng = np.random.default_rng(11)

# ---------------- render setup ----------------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = int(opt.get("samples", 12))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6
sc.cycles.diffuse_bounces = 1
sc.cycles.glossy_bounces = 2
sc.cycles.transmission_bounces = 4
sc.cycles.transparent_max_bounces = 4
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.03
sc.cycles.caustics_reflective = False
sc.cycles.caustics_refractive = False
sc.render.use_persistent_data = True
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.resolution_percentage = int(SC * 100)
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "Medium High Contrast"
col = sc.collection

world = bpy.data.worlds.new("w")
sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.006, 0.01, 0.014, 1)
bg.inputs[1].default_value = 1.0


def mat(name, base=(0.5, 0.5, 0.5), metal=0.0, rough=0.4, emit=None, estr=0.0, trans=0.0, ior=1.45, sss=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Transmission Weight"].default_value = trans
    b.inputs["IOR"].default_value = ior
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (1.0, 0.45, 0.3)
        b.inputs["Subsurface Scale"].default_value = 0.4
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = estr
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
    return m


def emis(m):
    return m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]


def link(o):
    if o.name not in col.objects:
        col.objects.link(o)
    return o


def active():
    return bpy.context.active_object


def show(objs, on):
    for o in objs:
        o.hide_render = not on


def curve_obj(name, pts, radius, material, extrude=0.0, res=4):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = res
    cu.extrude = extrude
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (*q, 1)
    o = link(bpy.data.objects.new(name, cu))
    o.data.materials.append(material)
    return o


def set_curve(o, pts):
    for p, q in zip(o.data.splines[0].points, pts):
        p.co = (*q, 1)


# ---------------- shared materials ----------------
M_EPI = mat("epi", (0.80, 0.50, 0.42), 0, 0.5, sss=0.35)
M_DER = mat("der", (0.42, 0.15, 0.15), 0, 0.55, sss=0.25)
M_GLASS = mat("glass", (0.92, 1.0, 0.95), 0, 0.04, trans=1.0, ior=1.45)
M_TIP = mat("tip", (0.9, 1.0, 1.0), 0, 0.02, emit=(0.75, 1.0, 1.0), estr=1.5, trans=0.6)
M_CORE = mat("core", (0.2, 1.0, 0.3), 0, 0.3, emit=(0.25, 1.0, 0.3), estr=1.2)
M_TOX = mat("tox", (0.1, 1.0, 0.2), 0, 0.3, emit=(0.15, 1.0, 0.25), estr=4.0)
M_LEAF = mat("leaf", (0.10, 0.32, 0.08), 0, 0.45, sss=0.15)
M_LEAFU = mat("leafu", (0.22, 0.45, 0.16), 0, 0.55, sss=0.15)


def nerve_material():
    """Pale fibre whose emission is moving bands (pain pulses). Controlled per frame via node values."""
    m = bpy.data.materials.new("nerve")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.85, 0.62, 0.45, 1)
    b.inputs["Roughness"].default_value = 0.35
    b.inputs["Subsurface Weight"].default_value = 0.3
    b.inputs["Emission Color"].default_value = (1.0, 0.12, 0.02, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = "X"
    wv.inputs["Scale"].default_value = 0.35
    wv.inputs["Distortion"].default_value = 0.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.35
    cr.color_ramp.elements[1].position = 1.0
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    nt.links.new(tc.outputs["Object"], mp.inputs[0])
    nt.links.new(mp.outputs[0], wv.inputs[0])
    nt.links.new(wv.outputs["Color"], cr.inputs[0])
    nt.links.new(cr.outputs[0], mul.inputs[0])
    nt.links.new(mul.outputs[0], add.inputs[0])
    nt.links.new(add.outputs[0], b.inputs["Emission Strength"])
    m["_mp"], m["_mul"], m["_add"] = mp.name, mul.name, add.name
    return m


M_NERVE = nerve_material()


def nerve_set(phase, pulse, base):
    nt = M_NERVE.node_tree
    nt.nodes[M_NERVE["_mp"]].inputs["Location"].default_value[0] = -phase
    nt.nodes[M_NERVE["_mul"]].inputs[1].default_value = pulse
    nt.nodes[M_NERVE["_add"]].inputs[1].default_value = base


# ---------------- hair mesh (glassy hollow needle, bulb base, bright silica tip) ----------------
def make_hair(name, length=2.2, rbase=0.16, rbulb=0.30, with_core=True):
    parts = []
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=rbase, radius2=0.012, depth=length, location=(0, 0, -length / 2))
    shaft = active()
    shaft.data.materials.append(M_GLASS)
    parts.append(shaft)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=rbulb, location=(0, 0, 0.02))
    bulb = active()
    bulb.scale = (1, 1, 0.8)
    bulb.data.materials.append(M_GLASS)
    parts.append(bulb)
    if with_core:
        bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=rbase * 0.42, radius2=0.004, depth=length * 0.92,
                                        location=(0, 0, -length * 0.46))
        core = active()
        core.data.materials.append(M_CORE)
        parts.append(core)
    for p in parts:
        bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = shaft
    bpy.ops.object.join()
    h = active()
    h.name = name
    bpy.ops.object.shade_smooth()
    bpy.context.scene.cursor.location = (0, 0, 0)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    h.location = (0, 0, 0)
    return h


def make_tip(name, r=0.05, ln=0.42):
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=r, radius2=0.004, depth=ln, location=(0, 0, 0))
    t = active()
    t.name = name
    t.data.materials.append(M_TIP)
    return t


# =========================================================================================
# 1) CUTAWAY: skin slab with a nerve; a leaf with a row of hairs comes down from above
# =========================================================================================
CUT = []
SK_X = 16.0
bpy.ops.mesh.primitive_cube_add(location=(0, 4, -0.45))
epi = active()
epi.scale = (SK_X, 4, 0.45)
epi.data.materials.append(M_EPI)
# cell texture bumps on the epidermis top: a field of flattened spheres
for i in range(120):
    x = rng.uniform(-SK_X, SK_X)
    y = rng.uniform(-0.2, 7.5)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=rng.uniform(0.45, 0.75), location=(x, y, -0.02))
    c = active()
    c.scale = (1, 1, 0.18)
    c.data.materials.append(M_EPI)
    bpy.ops.object.shade_smooth()
    CUT.append(c)
bpy.ops.mesh.primitive_cube_add(location=(0, 4, -4.9))
der = active()
der.scale = (SK_X, 4, 4.0)
der.data.materials.append(M_DER)
CUT += [epi, der]
# soft cells drawn on the cut face of the dermis (stylized, no blood)
M_CELL = mat("cell", (0.55, 0.24, 0.24), 0, 0.45, sss=0.3)
for i in range(90):
    x = rng.uniform(-SK_X, SK_X)
    z = rng.uniform(-8.5, -1.1)
    if abs(z + 3.6) < 0.9:
        continue
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=rng.uniform(0.3, 0.6), location=(x, -0.02, z))
    c = active()
    c.scale = (1.3, 0.25, 1)
    c.data.materials.append(M_CELL)
    bpy.ops.object.shade_smooth()
    CUT.append(c)

# nerve: main fibre along x with branches rising toward the surface
NZ = -3.6
xs = np.linspace(-SK_X, SK_X, 160)
main = [(x, -0.35, NZ + 0.25 * math.sin(x * 0.45)) for x in xs]
CUT.append(curve_obj("nerve", main, 0.42, M_NERVE))
NBR = []
for bx in [-6.0, -1.5, 3.0, 7.5]:
    zb = NZ + 0.25 * math.sin(bx * 0.45)
    pts = [(bx + 0.9 * math.sin(s * 2.2) * s, -0.35, zb + s * (abs(NZ) - 1.15)) for s in np.linspace(0, 1, 30)]
    CUT.append(curve_obj(f"nbr{bx}", pts, 0.16, M_NERVE))
    NBR.append(pts[-1])

# leaf slab above, hairs hanging down from its underside (front row at y = -0.3, more behind)
LEAF_T = 0.2
bpy.ops.mesh.primitive_cube_add(location=(0, 3, 0))
leaf_cut = active()
leaf_cut.scale = (SK_X + 2, 4.5, LEAF_T)
leaf_cut.data.materials.append(M_LEAF)
bpy.ops.object.modifier_add(type="BEVEL")
leaf_cut.modifiers[-1].width = 0.2
leaf_cut.modifiers[-1].segments = 3
CUT.append(leaf_cut)
HAIR = make_hair("hair_proto")
HAIR.hide_render = True
HAIR_L = 2.2
TIP_L = 0.42
hairs_cut, tips_cut = [], []
HX = [-7.2, -6.0, -4.6, -3.0, -1.5, 0.0, 1.5, 3.0, 4.4, 6.0, 7.5, 9.0, -9.0, 10.5, -10.5]
for i, x in enumerate(HX):
    for yy in (-0.3, 1.6, 3.4):
        h = link(bpy.data.objects.new(f"hc{i}_{yy}", HAIR.data))
        h.rotation_euler = (rng.uniform(-0.08, 0.08), rng.uniform(-0.1, 0.1), 0)
        h["x"], h["y"], h["dz"] = x + (0.6 if yy > 0 else 0) + rng.uniform(-0.2, 0.2), yy, rng.uniform(-0.15, 0.15)
        hairs_cut.append(h)
        t = make_tip(f"tc{i}_{yy}")
        t.rotation_euler = (math.pi, 0, 0)
        tips_cut.append(t)
CUT += hairs_cut + tips_cut

# toxin particles: assigned to front-row tips, drift down to the nearest nerve branch end / fibre
tox = []
front = [k for k, h in enumerate(hairs_cut) if h["y"] < 0]
for j in range(220):
    k = front[j % len(front)]
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=6, radius=rng.uniform(0.035, 0.08))
    p = active()
    p.data.materials.append(M_TOX)
    p["k"], p["ph"], p["jx"], p["jz"] = k, rng.uniform(0, 1), rng.normal(0, 0.6), rng.normal(0, 0.3)
    tox.append(p)
CUT += tox


def cut_state(leaf_bottom, pen_depth, snapped, lift, toxamt, t):
    """leaf_bottom: z of the leaf underside. Hair tips sit at leaf_bottom - HAIR_L.
    snapped: tips (last TIP_L) stay embedded at their deepest point; lift raises the leaf after the snap."""
    lb = leaf_bottom + lift
    leaf_cut.location.z = lb + LEAF_T
    for h, tp in zip(hairs_cut, tips_cut):
        hz = lb + h["dz"] * (1 - min(1, pen_depth))
        h.location = (h["x"], h["y"], hz)
        if snapped:
            deep = leaf_bottom + h["dz"] * 0 - HAIR_L
            tp.location = (h["x"], h["y"], deep + TIP_L / 2)
            tp.hide_render = False
        else:
            tp.location = (h["x"], h["y"], hz - HAIR_L + TIP_L / 2)
            tp.hide_render = True
    for p in tox:
        h = hairs_cut[p["k"]]
        tipz = leaf_bottom - HAIR_L
        ends = min(NBR, key=lambda e: abs(e[0] - h["x"]))
        s = ((t * 0.35 + p["ph"]) % 1.0)
        reach = min(1.0, toxamt)
        if reach <= 0:
            p.hide_render = True
            continue
        p.hide_render = False
        s *= reach
        x = h["x"] + (ends[0] - h["x"]) * s + p["jx"] * math.sin(math.pi * s)
        z = tipz + (ends[2] - tipz) * s + p["jz"] * math.sin(math.pi * s)
        p.location = (x, -0.5, z)
        sz = 1.0 - 0.6 * s
        p.scale = (sz, sz, sz)


# =========================================================================================
# 2) SURFACE: a leaf top covered in hairs (instanced), lit from behind so the glass sparkles
# =========================================================================================
SURF = []
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -40))
leaf_s = active()
leaf_s.data.materials.append(M_LEAF)
bpy.ops.object.modifier_add(type="SUBSURF")
leaf_s.modifiers[-1].levels = 2
SURF.append(leaf_s)
# veins: raised ridges
M_VEIN = mat("vein", (0.30, 0.55, 0.18), 0, 0.5, sss=0.2)
for vx in np.linspace(-26, 26, 7):
    pts = [(vx + 0.6 * math.sin(yv * 0.25), yv, -40 + 0.05) for yv in np.linspace(-30, 30, 60)]
    SURF.append(curve_obj(f"vein{vx}", pts, 0.16, M_VEIN))
HAIR_S = make_hair("hair_s", length=3.0, rbase=0.2, rbulb=0.42)
HAIR_S.hide_render = True
for i in range(520):
    x, y = rng.uniform(-28, 28), rng.uniform(-28, 28)
    h = link(bpy.data.objects.new(f"hs{i}", HAIR_S.data))
    s = rng.uniform(0.7, 1.25)
    h.scale = (s, s, s)
    h.location = (x, y, -40 + 0.1)
    h.rotation_euler = (math.pi + rng.uniform(-0.35, 0.35), rng.uniform(-0.35, 0.35), rng.uniform(0, 6.28))
    SURF.append(h)

# =========================================================================================
# 3) FOLD: three ribbon molecules morphing into a common knotted fold (illustration)
# =========================================================================================
FOLD = []
NP = 220


def knot(tt, scale=1.0):
    x = np.sin(tt) + 2 * np.sin(2 * tt)
    y = np.cos(tt) - 2 * np.cos(2 * tt)
    z = -np.sin(3 * tt)
    return np.stack([x, z * 1.3, y], 1) * scale


TT = np.linspace(0.05, 2 * math.pi - 0.05, NP)
TARGET = knot(TT, 1.15)
MOLS = []
MCOL = [(0.65, 0.3, 1.0), (1.0, 0.5, 0.1), (0.25, 1.0, 0.35)]
MZ = [7.2, 0.0, -7.2]
for i in range(3):
    phase = rng.uniform(0, 6.28, 3)
    start = np.stack([np.linspace(-3, 3, NP) * 1.0, 1.2 * np.sin(TT * (2 + i) + phase[0]),
                      2.2 * np.sin(TT * (1.5 + 0.5 * i) + phase[1])], 1)
    m = mat(f"mol{i}", MCOL[i], 0.1, 0.25, emit=MCOL[i], estr=0.6)
    o = curve_obj(f"mol{i}", [tuple(p) for p in start], 0.07, m, extrude=0.32, res=2)
    o.location = (0, 0, 60 + MZ[i])
    MOLS.append((o, start, m))
    FOLD.append(o)
# cystine bridges (yellow sticks) appear when folded
M_SS = mat("ss", (1.0, 0.85, 0.1), 0.2, 0.3, emit=(1.0, 0.8, 0.1), estr=2.0)
BRIDGE_IDX = [(30, 120), (70, 170), (100, 200)]
bridges = []
for i in range(3):
    for a, b in BRIDGE_IDX:
        bpy.ops.mesh.primitive_cylinder_add(radius=0.09, depth=1.0)
        c = active()
        c.data.materials.append(M_SS)
        bridges.append((i, a, b, c))
        FOLD.append(c)
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 30, 60), rotation=(math.pi / 2, 0, 0))
fold_bg = active()
fold_bg.data.materials.append(mat("fbg", (0.01, 0.015, 0.03), 0, 0.9))
FOLD.append(fold_bg)


def fold_state(m, rot):
    e = 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, m)))
    for i, (o, start, mm) in enumerate(MOLS):
        pts = start * (1 - e) + TARGET * e
        set_curve(o, [tuple(p) for p in pts])
        o.rotation_euler = (0.25, 0, rot + i * 0.0)
        emis(mm).default_value = 0.6 + 1.6 * e
    for i, a, b, c in bridges:
        o = MOLS[i][0]
        pts = MOLS[i][1] * (1 - e) + TARGET * e
        pa, pb = np.array(pts[a]), np.array(pts[b])
        mid, d = (pa + pb) / 2, pb - pa
        L_ = np.linalg.norm(d) + 1e-6
        c.hide_render = e < 0.85
        # bridge in molecule-local space -> world via the molecule transform
        mw = o.matrix_world.copy()
        import mathutils
        c.location = mw @ mathutils.Vector(mid)
        c.rotation_euler = mathutils.Vector((0, 0, 1)).rotation_difference(
            (mw.to_3x3() @ mathutils.Vector(d)).normalized()).to_euler()
        c.scale = (1, 1, L_)


# =========================================================================================
# 4) CHANNEL (side cutaway): membrane band with lipid heads, a pore of two visible subunits,
#    an inactivation lid below that tries to swing shut, a green toxin wedge holding it back, Na+ ions
# =========================================================================================
CH = []
CZ = -120.0
M_LIP = mat("lip", (0.98, 0.72, 0.42), 0, 0.35, sss=0.2)
M_TAIL = mat("tail", (0.42, 0.22, 0.2), 0, 0.7)
for sx in (-1, 1):
    bpy.ops.mesh.primitive_cube_add(location=(sx * 22.2, 20.0, CZ))
    m_ = active()
    m_.scale = (20, 21.5, 1.3)
    m_.data.materials.append(M_TAIL)
    CH.append(m_)
    for zz in (CZ + 1.5, CZ - 1.5):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.36,
                                             location=(sx * 2.6 if sx > 0 else -41.8, -1.25, zz))
        s_ = active()
        bpy.ops.object.shade_smooth()
        s_.data.materials.append(M_LIP)
        md = s_.modifiers.new("ax", "ARRAY")
        md.count = 54
        md.relative_offset_displace = (1.05, 0, 0)
        md2 = s_.modifiers.new("ay", "ARRAY")
        md2.count = 40
        md2.relative_offset_displace = (0, 1.05, 0)
        CH.append(s_)
M_SUB = mat("sub", (0.18, 0.36, 1.0), 0.0, 0.28, sss=0.2, emit=(0.15, 0.3, 1.0), estr=0.6)
subs = []
for k in range(2):
    bpy.ops.mesh.primitive_cylinder_add(radius=1.2, depth=5.4, vertices=32)
    c = active()
    c.data.materials.append(M_SUB)
    bpy.ops.object.modifier_add(type="BEVEL")
    c.modifiers[-1].width = 0.6
    c.modifiers[-1].segments = 4
    bpy.ops.object.shade_smooth()
    subs.append(c)
    CH.append(c)
M_LID = mat("lid", (1.0, 0.35, 0.6), 0, 0.3, emit=(1.0, 0.3, 0.55), estr=1.0)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.95, segments=24, ring_count=12)
lid = active()
bpy.ops.object.shade_smooth()
lid.data.materials.append(M_LID)
CH.append(lid)
lid_chain = curve_obj("lidc", [(0, 0, 0)] * 12, 0.16, M_LID)
CH.append(lid_chain)
bpy.ops.mesh.primitive_ico_sphere_add(radius=0.7, subdivisions=2)
wedge = active()
wedge.data.materials.append(M_TOX)
CH.append(wedge)
M_NA = mat("na", (1.0, 0.6, 0.05), 0, 0.2, emit=(1.0, 0.55, 0.05), estr=2.2)
ions = []
for i in range(44):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.26, segments=16, ring_count=8)
    p = active()
    bpy.ops.object.shade_smooth()
    p.data.materials.append(M_NA)
    p["ph"], p["x"], p["r"] = rng.uniform(0, 1), rng.uniform(-9, 9), rng.uniform(0, 1)
    ions.append(p)
    CH.append(p)
bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 45, CZ), rotation=(math.pi / 2, 0, 0))
CH.append(active())
M_CHBG = mat("chbg", (0.01, 0.012, 0.02), 0, 0.9, emit=(0.7, 0.08, 0.03), estr=0.0)
active().data.materials.append(M_CHBG)


def channel_state(opn, lid_try, wedge_in, flow, t):
    gx = 1.45 + 0.55 * opn
    for k, c in enumerate(subs):
        sx = -1 if k == 0 else 1
        c.location = (sx * gx, 0.4, CZ)
        c.rotation_euler = (0, sx * 0.10 * opn, 0)
    # lid hangs to the right below the pore; lid_try 0 = away, 1 = plugging the pore
    lx = 0.3 + 4.0 * (1 - lid_try)
    lz = CZ - 3.6 - 1.6 * (1 - lid_try)
    lid.location = (lx, 0.0, lz)
    anchor = np.array([gx + 0.4, 0.0, CZ - 2.8])
    end = np.array([lx, 0.0, lz])
    pts = [tuple(anchor + (end - anchor) * s + np.array([0, 0, -0.8 * math.sin(math.pi * s)])) for s in np.linspace(0, 1, 12)]
    set_curve(lid_chain, pts)
    wedge.hide_render = wedge_in <= 0
    wedge.location = (lx - 1.55 - 5 * (1 - wedge_in), -0.2, lz + 0.9 + 5 * (1 - wedge_in))
    wedge.rotation_euler = (t * 0.7, t * 0.5, 0)
    for p in ions:
        s = (t * 0.5 + p["ph"]) % 1.0
        through = flow > p["r"]
        if through:
            z = CZ + 7.5 - 16.0 * s
            d = abs(z - CZ)
            x = p["x"] * min(1.0, max(0.0, (d - 2.6) / 5.0)) * 0.6
        else:
            z = CZ + 5.0 + 1.6 * math.sin(6.28 * (s + p["r"]))
            x = p["x"] + 0.8 * math.sin(6.28 * s)
        p.location = (x, -0.6 + 0.4 * math.sin(p["ph"] * 9), z)
    emis(M_CHBG).default_value = 0.35 * flow * (0.75 + 0.25 * math.sin(t * 5))

# =========================================================================================
# 5) PLANT: heart-shaped leaves on stems, dark rainforest, hairs on the leaves
# =========================================================================================
PL = []
PZ = 220.0


def heart_mesh(name, w=1.0):
    th = np.linspace(0, 2 * math.pi, 120, endpoint=False)
    x = 16 * np.sin(th) ** 3
    y = 13 * np.cos(th) - 5 * np.cos(2 * th) - 2 * np.cos(3 * th) - np.cos(4 * th)
    pts = np.stack([x, y], 1) / 16.0 * w
    me = bpy.data.meshes.new(name)
    verts = [(0.0, 0.0, 0.0)] + [(p[0], p[1], 0.0) for p in pts]
    faces = [(0, i + 1, (i + 1) % len(pts) + 1) for i in range(len(pts))]
    me.from_pydata(verts, [], faces)
    o = link(bpy.data.objects.new(name, me))
    md = o.modifiers.new("ss", "SUBSURF")
    md.levels = 2
    md.render_levels = 2
    md2 = o.modifiers.new("so", "SOLIDIFY")
    md2.thickness = 0.03
    return o


M_LEAF2 = mat("leaf2", (0.13, 0.40, 0.10), 0, 0.5, sss=0.2)
M_STEM = mat("stem", (0.28, 0.38, 0.14), 0, 0.6)
leaves = []
for i in range(9):
    a = i * 2.4
    rr = 1.2 + 0.35 * i
    o = heart_mesh(f"hl{i}", 2.2 + 0.25 * rng.uniform(-1, 1))
    o.data.materials.append(M_LEAF2)
    o.location = (rr * math.cos(a), rr * math.sin(a), PZ + 3.0 + 0.5 * i - 0.06 * i * i)
    o.rotation_euler = (math.radians(rng.uniform(50, 75)), 0, a + math.pi / 2)
    leaves.append(o)
    PL.append(o)
    stem = curve_obj(f"st{i}", [(0, 0, PZ - 4), (o.location.x * 0.4, o.location.y * 0.4, o.location.z - 2),
                                tuple(o.location)], 0.07, M_STEM)
    PL.append(stem)
# fuzz: short hairs on leaf faces (instanced glass)
HAIR_F = make_hair("hair_f", length=0.18, rbase=0.012, rbulb=0.02, with_core=False)
HAIR_F.hide_render = True
for o in leaves:
    for j in range(70):
        u, v = rng.uniform(-0.8, 0.8), rng.uniform(-0.6, 0.9)
        h = link(bpy.data.objects.new("hf", HAIR_F.data))
        h.parent = o
        h.location = (u * 1.8, v * 1.8, 0.03)
        h.rotation_euler = (math.pi + rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), 0)
        PL.append(h)
# background foliage: dark, out-of-focus leaf silhouettes
M_BGL = mat("bgl", (0.02, 0.07, 0.03), 0, 0.7)
for i in range(40):
    o = heart_mesh(f"bg{i}", rng.uniform(1.5, 4.0))
    o.data.materials.append(M_BGL)
    a = rng.uniform(0, 6.28)
    rr = rng.uniform(9, 26)
    o.location = (rr * math.cos(a), rr * math.sin(a) + 12, PZ + rng.uniform(-6, 12))
    o.rotation_euler = (rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 6))
    PL.append(o)
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, PZ - 4))
active().data.materials.append(mat("soil", (0.03, 0.025, 0.015), 0, 0.95))
PL.append(active())

# ---------------- lights ----------------
def area(name, loc, rot, size, energy, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.size = size
    ld.energy = energy
    ld.color = color
    o = link(bpy.data.objects.new(name, ld))
    o.location = loc
    o.rotation_euler = rot
    return o


def look_rot(loc, target):
    d = np.array(target) - np.array(loc)
    return (math.atan2(math.hypot(d[0], d[1]), -d[2]), 0, -math.atan2(d[0], d[1]))


L_CUT = [area("c_key", (-10, -14, 14), look_rot((-10, -14, 14), (0, 0, -1)), 14, 2200, (1.0, 0.9, 0.8)),
         area("c_rim", (12, 10, 10), look_rot((12, 10, 10), (0, 0, 0)), 10, 2500, (0.5, 0.75, 1.0))]
L_SURF = [area("s_back", (0, 40, -30), look_rot((0, 40, -30), (0, 0, -40)), 20, 14000, (0.8, 1.0, 0.85)),
          area("s_key", (-15, -20, -20), look_rot((-15, -20, -20), (0, 0, -40)), 15, 2500, (1.0, 0.95, 0.85))]
L_FOLD = [area("f_key", (-10, -25, 75), look_rot((-10, -25, 75), (0, 0, 60)), 20, 4000, (0.9, 0.95, 1.0)),
          area("f_rim", (15, 15, 70), look_rot((15, 15, 70), (0, 0, 60)), 12, 4000, (0.7, 0.8, 1.0))]
L_CH = [area("ch_key", (-12, -25, CZ + 10), look_rot((-12, -25, CZ + 10), (0, 0, CZ)), 20, 9000, (1.0, 0.95, 0.9)),
        area("ch_rim", (10, 20, CZ + 12), look_rot((10, 20, CZ + 12), (0, 0, CZ)), 12, 6000, (0.6, 0.75, 1.0))]
L_PL = [area("p_sun", (-6, -4, PZ + 24), look_rot((-6, -4, PZ + 24), (0, 0, PZ)), 6, 6000, (1.0, 0.95, 0.8)),
        area("p_fill", (10, -16, PZ + 4), look_rot((10, -16, PZ + 4), (0, 0, PZ + 2)), 16, 1500, (0.5, 0.8, 0.6))]
GROUPS = {"cut": CUT + L_CUT, "surf": SURF + L_SURF, "fold": FOLD + L_FOLD, "ch": CH + L_CH, "pl": PL + L_PL}
KIND_GROUP = {"hook": "cut", "pierce": "cut", "nerve": "cut", "surface": "surf", "fold": "fold", "channel": "ch",
              "plant": "pl", "photo": None}

cam_d = bpy.data.cameras.new("cam")
cam = link(bpy.data.objects.new("cam", cam_d))
sc.camera = cam
cam_d.sensor_fit = "VERTICAL"
cam_d.sensor_height = 24
cam_d.clip_end = 2000
cam_d.dof.use_dof = True
cam_d.dof.aperture_fstop = 4.0

CAMS = {
    # name: (location, target, lens, fstop)
    "hook_a":   ((-0.6, -9.5, -1.0), (0.0, 0.0, -1.9), 42, 4.0),
    "hook_b":   ((0.5, -7.2, -1.6), (0.3, 0.0, -2.0), 45, 4.0),
    "cut_wide": ((0.0, -24.0, 0.5), (0.0, 0.0, -1.8), 36, 8.0),
    "cut_mid":  ((0.8, -17.0, -0.6), (0.4, 0.0, -1.5), 38, 6.0),
    "nerve_a":  ((-5.0, -8.0, -3.0), (-2.0, 0.0, -3.4), 34, 4.0),
    "nerve_b":  ((3.0, -7.0, -3.2), (4.5, 0.0, -3.4), 34, 4.0),
    "surf_a":   ((-14.0, -24.0, -33.0), (0.0, 0.0, -39.5), 30, 2.8),
    "surf_b":   ((6.0, -10.0, -36.0), (10.0, 6.0, -39.6), 30, 2.8),
    "surf_c":   ((2.0, -4.0, -37.6), (3.0, 2.0, -39.3), 30, 2.2),
    "fold_a":   ((0.0, -36.0, 60.0), (0.0, 0.0, 60.0), 34, 22.0),
    "fold_b":   ((0.0, -31.0, 60.5), (0.0, 0.0, 60.0), 34, 22.0),
    "fold_c":   ((0.0, -15.0, 53.2), (0.0, 0.0, 52.8), 36, 16.0),
    "ch_a":     ((0.0, -23.0, CZ + 3.5), (0.0, 0.0, CZ - 0.8), 32, 10.0),
    "ch_b":     ((1.5, -16.0, CZ + 1.0), (0.5, 0.0, CZ - 1.2), 32, 10.0),
    "pl_in":    ((1.0, -6.0, PZ + 5.0), (0.8, 0.0, PZ + 3.6), 35, 2.8),
    "pl_out":   ((0.0, -20.0, PZ + 8.0), (0.0, 0.0, PZ + 3.0), 35, 5.6),
}


def ease(u):
    return 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, u)))


def set_cam(a, b, u):
    u = ease(u)
    la, ta, fa, sa = CAMS[a]
    lb, tb, fb, sb = CAMS[b]
    loc = np.array(la) * (1 - u) + np.array(lb) * u
    tgt = np.array(ta) * (1 - u) + np.array(tb) * u
    cam.location = tuple(loc)
    cam.rotation_euler = look_rot(loc, tgt)
    cam_d.lens = fa * (1 - u) + fb * u
    cam_d.dof.focus_distance = float(np.linalg.norm(tgt - loc))
    cam_d.dof.aperture_fstop = sa * (1 - u) + sb * u


def seg(u, a, b):
    return max(0.0, min(1.0, (u - a) / (b - a)))


# ---------------- timeline ----------------
frames, overlay = [], []
f = 0
for sh in cfg["shots"]:
    n = int(round(sh["dur"] * FPS))
    for j in range(n):
        frames.append((f, sh, j / max(n - 1, 1), j / FPS))
        f += 1
TOTAL = f
lo, hi = 0, TOTAL - 1
if FR:
    lo, hi = map(int, FR.split("-"))
ALL = sum(GROUPS.values(), [])

for fi, sh, u, ts in frames:
    k = sh["kind"]
    overlay.append({"f": fi, "shot": sh["name"], "kind": k, "u": u, "ts": ts})
    if fi < lo or fi > hi or (fi - lo) % STEP:
        continue
    out = os.path.join(outdir, f"f_{fi:04d}.png")
    if os.path.exists(out) or k == "photo":
        continue
    g = KIND_GROUP[k]
    show(ALL, False)
    show(GROUPS[g], True)
    HAIR.hide_render = HAIR_S.hide_render = HAIR_F.hide_render = True
    cams = sh.get("cam", ["cut_wide", "cut_wide"])
    set_cam(cams[0], cams[-1], u)
    t = sh.get("t0", 0.0) + ts
    if k == "hook":
        cut_state(0.0, 1.0, False, 0.0, 1.0, t)
        nerve_set(t * 2.6, 6.0, 0.8)
    elif k == "pierce":
        # 0-.30 descend, .30-.42 pierce, .42-.50 snap, .50-.75 lift, toxin .45-1, nerve .65-1
        d = ease(seg(u, 0.0, 0.42))
        leaf_bottom = 3.6 * (1 - d) + 0.0 * d
        snapped = u >= 0.46
        lift = 4.5 * ease(seg(u, 0.48, 0.78)) if snapped else 0.0
        if snapped:
            for h in hairs_cut:
                pass
        cut_state(leaf_bottom, 1.0, snapped, lift, seg(u, 0.45, 0.8), t)
        if snapped:   # hairs lose their tips: shorten visually by hiding nothing; tips stay embedded
            pass
        fl = seg(u, 0.62, 1.0)
        nerve_set(t * 2.6, 6.0 * fl, 0.05 + 0.75 * fl)
    elif k == "nerve":
        cut_state(0.0, 1.0, True, 4.5, 1.0, t)
        wave = 0.5 + 0.5 * math.sin(t * 2.2)
        nerve_set(t * 3.0, 2.0 + 6.0 * wave, 0.2 + 0.8 * wave)
    elif k == "surface":
        pass
    elif k == "fold":
        fold_state(seg(u, sh.get("m0", 0.1), sh.get("m1", 0.75)) * sh.get("mmax", 1.0) + sh.get("mbase", 0.0),
                   0.25 * t)
    elif k == "channel":
        opn = ease(seg(u, 0.0, 0.2))
        lid_try = 0.55 * ease(seg(u, 0.35, 0.55)) - 0.2 * ease(seg(u, 0.6, 0.75)) if sh.get("wedge", True) else ease(seg(u, 0.35, 0.6))
        channel_state(opn, max(0.0, lid_try), ease(seg(u, 0.25, 0.5)) if sh.get("wedge", True) else 0.0,
                      ease(seg(u, 0.1, 0.4)), t)
    elif k == "plant":
        pass
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)

json.dump({"fps": FPS, "total": TOTAL, "frames": overlay}, open(os.path.join(outdir, "overlay.json"), "w"))
print("done", TOTAL, "frames")
