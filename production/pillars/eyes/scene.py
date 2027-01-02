"""EYES1 renderer: "Your Eye Sees Upside Down. Your Brain Never Flips It."

  python3 scene.py SHOTS.json OUTDIR [--samples 24] [--scale 1.0] [--frames A-B] [--only hook,ending]

One optics bench, rendered in Cycles: a lit candle, and a cut-away eye (clear shell, glass lens with real refraction,
curved retina at the back). Glowing rays from the flame's tip (gold) and base (cyan) cross in the lens, so the flame
lands on the retina upside down and mirrored; when the flame leans left its image leans right. In the goggles shots a
glass inverting prism slides in front of the eye and the rays cross a second time, so the retinal image turns upright.
The image on the retina is the same flame model (shape, flicker, lean), projected with the thin-lens magnification.

Every 3D shot is kind "bench" with its own camera path (keys of [t, loc, target, lens]) and prism state.
Writes OUTDIR/f_####.png (global frame numbers; skips existing) and OUTDIR/overlay.json (label anchors)."""
import json
import math
import os
import sys

import bpy  # noqa: I001
import bmesh
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from flame import flame_state, retina_image  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
shots_path, outdir = args[0], args[1]
opt = {args[i][2:]: args[i + 1] for i in range(2, len(args) - 1, 2)}
SAMPLES = int(opt.get("samples", 24))
SCALE = float(opt.get("scale", 1.0))
FR = [int(x) for x in opt["frames"].split("-")] if opt.get("frames") else None
ONLY = set(opt["only"].split(",")) if opt.get("only") else None
cfg = json.load(open(shots_path))
FPS = cfg["fps"]
os.makedirs(outdir, exist_ok=True)
TMP = os.path.join(outdir, "_ret")
os.makedirs(TMP, exist_ok=True)

AX = 2.1                 # optical axis height
FLAME_BASE, FLAME_H = 1.55, 1.15
LENS_Y = 7.05
CANDLE_Y = 3.9
TABLE_Z = -1.0
EYE_C = Vector((0.0, 9.55, AX))
EYE_R = 2.55
RET_Y = EYE_C.y + EYE_R  # back pole
DO = LENS_Y - CANDLE_Y
DI = RET_Y - 0.02 - LENS_Y
MAG = -DI / DO           # thin-lens magnification (negative: inverted)
PRISM_Y = 5.45


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, t):
    return a * (1 - t) + b * t


def vlerp(a, b, t):
    return Vector(a).lerp(Vector(b), t)


# ------------------------------------------------------------------ scene basics
def base_scene(samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.03
    sc.cycles.max_bounces = int(opt.get("mb", 8))
    sc.cycles.diffuse_bounces = 1
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = int(opt.get("tb", 6))
    sc.cycles.transparent_max_bounces = 12
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 1.0
    sc.cycles.volume_step_rate = float(opt.get("vstep", 1.0))
    sc.cycles.volume_max_steps = 256
    sc.render.resolution_x = int(1080 * SCALE)
    sc.render.resolution_y = int(1920 * SCALE)
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    return sc


def add_camera(sc, lens):
    cam = bpy.data.cameras.new("cam")
    cam.lens = lens
    cam.sensor_fit = "VERTICAL"
    cam.sensor_height = 36
    cam.clip_start = 0.01
    cam.clip_end = 500
    cam.dof.use_dof = opt.get("dof", "1") == "1"
    cam.dof.aperture_fstop = 2.8
    co = bpy.data.objects.new("cam", cam)
    sc.collection.objects.link(co)
    sc.camera = co
    return co


def look_at(obj, loc, tgt):
    obj.location = Vector(loc)
    d = Vector(tgt) - Vector(loc)
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree


def emis_mat(name, color, strength):
    m, nt = new_mat(name)
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.name = "em"
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def glass_mat(name, ior=1.5, rough=0.0, tint=(1, 1, 1)):
    m, nt = new_mat(name)
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*tint, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["IOR"].default_value = ior
    b.inputs["Transmission Weight"].default_value = 1.0
    return m


def cylinder(name, mat, verts=10):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=1.0, depth=1.0)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(mat)
    return o


