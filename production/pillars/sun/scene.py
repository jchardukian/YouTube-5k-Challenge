"""SUN1 renderer: "The Sun Isn't Yellow. It Peaks in Green."

  python3 scene.py SHOTS.json OUTDIR [--samples 16] [--scale 1.0] [--frames A-B] [--only hook,ending] [--step 1]

Sky shots use Blender's physically based sky (multiple scattering: Rayleigh + Mie + ozone), so the colors of the
sunset and of the sky at altitude come from the physics, not from painting. Other shots are emissive illustrations.
Shot kinds:
  hook     : camera rises from the sea at sunset to 90 km; the Sun's disc goes from orange to white (frame 0).
  split    : a white beam fans out into the colors of the spectrum, then closes back to white.
  scatter  : sunlight meets air molecules; blue photons bounce off sideways, red and yellow go straight; the air
             fills with blue.
  sunset   : at sea level the Sun sinks from 7 degrees to the horizon; its disc turns yellow, orange, red.
  curve    : the Sun's spectrum (Planck curve, 5,772 K) drawn as a glowing rainbow ribbon; peak near 500 nm.
  stars    : a star field of red, orange, white and blue stars; a green star in the middle turns white.
  ending   : camera descends from 90 km back to the sea at sunset, ending on the frame-0 state (loop).
Writes OUTDIR/f_####.png (global frame numbers; skips existing) and OUTDIR/overlay.json (label anchors)."""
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

SUN_ELEV0 = 0.8          # degrees, sun elevation in hook/ending
ALT0, ALT1 = 30.0, 90000.0


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, t):
    return a * (1 - t) + b * t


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
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 1
    sc.cycles.glossy_bounces = 2
    sc.cycles.transparent_max_bounces = 8
    sc.render.resolution_x = int(1080 * SCALE)
    sc.render.resolution_y = int(1920 * SCALE)
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.film_transparent = False
    return sc


def add_camera(sc, lens):
    cam = bpy.data.cameras.new("cam")
    cam.lens = lens
    cam.sensor_fit = "VERTICAL"
    cam.sensor_height = 36
    cam.clip_start = 0.01
    cam.clip_end = 1e8
    co = bpy.data.objects.new("cam", cam)
    sc.collection.objects.link(co)
    sc.camera = co
    return co


