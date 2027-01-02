"""ONION1 scene renderer ("Onions Make Tear Gas Only When You Cut Them").

  python3 scene.py SHOTS.json OUTDIR [--samples 24] [--step 1] [--frames A-B] [--only name1,name2] [--scale 1.0]

Shot kinds:
  hook    : macro, knife mid-slice through a half onion (ring face to camera), juice beads, vapour plume rising (frame 0)
  cells   : onion epidermis cells (brightfield look), each holding gold cytoplasm and teal enzyme sacs, slow dolly
  cut     : a giant blade edge sweeps through the cell layer; sacs burst; teal and gold mix
  gas     : in the mixed juice, purple 'second enzyme' blobs turn the mix into gas bubbles that rise and leave
  eye     : extreme macro of an eye; vapour drifts in; a tear wells along the lid and spills
  lab     : lab bench, halved onion in a petri dish, glass tubes (2002 discovery beat)
  calm    : same kitchen set, knife slices a second onion, NO vapour (gene silenced)
  ending  : hook set again (loops to frame 0)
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
sc = bpy.context.scene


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


def dark_world(c=(0.012, 0.009, 0.007), s=1.0):
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*c, 1)
    bg.inputs[1].default_value = s
    return w


# ---------------------------------------------------------------- vapour
class Vapor:
    """Volume domain box with animated 4D noise, drifting upward and toward +y; density ramps with 'amount'."""

    def __init__(self, name, center, size, density=8.0, scale=55.0, seed=0.0, color=(0.92, 0.96, 1.0)):
        m, nt, out = L.node_mat(name)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        self.mp = nt.nodes.new("ShaderNodeMapping")
        nt.links.new(tc.outputs["Object"], self.mp.inputs["Vector"])
        self.n = nt.nodes.new("ShaderNodeTexNoise")
        self.n.noise_dimensions = "4D"
        self.n.inputs["Scale"].default_value = scale
        self.n.inputs["Detail"].default_value = 5.0
        self.n.inputs["Roughness"].default_value = 0.62
        self.n.inputs["Distortion"].default_value = 0.6
        nt.links.new(self.mp.outputs[0], self.n.inputs["Vector"])
        # shape: column narrow at bottom, widening and fading toward top; centred at object origin (bottom)
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Object"], sep.inputs[0])
        hz = size[2]
        zf = L.math_node(nt, "DIVIDE", sep.outputs["Z"], vb=hz)                       # 0..1 up the column
        width = L.math_node(nt, "ADD", L.math_node(nt, "MULTIPLY", zf.outputs[0], vb=size[0] * 0.45).outputs[0],
                            vb=size[0] * 0.10)
        ax = L.math_node(nt, "DIVIDE", L.math_node(nt, "ABSOLUTE", sep.outputs["X"]).outputs[0], width.outputs[0])
        ay = L.math_node(nt, "DIVIDE", L.math_node(nt, "ABSOLUTE", sep.outputs["Y"]).outputs[0], width.outputs[0])
        rad = L.math_node(nt, "SQRT", L.math_node(nt, "ADD", L.math_node(nt, "MULTIPLY", ax.outputs[0], ax.outputs[0]).outputs[0],
                                                  L.math_node(nt, "MULTIPLY", ay.outputs[0], ay.outputs[0]).outputs[0]).outputs[0])
        side = L.math_node(nt, "SUBTRACT", va=1.0, b=rad.outputs[0], clamp=True)
        top = L.math_node(nt, "SUBTRACT", va=1.0, b=zf.outputs[0], clamp=True)
        bot = L.math_node(nt, "MINIMUM", L.math_node(nt, "MULTIPLY", zf.outputs[0], vb=12.0).outputs[0], vb=1.0)
        mask = L.math_node(nt, "MULTIPLY", L.math_node(nt, "MULTIPLY", side.outputs[0], top.outputs[0]).outputs[0], bot.outputs[0])
        wisp = L.ramp(nt, self.n.outputs["Fac"], [(0.48, (0, 0, 0)), (0.66, (1, 1, 1))])
        d = L.math_node(nt, "MULTIPLY", wisp.outputs[0], mask.outputs[0])
        self.amt = L.math_node(nt, "MULTIPLY", d.outputs[0], vb=density)
        self.density = density
        vol = nt.nodes.new("ShaderNodeVolumePrincipled")
        vol.inputs["Color"].default_value = (*color, 1)
        vol.inputs["Anisotropy"].default_value = 0.6
        nt.links.new(self.amt.outputs[0], vol.inputs["Density"])
        nt.links.new(vol.outputs[0], out.inputs["Volume"])
        v, f = box((0, 0, hz / 2), size)
        self.obj = L.mesh_obj(name, v, f, m, smooth=False)
        self.obj.location = center
        self.seed = seed

    def update(self, t, amount=1.0, rise=0.012, drift=0.004):
        self.n.inputs["W"].default_value = self.seed + t * 0.35
        self.mp.inputs["Location"].default_value = (0.0, -drift * t, -rise * t)
        self.amt.inputs[1].default_value = self.density * amount


def box(center, size):
    cx, cy, cz = center
    sx, sy, sz = (s / 2 for s in size)
    v = [(cx + x * sx, cy + y * sy, cz + z * sz) for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return v, f


# ---------------------------------------------------------------- onion pieces
OR_, OL = 0.040, 0.090    # bulb radius, length (root -y .. tip +y)


def onion_r(y):
    u = np.clip(y / (OL / 2), -0.999, 0.999)
    shape = np.sqrt(np.clip(1 - u * u, 0, 1)) ** 0.85
    shape *= (1.0 - 0.10 * u)          # a little fuller toward the root
    return OR_ * shape / 1.0


def onion_section(name, y0, y1, skin, nth=96, ny=40, root_cap=True):
    """Upper half (z>=0) of the bulb between y0<y1: side surface only."""
    ys = np.linspace(y0, y1, ny)
    th = np.linspace(0, math.pi, nth)
    v = []
    for y in ys:
        r = float(onion_r(y))
        for t in th:
            # tiny lumpy irregularity so the silhouette is not a perfect lathe
            rr = r * (1 + 0.012 * math.sin(5 * t + 3 * y / OL) + 0.006 * math.sin(13 * t))
            v.append((rr * math.cos(t), y, rr * math.sin(t)))
    f = L.grid_faces(nth, ny)
    f = [(a, d, c, b) for a, b, c, d in f]
    return L.mesh_obj(name, v, f, skin)


RING_FR = np.array([0.0, 0.05, 0.11, 0.18, 0.26, 0.345, 0.43, 0.52, 0.61, 0.70, 0.785, 0.865, 0.935, 0.985, 1.0])


def layer_mats(n, seed=0):
    rng = np.random.default_rng(seed)
    mats = []
    for i in range(n):
        f = i / max(1, n - 1)          # 0 centre .. 1 outer
        base = lerp((0.90, 0.92, 0.82), (0.93, 0.88, 0.66), f) * rng.uniform(0.95, 1.02)
        if i % 3 == 1:
            base = base * np.array([0.98, 1.0, 0.94])
        mats.append(L.onion_layer_material("ly%d_%d" % (seed, i), tuple(np.clip(base, 0, 1)), seed=i + seed * 10))
    return mats


def ring_face(name, y, mats, memb, nth=180, flip=False, seed=0, film=None, depth=0.0045, skin=None):
    """Cut face built from CLOSED layer solids (front face, back face, inner and outer walls), so subsurface
    scattering gives real translucency and the hair-thin gaps between layers read as membranes. Thickness, centre,
    protrusion and gap vary around each ring. The outermost thin layer uses the papery skin material."""
    rng = np.random.default_rng(seed)
    r = float(onion_r(y))
    sgn = -1.0 if flip else 1.0
    objs = []
    edges = RING_FR * r
    nb = 6
    ts = np.linspace(0, math.pi, nth)
    nl = len(edges) - 1
    wob = []
    for i in range(nl + 1):
        ph = rng.uniform(0, 6.28, 3)
        amp = (0.0009 + 0.0012 * rng.random()) * (i / nl) ** 0.7 if 0 < i < nl else 0.0
        wob.append(amp * (0.6 * np.sin(2 * ts + ph[0]) + 0.3 * np.sin(5 * ts + ph[1]) + 0.1 * np.sin(11 * ts + ph[2])))
    cx = 0.0016
    for i in range(nl):
        e0 = edges[i] + wob[i] + cx * (1 - i / nl) ** 2
        e1 = edges[i + 1] + wob[i + 1] + cx * (1 - (i + 1) / nl) ** 2
        gap0 = 0.00004 + 0.00003 * (1 + np.sin(3 * ts + rng.uniform(0, 6)))
        a0 = (np.zeros(nth) if i == 0 else e0 + gap0)
        a1 = e1 - gap0
        dy = rng.uniform(-0.0003, 0.0003) + 0.00012 * np.sin(ts * 2 + rng.uniform(0, 6))
        bev = rng.uniform(0.00004, 0.00012)
        V = []
        for side in (0, 1):      # 0 front, 1 back
            for k in range(nb):
                u = k / (nb - 1)
                rr = a0 + (a1 - a0) * u
                rec = (bev * (1 - math.sin(math.pi * u)) ** 3.0 - 0.00006 * math.sin(math.pi * u)) if side == 0 else 0.0
                for j, t in enumerate(ts):
                    yy_ = y + sgn * (dy[j] - rec) if side == 0 else y - sgn * depth
                    V.append((rr[j] * math.cos(t), yy_, rr[j] * math.sin(t)))
        n = nb * nth
        F = []
        for k in range(nb - 1):
            for j in range(nth - 1):
                a_ = k * nth + j
                q = (a_, a_ + 1, a_ + nth + 1, a_ + nth)       # front
                F.append(q if flip else q[::-1])
                qb = (n + a_, n + a_ + 1, n + a_ + nth + 1, n + a_ + nth)
                F.append(qb[::-1] if flip else qb)
        for j in range(nth - 1):   # inner wall (k=0) and outer wall (k=nb-1)
            a_, b_ = j, j + 1
            q = (a_, b_, n + b_, n + a_)
            F.append(q[::-1] if flip else q)
            a_, b_ = (nb - 1) * nth + j, (nb - 1) * nth + j + 1
            q = (a_, n + a_, n + b_, b_)
            F.append(q[::-1] if flip else q)
        for j in (0, nth - 1):     # the two flat ends on the board
            for k in range(nb - 1):
                a_, b_ = k * nth + j, (k + 1) * nth + j
                q = (a_, b_, n + b_, n + a_)
                F.append(q if (j == 0) != flip else q[::-1])
        mat = skin if (skin is not None and i == nl - 1) else mats[i % len(mats)]
        objs.append(L.mesh_obj("%s_l%d" % (name, i), V, F, mat))
    if film is not None:   # thin wet juice film with tiny ripples, just proud of the face
        nr = 50
        V = []
        for k in range(nr):
            rr = r * 0.97 * k / (nr - 1)
            for t in ts:
                bumpy = 0.00004 * math.sin(rr * 9000 + t * 7) * math.sin(t * 23 + rr * 4000)
                V.append((rr * math.cos(t), y + sgn * (0.00045 + bumpy), rr * math.sin(t)))
        F = L.grid_faces(nth, nr)
        if flip:
            F = [tuple(reversed(q)) for q in F]
        objs.append(L.mesh_obj(name + "_film", V, F, film))
    return objs, r


def onion_solid(name, y0, y1, mat, nth=160, ny=30, nr=36, cap0=True, cap1=True, scale=1.0):
    """Closed upper-half bulb section between y0<y1 (side + flat bottom + half-disc caps), one mesh, so subsurface
    scattering behaves like a real solid."""
    ys = np.linspace(y0, y1, ny)
    th = np.linspace(0, math.pi, nth)
    V, F = [], []

    def rad(y, t):
        r = float(onion_r(y)) * scale
        return r * (1 + 0.012 * math.sin(5 * t + 3 * y / OL) + 0.006 * math.sin(13 * t))
    for y in ys:
        for t in th:
            r = rad(y, t)
            V.append((r * math.cos(t), y, r * math.sin(t)))
    for j in range(ny - 1):
        for i in range(nth - 1):
            a = j * nth + i
            F.append((a, a + nth, a + nth + 1, a + 1))
    for j in range(ny - 1):          # bottom (z = 0)
        a0, a1 = j * nth, j * nth + nth - 1
        b0, b1 = (j + 1) * nth, (j + 1) * nth + nth - 1
        F.append((a0, a1, b1, b0))

    def cap(j, flip):
        y = ys[j]
        base = len(V)
        for k in range(1, nr):
            f = k / nr
            for i, t in enumerate(th):
                r = rad(y, t) * f
                V.append((r * math.cos(t), y, r * math.sin(t)))
        c = len(V)
        V.append((0.0, y, 0.0))
        ring = [base + (k - 1) * nth for k in range(1, nr)] + [j * nth]
        for i in range(nth - 1):
            q = (c, ring[0] + i, ring[0] + i + 1)
            F.append(q[::-1] if flip else q)
        for k in range(len(ring) - 1):
            for i in range(nth - 1):
                a, b = ring[k] + i, ring[k + 1] + i
                q = (a, b, b + 1, a + 1)
                F.append(q[::-1] if flip else q)
    if cap0:
        cap(0, True)
    if cap1:
        cap(ny - 1, False)
    return L.mesh_obj(name, V, F, mat)


def knife(name, steel, y, length=0.24, height=0.032, thick=0.0018):
    """Chef's knife blade in the XZ plane at Y=y; edge at z=0 (object), spine at z=height; tip toward +x.
    Returns the blade object (origin at the edge directly over x=0)."""
    nx, nz = 120, 16
    xs = np.linspace(-0.14, 0.10, nx)
    verts, faces = [], []

    def edge_z(x):
        # straight edge rising toward the tip (last 6 cm)
        return 0.0 if x < 0.04 else ((x - 0.04) / 0.06) ** 2 * height * 0.85

    def spine_z(x):
        return height if x < 0.02 else height - ((x - 0.02) / 0.08) ** 1.6 * height * 0.15
    for side in (1, -1):
        for x in xs:
            e, s = edge_z(x), spine_z(x)
            for k in range(nz):
                f = k / (nz - 1)
                z = e + (s - e) * f
                t = thick * (0.06 + 0.94 * f ** 0.6) / 2
                verts.append((x, side * t, z))
    n = nx * nz
    for side in (0, 1):
        o = side * n
        for i in range(nx - 1):
            for k in range(nz - 1):
                a = o + i * nz + k
                q = (a, a + nz, a + nz + 1, a + 1)
                faces.append(q if side == 0 else tuple(reversed(q)))
    for i in range(nx - 1):  # spine + edge strips
        a, b = i * nz + nz - 1, (i + 1) * nz + nz - 1
        faces.append((a, b, n + b, n + a)[::-1])
        a, b = i * nz, (i + 1) * nz
        faces.append((a, b, n + b, n + a))
    o = L.mesh_obj(name, verts, faces, steel, smooth=True)
    o.location = (0, y, 0)
    return o


def kitchen_set(rng, dark=True):
    M = {"board": L.wood_material("board"), "skin": L.peeled_material(), "steel": L.steel_material(),
         "glint": L.glint_material()}
    bv, bf = box((0, -0.05, -0.009), (0.6, 0.45, 0.018))
    L.mesh_obj("board", bv, bf, M["board"], smooth=False)
    dark_world()
    # background bokeh: warm pendant blobs and a cool window strip far behind
    for k in range(9):
        p = (rng.uniform(-0.5, 0.5), rng.uniform(-1.6, -1.0), rng.uniform(0.05, 0.55))
        e = L.emissive("bk%d" % k, (1.0, 0.62, 0.32) if k % 3 else (0.7, 0.8, 1.0), rng.uniform(2.0, 6.0))
        v, f = L.ICO
        L.mesh_obj("bk%d" % k, v * rng.uniform(0.012, 0.03) + np.array(p), f, e)
    wv, wf = box((-0.25, -1.4, 0.35), (0.5, 0.02, 0.5))
    L.mesh_obj("window", wv, wf, L.emissive("win", (0.75, 0.85, 1.0), 1.2), smooth=False)
    # lights: warm key front-left, strong cool back light (rim + vapour), soft fill
    L.area_light("key", (0.16, 0.30, 0.34), (0, 0, 0.02), 4.0, 0.25, (1.0, 0.84, 0.64))
    sv, sf = box((0.05, 0.10, 0.55), (0.7, 0.5, 0.01))
    L.mesh_obj("softbox", sv, sf, L.emissive("soft", (1.0, 0.95, 0.88), 1.6), smooth=False)
    L.area_light("back", (0.10, -0.25, 0.12), (0, 0.01, 0.03), 12.0, 0.10, (1.0, 0.95, 0.88))
    L.area_light("fill", (0.35, 0.30, 0.10), (0, 0, 0.02), 1.5, 0.4, (0.9, 0.92, 1.0))
    L.area_light("face", (0.02, 0.32, 0.09), (0, 0.012, 0.02), 1.4, 0.16, (1.0, 0.88, 0.72))
    return M


def juice_beads(rng, face_y, r_face, mat, n=26, zmin=0.25):
    """Small wet beads sitting on the ring face (mostly on membranes)."""
    for k in range(n):
        t = rng.uniform(0.15, math.pi - 0.15)
        rr = r_face * rng.uniform(zmin, 0.95)
        x, z = rr * math.cos(t), rr * math.sin(t)
        L.drop("bead%d" % k, (x, face_y + 0.0003, z), rng.uniform(0.0003, 0.0009), mat, squash=0.45,
               axis=(0, 1, 0))


class Spray:
    """Tiny juice droplets popping from the cut line and flying up/out (ballistic)."""

    def __init__(self, rng, mat, y, xr, n=40, t0=0.0, t1=3.0, base=0.0):
        self.d = []
        for k in range(n):
            ts = rng.uniform(t0, t1)
            x = rng.uniform(-xr, xr)
            v = np.array([rng.normal(0, 0.06), rng.uniform(0.04, 0.16), rng.uniform(0.12, 0.32)])
            o = L.drop("spr%d" % k, (0, 0, 0), rng.uniform(0.00018, 0.0005), mat, squash=1.0)
            self.d.append((o, ts, np.array([x, y, base]), v))

    def update(self, t, ztop):
        for o, ts, p0, v in self.d:
            dt = t - ts
            if dt < 0 or dt > 0.5:
                o.hide_render = True
                continue
            o.hide_render = False
            p = p0 + v * dt + np.array([0, 0, -4.9 * dt * dt])
            p[2] += ztop(p0[0])
            o.location = p


def build_hook(shot, ending=False, calm=False, lab=False):
    rng = np.random.default_rng(3)
    M = kitchen_set(rng)
    yf = 0.012                   # front ring face (toward camera, +y)
    sl = 0.006                   # slice thickness
    yk = yf - sl                 # knife plane
    rf = float(onion_r(yk))
    mats = layer_mats(len(RING_FR) - 1)
    skin_s = L.papery_skin_material("papers")
    film = L.glint_material("film")
    y_root = -OL / 2 + 0.006
    onion_solid("body", y_root, yk - 0.0035, L.onion_flesh2_material("flesh2", R=rf, seed=4), cap0=True, cap1=False)
    onion_solid("bodyskin", y_root - 0.001, yk, L.papery_skin_material("paperb", face_y=yk, recede=0.0008), cap0=False,
                cap1=False, scale=1.004, nr=2)
    ring_face("bodyface", yk - 0.0001, mats, None, seed=3, film=film, depth=0.0035, skin=skin_s)
    piv = L.link(bpy.data.objects.new("piv", None))
    piv.location = (0, yf, 0)
    ff, rface = ring_face("sliceface", yf, mats, None, seed=1, film=film, depth=(yf - yk - 0.0002), skin=skin_s)
    for o in ff:
        o.parent = piv
        o.location = (0, -yf, 0)
    juice_beads(rng, yf, rface, M["glint"])
    blade = knife("knife", M["steel"], yk + 0.0012)
    sp = Spray(rng, M["glint"], yk + 0.002, rf * 0.8, n=0 if (calm or lab) else 36, t0=(-3.0 if ending else 0.0), t1=(0.0 if ending else 1.6))
    vap = [] if True else [Vapor("vap0", (0.0, yk + 0.004, 0.015), (0.07, 0.05, 0.11), density=900.0, scale=70.0, seed=1.0),
                           Vapor("vap1", (0.012, yk + 0.010, 0.03), (0.06, 0.05, 0.10), density=600.0, scale=95.0, seed=7.0)]
    cam = L.make_camera(lens=60, fstop=2.0)
    D = shot["dur"]

    def ztop(x):
        return math.sqrt(max(0.0, rf * rf - x * x))

    def upd(t, f):
        tt = t
        if ending:      # approach the frame-0 moment so the loop is seamless
            hz = lerp(rf * 1.30, rf * 0.62, 1 - (1 - min(1.0, tt / D)) ** 2)
            tip = 0.0
            ztime = tt - D
        elif calm:
            hz = lerp(rf * 1.30, 0.0, ease(tt / 2.4))
            tip = -ease((tt - 2.5) / 1.4) * 0.26
            ztime = tt
        elif lab:
            hz = 0.25
            tip = -0.26
            ztime = 10.0
        else:
            hz = lerp(rf * 0.62, 0.0, ease(tt / 1.5))
            tip = -ease((tt - 1.5) / 1.3) * 0.26
            ztime = tt
        blade.location = (0.015 + 0.01 * (tt if not ending else tt - D), yk + 0.0012, float(hz))
        piv.rotation_euler = (tip, 0, 0)
        sp.update(ztime, ztop)
        for k, v in enumerate(vap):
            v.update(tt + 2.0, amount=1.0)
        a = tt / max(D, 1e-3)
        if ending:
            eye = lerp((0.135, 0.28, 0.125), (0.12, 0.25, 0.115), a)
        elif calm:
            eye = lerp((0.16, 0.23, 0.12), (0.14, 0.21, 0.105), a)
        elif lab:
            ang = lerp(1.15, 0.25, ease(a))
            eye = np.array((0.24 * math.sin(ang), 0.24 * math.cos(ang) + 0.01, 0.16 - 0.02 * a))
        else:
            eye = lerp((0.12, 0.25, 0.115), (0.105, 0.215, 0.10), a)
        L.look_at(cam, tuple(eye), (0.004, yf - 0.006, 0.030 if not lab else 0.02),
                  focus=float(np.linalg.norm(eye - np.array((0, yf, 0.022)))))
        if lab:
            cam.data.dof.aperture_fstop = 5.6
            cam.data.dof.focus_distance = float(np.linalg.norm(eye - np.array((0.0, yf - 0.004, 0.02))))
    return upd


# ---------------------------------------------------------------- cell-scale shots (units: 1 = 1 mm)
def superellipsoid(a, b, c, e=0.25, nu=40, nv=20):
    """Rounded box (superellipsoid) mesh with semi-axes a,b,c."""
    def sg(x, p):
        return np.sign(x) * np.abs(x) ** p
    v = []
    for j in range(nv + 1):
        phi = -math.pi / 2 + math.pi * j / nv
        for i in range(nu):
            th = 2 * math.pi * i / nu
            x = a * sg(math.cos(phi), e) * sg(math.cos(th), e)
            y = b * sg(math.cos(phi), e) * sg(math.sin(th), e)
            z = c * sg(math.sin(phi), e)
            v.append((x, y, z))
    f = []
    for j in range(nv):
        for i in range(nu):
            a0 = j * nu + i
            b0 = j * nu + (i + 1) % nu
            f.append((a0, b0, b0 + nu, a0 + nu))
    return np.array(v), f


def blob(rng, r, lump=0.18, sub=3):
    v, f = L.icosphere(sub)
    v = v.copy()
    k = rng.normal(size=(6, 3))
    disp = sum(np.sin(v @ k[i] * (2 + i) + rng.uniform(0, 6)) for i in range(6)) / 6
    return v * (r * (1 + lump * disp))[:, None], f


class CellField:
    """Staggered rows of elongated onion epidermis cells; each has a glassy wall, gold cytoplasm and teal sacs."""

    def __init__(self, rng, nx=7, ny=9, Lc=0.26, Wc=0.055, Hc=0.035):
        self.M = {"wall": L.cell_wall_material(), "gold": L.goo_material("gold", (0.95, 0.62, 0.12), emit=0.6, trans=0.4),
                  "teal": L.goo_material("teal", (0.10, 0.80, 0.75), emit=1.2, trans=0.3),
                  "nuc": L.goo_material("nuc", (0.55, 0.5, 0.45), emit=0.0, trans=0.5)}
        self.cells = []
        wv, wf = superellipsoid(Lc / 2, Wc / 2, Hc / 2, e=0.22)
        gv, gf = superellipsoid(Lc / 2 * 0.9, Wc / 2 * 0.8, Hc / 2 * 0.72, e=0.3, nu=32, nv=14)
        for j in range(ny):
            off = (j % 2) * Lc * 0.5 + rng.uniform(-0.03, 0.03)
            for i in range(nx):
                cx = (i - nx / 2) * (Lc + 0.004) + off
                cy = (j - ny / 2) * (Wc + 0.004)
                sl = rng.uniform(0.85, 1.15)
                c = np.array([cx, cy, 0.0])
                sc_ = np.array([sl, rng.uniform(0.92, 1.08), rng.uniform(0.9, 1.1)])
                w = L.mesh_obj("w%d_%d" % (i, j), wv * sc_ + c, wf, self.M["wall"])
                g = L.mesh_obj("g%d_%d" % (i, j), gv * sc_ + c, gf, self.M["gold"])
                sacs = []
                for k in range(int(rng.integers(4, 7))):
                    p = c + np.array([rng.uniform(-0.38, 0.38) * Lc * sl, rng.uniform(-0.25, 0.25) * Wc, rng.uniform(-0.15, 0.15) * Hc])
                    bv, bf = blob(rng, rng.uniform(0.0055, 0.009), 0.12, 2)
                    sacs.append(L.mesh_obj("s%d_%d_%d" % (i, j, k), bv + p, bf, self.M["teal"]))
                nv_, nf_ = blob(rng, 0.011, 0.08, 2)
                nuc = L.mesh_obj("n%d_%d" % (i, j), nv_ * np.array([1.3, 1, 0.8]) + c + np.array([rng.uniform(-0.2, 0.2) * Lc, 0, 0]), nf_, self.M["nuc"])
                self.cells.append({"c": c, "w": w, "g": g, "s": sacs, "n": nuc, "L": Lc * sl})


def micro_lights(bright=True):
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.05, 0.045, 0.035, 1)
    bg.inputs[1].default_value = 1.0
    # brightfield: warm backlight plane under the cells, soft top fill, cool rim
    pv, pf = box((0, 0, -0.06), (6, 6, 0.002))
    L.mesh_obj("bf", pv, pf, L.emissive("bfm", (1.0, 0.93, 0.78), 0.9 if bright else 0.35), smooth=False)
    L.area_light("top", (0.3, 0.6, 0.8), (0, 0, 0), 0.08, 0.6, (1.0, 0.95, 0.9))
    L.area_light("rim", (-0.6, -0.4, 0.25), (0, 0, 0), 0.05, 0.3, (0.7, 0.85, 1.0))


def build_cells(shot):
    rng = np.random.default_rng(11)
    micro_lights()
    F = CellField(rng)
    cam = L.make_camera(lens=50, fstop=2.0)
    D = shot["dur"]

    def upd(t, f):
        a = t / D
        eye = lerp((-0.30, -0.42, 0.30), (-0.10, -0.30, 0.22), ease(a))
        tgt = lerp((-0.12, -0.02, 0.0), (0.02, 0.0, 0.0), ease(a))
        L.look_at(cam, tuple(eye), tuple(tgt), focus=float(np.linalg.norm(eye - tgt)))
        for c in F.cells:   # gentle cytoplasmic streaming: sacs drift
            for k, sobj in enumerate(c["s"]):
                sobj.location = (0.004 * math.sin(t * 0.9 + k * 1.7 + c["c"][0] * 20), 0.0015 * math.cos(t * 0.7 + k), 0.0)
    return upd


class Burst:
    """Particles released from ruptured cells: gold + teal droplets flowing out and mixing; optional gas bubbles."""

    def __init__(self, rng, M, n=400):
        self.p = []
        mats = [M["gold"], M["teal"]]
        for k in range(n):
            bv, bf = blob(rng, rng.uniform(0.0025, 0.0055), 0.15, 1)
            o = L.mesh_obj("bp%d" % k, bv, bf, mats[k % 2])
            o.hide_render = True
            self.p.append(o)


def build_cut(shot):
    """Blade edge (steel wedge) sweeps through the cell layer; walls it passes vanish, contents spill and mix."""
    rng = np.random.default_rng(12)
    micro_lights()
    F = CellField(rng)
    steel = L.steel_material("bigsteel")
    # wedge blade: edge along y, moving along +x; lies above and cuts down through the layer
    bv = [(-0.004, -1.0, -0.05), (0.004, -1.0, -0.05), (0.0, -1.0, -0.06), (-0.04, -1.0, 0.6), (0.04, -1.0, 0.6),
          (-0.004, 1.0, -0.05), (0.004, 1.0, -0.05), (0.0, 1.0, -0.06), (-0.04, 1.0, 0.6), (0.04, 1.0, 0.6)]
    bf = [(2, 1, 6, 7), (0, 2, 7, 5), (1, 4, 9, 6), (0, 5, 8, 3), (3, 8, 9, 4), (0, 3, 4, 1, 2), (5, 7, 6, 9, 8)]
    blade = L.mesh_obj("blade", bv, bf, steel, smooth=False)
    parts = []
    for c in F.cells:
        n = 30
        P_ = []
        for k in range(n):
            mat = F.M["gold"] if k % 2 else F.M["teal"]
            v_, f_ = blob(rng, rng.uniform(0.003, 0.006), 0.15, 1)
            o = L.mesh_obj("p", v_, f_, mat)
            o.hide_render = True
            loc0 = c["c"] + np.array([rng.uniform(-0.45, 0.45) * c["L"], rng.uniform(-0.022, 0.022), rng.uniform(-0.012, 0.012)])
            vel = np.array([rng.normal(0, 0.03), rng.normal(0, 0.03), rng.uniform(-0.005, 0.02)])
            P_.append((o, loc0, vel, rng.uniform(0, 6.28)))
        parts.append(P_)
    cam = L.make_camera(lens=45, fstop=2.2)
    D = shot["dur"]
    x0, x1 = -0.9, 0.9

    def upd(t, f):
        bx = lerp(x0, x1, min(1.0, t / (D * 0.75)))
        blade.location = (float(bx), 0, 0)
        blade.rotation_euler = (0, 0, 0.35)
        for c, P_ in zip(F.cells, parts):
            # distance of the cell centre from the (rotated) blade line
            d = (c["c"][0] - bx) * math.cos(0.35) + c["c"][1] * math.sin(0.35)
            tr = d < 0.0
            if tr:
                age = (-d) / ((x1 - x0) / (D * 0.75))
                c["w"].hide_render = True
                c["g"].hide_render = True
                for sobj in c["s"]:
                    sobj.hide_render = True
                c["n"].hide_render = True
                for o, l0, v, ph in P_:
                    o.hide_render = False
                    sw = np.array([math.sin(age * 2 + ph), math.cos(age * 1.7 + ph), 0]) * 0.006 * min(age, 1)
                    o.location = tuple(l0 + v * min(age, 1.6) + sw)
            else:
                c["w"].hide_render = False
        a = t / D
        eye = lerp((0.10, -0.50, 0.36), (0.25, -0.42, 0.30), a)
        tgt = (float(lerp(-0.1, 0.15, a)), 0.0, 0.0)
        L.look_at(cam, tuple(eye), tgt, focus=float(np.linalg.norm(eye - np.array(tgt))))
    return upd


def build_gas(shot):
    """Close on the mixed juice: purple enzyme blobs meet gold/teal droplets; each contact releases a gas
    bubble (clear, faint glow) that rises out of frame."""
    rng = np.random.default_rng(13)
    micro_lights(bright=False)
    M = {"gold": L.goo_material("gold", (0.95, 0.62, 0.12), emit=0.6, trans=0.4),
         "teal": L.goo_material("teal", (0.10, 0.80, 0.75), emit=1.2, trans=0.3),
         "enz": L.protein_material("enz", (0.62, 0.30, 0.85), emit=0.8),
         "gas": L.goo_material("gas", (0.85, 0.95, 1.0), emit=0.9, trans=0.9, sss=0.0),
         "film": L.goo_material("film", (0.75, 0.62, 0.30), emit=0.05, trans=0.7)}
    # juice film surface (wavy sheet)
    xs = np.linspace(-0.4, 0.4, 120)
    X, Y = np.meshgrid(xs, xs)
    Z = 0.004 * np.sin(X * 30) * np.cos(Y * 24) - 0.01
    film = L.mesh_obj("film", np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1), L.grid_faces(120, 120), M["film"])
    drops, enz, gas = [], [], []
    for k in range(120):
        v_, f_ = blob(rng, rng.uniform(0.004, 0.008), 0.15, 2)
        o = L.mesh_obj("d%d" % k, v_, f_, M["gold"] if k % 2 else M["teal"])
        drops.append((o, np.array([rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), rng.uniform(-0.004, 0.01)]), rng.uniform(0, 6.28)))
    for k in range(14):
        v_, f_ = blob(rng, rng.uniform(0.016, 0.022), 0.28, 3)
        o = L.mesh_obj("e%d" % k, v_, f_, M["enz"])
        enz.append((o, np.array([rng.uniform(-0.22, 0.22), rng.uniform(-0.22, 0.22), 0.012]), rng.uniform(0, 6.28)))
    for k in range(60):
        v_, f_ = L.icosphere(2)
        r = rng.uniform(0.005, 0.011)
        o = L.mesh_obj("g%d" % k, v_ * r, f_, M["gas"])
        e = enz[k % len(enz)]
        gas.append((o, e, rng.uniform(0.2, shot["dur"] - 0.3), np.array([rng.normal(0, 0.02), rng.normal(0, 0.02), rng.uniform(0.09, 0.15)])))
    cam = L.make_camera(lens=50, fstop=2.0)
    D = shot["dur"]

    def upd(t, f):
        for o, p, ph in drops:
            o.location = tuple(p + np.array([0.01 * math.sin(t * 0.8 + ph), 0.01 * math.cos(t * 0.6 + ph), 0]))
        for o, p, ph in enz:
            o.location = tuple(p + np.array([0.012 * math.sin(t * 0.7 + ph), 0.012 * math.cos(t * 0.5 + ph), 0]))
            o.rotation_euler = (t * 0.3 + ph, t * 0.2, ph)
        for o, e, ts, v in gas:
            dt = t - ts
            if dt < 0:
                o.hide_render = True
                continue
            o.hide_render = False
            base = np.array(e[0].location)
            o.location = tuple(base + np.array([0, 0, 0.02]) + v * dt + np.array([0.01 * math.sin(dt * 3), 0, 0]))
            o.scale = (min(1.0, dt * 3),) * 3
        a = t / D
        eye = lerp((0.0, -0.42, 0.22), (0.05, -0.36, 0.26), a)
        L.look_at(cam, tuple(eye), (0.0, 0.0, 0.05 + 0.05 * a), focus=float(np.linalg.norm(eye)))
    return upd


BUILD = {"hook": build_hook, "cells": build_cells, "cut": build_cut, "gas": build_gas, "ending": lambda s: build_hook(s, ending=True), "calm": lambda s: build_hook(s, calm=True), "lab": lambda s: build_hook(s, lab=True)}

# ---------------------------------------------------------------- main
starts, acc = [], 0
for s in cfg["shots"]:
    starts.append(acc)
    acc += int(round(s["dur"] * FPS))
json.dump({"fps": FPS, "shots": [{"name": s["name"], "start": st, "n": int(round(s["dur"] * FPS))}
                                 for s, st in zip(cfg["shots"], starts)]},
          open(os.path.join(outdir, "overlay.json"), "w"), indent=1)
L.setup_render(SAMPLES, SCALE)
sc.cycles.volume_bounces = 1
sc.cycles.volume_step_rate = float(os.environ.get("VSTEP", 6.0))
sc.cycles.volume_max_steps = 96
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
        sc.render.filepath = os.path.join(outdir, "f_%04d.png" % f)
        bpy.ops.render.render(write_still=True)
        print("frame", f, s["name"], "%.1fs" % (time.time() - t0), flush=True)
