#!/usr/bin/env python3
"""3D pillar comparison renderer, v2 (long-form, readable pacing). Blender via the bpy module, Cycles on CPU.

Each entity is a navy-and-gold pillar whose height is proportional to its value, with a label panel on its front and a
framed photo card on top that always turns to face the camera. A hazy city skyline sits far behind the row.
The camera eases into a slow drift at each pillar for `hold` seconds (labels sharp and readable), glides to the next in
`move` seconds, and for the final entity arrives low, tilts up to the top, then pulls back down the whole row.

Config (JSON): entities[{label,value,value_text,sub,flag,photo, hold?}], unit_per_value, fps, aspect ("16:9"|"9:16"),
hold (default seconds per pillar), move, intro_sec, final {tilt, look, wide, outro}.
  python3 pillars3d_v2.py CONFIG.json OUTDIR [--frames A-B] [--scale 1] [--samples 10] [--step N]
--step N renders every Nth frame (for previews). Writes OUTDIR/f_####.png. Run make_labels.py first."""
import json
import math
import os
import random
import sys

import bpy

args = sys.argv[1:]
cfg_path, outdir = args[0], args[1]
opt = {args[i][2:]: args[i + 1] for i in range(2, len(args) - 1, 2)}
cfg = json.load(open(cfg_path))
base = os.path.dirname(os.path.abspath(cfg_path))
E = cfg["entities"]
U = cfg["unit_per_value"]
FPS = cfg.get("fps", 30)
LAND = cfg.get("aspect", "16:9") == "16:9"
GAP = cfg.get("gap", 3.0)
DOWN = cfg.get("direction", "up") == "down"   # pillars hang from a water surface; camera dives
SGN = -1.0 if DOWN else 1.0
W = D = cfg.get("width", 1.4)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = int(opt.get("samples", 10))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.cycles.transmission_bounces = 0
sc.cycles.transparent_max_bounces = 4
sc.render.resolution_x, sc.render.resolution_y = (1920, 1080) if LAND else (1080, 1920)
sc.render.resolution_percentage = int(float(opt.get("scale", 1)) * 100)
sc.render.fps = FPS
sc.view_settings.view_transform = "Standard"
sc.view_settings.exposure = cfg.get("exposure", -0.15)
sc.render.image_settings.file_format = "PNG"
sc.frame_step = int(opt.get("step", 1))