def place_segment(o, a, b, r):
    a, b = Vector(a), Vector(b)
    d = b - a
    L = max(d.length, 1e-5)
    o.location = (a + b) / 2
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    o.scale = (r, r, L)


def proj(sc, cam, p):
    bpy.context.view_layer.update()
    v = world_to_camera_view(sc, cam, Vector(p))
    return [round(v.x * 1080, 1), round((1 - v.y) * 1920, 1), round(v.z, 3)]


# ------------------------------------------------------------------ the bench
def world_dark(sc):
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.010, 0.013, 0.022, 1)
    bg.inputs[1].default_value = 1.0


def make_table():
    bpy.ops.mesh.primitive_plane_add(size=1)
    p = bpy.context.active_object
    p.scale = (60, 80, 1)
    p.location = (0, 6, TABLE_Z)
    m, nt = new_mat("table")
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.012, 0.012, 0.014, 1)
    b.inputs["Roughness"].default_value = 0.22
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.0
    nz.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.16
    mr.inputs["To Max"].default_value = 0.34
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
    p.data.materials.append(m)
    return p


def make_candle():
    hgt = FLAME_BASE - 0.12 - TABLE_Z
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.42, depth=hgt)
    c = bpy.context.active_object
    c.location = (0, CANDLE_Y, TABLE_Z + hgt / 2)
    bpy.ops.object.shade_smooth()
    bev = c.modifiers.new("bev", "BEVEL")
    bev.width = 0.05
    bev.segments = 4
    m, nt = new_mat("wax")
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.82, 0.74, 0.60, 1)
    b.inputs["Roughness"].default_value = 0.45
    b.inputs["Subsurface Weight"].default_value = float(opt.get("sss", 0.5))
    b.inputs["Subsurface Radius"].default_value = (0.6, 0.35, 0.2)
    b.inputs["Subsurface Scale"].default_value = 0.25
    c.data.materials.append(m)
    # wick
    w = cylinder("wick", emis_mat("wick", (0.02, 0.01, 0.005), 1.0), verts=8)
    place_segment(w, (0, CANDLE_Y, FLAME_BASE - 0.13), (0, CANDLE_Y, FLAME_BASE + 0.12), 0.018)
    tipm = emis_mat("wicktip", (1.0, 0.35, 0.08), 6.0)
    t = cylinder("wicktip", tipm, verts=8)
    place_segment(t, (0, CANDLE_Y, FLAME_BASE + 0.08), (0, CANDLE_Y, FLAME_BASE + 0.13), 0.02)
    return c


