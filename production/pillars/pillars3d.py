#!/usr/bin/env python3
"""3D pillar comparison renderer (Blender via the bpy module, Cycles on CPU). Each entity is a pillar whose height is
proportional to its value, with a label panel on the front and a framed photo card on top. The camera glides along the
row from smallest to largest, never stopping, and cranes up at the end to find the top of the last pillar.

  python3 pillars3d.py CONFIG.json OUTDIR [--frames A-B] [--scale 0.5] [--samples 24]
Writes OUTDIR/f_####.png. Run make_labels.py first."""
import json
import math
import os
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
SPP = cfg["seconds_per_pillar"]
GAP = 2.6          # distance between pillars
W, D = 1.3, 1.3    # pillar footprint

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = int(opt.get("samples", 24))
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.resolution_percentage = int(float(opt.get("scale", 1)) * 100)
sc.render.fps = FPS
sc.view_settings.view_transform = "Standard"
sc.view_settings.exposure = -0.2
sc.render.image_settings.file_format = "PNG"


def mat(name, color, rough=0.5, metal=0.0, emit_img=None, alpha=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emit_img:
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(emit_img)
        tex.extension = "CLIP"
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 0.85
        bsdf.inputs["Roughness"].default_value = 0.35
        if alpha:
            nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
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


def plane(name, w, h, loc, rot, material):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = (w, h, 1)
    o.data.materials.append(material)
    return o


# world: dusk sky + low sun
world = bpy.data.worlds.new("w")
sc.world = world
world.use_nodes = True
sky = world.node_tree.nodes.new("ShaderNodeTexSky")
for k, v in (("sky_type", "MULTIPLE_SCATTERING"), ("sun_elevation", math.radians(14)), ("sun_rotation", math.radians(200)),
             ("altitude", 0), ("air_density", 1.2), ("dust_density", 2.0)):
    if hasattr(sky, k):
        setattr(sky, k, v)
bg = world.node_tree.nodes["Background"]
bg.inputs["Strength"].default_value = 0.22
world.node_tree.links.new(sky.outputs["Color"], bg.inputs["Color"])
bpy.ops.object.light_add(type="SUN", rotation=(math.radians(62), 0, math.radians(-35)))
bpy.context.object.data.energy = 3.2
bpy.context.object.data.color = (1.0, 0.86, 0.68)
bpy.context.object.data.angle = math.radians(3)

# ground
g = mat("ground", (0.06, 0.07, 0.09, 1), rough=0.35)
bpy.ops.mesh.primitive_plane_add(size=6000, location=(GAP * len(E) / 2, 0, 0))
bpy.context.object.data.materials.append(g)

pillar_m = mat("pillar", (0.008, 0.014, 0.045, 1), rough=0.4, metal=0.0)
gold_m = mat("gold", (1.0, 0.70, 0.18, 1), rough=0.25, metal=1.0)
for i, e in enumerate(E):
    h = e["value"] * U
    x = i * GAP
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, 0, h / 2))
    p = bpy.context.object
    p.scale = (W, D, h)
    p.data.materials.append(pillar_m)
    bev = p.modifiers.new("b", "BEVEL")
    bev.width, bev.segments = 0.03, 3
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, 0, h + 0.03))
    cap = bpy.context.object
    cap.scale = (W + 0.06, D + 0.06, 0.06)
    cap.data.materials.append(gold_m)
    pw = W * 0.92
    ph = pw * 520 / 640
    plane(f"panel{i}", pw, ph, (x, -D / 2 - 0.006, h - ph / 2 - 0.12), (math.radians(90), 0, 0),
          emis(f"pm{i}", os.path.join(base, "tex", f"panel_{i}.png"), alpha=True))
    if os.path.exists(os.path.join(base, "tex", f"card_{i}.jpg")):
        cw = W * 0.78
        chh = cw * 880 / 640
        plane(f"card{i}", cw, chh, (x, 0, h + 0.06 + chh / 2), (math.radians(90), 0, math.radians(-8)),
              emis(f"cm{i}", os.path.join(base, "tex", f"card_{i}.jpg")))

# camera: glides along the row, never stops; final crane up to the top of the last pillar
cam_d = bpy.data.cameras.new("cam")
cam_d.lens = 32
cam = bpy.data.objects.new("cam", cam_d)
sc.collection.objects.link(cam)
sc.camera = cam
tgt = bpy.data.objects.new("tgt", None)
sc.collection.objects.link(tgt)
c = cam.constraints.new("TRACK_TO")
c.target, c.track_axis, c.up_axis = tgt, "TRACK_NEGATIVE_Z", "UP_Y"

n = len(E)
keys = []   # (frame, cam xyz, target xyz)
for i, e in enumerate(E[:-1]):
    h = e["value"] * U
    x = i * GAP
    keys.append((round(i * SPP * FPS) + 1, (x - 1.9, -4.8, h * 0.78), (x + 0.4, 0, h - 0.55)))
last_t = (n - 1) * SPP
xl = (n - 1) * GAP
h_prev, h_last = E[-2]["value"] * U, E[-1]["value"] * U
keys.append((round(last_t * FPS) + 1, (xl - 1.7, -3.9, h_prev * 0.62), (xl + 0.3, 0, h_prev * 0.70)))  # arrive low: top out of frame
t_tilt = last_t + cfg.get("crane_sec", 1.8)
keys.append((round(t_tilt * FPS) + 1, (xl - 1.9, -4.4, h_prev * 0.70), (xl + 0.2, 0, h_last - 0.45)))  # steep tilt up to the top
t_look = t_tilt + 1.0
keys.append((round(t_look * FPS) + 1, (xl - 2.1, -4.7, h_prev * 0.74), (xl + 0.2, 0, h_last - 0.40)))  # keep drifting
t_wide = t_look + 2.0
keys.append((round(t_wide * FPS) + 1, (-5.5, -4.2, 2.6), (xl * 0.8, 0.4, h_last * 0.50)))            # swoop back: down the row
end_f = round((t_wide + cfg["final_hold"]) * FPS)
keys.append((end_f, (-6.6, -4.6, 2.9), (xl * 0.8, 0.4, h_last * 0.52)))                               # slow drift, no freeze
# frame 0 already moving: start half a pillar before the first
h0 = E[0]["value"] * U
keys.insert(0, (1 - round(0.5 * SPP * FPS), (-1.9 - GAP * 0.5, -4.8, h0 * 0.78), (0.4 - GAP * 0.5, 0, h0 - 0.55)))
for f, cl, tl in keys:
    cam.location = cl
    cam.keyframe_insert("location", frame=f)
    tgt.location = tl
    tgt.keyframe_insert("location", frame=f)
sc.frame_start, sc.frame_end = 1, end_f
if "frames" in opt:
    a, b = opt["frames"].split("-")
    sc.frame_start, sc.frame_end = int(a), int(b)
os.makedirs(outdir, exist_ok=True)
sc.render.filepath = os.path.join(os.path.abspath(outdir), "f_")
print("frames", sc.frame_start, sc.frame_end)
bpy.ops.render.render(animation=True)