def principled(name, color, rough=0.5, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m


def hazed(name, color, haze, near, far, rough=0.6):
    """Diffuse material that fades into the haze colour with camera distance (cheap aerial perspective)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    cam = nt.nodes.new("ShaderNodeCameraData")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = near, far
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = color
    mix.inputs["B"].default_value = haze
    nt.links.new(cam.outputs["View Distance"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    nt.links.new(mix.outputs["Result"], b.inputs["Emission Color"])
    ms = nt.nodes.new("ShaderNodeMath")
    ms.operation, ms.inputs[1].default_value = "MULTIPLY", 0.55
    nt.links.new(mr.outputs["Result"], ms.inputs[0])
    nt.links.new(ms.outputs[0], b.inputs["Emission Strength"])
    return m


def silhouette(name, near_col, far_col, near, far):
    """Unlit city silhouette that fades from near_col to far_col with distance (atmospheric depth)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    cam = nt.nodes.new("ShaderNodeCameraData")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = near, far
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value, mix.inputs["B"].default_value = near_col, far_col
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(cam.outputs["View Distance"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def emis(name, img, alpha=False, strength=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(img)
    tex.extension = "CLIP"
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    if alpha:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(tex.outputs["Alpha"], mix.inputs["Fac"])
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
    else:
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def box(loc, scale, material, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.scale = scale
    o.data.materials.append(material)
    if bevel:
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments = bevel, 2
    return o


def plane(loc, rot, w, h, material):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = (w, h, 1)
    o.data.materials.append(material)
    return o


# ---------- world: warm late-afternoon sky ----------
HAZE = tuple(cfg.get("haze", (0.52, 0.58, 0.68, 1.0)))
if DOWN:
    world = bpy.data.worlds.new("w")
    sc.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = tuple(cfg.get("water", (0.004, 0.016, 0.035, 1)))
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(20), 0, math.radians(-30)))
    sun = bpy.context.object.data
    sun.energy, sun.color = 2.6, (0.75, 0.9, 1.0)
    n = len(E)
    row_len = (n - 1) * GAP
    surf = bpy.data.materials.new("surface")
    surf.use_nodes = True
    nt = surf.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    o_ = nt.nodes.new("ShaderNodeOutputMaterial")
    em_ = nt.nodes.new("ShaderNodeEmission")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.35
    noise.inputs["Detail"].default_value = 6
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.10, 0.32, 0.45, 1)
    ramp.color_ramp.elements[1].color = (0.45, 0.78, 0.92, 1)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em_.inputs["Color"])
    em_.inputs["Strength"].default_value = 0.9
    camd = nt.nodes.new("ShaderNodeCameraData")
    fade = nt.nodes.new("ShaderNodeMapRange")
    fade.inputs["From Min"].default_value, fade.inputs["From Max"].default_value = 12, 70
    tr_ = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx_ = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(camd.outputs["View Distance"], fade.inputs["Value"])
    nt.links.new(fade.outputs["Result"], mx_.inputs["Fac"])          # far away -> transparent (fades into the deep)
    nt.links.new(em_.outputs[0], mx_.inputs[1])
    nt.links.new(tr_.outputs[0], mx_.inputs[2])
    nt.links.new(mx_.outputs[0], o_.inputs["Surface"])
    bpy.ops.mesh.primitive_plane_add(size=3000, location=(row_len / 2, 0, 0.0))
    so = bpy.context.object
    so.data.materials.append(surf)
    so.visible_shadow = False
    # marine snow: small glowing specks along the dive path
    snow = bpy.data.materials.new("snow")
    snow.use_nodes = True
    nt = snow.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    o_ = nt.nodes.new("ShaderNodeOutputMaterial")
    em_ = nt.nodes.new("ShaderNodeEmission")
    em_.inputs["Color"].default_value = (0.7, 0.85, 1.0, 1)
    em_.inputs["Strength"].default_value = 1.4
    nt.links.new(em_.outputs[0], o_.inputs["Surface"])
    deepest = max(e["value"] for e in E) * U
    rs = random.Random(5)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.012, location=(0, 0, -1))
    speck = bpy.context.object
    speck.data.materials.append(snow)
    speck.visible_shadow = False
    for _ in range(int(cfg.get("snow", 2500))):
        c_ = speck.copy()
        c_.location = (rs.uniform(-12, row_len + 6), rs.uniform(-14, 6), -rs.uniform(0.3, deepest + 4))
        sc.collection.objects.link(c_)
else:
    world = bpy.data.worlds.new("w")
    sc.world = world
    world.use_nodes = True
    sky = world.node_tree.nodes.new("ShaderNodeTexSky")
    for k, v in (("sky_type", "MULTIPLE_SCATTERING"), ("sun_elevation", math.radians(cfg.get("sun_elev", 18))),
                 ("sun_rotation", math.radians(205)), ("air_density", 1.3), ("dust_density", 2.5)):
        if hasattr(sky, k):
            setattr(sky, k, v)
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Strength"].default_value = cfg.get("sky_strength", 0.13)
    world.node_tree.links.new(sky.outputs["Color"], bg.inputs["Color"])
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(58), 0, math.radians(-38)))
    sun = bpy.context.object.data
    sun.energy, sun.color, sun.angle = 3.4, (1.0, 0.85, 0.66), math.radians(2.5)

    n = len(E)
    row_len = (n - 1) * GAP
    # ---------- ground: dark plaza that fades to haze ----------
    g = hazed("ground", (0.03, 0.033, 0.045, 1), HAZE, 60, 1400, rough=0.3)
    bpy.ops.mesh.primitive_plane_add(size=5000, location=(row_len / 2, 0, 0))
    bpy.context.object.data.materials.append(g)
    # ---------- distant skyline (procedural blocks, hazed) ----------
    rnd = random.Random(11)
    city = silhouette("city", (0.16, 0.20, 0.29, 1), (0.42, 0.50, 0.63, 1), 300, 900)
    for layer, (dmin, dmax, hs) in enumerate(((330, 420, 1.0), (450, 600, 1.4), (650, 850, 1.9))):
        x = -500.0
        while x < row_len + 600:
            w = rnd.uniform(6, 18) * hs
            cluster = math.exp(-((x - row_len * 0.7) / 260.0) ** 2)            # a downtown cluster behind the row
            h = (rnd.uniform(5, 16) + cluster * rnd.uniform(10, 45)) * hs
            box((x, rnd.uniform(dmin, dmax), h / 2), (w, rnd.uniform(6, 16), h), city)
            x += w + rnd.uniform(0.5, 4) * hs

