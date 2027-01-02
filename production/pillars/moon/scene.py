"""MOON1 renderer: "The Moon Spins. That's Why It Hides Its Back".

  python3 scene.py SHOTS.json OUTDIR [--samples 16] [--scale 1.0] [--frames A-B] [--only hook,ending] [--step 1]

Earth and Moon in space with real surface maps (Solar System Scope, CC BY 4.0, from NASA data). Not to scale.
Shot kinds:
  hook    : orbit seen from above at an angle; the real Moon (red marker always pointing at Earth) and a translucent
            'ghost' Moon on the opposite side that does not spin (its marker keeps one direction). Frame 0.
  nospin  : seen from Earth: a Moon that does not spin shows its far side as it goes round.
  sync    : the real Moon going round Earth with its marker locked on Earth (camera tracks the Moon).
  tides   : a young, molten, stretched Moon close to Earth; its spin brakes until it locks.
  farside : the camera flies round the real Moon from the near side to the far side.
  laser   : a laser pulse goes Earth -> Moon -> Earth; the Moon drifts outward.
  ending  : hook again, timed so its last frame leads back into frame 0.
Writes OUTDIR/f_####.png (global frame numbers; skips existing) and OUTDIR/overlay.json (projected label anchors)."""
import json
import math
import os
import sys

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
shots_path, outdir = args[0], args[1]
opt = {args[i][2:]: args[i + 1] for i in range(2, len(args) - 1, 2)}
SAMPLES = int(opt.get("samples", 16))
SCALE = float(opt.get("scale", 1.0))
STEP = int(opt.get("step", 1))
FR = [int(x) for x in opt["frames"].split("-")] if opt.get("frames") else None
ONLY = set(opt["only"].split(",")) if opt.get("only") else None
cfg = json.load(open(shots_path))
FPS = cfg["fps"]
os.makedirs(outdir, exist_ok=True)
TEX = os.path.join(HERE, "tex")

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.cycles.denoiser = "OPENIMAGEDENOISE"
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.03
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 1
sc.cycles.glossy_bounces = 1
sc.cycles.transparent_max_bounces = 8
sc.render.resolution_x = int(1080 * SCALE)
sc.render.resolution_y = int(1920 * SCALE)
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGB"
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.film_transparent = False
sc.render.use_motion_blur = False
sc.render.motion_blur_shutter = 0.35

SUN_DIR = Vector((1.0, 0.35, 0.22)).normalized()   # direction TOWARD the sun


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, t):
    if isinstance(a, (tuple, list, Vector)):
        return Vector(a) * (1 - t) + Vector(b) * t
    return a * (1 - t) + b * t


def img(name):
    p = os.path.join(TEX, name)
    return bpy.data.images.load(p, check_existing=True)


def node_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    return m, nt, out


def uv_sphere(name, r, mat, seg=192, rings=96):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=r)
    o = bpy.context.active_object
    o.name = name
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat)
    return o


def tex_node(nt, image, colorspace="sRGB"):
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = image
    t.image.colorspace_settings.name = colorspace
    t.interpolation = "Cubic"
    return t