def emis_mat(name, color, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.name = "em"
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def set_emis(m, color=None, strength=None):
    em = m.node_tree.nodes["em"]
    if color is not None:
        em.inputs["Color"].default_value = (*color, 1)
    if strength is not None:
        em.inputs["Strength"].default_value = strength


def black_world(sc, stars=True):
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    bg.inputs[0].default_value = (0, 0, 0, 1)
    bg.inputs[1].default_value = 1.0
    if stars:
        # sparse procedural stars: voronoi points thresholded
        tc = nt.nodes.new("ShaderNodeTexCoord")
        vo = nt.nodes.new("ShaderNodeTexVoronoi")
        vo.feature = "F1"
        vo.inputs["Scale"].default_value = 420.0
        nt.links.new(tc.outputs["Generated"], vo.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0.06
        mr.inputs["From Max"].default_value = 0.0
        mr.inputs["To Max"].default_value = 0.5
        nt.links.new(vo.outputs["Distance"], mr.inputs["Value"])
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 900.0
        nt.links.new(tc.outputs["Generated"], nz.inputs["Vector"])
        g = nt.nodes.new("ShaderNodeMapRange")
        g.inputs["From Min"].default_value = 0.62
        g.inputs["From Max"].default_value = 0.75
        nt.links.new(nz.outputs["Fac"], g.inputs["Value"])
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        nt.links.new(mr.outputs["Result"], mul.inputs[0])
        nt.links.new(g.outputs["Result"], mul.inputs[1])
        nt.links.new(mul.outputs[0], bg.inputs[1])
        bg.inputs[0].default_value = (0.85, 0.9, 1.0, 1)
    return w


# ------------------------------------------------------------------ sky (physically based)
class Sky:
    def __init__(self, sc, lens=30, sea=True):
        w = bpy.data.worlds.new("sky")
        sc.world = w
        w.use_nodes = True
        nt = w.node_tree
        self.sky = nt.nodes.new("ShaderNodeTexSky")
        self.sky.sky_type = "MULTIPLE_SCATTERING"
        self.sky.sun_size = math.radians(2.4)
        self.sky.sun_disc = False
        self.sky.sun_rotation = 0.0
        self.bg = nt.nodes["Background"]
        self.bg.inputs[1].default_value = 0.12
        nt.links.new(self.sky.outputs[0], self.bg.inputs[0])
        self.cam = add_camera(sc, lens)
        bpy.ops.mesh.primitive_circle_add(vertices=96, radius=1.0, fill_type="NGON")
        self.disc = bpy.context.active_object
        self.discm = emis_mat("disc", (1, 1, 1), 3.0)
        self.disc.data.materials.append(self.discm)
        self.sea = None
        if sea:
            bpy.ops.mesh.primitive_plane_add(size=1)
            p = bpy.context.active_object
            p.scale = (4e6, 4e6, 1)
            m = bpy.data.materials.new("sea")
            m.use_nodes = True
            nt2 = m.node_tree
            b = nt2.nodes["Principled BSDF"]
            b.inputs["Base Color"].default_value = (0.004, 0.010, 0.018, 1)
            b.inputs["Roughness"].default_value = 0.05
            tc = nt2.nodes.new("ShaderNodeTexCoord")
            mp = nt2.nodes.new("ShaderNodeMapping")
            mp.name = "seamap"
            nt2.links.new(tc.outputs["Object"], mp.inputs["Vector"])
            wv = nt2.nodes.new("ShaderNodeTexNoise")
            wv.inputs["Scale"].default_value = 60000.0
            wv.inputs["Detail"].default_value = 6.0
            nt2.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
            bm = nt2.nodes.new("ShaderNodeBump")
            bm.inputs["Strength"].default_value = 0.12
            nt2.links.new(wv.outputs["Fac"], bm.inputs["Height"])
            nt2.links.new(bm.outputs["Normal"], b.inputs["Normal"])
            tr = nt2.nodes.new("ShaderNodeBsdfTransparent")
            mx = nt2.nodes.new("ShaderNodeMixShader")
            mx.name = "seafade"
            mx.inputs[0].default_value = 1.0
            out = nt2.nodes["Material Output"]
            nt2.links.new(tr.outputs[0], mx.inputs[1])
            nt2.links.new(b.outputs[0], mx.inputs[2])
            nt2.links.new(mx.outputs[0], out.inputs["Surface"])
            p.data.materials.append(m)
            self.sea = (p, m)

    def set(self, alt, elev_deg, sun_int, t, pitch_extra=0.0, expo=0.12):
        self.bg.inputs[1].default_value = expo
        self.sky.altitude = alt
        self.sky.sun_elevation = math.radians(elev_deg)
        self.sky.sun_intensity = sun_int
        dip = -math.degrees(math.acos(6371.0 / (6371.0 + alt / 1000.0)))
        pitch = 90 + dip * 0.75 + elev_deg * 0.55 + pitch_extra
        self.cam.rotation_euler = (math.radians(pitch), 0, 0)
        self.cam.location = (0, 0, max(alt, ALT0))
        # sun disc: colour from Rayleigh + light aerosol extinction along the path (Kasten-Young airmass)
        e = elev_deg
        m = 1.0 / (math.sin(math.radians(max(e, -0.5) + 0.0)) + 0.50572 * (max(e, -0.5) + 6.07995) ** -1.6364)
        m *= math.exp(-alt / 8000.0)
        tau = [0.0088 * (w ** -4.05) + 0.02 * (w ** -1.3) for w in (0.68, 0.55, 0.44)]
        T = [math.exp(-t * m) for t in tau]
        T = [x ** 0.8 for x in T]
        mx = max(T)
        col = tuple(x / mx for x in T)
        self.discm.node_tree.nodes["em"].inputs["Color"].default_value = (*col, 1)
        self.discm.node_tree.nodes["em"].inputs["Strength"].default_value = sun_int
        dist = 1.0e6
        d = Vector((0, math.cos(math.radians(e)), math.sin(math.radians(e))))
        self.disc.location = Vector(self.cam.location) + d * dist
        r = math.tan(math.radians(1.2)) * dist
        self.disc.scale = (r, r, r)
        self.disc.rotation_euler = (math.radians(90 - e), 0, 0)
        if self.sea:
            p, m = self.sea
            fade = 1.0 - ease((alt - 900.0) / 2600.0)
            m.node_tree.nodes["seafade"].inputs[0].default_value = fade
            p.hide_render = fade <= 0.001
            m.node_tree.nodes["seamap"].inputs["Location"].default_value = (0, t * 0.9, 0)
        return dip


def alt_at(u):
    """log-interpolated altitude for u in [0,1]."""
    return math.exp(lerp(math.log(ALT0), math.log(ALT1), u))


def sun_int_for(alt):
    u = ease((math.log(alt) - math.log(ALT0)) / (math.log(ALT1) - math.log(ALT0)))
    return lerp(6.5, 14.0, u ** 1.6)


# ------------------------------------------------------------------ spectrum colors
def wl_rgb(wl):
    """approximate linear-ish RGB for a visible wavelength (nm), saturated for display."""
    if wl < 440:
        r, g, b = -(wl - 440) / 60, 0.0, 1.0
    elif wl < 490:
        r, g, b = 0.0, (wl - 440) / 50, 1.0
    elif wl < 510:
        r, g, b = 0.0, 1.0, -(wl - 510) / 20
    elif wl < 580:
        r, g, b = (wl - 510) / 70, 1.0, 0.0
    elif wl < 645:
        r, g, b = 1.0, -(wl - 645) / 65, 0.0
    else:
        r, g, b = 1.0, 0.0, 0.0
    f = 1.0
    if wl < 420:
        f = 0.35 + 0.65 * (wl - 380) / 40
    elif wl > 700:
        f = 0.35 + 0.65 * (780 - wl) / 80
    return tuple(max(0.0, c * f) ** 2.2 for c in (r, g, b))


def planck(wl_nm, T=5772.0):
    l = wl_nm * 1e-9
    h, c, k = 6.626e-34, 2.998e8, 1.381e-23
    return (2 * h * c * c / l ** 5) / (math.exp(h * c / (l * k * T)) - 1)


def cylinder(name, mat, r=0.02, depth=1.0, verts=16):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth)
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


def sphere(name, mat, r, seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=1.0)
    o = bpy.context.active_object
    o.name = name
    o.scale = (r, r, r)
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat)
    return o