def flame_shell(name, rscale, hscale, color, strength):
    """teardrop volume: emission-only volume shell."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=1.0)
    o = bpy.context.active_object
    o.name = name
    me = o.data
    for v in me.vertices:
        z = v.co.z               # -1..1
        u = (z + 1) / 2          # 0 bottom .. 1 top
        prof = 2.35 * math.sqrt(max(0.0, u)) * max(0.0, 1 - u) ** 0.85
        v.co.x *= prof / max(1e-3, math.sqrt(max(1e-6, 1 - z * z)))
        v.co.y *= prof / max(1e-3, math.sqrt(max(1e-6, 1 - z * z)))
        v.co.z = u
    bpy.ops.object.shade_smooth()
    o.scale = (rscale, rscale, hscale)
    m, nt = new_mat(name + "m")
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.name = "em"
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = strength
    # fade emission towards the top of the shell (object Z 0..1)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.35
    mr.inputs["From Max"].default_value = 1.0
    mr.inputs["To Min"].default_value = 1.0
    mr.inputs["To Max"].default_value = 0.15
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.name = "nz"
    nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value = 2.5
    nz.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(mr.outputs["Result"], mul.inputs[0])
    nm = nt.nodes.new("ShaderNodeMapRange")
    nm.inputs["To Min"].default_value = 0.6
    nm.inputs["To Max"].default_value = 1.3
    nt.links.new(nz.outputs["Fac"], nm.inputs["Value"])
    nt.links.new(nm.outputs["Result"], mul.inputs[1])
    mul2 = nt.nodes.new("ShaderNodeMath")
    mul2.operation = "MULTIPLY"
    mul2.name = "str"
    mul2.inputs[1].default_value = strength
    nt.links.new(mul.outputs[0], mul2.inputs[0])
    nt.links.new(mul2.outputs[0], em.inputs["Strength"])
    nt.links.new(em.outputs[0], out.inputs["Volume"])
    o.data.materials.append(m)
    return o, m


SHELLS = [(0.30 * (1 - 0.62 * q), 1.0 - 0.42 * q,
           (1.0, 0.40 + 0.55 * q, 0.08 + 0.72 * q ** 1.5), 3.0 + 9.0 * q ** 2) for q in np.linspace(0, 1, 8)]


def make_flame():
    shells = [flame_shell(f"fl{k}", rs, hs, col, stg) for k, (rs, hs, col, stg) in enumerate(SHELLS)]
    # blue base
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.0)
    b = bpy.context.active_object
    b.scale = (0.12, 0.12, 0.07)
    bm = emis_mat("blue", (0.15, 0.35, 1.0), 0.0)
    nt = bm.node_tree
    out = nt.nodes["Material Output"]
    em = nt.nodes["em"]
    em.inputs["Strength"].default_value = 5.0
    for lk in list(nt.links):
        nt.links.remove(lk)
    nt.links.new(em.outputs[0], out.inputs["Volume"])
    b.data.materials.append(bm)
    # warm light from the flame
    ld = bpy.data.lights.new("fl_light", "POINT")
    ld.energy = 60.0
    ld.color = (1.0, 0.62, 0.30)
    ld.shadow_soft_size = 0.25
    lo = bpy.data.objects.new("fl_light", ld)
    bpy.context.scene.collection.objects.link(lo)
    return {"shells": shells, "blue": b, "light": lo}


def set_flame(F, st):
    """st: dict with lean (x offset of tip), scale, t."""
    base = Vector((0, CANDLE_Y, FLAME_BASE))
    for (o, m), (rs, hs, _c, _s) in zip(F["shells"], SHELLS):
        o.location = base + Vector((0, 0, 0.0 + (1.0 - hs) * 0.10))
        o.scale = (rs * st["w"], rs * st["w"], FLAME_H * hs * st["h"])
        # lean: shear by rotating around the base a little
        o.rotation_euler = (0, math.atan2(st["lean"], FLAME_H) * 1.0, 0)
        m.node_tree.nodes["nz"].inputs["W"].default_value = st["t"] * 1.7
    F["blue"].location = base + Vector((0, 0, 0.05))
    F["light"].location = base + Vector((st["lean"] * 0.4, 0, 0.45))
    F["light"].data.energy = 60.0 * st["b"]


def flame_points(st):
    tip = Vector((st["lean"], CANDLE_Y, FLAME_BASE + FLAME_H * st["h"] * 0.97))
    base = Vector((0, CANDLE_Y, FLAME_BASE + 0.06))
    return tip, base


def make_eye():
    R = EYE_R
    # clear shell, cut away on the -x side (facing the camera), with a pupil opening at the front
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=64, radius=R)
    rot = __import__("mathutils").Matrix.Rotation(math.radians(90), 4, "X")
    bmesh.ops.transform(bm, matrix=rot, verts=bm.verts)          # poles along Y
    kill = [f for f in bm.faces if f.calc_center_median().x > 0.02
            or (f.calc_center_median().y < -R * 0.93)]
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    me = bpy.data.meshes.new("shell")
    bm.to_mesh(me)
    bm.free()
    sh = bpy.data.objects.new("shell", me)
    bpy.context.scene.collection.objects.link(sh)
    sh.location = EYE_C
    for p in me.polygons:
        p.use_smooth = True
    sol = sh.modifiers.new("sol", "SOLIDIFY")
    sol.thickness = 0.05
    m, nt = new_mat("shellm")
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    gl = nt.nodes.new("ShaderNodeBsdfGlass")
    gl.inputs["IOR"].default_value = 1.34
    gl.inputs["Roughness"].default_value = 0.05
    gl.inputs["Color"].default_value = (0.92, 0.96, 1.0, 1)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    fr = nt.nodes.new("ShaderNodeLayerWeight")
    fr.inputs["Blend"].default_value = 0.25
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fr.outputs["Facing"], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(gl.outputs[0], mx.inputs[2])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.45, 0.70, 1.0, 1)
    fr2 = nt.nodes.new("ShaderNodeLayerWeight")
    fr2.inputs["Blend"].default_value = 0.08
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 3.0
    nt.links.new(fr2.outputs["Facing"], pw.inputs[0])
    sm = nt.nodes.new("ShaderNodeMath")
    sm.operation = "MULTIPLY"
    sm.inputs[1].default_value = 0.6
    nt.links.new(pw.outputs[0], sm.inputs[0])
    nt.links.new(sm.outputs[0], em.inputs["Strength"])
    ad = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(mx.outputs[0], ad.inputs[0])
    nt.links.new(em.outputs[0], ad.inputs[1])
    nt.links.new(ad.outputs[0], out.inputs["Surface"])
    sh.data.materials.append(m)
    # glowing rim along the cut
    rim = bpy.data.meshes.new("rim")
    bmr = bmesh.new()
    N = 160
    vs = []
    for k in range(N):
        a = 2 * math.pi * k / N
        y, z = R * math.cos(a), R * math.sin(a)
        if y < -R * 0.93:
            continue
        vs.append(bmr.verts.new((0.0, y, z)))
    for a_, b_ in zip(vs[:-1], vs[1:]):
        bmr.edges.new((a_, b_))
    bmr.to_mesh(rim)
    bmr.free()
    ro = bpy.data.objects.new("rim", rim)
    bpy.context.scene.collection.objects.link(ro)
    ro.location = EYE_C
    sk = ro.modifiers.new("sk", "SKIN")
    ro.data.skin_vertices[0].data.foreach_set("radius", [0.011, 0.011] * len(rim.vertices))
    ro.data.materials.append(emis_mat("rimm", (0.45, 0.72, 1.0), 1.1))
    _ = sk
    # retina: back cap (inner surface) with UVs = world (x, z) so the projected image maps linearly
    bmc = bmesh.new()
    rr = R - 0.03
    span = R * 0.86
    NR, NA = 60, 160
    uvl = bmc.loops.layers.uv.new()
    rings = []
    for i in range(NR + 1):
        rad = span * i / NR
        ring = []
        for j in range(NA if i else 1):
            a = 2 * math.pi * j / NA
            x, z = rad * math.cos(a), rad * math.sin(a)
            y = math.sqrt(max(0.0, rr * rr - x * x - z * z))
            ring.append(bmc.verts.new((x, y, z)))
        rings.append(ring)
    def uvset(f):
        for lp in f.loops:
            co = lp.vert.co
            lp[uvl].uv = ((co.x + span) / (2 * span), (co.z + span) / (2 * span))
    for j in range(NA):
        uvset(bmc.faces.new((rings[0][0], rings[1][j], rings[1][(j + 1) % NA])))
    for i in range(1, NR):
        for j in range(NA):
            uvset(bmc.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][(j + 1) % NA], rings[i][(j + 1) % NA])))
    bmesh.ops.reverse_faces(bmc, faces=bmc.faces)
    rme = bpy.data.meshes.new("retina")
    bmc.to_mesh(rme)
    bmc.free()
    ret = bpy.data.objects.new("retina", rme)
    bpy.context.scene.collection.objects.link(ret)
    ret.location = EYE_C
    for p in rme.polygons:
        p.use_smooth = True
    m, nt = new_mat("retm")
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.32, 0.07, 0.035, 1)
    b.inputs["Roughness"].default_value = 0.55
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 260.0
    nt.links.new(tc.outputs["UV"], vo.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.6
    mr.inputs["To Max"].default_value = 1.0
    nt.links.new(vo.outputs["Distance"], mr.inputs["Value"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 1.0
    mix.inputs[6].default_value = (0.32, 0.07, 0.035, 1)
    vs = nt.nodes.new("ShaderNodeVectorMath")
    vs.operation = "SUBTRACT"
    vs.inputs[1].default_value = (0.5, 0.5, 0.0)
    nt.links.new(tc.outputs["UV"], vs.inputs[0])
    vl = nt.nodes.new("ShaderNodeVectorMath")
    vl.operation = "LENGTH"
    nt.links.new(vs.outputs[0], vl.inputs[0])
    rf = nt.nodes.new("ShaderNodeMapRange")
    rf.inputs["From Min"].default_value = 0.30
    rf.inputs["From Max"].default_value = 0.50
    rf.inputs["To Min"].default_value = 1.0
    rf.inputs["To Max"].default_value = 0.12
    nt.links.new(vl.outputs["Value"], rf.inputs["Value"])
    mm = nt.nodes.new("ShaderNodeMath")
    mm.operation = "MULTIPLY"
    nt.links.new(mr.outputs["Result"], mm.inputs[0])
    nt.links.new(rf.outputs["Result"], mm.inputs[1])
    nt.links.new(mm.outputs[0], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    img = bpy.data.images.new("retimg", 512, 512)
    it = nt.nodes.new("ShaderNodeTexImage")
    it.name = "img"
    it.image = img
    it.extension = "CLIP"
    nt.links.new(tc.outputs["UV"], it.inputs["Vector"])
    nt.links.new(it.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 9.0
    b.name = "bsdf"
    ret.data.materials.append(m)
    # lens: biconvex glass, in a thin dark ring
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=1.0)
    ln = bpy.context.active_object
    ln.scale = (0.78, 0.17, 0.78)
    ln.location = (0, LENS_Y, AX)
    bpy.ops.object.shade_smooth()
    ln.data.materials.append(glass_mat("lensm", 1.42, 0.0, (0.97, 0.99, 1.0)))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.80, minor_radius=0.014, major_segments=96, minor_segments=12)
    tor = bpy.context.active_object
    tor.rotation_euler = (math.radians(90), 0, 0)
    tor.location = (0, LENS_Y, AX)
    tor.data.materials.append(emis_mat("lensring", (0.45, 0.72, 1.0), 0.9))
    return {"shell": sh, "ret": ret, "img": img, "lens": ln, "span": span}


def make_prism():
    """Dove-type inverting prism (trapezoid block), slides in from above."""
    bm = bmesh.new()
    L, h, w = 1.5, 0.72, 0.72      # length along Y, half height, half width
    top_in = 0.42
    pts = [(-L / 2, -h), (L / 2, -h), (L / 2 - top_in, h), (-L / 2 + top_in, h)]
    vs = []
    for x in (-w, w):
        for (y, z) in pts:
            vs.append(bm.verts.new((x, y, z)))
    bm.faces.new(vs[0:4])
    bm.faces.new(vs[4:8][::-1])
    for k in range(4):
        a, b = k, (k + 1) % 4
        bm.faces.new((vs[a], vs[b], vs[b + 4], vs[a + 4]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("prism")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("prism", me)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = (0, 0, 0)
    o.data.materials.append(glass_mat("prismm", 1.5, 0.02, (0.93, 0.97, 1.0)))
    # frame edges glow a little so the block reads on black
    ed = bpy.data.objects.new("prism_edges", me.copy())
    bpy.context.scene.collection.objects.link(ed)
    wf = ed.modifiers.new("wf", "WIREFRAME")
    wf.thickness = 0.018
    ed.data.materials.clear()
    ed.data.materials.append(emis_mat("prismedge", (0.55, 0.80, 1.0), 1.4))
    return {"o": o, "e": ed}


def ray_mat(name, col, s):
    return emis_mat(name, col, s)


def setup_bench(sh):
    sc = base_scene(SAMPLES)
    world_dark(sc)
    cam = add_camera(sc, 30)
    make_table()
    make_candle()
    F = make_flame()
    E = make_eye()
    P = make_prism()
    # soft cool key from above-left so the candle/eye read on black
    ar = bpy.data.lights.new("key", "AREA")
    ar.energy = 180.0
    ar.size = 6.0
    ar.color = (0.65, 0.75, 1.0)
    ak = bpy.data.objects.new("key", ar)
    sc.collection.objects.link(ak)
    look_at(ak, (6, 3, 9), (0, 6, 1))
    gm = ray_mat("rg", (1.0, 0.55, 0.12), 2.6)
    cm = ray_mat("rc", (0.15, 0.65, 1.0), 2.6)
    rays = {"tip": [[cylinder(f"t{k}{s}", gm, 8) for s in range(3)] for k in range(3)],
            "base": [[cylinder(f"b{k}{s}", cm, 8) for s in range(3)] for k in range(3)]}
    return {"sc": sc, "cam": cam, "F": F, "E": E, "P": P, "rays": rays, "gm": gm, "cm": cm}


def cam_at(keys, ts):
    """keys: [[t, loc, tgt, lens], ...] eased piecewise."""
    if ts <= keys[0][0]:
        k = keys[0]
        return Vector(k[1]), Vector(k[2]), k[3]
    for a, b in zip(keys[:-1], keys[1:]):
        if ts <= b[0]:
            u = ease((ts - a[0]) / max(1e-6, b[0] - a[0]))
            return vlerp(a[1], b[1], u), vlerp(a[2], b[2], u), lerp(a[3], b[3], u)
    k = keys[-1]
    return Vector(k[1]), Vector(k[2]), k[3]


def retina_point(x, z):
    """world point on the retina for image-plane offsets (x, z) from the axis."""
    rr = EYE_R - 0.03
    y = math.sqrt(max(0.0, rr * rr - x * x - z * z))
    return EYE_C + Vector((x, y, z))


def frame_bench(S, i, n, D, sh, gi):
    ts = i / FPS
    tg = gi / FPS                                   # global time: flame flicker is continuous across cuts
    st = flame_state(tg, sh.get("lean", "calm"), ts, D)
    set_flame(S["F"], st)
    tip, base = flame_points(st)
    # prism state: 0 = out (above, hidden), 1 = in place
    pv = sh.get("prism", 0)
    if isinstance(pv, list):                        # [t0, t1, from, to]
        pu = lerp(pv[2], pv[3], ease((ts - pv[0]) / max(1e-6, pv[1] - pv[0])))
    else:
        pu = float(pv)
    inv = pu > 0.98
    py = AX + lerp(4.5, 0.0, ease(pu))
    for o in (S["P"]["o"], S["P"]["e"]):
        o.location = (0, PRISM_Y, py)
        o.hide_render = pu < 0.02
    # image: thin lens; with the prism in, the prism flips vertically first (source seen upside down)
    sgn_z = -1.0 if inv else 1.0
    def img_of(p):
        dz = (p.z - AX) * sgn_z
        return Vector((p.x * MAG, 0, dz * MAG))
    it, ib = img_of(tip), img_of(base)
    Rt, Rb = retina_point(it.x, it.z), retina_point(ib.x, ib.z)
    hs = [-0.52, 0.0, 0.52]
    show_rays = sh.get("rays", 1.0)
    ray_u = ease((ts - sh.get("rays_t0", -1)) / 0.8) * show_rays if "rays_t0" in sh else show_rays
    for key, P0, R1, col in (("tip", tip, Rt, S["gm"]), ("base", base, Rb, S["cm"])):
        for k, h in enumerate(hs):
            L = Vector((0, LENS_Y, AX + h))
            segs = []
            if inv and pu > 0.98:
                # source -> prism entry (same height) -> crosses inside -> exit at mirrored height -> lens
                e1 = Vector((P0.x * 0.6, PRISM_Y - 0.75, lerp(P0.z, AX + h * 0.55, 0.5)))
                e2 = Vector((P0.x * 0.35, PRISM_Y + 0.75, 2 * AX - e1.z))
                segs = [(P0, e1), (e1, e2), (e2, L), (L, R1)]
            else:
                segs = [(P0, L), (L, R1)]
            objs = S["rays"][key][k]
            for s, o in enumerate(objs):
                if s < len(segs) and ray_u > 0.01:
                    a, b = segs[s]
                    place_segment(o, a, b, 0.0075)
                    o.hide_render = False
                else:
                    o.hide_render = True
    for m in (S["gm"], S["cm"]):
        m.node_tree.nodes["em"].inputs["Strength"].default_value = 2.6 * ray_u
    # retina picture (same flame model, projected)
    img = retina_image(st, MAG, inv, S["E"]["span"], 768)
    pth = os.path.join(TMP, f"r_{gi:04d}.png")
    img.save(pth)
    S["E"]["img"].filepath = pth
    S["E"]["img"].source = "FILE"
    S["E"]["img"].reload()
    nt = S["E"]["ret"].data.materials[0].node_tree
    nt.nodes["img"].image = S["E"]["img"]
    # camera
    loc, tgt, lens = cam_at(sh["cam"], ts)
    look_at(S["cam"], loc, tgt)
    S["cam"].data.lens = lens
    S["cam"].data.dof.focus_distance = (Vector(sh.get("focus", tgt)) - loc).length
    S["cam"].data.dof.aperture_fstop = sh.get("fstop", 4.0)
    sc = S["sc"]
    return {"tip": proj(sc, S["cam"], tip), "base": proj(sc, S["cam"], base),
            "itip": proj(sc, S["cam"], Rt), "ibase": proj(sc, S["cam"], Rb),
            "lens": proj(sc, S["cam"], (0, LENS_Y, AX + 0.9)),
            "ret": proj(sc, S["cam"], retina_point(0, 0.95)),
            "prism": proj(sc, S["cam"], (0, PRISM_Y, py + 0.95)), "pu": round(pu, 3),
            "lean": round(st["lean"], 3)}


KINDS = {"bench": (setup_bench, frame_bench)}

if __name__ == "__main__":
    ov_path = os.path.join(outdir, "overlay.json")
    overlay = json.load(open(ov_path)) if os.path.exists(ov_path) else {}
    gi0 = 0
    for sh in cfg["shots"]:
        n = int(round(sh["dur"] * FPS))
        k = sh["kind"]
        if k not in KINDS:
            gi0 += n
            continue
        step = int(opt.get("step", 1))
        todo = [i for i in range(0, n, step)
                if (not FR or FR[0] <= gi0 + i <= FR[1]) and (not ONLY or sh["name"] in ONLY)
                and not os.path.exists(os.path.join(outdir, f"f_{gi0 + i:04d}.png"))]
        if todo:
            setup, frame = KINDS[k]
            S = setup(sh)
            sc = S["sc"]
            for i in todo:
                gi = gi0 + i
                info = frame(S, i, n, sh["dur"], sh, gi)
                overlay[str(gi)] = info
                sc.render.filepath = os.path.join(outdir, f"f_{gi:04d}.png")
                bpy.ops.render.render(write_still=True)
                print("frame", gi, sh["name"], flush=True)
                json.dump(overlay, open(ov_path, "w"))
        gi0 += n
    print("render done")