# ---------- pillars ----------
pillar_m = (hazed("pillar", tuple(cfg.get("pillar", (0.05, 0.11, 0.16, 1))), tuple(cfg.get("water", (0.004, 0.016, 0.035, 1))), 30, 260, rough=0.4)
            if DOWN else principled("pillar", (0.004, 0.010, 0.060, 1), rough=0.42, metal=0.0))
gold_m = principled("gold", (1.0, 0.68, 0.16, 1), rough=0.22, metal=1.0)
plinth_m = principled("plinth", (0.05, 0.055, 0.07, 1), rough=0.5)
cam_obj = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam_obj)
sc.camera = cam_obj
cam_obj.data.lens = cfg.get("lens", 35 if LAND else 32)
for i, e in enumerate(E):
    h = e["value"] * U
    x = i * GAP
    box((x, 0, SGN * 0.06), (W + 0.5, D + 0.5, 0.12), plinth_m, bevel=0.02)
    box((x, 0, SGN * h / 2), (W, D, h), pillar_m, bevel=0.025)
    for sx in (-1, 1):  # gold corner trims on the front edges
        box((x + sx * (W / 2 - 0.012), -D / 2 + 0.012, SGN * h / 2), (0.035, 0.035, h), gold_m)
    box((x, 0, SGN * (h + 0.04)), (W + 0.08, D + 0.08, 0.08), gold_m, bevel=0.01)
    pw = W * 0.94
    ph = pw * 520 / 640
    plane((x, -D / 2 - 0.006, SGN * (h - ph / 2 - 0.16)), (math.radians(90), 0, 0), pw, ph,
          emis(f"pm{i}", os.path.join(base, "tex", f"panel_{i}.png"), alpha=True))
    cp = os.path.join(base, "tex", f"card_{i}.jpg")
    if os.path.exists(cp):
        cw = W * 0.82
        chh = cw * 880 / 640
        holder = bpy.data.objects.new(f"ch{i}", None)
        sc.collection.objects.link(holder)
        holder.location = (x, 0, SGN * (h + 0.09 + chh / 2))
        c = holder.constraints.new("LOCKED_TRACK")  # card turns to face the camera, stays upright
        c.target, c.track_axis, c.lock_axis = cam_obj, "TRACK_NEGATIVE_Y", "LOCK_Z"
        card = plane((0, 0, 0), (math.radians(90), 0, math.radians(180)), cw, chh,
                     emis(f"cm{i}", cp))
        card.parent = holder
        frame = box((0, 0.004, 0), (cw + 0.06, 0.006, chh + 0.06), gold_m)
        frame.parent = holder