def proj(sc, cam, p):
    bpy.context.view_layer.update()
    v = world_to_camera_view(sc, cam, Vector(p))
    return [round(v.x * 1080, 1), round((1 - v.y) * 1920, 1), round(v.z, 3)]


# ------------------------------------------------------------------ shots
SPEC_WL = [405, 445, 480, 510, 545, 580, 610, 650, 690]


def setup_hook(sh):
    sc = base_scene(SAMPLES)
    return {"sc": sc, "sky": Sky(sc, lens=30)}


HOOK_D = next(s["dur"] for s in cfg["shots"] if s["kind"] == "hook")
U0 = ease(min(1.0, 0.25 / (HOOK_D * 0.92))) ** 1.15


def frame_hook(S, i, n, D, k):
    ts = i / FPS
    if k == "hook":
        u = ease(min(1.0, (ts + 0.25) / (D * 0.92)))   # already moving at frame 0
        u = u ** 1.15
    else:                                              # ending: descend, arrive at frame-0 state
        u = lerp(1.0, U0, ease(min(1.0, ts / (D - 1.0 / FPS))))
    alt = alt_at(u)
    ua = (math.log(alt) - math.log(ALT0)) / (math.log(ALT1) - math.log(ALT0))
    S["sky"].set(alt, SUN_ELEV0, sun_int_for(alt), ts + (0 if k == "hook" else 40), expo=lerp(0.06, 0.12, ease(ua)))
    return {"alt_km": round(alt / 1000.0, 2)}


def setup_sunset(sh):
    sc = base_scene(SAMPLES)
    return {"sc": sc, "sky": Sky(sc, lens=38)}


def frame_sunset(S, i, n, D, k):
    ts = i / FPS
    u = ease(ts / D)
    elev = lerp(7.0, -0.35, u)
    S["sky"].set(ALT0, elev, 7.0, ts + 80, pitch_extra=-(elev * 0.55) + 1.2 + elev * 0.8,
                 expo=lerp(0.035, 0.07, u))
    return {"elev": round(elev, 2)}