# ---------------------------------------------------------------- materials
def earth_material():
    m, nt, out = node_mat("earth")
    day = tex_node(nt, img("earth_day.jpg"))
    night = tex_node(nt, img("earth_night.jpg"))
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.6
    nt.links.new(day.outputs["Color"], bsdf.inputs["Base Color"])
    # night lights only on the dark side: emission * smoothstep(-dot(N, sun))
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    dot = nt.nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    dot.name = "sundot"
    dot.inputs[1].default_value = tuple(SUN_DIR)
    nt.links.new(geo.outputs["Normal"], dot.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.05
    mr.inputs["From Max"].default_value = -0.25
    nt.links.new(dot.outputs["Value"], mr.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(mr.outputs["Result"], mul.inputs[0])
    mul.inputs[1].default_value = 2.2
    nt.links.new(night.outputs["Color"], bsdf.inputs["Emission Color"])
    nt.links.new(mul.outputs["Value"], bsdf.inputs["Emission Strength"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def cloud_material():
    m, nt, out = node_mat("clouds")
    cl = tex_node(nt, img("earth_clouds.jpg"), "Non-Color")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (1, 1, 1, 1)
    bsdf.inputs["Roughness"].default_value = 0.9
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    op = nt.nodes.new("ShaderNodeMath")
    op.operation = "MULTIPLY"
    op.inputs[1].default_value = 0.8
    nt.links.new(cl.outputs["Color"], op.inputs[0])
    nt.links.new(op.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(bsdf.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    m.blend_method = "BLEND"
    return m


def atmo_material():
    m, nt, out = node_mat("atmo")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.30, 0.55, 1.0, 1)
    # brighter on the lit side
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    dot = nt.nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    dot.name = "sundot"
    dot.inputs[1].default_value = tuple(SUN_DIR)
    nt.links.new(geo.outputs["Normal"], dot.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -0.3
    mr.inputs["From Max"].default_value = 0.6
    mr.inputs["To Min"].default_value = 0.05
    mr.inputs["To Max"].default_value = 1.3
    nt.links.new(dot.outputs["Value"], mr.inputs["Value"])
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    nt.links.new(lw.outputs["Facing"], pw.inputs[0])
    pw.inputs[1].default_value = 3.0
    st = nt.nodes.new("ShaderNodeMath")
    st.operation = "MULTIPLY"
    nt.links.new(pw.outputs[0], st.inputs[0])
    nt.links.new(mr.outputs["Result"], st.inputs[1])
    nt.links.new(st.outputs[0], em.inputs["Strength"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(tr.outputs[0], add.inputs[0])
    nt.links.new(em.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    m.blend_method = "BLEND"
    return m


def moon_material(name="moon", ghost=0.0, lava=False):
    """ghost > 0: translucent cyan-tinted copy. lava: molten young Moon (glowing cracks), strength via node 'lavaS'."""
    m, nt, out = node_mat(name)
    t = tex_node(nt, img("moon.jpg"))
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 1.0
    bsdf.inputs["Specular IOR Level"].default_value = 0.1
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(t.outputs["Color"], bw.inputs[0])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.25
    bmp.inputs["Distance"].default_value = 0.01
    nt.links.new(bw.outputs[0], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    gain = nt.nodes.new("ShaderNodeMixRGB")
    gain.blend_type = "MULTIPLY"
    gain.inputs[0].default_value = 1.0
    gain.inputs[2].default_value = (1.15, 1.12, 1.08, 1)
    nt.links.new(t.outputs["Color"], gain.inputs[1])
    shader_out = bsdf.outputs["BSDF"]
    if lava:
        # dark crust + bright orange cracks from voronoi edges; strength node named lavaS (animated per frame)
        crust = nt.nodes.new("ShaderNodeMixRGB")
        crust.blend_type = "MULTIPLY"
        crust.inputs[0].default_value = 1.0
        crust.inputs[2].default_value = (0.22, 0.19, 0.18, 1)
        nt.links.new(gain.outputs[0], crust.inputs[1])
        nt.links.new(crust.outputs[0], bsdf.inputs["Base Color"])
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 14.0
        nz.inputs["Detail"].default_value = 8.0
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange")          # dark maria -> 1, bright highlands -> 0
        mr.inputs["From Min"].default_value = 0.42
        mr.inputs["From Max"].default_value = 0.22
        nt.links.new(bw.outputs[0], mr.inputs["Value"])
        n2 = nt.nodes.new("ShaderNodeMapRange")
        n2.inputs["From Min"].default_value = 0.45
        n2.inputs["From Max"].default_value = 0.68
        nt.links.new(nz.outputs["Fac"], n2.inputs["Value"])
        mx = nt.nodes.new("ShaderNodeMath")
        mx.operation = "MAXIMUM"
        nt.links.new(mr.outputs["Result"], mx.inputs[0])
        sm = nt.nodes.new("ShaderNodeMath")
        sm.operation = "MULTIPLY"
        nt.links.new(n2.outputs["Result"], sm.inputs[0])
        sm.inputs[1].default_value = 0.35
        nt.links.new(sm.outputs[0], mx.inputs[1])
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "POWER"
        nt.links.new(mx.outputs[0], mul.inputs[0])
        mul.inputs[1].default_value = 1.5
        s = nt.nodes.new("ShaderNodeMath")
        s.name = "lavaS"
        s.operation = "MULTIPLY"
        nt.links.new(mul.outputs[0], s.inputs[0])
        s.inputs[1].default_value = 6.0
        bsdf.inputs["Emission Color"].default_value = (1.0, 0.22, 0.03, 1)
        nt.links.new(s.outputs[0], bsdf.inputs["Emission Strength"])
    else:
        nt.links.new(gain.outputs[0], bsdf.inputs["Base Color"])
    if ghost > 0:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (0.45, 0.85, 1.0, 1)
        em.inputs["Strength"].default_value = 0.35
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.3
        add = nt.nodes.new("ShaderNodeAddShader")
        mix = nt.nodes.new("ShaderNodeMixShader")
        mix.inputs[0].default_value = 1 - ghost
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(bsdf.outputs["BSDF"], mix.inputs[2])
        rim = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lw.outputs["Fresnel"], rim.inputs[0])
        nt.links.new(mix.outputs[0], rim.inputs[1])
        nt.links.new(em.outputs[0], rim.inputs[2])
        shader_out = rim.outputs[0]
        m.blend_method = "BLEND"
    nt.links.new(shader_out, out.inputs["Surface"])
    return m


def emit_material(name, color, strength):
    m, nt, out = node_mat(name)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = strength
    em.name = "em"
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def world_stars(strength=0.35):
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    if os.path.exists(os.path.join(TEX, "stars.jpg")):
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = img("stars.jpg")
        nt.links.new(env.outputs["Color"], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = strength
    else:
        bg.inputs["Color"].default_value = (0, 0, 0, 1)
    # stars visible to camera only (no fill light on the planets)
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMixShader")
    blk = nt.nodes.new("ShaderNodeBackground")
    blk.inputs["Color"].default_value = (0.004, 0.005, 0.008, 1)
    outn = nt.nodes["World Output"]
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
    nt.links.new(blk.outputs[0], mix.inputs[1])
    nt.links.new(bg.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], outn.inputs["Surface"])


# ---------------------------------------------------------------- build the world
world_stars()
sun_data = bpy.data.lights.new("sun", "SUN")
sun_data.energy = 4.2
sun_data.angle = math.radians(0.6)
sun = bpy.data.objects.new("sun", sun_data)
sc.collection.objects.link(sun)
sun.rotation_euler = SUN_DIR.to_track_quat("Z", "Y").to_euler()

R_E, R_M = 1.4, 0.5
EARTH_TILT = math.radians(23.4)
earth = uv_sphere("earth", R_E, earth_material())
clouds = uv_sphere("clouds", R_E * 1.008, cloud_material(), 128, 64)
atmo = uv_sphere("atmo", R_E * 1.035, atmo_material(), 128, 64)
for o in (clouds, atmo):
    o.parent = earth
earth.rotation_euler = (EARTH_TILT, 0, 0)

MOON_MAT = moon_material("moon")
GHOST_MAT = moon_material("ghost", ghost=0.55)
LAVA_MAT = moon_material("lava", lava=True)
RED = emit_material("red", (1.0, 0.06, 0.03), 2.2)
REDG = emit_material("redg", (1.0, 0.2, 0.15), 1.6)
ORBIT = emit_material("orbit", (0.75, 0.85, 1.0), 0.6)
LASER = emit_material("laser", (0.05, 1.0, 0.15), 3.0)
BEAM = emit_material("beam", (0.05, 1.0, 0.15), 0.5)


def marker(name, parent, r, mat, length=0.62):
    """Red spike sticking out of the moon along its local +X (the face that points at Earth when locked)."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.045, depth=length)
    shaft = bpy.context.active_object
    shaft.name = name + "_shaft"
    shaft.rotation_euler = (0, math.radians(90), 0)
    shaft.location = ((r + length / 2 - 0.02), 0, 0)
    shaft.data.materials.append(mat)
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.11, radius2=0, depth=0.2)
    tip = bpy.context.active_object
    tip.name = name + "_tip"
    tip.rotation_euler = (0, math.radians(90), 0)
    tip.location = ((r + length + 0.08), 0, 0)
    tip.data.materials.append(mat)
    for o in (shaft, tip):
        o.parent = parent
    return shaft, tip


moon = uv_sphere("moon", R_M, MOON_MAT)
ghost = uv_sphere("ghost", R_M, GHOST_MAT)
m_marker = marker("mk", moon, R_M, RED)
for o in (moon, ghost):
    o.visible_shadow = False
g_marker = marker("gk", ghost, R_M, REDG)

bpy.ops.mesh.primitive_torus_add(major_radius=4.6, minor_radius=0.008, major_segments=256, minor_segments=8)
orbit_ring = bpy.context.active_object
orbit_ring.data.materials.append(ORBIT)

bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.04, depth=1.0)
laser = bpy.context.active_object
laser.data.materials.append(LASER)
bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.012, depth=1.0)
beam = bpy.context.active_object
beam.data.materials.append(BEAM)

cam_data = bpy.data.cameras.new("cam")
cam_data.sensor_width = 36
cam_data.sensor_fit = "VERTICAL"
cam = bpy.data.objects.new("cam", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam


def look(eye, target, lens, roll=0.0):
    cam.location = Vector(eye)
    d = Vector(target) - Vector(eye)
    q = d.to_track_quat("-Z", "Y")
    cam.rotation_euler = q.to_euler()
    if roll:
        cam.rotation_euler.rotate_axis("Z", roll)
    cam_data.lens = lens
    cam_data.dof.use_dof = False


def show(objs_on):
    for o in (moon, ghost, orbit_ring, laser, beam, *m_marker, *g_marker):
        vis = o in objs_on
        o.hide_render = not vis
    for o in (earth, clouds, atmo):
        o.hide_render = False


def orbit_pos(theta, R=4.6, z=0.0):
    return Vector((R * math.cos(theta), R * math.sin(theta), z))


def place_locked(obj, theta, R=4.6, spin_extra=0.0):
    """Synchronous rotation: local +X (near side + marker) points at Earth (orbit angle theta)."""
    obj.location = orbit_pos(theta, R)
    obj.rotation_euler = (0, 0, theta + math.pi + spin_extra)


def place_nospin(obj, theta, R=4.6, fixed=math.pi):
    obj.location = orbit_pos(theta, R)
    obj.rotation_euler = (0, 0, fixed)


def set_sun(d):
    d = Vector(d).normalized()
    sun.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    for mname in ("earth", "atmo"):
        bpy.data.materials[mname].node_tree.nodes["sundot"].inputs[1].default_value = tuple(d)


EARTH_SPIN = 2.0     # radians per second of screen time in time-lapse shots
anchors = {}


def proj(name, gi, obj_loc):
    bpy.context.view_layer.update()
    v = world_to_camera_view(sc, cam, Vector(obj_loc))
    anchors.setdefault(str(gi), {})[name] = [round(v.x * 1080, 1), round((1 - v.y) * 1920, 1), round(v.z, 2)]


# ---------------------------------------------------------------- shots
TH0 = math.radians(float(opt.get("th0", -108)))
W_HOOK = math.radians(9)     # orbit angular speed in the hook (rad/s of screen time)
SUN0 = (1.0, 0.35, 0.22)


HOOK_EYE0 = Vector(json.loads(opt.get("eye0", "[0.5, -10.0, 5.6]")))
HOOK_TGT = Vector(json.loads(opt.get("tgt", "[0.0, -1.4, 0.0]")))
HOOK_LENS = float(opt.get("lens", 24.0))


def shot_hook(t, D, gi, shift=0.0):
    tt = t + shift
    set_sun((0.75, -0.55, 0.38))
    show([moon, ghost, orbit_ring, *m_marker, *g_marker])
    ghost.data.materials[0] = GHOST_MAT
    th = TH0 + W_HOOK * tt
    place_locked(moon, th)
    place_nospin(ghost, th + math.pi, fixed=math.radians(-62))
    earth.rotation_euler = (EARTH_TILT, 0, EARTH_SPIN * tt)
    a = ease((tt + 1.0) / 6.0)
    eye = HOOK_EYE0 * lerp(1.0, 0.93, a)
    look(eye, HOOK_TGT, HOOK_LENS)
    proj("moon", gi, moon.location)
    proj("ghost", gi, ghost.location)
    proj("earth", gi, earth.location)


def shot_ending(t, D, gi):
    shot_hook(t, D, gi, shift=-D)


def shot_nospin(t, D, gi):
    """Seen from Earth: a Moon that does not spin turns its far side toward us as it goes round. Lit from behind
    the camera so the whole face stays visible."""
    show([ghost])
    ghost.data.materials[0] = MOON_MAT
    th = math.radians(-60) + math.radians(165) * (0.25 * (t / D) + 0.75 * ease(t / D))
    place_nospin(ghost, th, fixed=math.radians(-60) + math.pi)   # marker (near side) faces Earth at the start
    eye = ghost.location.normalized() * (R_E * 1.1) + Vector((0, 0, 0.25))
    d = (eye - ghost.location).normalized()
    set_sun(d + Vector((0.0, 0.0, 0.35)) + Vector((-d.y, d.x, 0)) * 0.45)
    look(eye, ghost.location, 50.0)
    earth.hide_render = clouds.hide_render = atmo.hide_render = True
    proj("moon", gi, ghost.location)


def shot_sync(t, D, gi):
    """Top-side view following the real Moon round Earth; its marker stays locked on Earth."""
    show([moon, orbit_ring, *m_marker])
    th = math.radians(-150) + math.radians(34) * t
    place_locked(moon, th)
    earth.rotation_euler = (EARTH_TILT, 0, EARTH_SPIN * t)
    tgt = lerp(moon.location, Vector((0, 0, 0)), 0.36)
    back = Vector((math.cos(th), math.sin(th), 0)) * 2.4
    side = Vector((-math.sin(th), math.cos(th), 0)) * 1.2
    eye = moon.location + back + side + Vector((0, 0, 3.8))
    dc = (eye - tgt).normalized()
    set_sun(dc + Vector((-dc.y, dc.x, 0)) * 0.9 + Vector((0, 0, 0.2)))
    look(eye, tgt, 22.0)
    proj("moon", gi, moon.location)
    proj("earth", gi, earth.location)


def shot_tides(t, D, gi):
    """Young molten Moon close to Earth (its maria still glowing lava seas); its fast spin brakes to a lock."""
    set_sun(SUN0)
    show([moon])
    moon.data.materials[0] = LAVA_MAT
    for o in m_marker:
        o.hide_render = True
    th = math.radians(-35)
    moon.location = orbit_pos(th, 2.9)
    w0, Tl = 7.0, 0.8 * D
    ang = w0 * (t - t * t / (2 * Tl)) if t < Tl else w0 * Tl / 2
    moon.rotation_euler = (0, 0, th + math.pi - w0 * Tl / 2 + ang)     # ends locked (near side toward Earth)
    LAVA_MAT.node_tree.nodes["lavaS"].inputs[1].default_value = lerp(1.5, 0.3, ease(t / D))
    earth.rotation_euler = (EARTH_TILT, 0, 3.0 * t)
    a = ease(t / D)
    eye = moon.location + Vector((1.0, -3.8, 1.15)) * lerp(1.0, 0.9, a)
    look(eye, lerp(moon.location, Vector((0, 0, 0)), 0.33), 30.0)
    proj("moon", gi, moon.location)


def shot_farside(t, D, gi):
    """Camera flies round the real Moon from the near side (Earth behind the camera) to the sunlit far side."""
    show([moon])
    moon.data.materials[0] = MOON_MAT
    for o in m_marker:
        o.hide_render = True
    th = math.radians(-20)
    place_locked(moon, th)
    earth.rotation_euler = (EARTH_TILT, 0, 0.3 * t)
    a = ease(t / D)
    base = math.atan2(moon.location.y, moon.location.x)
    ang = math.pi - math.radians(170) * a         # pi: between Earth and Moon; ~0: beyond the far side
    rr = lerp(2.7, 2.05, a)
    eye = moon.location + Vector((rr * math.cos(base + ang), rr * math.sin(base + ang), lerp(0.3, 0.5, a)))
    # sun from behind the camera, a little to the side, turning with it
    dcam = (eye - moon.location).normalized()
    set_sun(dcam + Vector((-dcam.y, dcam.x, 0)) * 0.7 + Vector((0, 0, 0.3)))
    look(eye, moon.location, lerp(34.0, 38.0, a))
    proj("moon", gi, moon.location)


def shot_laser(t, D, gi):
    """Earth low, Moon high (vertical frame); a laser pulse goes up and back; the Moon drifts outward."""
    set_sun((1.0, -0.6, 0.25))
    show([moon, laser, beam])
    moon.data.materials[0] = MOON_MAT
    Rr = 4.1 + 0.4 * ease(t / D)
    moon.location = Vector((0, 0, Rr))
    moon.rotation_euler = (0, math.radians(90), 0)      # local +X (near side, marker) points down at Earth
    earth.rotation_euler = (EARTH_TILT, 0, 0.6 * t)
    p = (t / D - 0.1) / 0.75
    start = Vector((0, 0, R_E * 1.04))
    end = moon.location - Vector((0, 0, R_M * 0.98))
    beam.location = (start + end) / 2
    beam.scale = (1, 1, (end - start).length)
    beam.rotation_euler = (0, 0, 0)
    seg = 0.6
    if 0 <= p <= 1:
        f = p * 2 if p < 0.5 else 2 - p * 2
        head = start + (end - start) * f
        laser.location = head - Vector((0, 0, seg * 0.5)) * (1 if p < 0.5 else -1)
        laser.scale = (1, 1, seg)
        laser.rotation_euler = (0, 0, 0)
        laser.hide_render = False
    else:
        laser.hide_render = True
    a = ease(t / D)
    look(lerp((6.2, -2.2, 2.2), (6.0, -2.6, 2.5), a), (0.0, 0.0, 2.45), 28.0)
    proj("moon", gi, moon.location)
    proj("earth", gi, earth.location)


SHOTS = {"hook": shot_hook, "ending": shot_ending, "nospin": shot_nospin, "sync": shot_sync,
         "tides": shot_tides, "farside": shot_farside, "laser": shot_laser}

ov_path = os.path.join(outdir, "overlay.json")
if os.path.exists(ov_path):
    anchors.update(json.load(open(ov_path)))

g = 0
for sh in cfg["shots"]:
    n = int(round(sh["dur"] * FPS))
    if (ONLY is None or sh["name"] in ONLY) and sh["kind"] in SHOTS:
        for i in range(0, n, STEP):
            gi = g + i
            if FR and not (FR[0] <= gi <= FR[1]):
                continue
            p = os.path.join(outdir, f"f_{gi:04d}.png")
            earth.hide_render = clouds.hide_render = atmo.hide_render = False
            sc.frame_set(gi)
            SHOTS[sh["kind"]](i / FPS, sh["dur"], gi)
            json.dump(anchors, open(ov_path, "w"))
            if os.path.exists(p) or opt.get("dry"):
                continue
            sc.render.filepath = p
            bpy.ops.render.render(write_still=True)
            print("frame", gi, sh["name"], flush=True)
    g += n
json.dump(anchors, open(ov_path, "w"))
print("DONE")