# ---------- ghost pillar (e.g. under construction): translucent glass with gold edges ----------
G = cfg.get("ghost")
if G:
    gm = bpy.data.materials.new("ghost")
    gm.use_nodes = True
    nt = gm.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.55, 0.75, 1.0, 1)
    em.inputs["Strength"].default_value = 0.6
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = 0.22
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    gh = G["value"] * U
    gx = n * GAP + G.get("extra_gap", 0.6)
    rig = bpy.data.objects.new("ghost_rig", None)
    sc.collection.objects.link(rig)
    parts = [box((gx, 0, gh / 2), (W, D, gh), gm)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(box((gx + sx * W / 2, sy * D / 2, gh / 2), (0.03, 0.03, gh), gold_m))
    parts.append(box((gx, 0, gh), (W + 0.04, D + 0.04, 0.03), gold_m))
    pw = W * 0.94
    ph = pw * 520 / 640
    parts.append(plane((gx, -D / 2 - 0.006, gh - ph / 2 - 0.16), (math.radians(90), 0, 0), pw, ph,
                       emis("pmg", os.path.join(base, "tex", "panel_ghost.png"), alpha=True)))
    for o in parts:
        o.parent = rig

# ---------- camera path ----------
tgt = bpy.data.objects.new("tgt", None)
sc.collection.objects.link(tgt)
c = cam_obj.constraints.new("TRACK_TO")
c.target, c.track_axis, c.up_axis = tgt, "TRACK_NEGATIVE_Z", "UP_Y"
HOLD, MOVE = cfg.get("hold", 4.0), cfg.get("move", 1.4)
DX, DY = (2.8, -8.2) if LAND else (2.0, -5.6)   # camera offset from the pillar it is presenting
DRIFT = 0.35                                     # metres of slow drift while holding


def view(i, h, along=0.0, rise=0.0):
    x = i * GAP + along
    zc = h - min(0.14 * h - 0.35, 1.0)          # == h*0.86+0.35 for short pillars; capped for very tall ones
    return (x - DX, DY, zc + rise), (x + 0.7, 0, h - 0.15 + rise * 0.4)


keys = []
t = cfg.get("intro_sec", 0.0)
for i, e in enumerate(E[:-1]):
    h = e["value"] * U
    hold = e.get("hold", HOLD)
    dr = max(DRIFT, min(1.3, 0.055 * hold))      # longer holds drift further, so the shot keeps moving
    keys.append((t, *view(i, h, -dr / 2, -dr * 0.15)))
    keys.append((t + hold, *view(i, h, dr / 2, dr * 0.15)))
    t += hold + E[i + 1].get("move", MOVE)
fin = cfg.get("final", {})
xl = (n - 1) * GAP
h_prev, h_last = E[-2]["value"] * U, E[-1]["value"] * U
if DOWN:
    dr = max(DRIFT, min(1.3, 0.055 * fin.get("look", 6.0)))
    keys.append((t, *view(n - 1, h_last, -dr / 2, -dr * 0.15)))
    t += fin.get("look", 6.0)
    keys.append((t, *view(n - 1, h_last, dr / 2, dr * 0.15)))
    t += fin.get("wide", 3.5)
    h_mid = E[-2]["value"] * U
    zm = (h_mid + h_last) / 2 - 0.5
    keys.append((t, (xl - GAP * 1.6, DY * 3.5, zm), (xl - GAP * 1.6, 0, zm + 0.4)))      # pull back: deepest dives vs Kola
    t += fin.get("outro", 8.0)
    keys.append((t, (xl - GAP * 1.4, DY * 3.8, zm - 0.6), (xl - GAP * 1.5, 0, zm + 0.2)))
    top = h_last
elif fin.get("mode") == "present":   # very tall last pillar: frame its label like the others, then pull back to the whole row
    top = h_last
    dr = max(DRIFT, min(1.3, 0.055 * fin.get("look", 4.0)))
    keys.append((t, *view(n - 1, h_last, -dr / 2, -dr * 0.15)))
    t += fin.get("look", 4.0)
    keys.append((t, *view(n - 1, h_last, dr / 2, dr * 0.15)))
    t += fin.get("wide", 3.0)
    xm = xl / 2
    keys.append((t, (xm, -top * 1.05, top * 0.52), (xm, 0, top * 0.50)))
    t += fin.get("outro", 5.0)
    keys.append((t, (xm - 0.4, -top * 1.15, top * 0.55), (xm - 0.2, 0, top * 0.52)))
else:
    keys.append((t, (xl - DX * 0.35, DY * 0.82, h_prev * 0.62), (xl + 0.3, 0, h_prev * 0.70)))          # arrive low, top hidden
    t += fin.get("tilt", 2.2)
    keys.append((t, (xl - DX * 0.4, DY * 0.92, h_prev * 0.70), (xl + 0.2, 0, h_last - 0.5)))         # tilt up to the top
    t += fin.get("look", E[-1].get("hold", 4.0))
    keys.append((t, (xl - DX * 0.5, DY * 1.0, h_prev * 0.76), (xl + 0.2, 0, h_last - 0.45)))         # read it, drifting
    t += fin.get("wide", 3.0)
    top = max(h_last, cfg["ghost"]["value"] * U) if G else h_last
    if G:
        rise_a, rise_b = round((t - fin.get("wide", 3.0)) * FPS) + 1, round((t + 1.5) * FPS) + 1
        rig.location = (0, 0, -(top + 1.0))
        rig.keyframe_insert("location", frame=rise_a)
        rig.location = (0, 0, 0)
        rig.keyframe_insert("location", frame=rise_b)
    keys.append((t, (xl - GAP * 3.2, DY * 1.55, top * 0.42), (xl + GAP * 0.3, 0, top * 0.55)))                           # pull back down the row
    t += fin.get("outro", 5.0)
    keys.append((t, (xl - GAP * 4.0, DY * 1.75, top * 0.46), (xl + GAP * 0.2, 0, top * 0.56)))                         # slow drift (no freeze)
h0 = E[0]["value"] * U
pre = cfg.get("intro_sec", 0.0) + 1.0
c0, t0 = view(0, h0, -DRIFT / 2 - GAP * 0.6)
keys.insert(0, (cfg.get("intro_sec", 0.0) - pre, c0, t0))   # already moving at frame 1
if DOWN:
    bgc = sc.world.node_tree.nodes["Background"].inputs["Color"]
    deep_v = max(e["value"] for e in E) * U
    for tt, cl, tl in keys:
        fr = min(1.0, max(0.0, cl[2] / deep_v)) ** 0.5
        a_, b_ = (0.05, 0.20, 0.30), (0.002, 0.008, 0.02)
        bgc.default_value = tuple(a_[k] + (b_[k] - a_[k]) * fr for k in range(3)) + (1,)
        bgc.keyframe_insert("default_value", frame=round(tt * FPS) + 1)
keys = [(tt, (cl[0], cl[1], SGN * cl[2]), (tl[0], tl[1], SGN * tl[2])) for tt, cl, tl in keys]
for tt, cl, tl in keys:
    f = round(tt * FPS) + 1
    cam_obj.location = cl
    cam_obj.keyframe_insert("location", frame=f)
    tgt.location = tl
    tgt.keyframe_insert("location", frame=f)
end_f = round(t * FPS)
sc.frame_start, sc.frame_end = 1, end_f
if "frames" in opt:
    a, b = opt["frames"].split("-")
    sc.frame_start, sc.frame_end = int(a), int(b)
# segments: "hold" = slow drift (rendered sparsely, every SPARSE-th frame, then motion-interpolated); "move" = full rate
SPARSE = int(cfg.get("sparse", 6))
kf = [round(k[0] * FPS) + 1 for k in keys]
hold_pairs = set()
for j in range(1, len(keys) - 1, 2):
    if j + 1 < len(keys) - 4:   # pillar arrive/leave pairs (the finale is all full rate except its two drifts)
        hold_pairs.add((kf[j], kf[j + 1]))
hold_pairs.add((kf[-4], kf[-3]))   # reading the last pillar
hold_pairs.add((kf[-2], kf[-1]))   # final drift
segs, f = [], 1
for a, b in sorted(hold_pairs):
    a, b = max(a, 1), min(b, end_f)
    if a > f:
        segs.append(["move", f, a - 1])
    segs.append(["hold", a, b])
    f = b + 1
if f <= end_f:
    segs.append(["move", f, end_f])
json.dump({"end_frame": end_f, "fps": FPS, "sparse": SPARSE, "segments": segs}, open(os.path.join(base, "timeline.json"), "w"), indent=0)
want = []
for kind, a, b in segs:
    if kind == "move":
        want += list(range(a, b + 1))
    else:
        want += list(range(a, b + 1, SPARSE)) + [b]
want = sorted(set(x for x in want if sc.frame_start <= x <= sc.frame_end))
if "full" in opt:
    want = list(range(sc.frame_start, sc.frame_end + 1))
os.makedirs(outdir, exist_ok=True)
print("frames", sc.frame_start, sc.frame_end, "seconds", round(t, 1), "to render", len(want))
if "plan" in opt:
    sys.exit(0)
for fr in want:
    path = os.path.join(os.path.abspath(outdir), f"f_{fr:04d}.png")
    if os.path.exists(path):
        continue                       # resumable
    sc.frame_set(fr)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