def setup_split(sh):
    sc = base_scene(max(8, SAMPLES // 2))
    black_world(sc)
    cam = add_camera(sc, 35)
    cam.location = (0, -7.5, -0.4)
    cam.rotation_euler = (math.radians(90), 0, 0)
    beam_in = cylinder("in", emis_mat("white", (1, 1, 1), 7.0))
    beam_out = cylinder("out", emis_mat("white2", (1, 1, 1), 7.0))
    rays = []
    for wl in SPEC_WL:
        rays.append(cylinder(f"ray{wl}", emis_mat(f"r{wl}", wl_rgb(wl), 2.6)))
    core = sphere("core", emis_mat("core", (1, 1, 1), 14.0), 0.12)
    return {"sc": sc, "cam": cam, "in": beam_in, "out": beam_out, "rays": rays, "core": core}


def frame_split(S, i, n, D, k):
    ts = i / FPS
    src = Vector((1.1, 0, 7.0))
    hub = Vector((0.0, 0, 1.1))
    grow = ease((ts + 0.2) / 0.45)
    place_segment(S["in"], src, lerp(src, hub, grow), 0.11)
    spread = ease((ts - 0.3) / 1.1) * (1 - ease((ts - D * 0.6) / 0.9))
    reach = ease((ts - 0.3) / 0.8)
    end_c = Vector((-0.5, 0, -6.0))
    d = (end_c - hub).normalized()
    L = (end_c - hub).length * reach
    nr = len(S["rays"])
    for j, o in enumerate(S["rays"]):
        ang = (j - (nr - 1) / 2) * 0.085 * spread
        rot = Vector((d.x * math.cos(ang) - d.z * math.sin(ang), 0, d.x * math.sin(ang) + d.z * math.cos(ang)))
        o.hide_render = bool(L < 0.02 or spread <= 0.06)
        place_segment(o, hub, hub + rot * max(L, 0.02), 0.085)
    S["out"].hide_render = bool(spread > 0.06 or L < 0.02)
    place_segment(S["out"], hub, hub + d * max(L, 0.02), 0.11)
    S["core"].location = hub
    S["cam"].location = (0.2 * math.sin(ts * 0.5), -7.5 + ts * 0.3, -0.4)
    return {}


def setup_scatter(sh):
    sc = base_scene(max(8, SAMPLES // 2))
    w = black_world(sc, stars=False)
    cam = add_camera(sc, 30)
    cam.location = (0, -17, -1.0)
    cam.rotation_euler = (math.radians(90), 0, 0)
    rng = np.random.default_rng(5)
    mm = emis_mat("mol", (0.70, 0.76, 0.88), 0.35)
    mols = []
    for _ in range(70):
        p = Vector((rng.uniform(-4.6, 4.6), rng.uniform(-1.0, 1.0), rng.uniform(-9.0, 2.5)))
        o = sphere("m", mm, rng.uniform(0.08, 0.12), seg=16)
        o.location = p
        mols.append(p)
    # ground silhouette
    bpy.ops.mesh.primitive_plane_add(size=1)
    gnd = bpy.context.active_object
    gnd.rotation_euler = (math.radians(90), 0, 0)
    gnd.location = (0, 1.5, -11.0)
    gnd.scale = (30, 3.0, 1)
    gnd.data.materials.append(emis_mat("gnd", (0.01, 0.012, 0.01), 1.0))
    cols = {"b": wl_rgb(455), "v": wl_rgb(425), "g": wl_rgb(530), "y": wl_rgb(585), "r": wl_rgb(640), "o": wl_rgb(610)}
    phot = []
    for j in range(46):
        kind = ["b", "r", "v", "y", "b", "g", "o", "b"][j % 8]
        t0 = rng.uniform(-1.5, 5.5)
        start = Vector((rng.uniform(-1.0, 7.5), rng.uniform(-0.6, 0.6), 9.0))
        dvec = Vector((-0.38, 0, -1)).normalized()
        st = None
        nd = None
        if kind in ("b", "v"):
            # scatter off the nearest molecule along the path
            best = None
            for p in mols:
                v = p - start
                tt = v.dot(dvec)
                if tt <= 0:
                    continue
                dist = (start + dvec * tt - p).length
                if dist < 0.35 and (best is None or tt < best[0]):
                    best = (tt, p)
            if best is None:
                tt = rng.uniform(9.0, 14.0)
                best = (tt, start + dvec * tt)
            st = best[0]
            ang = rng.uniform(0, 2 * math.pi)
            nd = Vector((math.cos(ang), rng.uniform(-0.2, 0.2), math.sin(ang) * 0.8 + 0.15)).normalized()
            hit = best[1]
        m = emis_mat(f"p{j}", cols[kind], 6.0)
        o = cylinder(f"ph{j}", m, verts=8)
        phot.append({"o": o, "t0": t0, "s": start, "d": dvec, "st": st, "nd": nd, "k": kind,
                     "hit": hit if st is not None else None})
    return {"sc": sc, "cam": cam, "w": w, "ph": phot}


def frame_scatter(S, i, n, D, k):
    ts = i / FPS
    speed = 9.0
    for p in S["ph"]:
        t = ts - p["t0"]
        if t > 0:
            t = t % 3.0
        if t <= 0:
            p["o"].hide_render = True
            continue
        dist = speed * t
        L = 1.1
        if p["st"] is not None and dist > p["st"]:
            extra = dist - p["st"]
            tip = p["hit"] + p["nd"] * extra
            tail = p["hit"] + p["nd"] * max(0.0, extra - L) if extra > L else p["s"] + p["d"] * (p["st"] - (L - extra))
            if extra <= L:
                # bend: draw only the new leg plus the part before the hit using tail on the old path
                tail = p["hit"]
        else:
            tip = p["s"] + p["d"] * dist
            tail = p["s"] + p["d"] * max(0.0, dist - L)
        p["o"].hide_render = bool(tip.z < -10.6 or abs(tip.x) > 9 or tip.z > 9.5)
        place_segment(p["o"], tail, tip, 0.11)
    bg = S["w"].node_tree.nodes["Background"]
    u = ease((ts - 1.0) / (D * 0.65))
    bg.inputs[0].default_value = (0.02, 0.10, 0.55, 1)
    bg.inputs[1].default_value = 0.75 * u
    S["cam"].location = (0.0, -17 + ts * 0.3, -1.0)
    return {"sky_u": round(u, 3)}


def setup_curve(sh):
    sc = base_scene(max(8, SAMPLES // 2))
    black_world(sc)
    cam = add_camera(sc, 38)
    rng_wl = np.linspace(380, 760, 96)
    vals = np.array([planck(w) for w in rng_wl])
    vals = vals / vals.max()
    X = (rng_wl - 570) / 380 * 7.6
    Z = vals * 5.2 - 2.0
    bars = []
    for w, x, z in zip(rng_wl, X, Z):
        m = emis_mat(f"b{int(w)}", wl_rgb(w), 2.2)
        bpy.ops.mesh.primitive_cube_add(size=1)
        o = bpy.context.active_object
        o.data.materials.append(m)
        o.scale = (7.6 / 96 * 0.92, 0.05, max(0.01, z + 2.0))
        o.location = (x, 0, -2.0 + (z + 2.0) / 2)
        bars.append((o, x, z))
    # the curve line itself: white-hot segments
    lm = emis_mat("line", (1, 1, 1), 12.0)
    segs = []
    for j in range(len(X) - 1):
        o = cylinder(f"l{j}", lm, verts=8)
        place_segment(o, (X[j], -0.06, Z[j]), (X[j + 1], -0.06, Z[j + 1]), 0.045)
        segs.append((o, X[j]))
    # peak marker
    pk = 502.0
    xp = (pk - 570) / 380 * 7.6
    zp = planck(pk) / max(planck(w) for w in rng_wl) * 5.2 - 2.0
    mk = cylinder("mk", emis_mat("mk", (1, 1, 1), 6.0), verts=8)
    place_segment(mk, (xp, -0.1, -2.0), (xp, -0.1, zp + 0.9), 0.02)
    dot = sphere("dot", emis_mat("dot", (1, 1, 1), 30.0), 0.13)
    dot.location = (xp, -0.12, zp)
    # base axis
    ax = cylinder("ax", emis_mat("ax", (0.5, 0.55, 0.65), 1.5), verts=8)
    place_segment(ax, (X[0] - 0.2, -0.05, -2.02), (X[-1] + 0.2, -0.05, -2.02), 0.02)
    return {"sc": sc, "cam": cam, "bars": bars, "segs": segs, "mk": mk, "dot": dot, "peak": (xp, zp)}


def frame_curve(S, i, n, D, k):
    ts = i / FPS
    reveal = lerp(-3.4, 4.2, ease((ts + 0.3) / (D * 0.55)))
    for o, x, z in S["bars"]:
        o.hide_render = bool(x > reveal)
    for o, x in S["segs"]:
        o.hide_render = bool(x > reveal)
    show_pk = S["peak"][0] < reveal - 0.3
    S["mk"].hide_render = bool(not show_pk)
    S["dot"].hide_render = bool(not show_pk)
    a = -0.35 + 0.25 * ease(ts / D)
    r = 15.0
    S["cam"].location = (r * math.sin(a), -r * math.cos(a), 0.6)
    S["cam"].rotation_euler = (math.radians(90), 0, a)
    return {"peak": proj(S["sc"], S["cam"], (S["peak"][0], -0.12, S["peak"][1])),
            "left": proj(S["sc"], S["cam"], (-7.6 / 2 * (190 / 190), -0.1, -2.6)),
            "reveal_x": round(reveal, 3)}


def setup_stars(sh):
    sc = base_scene(max(8, SAMPLES // 2))
    black_world(sc)
    cam = add_camera(sc, 30)
    rng = np.random.default_rng(11)
    temps = [(1.0, 0.32, 0.12), (1.0, 0.55, 0.25), (1.0, 0.85, 0.6), (1.0, 0.97, 0.92), (0.75, 0.85, 1.0),
             (0.55, 0.7, 1.0)]
    stars = []
    for _ in range(170):
        c = temps[rng.integers(0, len(temps))]
        p = Vector((rng.uniform(-14, 14), rng.uniform(4, 60), rng.uniform(-24, 24)))
        o = sphere("s", emis_mat("s", c, rng.uniform(1.5, 4.0)), rng.uniform(0.05, 0.14), seg=12)
        o.location = p
        stars.append(o)
    big = []
    for c, p, r in [((1.0, 0.3, 0.1), (-3.2, 14, 6.5), 0.42), ((0.5, 0.68, 1.0), (3.6, 18, -5.5), 0.5),
                    ((1.0, 0.82, 0.55), (-3.8, 20, -7.0), 0.38), ((1.0, 0.97, 0.92), (4.0, 16, 7.2), 0.36)]:
        o = sphere("big", emis_mat("big", c, 3.0), r)
        o.location = p
        big.append((o, p))
    gm = emis_mat("green", (0.15, 1.0, 0.25), 3.0)
    g = sphere("green", gm, 0.62, seg=32)
    g.location = (0, 12, 0.4)
    return {"sc": sc, "cam": cam, "g": g, "gm": gm, "big": big}


def frame_stars(S, i, n, D, k):
    ts = i / FPS
    u = ease((ts - D * 0.42) / 1.3)
    col = (lerp(0.15, 1.0, u), lerp(1.0, 0.98, u), lerp(0.25, 0.94, u))
    set_emis(S["gm"], color=col, strength=3.0)
    S["cam"].location = (0.0, -2.0 + ts * 0.55, 0.0)
    S["cam"].rotation_euler = (math.radians(90), math.radians(2.0 * math.sin(ts * 0.3)), 0)
    return {"green_u": round(u, 3), "star": proj(S["sc"], S["cam"], tuple(S["g"].location))}


KINDS = {
    "hook": (setup_hook, frame_hook), "ending": (setup_hook, frame_hook),
    "sunset": (setup_sunset, frame_sunset), "split": (setup_split, frame_split),
    "scatter": (setup_scatter, frame_scatter), "curve": (setup_curve, frame_curve),
    "stars": (setup_stars, frame_stars),
}

ov_path = os.path.join(outdir, "overlay.json")
overlay = json.load(open(ov_path)) if os.path.exists(ov_path) else {}
gi0 = 0
for sh in cfg["shots"]:
    n = int(round(sh["dur"] * FPS))
    k = sh["kind"]
    todo = [i for i in range(0, n, STEP)
            if (not FR or FR[0] <= gi0 + i <= FR[1]) and (not ONLY or sh["name"] in ONLY)
            and not os.path.exists(os.path.join(outdir, f"f_{gi0 + i:04d}.png"))]
    if todo:
        setup, frame = KINDS[k]
        S = setup(sh)
        sc = S["sc"]
        for i in todo:
            gi = gi0 + i
            info = frame(S, i, n, sh["dur"], k)
            overlay[str(gi)] = info
            sc.render.filepath = os.path.join(outdir, f"f_{gi:04d}.png")
            bpy.ops.render.render(write_still=True)
            print("frame", gi, sh["name"], flush=True)
            json.dump(overlay, open(ov_path, "w"))
    gi0 += n
print("render done")
