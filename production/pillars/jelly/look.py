#!/usr/bin/env python3
"""Immortal jellyfish: shared look (materials, medusa rig, water, marine snow).
Imported by scene.py. Blender bpy (Cycles CPU)."""
import math

import bpy
import numpy as np

rng = np.random.default_rng(7)
sc = bpy.context.scene
col = sc.collection


def setup_render(samples=32, scale=1.0):
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.02
    sc.cycles.max_bounces = 16
    sc.cycles.diffuse_bounces = 1
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 24
    sc.cycles.volume_bounces = 0
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 1.0
    sc.render.use_persistent_data = True
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.resolution_percentage = int(scale * 100)
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = 0.0
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_depth = "8"


def node_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    return m, nt, out


def gel_material(name, rim=(0.55, 0.8, 1.0), rim_str=2.6, body=(0.6, 0.85, 1.0), body_str=0.004,
                 glass=0.0, power=3.5):
    """Rim-lit gelatin: transparent body, fresnel-driven edge glow, a touch of glass."""
    m, nt, out = node_mat(name)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.22
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = power
    nt.links.new(lw.outputs["Facing"], pw.inputs[0])
    em_rim = nt.nodes.new("ShaderNodeEmission")
    em_rim.inputs[0].default_value = (*rim, 1)
    em_rim.inputs[1].default_value = rim_str
    em_body = nt.nodes.new("ShaderNodeEmission")
    em_body.inputs[0].default_value = (*body, 1)
    em_body.inputs[1].default_value = body_str
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs[0].default_value = (0.985, 0.995, 1.0, 1)
    gl = nt.nodes.new("ShaderNodeBsdfGlass")
    gl.inputs["IOR"].default_value = 1.34
    gl.inputs["Roughness"].default_value = 0.04
    gl.inputs["Color"].default_value = (0.9, 0.97, 1.0, 1)
    mix_g = nt.nodes.new("ShaderNodeMixShader")
    mix_g.inputs[0].default_value = glass
    nt.links.new(tr.outputs[0], mix_g.inputs[1])
    nt.links.new(gl.outputs[0], mix_g.inputs[2])
    # emission rim mask
    mix_e = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(pw.outputs[0], mix_e.inputs[0])
    nt.links.new(em_body.outputs[0], mix_e.inputs[1])
    nt.links.new(em_rim.outputs[0], mix_e.inputs[2])
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(mix_g.outputs[0], add.inputs[0])
    nt.links.new(mix_e.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    m.blend_method = "BLEND" if hasattr(m, "blend_method") else None
    return m, em_rim, em_body


def glow_material(name, color, strength, alpha=0.7, noise=0.0):
    """Translucent emissive tissue (manubrium, tentacles, cells)."""
    m, nt, out = node_mat(name)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (*color, 1)
    em.inputs[1].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    if noise > 0:
        tex = nt.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = 18.0
        tex.inputs["Detail"].default_value = 6.0
        ramp = nt.nodes.new("ShaderNodeMapRange")
        ramp.inputs["From Min"].default_value = 0.3
        ramp.inputs["From Max"].default_value = 0.75
        ramp.inputs["To Min"].default_value = 1 - noise
        ramp.inputs["To Max"].default_value = 1.0
        nt.links.new(tex.outputs[0], ramp.inputs[0])
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        mul.inputs[1].default_value = alpha
        nt.links.new(ramp.outputs[0], mul.inputs[0])
        nt.links.new(mul.outputs[0], mx.inputs[0])
        sm = nt.nodes.new("ShaderNodeMath")
        sm.operation = "MULTIPLY"
        sm.inputs[1].default_value = strength
        nt.links.new(ramp.outputs[0], sm.inputs[0])
        nt.links.new(sm.outputs[0], em.inputs[1])
    else:
        mx.inputs[0].default_value = alpha
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m, em, mx


def rock_material(name="rock", spot=(0.0, 0.0), spot_r=1.1, base=0.22):
    """Cheap emission-only seafloor: rock texture times a fake soft top-light pool
    centred on the subject (no light sampling, so transparent layers stay fast)."""
    m, nt, out = node_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tex = nt.nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = 3.0
    tex.inputs["Detail"].default_value = 12.0
    tex.inputs["Roughness"].default_value = 0.62
    nt.links.new(tc.outputs["Object"], tex.inputs["Vector"])
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 9.0
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMath")
    mx.operation = "MULTIPLY_ADD"
    mx.inputs[1].default_value = 0.4
    nt.links.new(vor.outputs["Distance"], mx.inputs[0])
    nt.links.new(tex.outputs[0], mx.inputs[2])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = (0.01, 0.012, 0.014, 1)
    ramp.color_ramp.elements[1].position = 0.9
    ramp.color_ramp.elements[1].color = (0.13, 0.12, 0.10, 1)
    nt.links.new(mx.outputs[0], ramp.inputs[0])
    # light pool: exp(-d^2 / r^2) around the subject, plus slope shading from the normal
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    dx = nt.nodes.new("ShaderNodeMath"); dx.operation = "SUBTRACT"; dx.inputs[1].default_value = spot[0]
    dy = nt.nodes.new("ShaderNodeMath"); dy.operation = "SUBTRACT"; dy.inputs[1].default_value = spot[1]
    nt.links.new(sep.outputs["X"], dx.inputs[0]); nt.links.new(sep.outputs["Y"], dy.inputs[0])
    vx = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(dx.outputs[0], vx.inputs["X"]); nt.links.new(dy.outputs[0], vx.inputs["Y"])
    ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"
    nt.links.new(vx.outputs[0], ln.inputs[0])
    sq = nt.nodes.new("ShaderNodeMath"); sq.operation = "POWER"; sq.inputs[1].default_value = 2.0
    nt.links.new(ln.outputs["Value"], sq.inputs[0])
    dv = nt.nodes.new("ShaderNodeMath"); dv.operation = "DIVIDE"; dv.inputs[1].default_value = -spot_r * spot_r
    nt.links.new(sq.outputs[0], dv.inputs[0])
    ex = nt.nodes.new("ShaderNodeMath"); ex.operation = "EXPONENT"
    nt.links.new(dv.outputs[0], ex.inputs[0])
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sn = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], sn.inputs[0])
    sl = nt.nodes.new("ShaderNodeMath"); sl.operation = "POWER"; sl.inputs[1].default_value = 3.0
    nt.links.new(sn.outputs["Z"], sl.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    nt.links.new(ex.outputs[0], mul.inputs[0]); nt.links.new(sl.outputs[0], mul.inputs[1])
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "MULTIPLY_ADD"
    add.inputs[1].default_value = 2.2; add.inputs[2].default_value = 0.08
    nt.links.new(mul.outputs[0], add.inputs[0])
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = "RGBA"; tint.blend_type = "MULTIPLY"
    tint.inputs["Factor"].default_value = 1.0
    tint.inputs["B"].default_value = (0.75, 0.88, 1.0, 1)
    nt.links.new(ramp.outputs[0], tint.inputs["A"])
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(tint.outputs["Result"], em.inputs[0])
    st = nt.nodes.new("ShaderNodeMath"); st.operation = "MULTIPLY"; st.inputs[1].default_value = base * 3
    nt.links.new(add.outputs[0], st.inputs[0])
    nt.links.new(st.outputs[0], em.inputs[1])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def setup_world(top=(0.004, 0.02, 0.04), bottom=(0.0, 0.002, 0.005), strength=1.0):
    w = bpy.data.worlds.new("water")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.35
    mr.inputs["From Max"].default_value = 0.85
    nt.links.new(sep.outputs["Z"], mr.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*bottom, 1)
    ramp.color_ramp.elements[1].color = (*top, 1)
    nt.links.new(mr.outputs[0], ramp.inputs[0])
    # camera rays see gradient; lighting contribution kept low
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMixRGB")
    mix.inputs[1].default_value = (0.004, 0.012, 0.02, 1)
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
    nt.links.new(ramp.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = strength
    return w


def link(o):
    if o.name not in col.objects:
        col.objects.link(o)
    return o


def mesh_obj(name, verts, faces, material=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.update()
    if smooth:
        me.shade_smooth() if hasattr(me, "shade_smooth") else None
        for p in me.polygons:
            p.use_smooth = True
    o = link(bpy.data.objects.new(name, me))
    if material:
        me.materials.append(material)
    return o


def set_verts(o, verts):
    o.data.vertices.foreach_set("co", np.asarray(verts, dtype=np.float32).ravel())
    o.data.update()


def grid_faces(nu, nv, wrap_u=True):
    faces = []
    for j in range(nv - 1):
        for i in range(nu if wrap_u else nu - 1):
            a = j * nu + i
            b = j * nu + (i + 1) % nu
            faces.append((a, b, b + nu, a + nu))
    return faces


# ---------------------------------------------------------------- medusa rig
class Medusa:
    """Turritopsis-like medusa: tall clear bell (outer + inner wall), red-orange
    manubrium/gonads, white rim bulbs, ~64 fine tentacles. Built from numpy surfaces
    so every frame can reshape it (pulse, collapse into a cyst)."""

    NU, NV = 72, 28

    def __init__(self, name="med", n_tent=64, scale=1.0, mats=None):
        self.name = name
        self.s = scale
        self.n_tent = n_tent
        self.mats = mats
        nu, nv = self.NU, self.NV
        z = np.zeros((nu * nv, 3))
        self.outer = mesh_obj(name + "_out", z, grid_faces(nu, nv), mats["gel"])
        self.inner = mesh_obj(name + "_in", z, grid_faces(nu, nv), mats["gel_in"])
        # manubrium: four-lobed blob
        self.mnu, self.mnv = 64, 32
        self.manu = mesh_obj(name + "_manu", np.zeros((self.mnu * self.mnv, 3)),
                             grid_faces(self.mnu, self.mnv), mats["manu"])
        # cyst blob (hidden until collapse)
        self.cyst = mesh_obj(name + "_cyst", np.zeros((self.mnu * self.mnv, 3)),
                             grid_faces(self.mnu, self.mnv), mats["cyst"])
        # rim bulbs: one mesh of small spheres
        self.bulb_n = n_tent
        sph_v, sph_f = icosphere(1)
        self.sph_v, self.sph_f = sph_v, sph_f
        bv = np.zeros((len(sph_v) * self.bulb_n, 3))
        bf = []
        for k in range(self.bulb_n):
            bf += [tuple(np.array(f) + k * len(sph_v)) for f in sph_f]
        self.bulbs = mesh_obj(name + "_bulbs", bv, bf, mats["bulb"])
        # tentacles: one curve with many splines
        cu = bpy.data.curves.new(name + "_tent", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.0016 * scale
        cu.bevel_resolution = 1
        cu.use_fill_caps = False
        self.TP = 26
        for _ in range(n_tent):
            sp = cu.splines.new("POLY")
            sp.points.add(self.TP - 1)
        self.tent = link(bpy.data.objects.new(name + "_tent", cu))
        cu.materials.append(mats["tent"])
        cc = bpy.data.curves.new(name + "_can", "CURVE")
        cc.dimensions = "3D"
        cc.bevel_depth = 0.0022 * scale
        cc.bevel_resolution = 2
        for _ in range(4):
            sp = cc.splines.new("POLY")
            sp.points.add(self.NV - 1)
        ring = cc.splines.new("POLY")
        ring.points.add(self.NU - 1)
        ring.use_cyclic_u = True
        self.can = link(bpy.data.objects.new(name + "_can", cc))
        cc.materials.append(mats.get("canal", mats["tent"]))
        self.phase = rng.uniform(0, 2 * math.pi, n_tent)
        self.lenvar = rng.uniform(0.45, 1.1, n_tent)
        self.curl = rng.uniform(-1, 1, n_tent)
        self.objs = [self.outer, self.inner, self.manu, self.cyst, self.bulbs, self.tent, self.can]

    def hide(self, on):
        for o in self.objs:
            o.hide_render = on

    def update(self, t, origin=(0, 0, 0), pulse_amp=1.0, collapse=0.0, tilt=(0.0, 0.0),
               tent_len=1.0, drift=(0, 0, 0), cyst_spread=0.0, cyst_shrink=0.0):
        """t seconds; collapse 0 = healthy medusa, 1 = fully a cyst on the ground."""
        s = self.s
        nu, nv = self.NU, self.NV
        c = np.clip(collapse, 0, 1)
        ce = c * c * (3 - 2 * c)
        # pulse: fast contraction, slow relaxation, ~1.1 s period
        ph = (t / 1.1) % 1.0
        p = (math.sin(ph * math.pi / 0.3) if ph < 0.3 else 0.0) * pulse_amp * (1 - ce)
        # bell profile
        u = np.linspace(0, 2 * math.pi, nu, endpoint=False)
        v = np.linspace(0.0, 1.0, nv)
        U, V = np.meshgrid(u, v)
        phi = V * math.radians(104)
        R0, H0 = 0.5 * s, 0.62 * s
        r = R0 * np.sin(phi) * (1 - 0.18 * p * V ** 1.5)
        zc = H0 * np.cos(phi) + 0.10 * s * p * V ** 2
        wob = 1 + 0.025 * np.sin(4 * U + t * 1.3) * V + 0.018 * np.sin(9 * U - t * 2.1) * V ** 2
        r = r * wob
        bell = np.stack([r * np.cos(U), r * np.sin(U), zc], -1)
        # collapsed form: a lumpy ball resting on the ground (bottom at local z=0)
        Rc = 0.17 * s
        phs = V * math.pi * 0.86
        crump = 0.14 * math.sin(math.pi * ce) * np.sin(6 * U + 3 * V * math.pi + 0.8 * t) * np.sin(V * math.pi)
        lumps = 1 + 0.07 * np.sin(5 * U + 2 + 0.3 * t) * np.sin(3 * phs) + 0.05 * np.cos(9 * U - 1) * np.sin(phs) + crump
        rs = Rc * np.sin(phs) * lumps * (1 + 0.5 * cyst_spread)
        zs = (Rc + Rc * np.cos(phs) * (1 - 0.35 * cyst_spread)) * lumps
        ball = np.stack([rs * np.cos(U), rs * np.sin(U), zs], -1)
        # mid-collapse: margin curls inward first, then everything balls up
        curl = np.clip((V - 0.5) / 0.5, 0, 1) ** 2 * math.sin(math.pi * min(1.0, ce * 1.6))
        bell_c = bell.copy()
        bell_c[..., 0] *= 1 - 0.45 * curl
        bell_c[..., 1] *= 1 - 0.45 * curl
        bell_c[..., 2] += 0.25 * s * curl
        outer3 = (1 - ce) * bell_c + ce * ball
        # extra crumple wrinkles in the transition
        outer3[..., :2] *= (1 + crump[..., None] * (1 - ce) * 1.2)
        outer = outer3.reshape(-1, 3)
        k_in = 0.86 + 0.08 * ce
        ctr = np.array([0, 0, (1 - ce) * 0 + ce * Rc])
        inner = ((outer3 - ctr) * np.array([k_in, k_in, 0.93 + 0.05 * ce]) + ctr
                 - np.array([0, 0, 0.035 * s * (1 - ce)])).reshape(-1, 3)

        def place(pts):
            pts = pts.copy()
            ax, ay = tilt
            ca, sa = math.cos(ax), math.sin(ax)
            y, z = pts[:, 1] * ca - pts[:, 2] * sa, pts[:, 1] * sa + pts[:, 2] * ca
            pts[:, 1], pts[:, 2] = y, z
            cb, sb = math.cos(ay), math.sin(ay)
            x, z = pts[:, 0] * cb + pts[:, 2] * sb, -pts[:, 0] * sb + pts[:, 2] * cb
            pts[:, 0], pts[:, 2] = x, z
            return pts + np.array(origin) + np.array(drift)

        set_verts(self.outer, place(outer))
        set_verts(self.inner, place(inner))
        # manubrium: hangs from the apex inside the bell; shrinks to the ball's core
        mu = np.linspace(0, 2 * math.pi, self.mnu, endpoint=False)
        mv = np.linspace(0, 1, self.mnv)
        MU, MV = np.meshgrid(mu, mv)
        cross = 0.86 + 0.14 * np.cos(4 * MU)
        org = 1 + 0.05 * np.sin(7 * MU + 3 * MV * math.pi + 0.6 * t) + 0.03 * np.sin(13 * MU - 5 * MV * math.pi)
        prof = (np.sin(np.minimum(MV, 0.93) * math.pi) + 0.12 * MV) ** 0.6 * (1.05 - 0.55 * MV)
        k = 1 - 0.72 * ce
        mr = 0.14 * s * prof * cross * org * (1 - 0.12 * p) * k
        top = (1 - ce) * H0 * 0.90 + ce * (Rc * 1.25)
        mz = top - MV * 0.32 * s * k
        manu = np.stack([mr * np.cos(MU), mr * np.sin(MU), mz], -1).reshape(-1, 3)
        set_verts(self.manu, place(manu))
        # cyst tissue: fills the ball as the medusa reorganises
        grow = float(np.clip((ce - 0.45) / 0.5, 0, 1))
        cr = Rc * 0.8 * (0.3 + 0.7 * grow) * (1 + 0.5 * cyst_spread) * (1 - 0.45 * cyst_shrink)
        lump = 1 + 0.035 * np.sin(5 * MU + 2 + 0.25 * t) * np.sin(3 * MV * math.pi) + 0.02 * np.cos(3 * MU - 1) * np.sin(MV * math.pi)
        cz = (np.cos(MV * math.pi) * (1 - 0.35 * cyst_spread) + 1.0) * cr * lump / (1 + 0.5 * cyst_spread) + (Rc - cr) * 0.15
        cz = cz + (1 - grow) * max(0.0, top - 0.12 * s - cr)
        cyst = np.stack([cr * np.sin(MV * math.pi) * lump * np.cos(MU),
                         cr * np.sin(MV * math.pi) * lump * np.sin(MU), cz], -1).reshape(-1, 3)
        set_verts(self.cyst, place(cyst))
        self.cyst.hide_render = bool(ce < 0.45)
        mat_alpha = self.mats.get("_cyst_al")
        if mat_alpha is not None:
            mat_alpha.inputs[1].default_value = 0.9 * grow
        # rim points (last ring of outer surface)
        rim = outer.reshape(nv, nu, 3)[-1]
        idx = (np.arange(self.n_tent) * nu // self.n_tent)
        rim_pts = rim[idx]
        # bulbs
        bsz = 0.0065 * s * (1 - 0.7 * ce)
        bv = (self.sph_v[None, :, :] * bsz + rim_pts[:, None, :]).reshape(-1, 3)
        set_verts(self.bulbs, place(bv))
        # tentacles: hang down from rim, trailing wave; retract with collapse
        L = 0.70 * s * tent_len * (1 - ce) + 1e-4
        sp_pts = []
        tt = np.linspace(0, 1, self.TP)
        for k in range(self.n_tent):
            base = rim_pts[k]
            ang = idx[k] / nu * 2 * math.pi
            out_dir = np.array([math.cos(ang), math.sin(ang), 0.0])
            l = L * self.lenvar[k]
            w = 0.09 * s * tt ** 1.2 * np.sin(7.0 * tt - t * 2.4 + self.phase[k])
            w2 = 0.07 * s * tt ** 1.3 * np.sin(5.0 * tt - t * 1.6 + 2 * self.phase[k]) + 0.10 * s * self.curl[k] * tt ** 2
            # flare out after a contraction, then trail
            flare = (0.30 + 0.18 * p) * s * np.sin(tt * math.pi * 0.5) * (1 - 0.15 * tt)
            perp = np.array([-math.sin(ang), math.cos(ang), 0.0])
            kk = (1 - ce)
            pts = (base[None, :] + out_dir[None, :] * ((flare + w) * kk)[:, None] + perp[None, :] * (w2 * kk)[:, None]
                   + np.array([0, 0, -1.0])[None, :] * (l * tt)[:, None] * (1 - 0.15 * p))
            # retraction curls tentacles up toward the rim
            if ce > 0:
                pts[:, 2] += (l * tt) * 0.4 * ce
            sp_pts.append(place(pts))
        for sp, pts in zip(self.tent.data.splines, sp_pts):
            sp.points.foreach_set("co", np.hstack([pts, np.ones((len(pts), 1))]).astype(np.float32).ravel())
        self.tent.data.bevel_depth = 0.0016 * s * (1 - 0.5 * ce)
        rad = np.tile(np.linspace(1.0, 0.25, self.TP), 1).astype(np.float32)
        for sp in self.tent.data.splines:
            sp.points.foreach_set("radius", rad)
        o3 = outer.reshape(nv, nu, 3) * np.array([0.96, 0.96, 0.98])
        for q, sp in enumerate(self.can.data.splines[:4]):
            line = place(o3[:, (q * nu) // 4 + nu // 8])
            sp.points.foreach_set("co", np.hstack([line, np.ones((nv, 1))]).astype(np.float32).ravel())
        ringp = place(o3[-1])
        self.can.data.splines[4].points.foreach_set("co", np.hstack([ringp, np.ones((nu, 1))]).astype(np.float32).ravel())
        self.can.data.bevel_depth = 0.0022 * s * (1 - 0.6 * ce)
        return rim_pts


def icosphere(sub=1):
    t = (1 + 5 ** 0.5) / 2
    v = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t),
         (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2),
         (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5),
         (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    v = [np.array(x, float) / np.linalg.norm(x) for x in v]
    for _ in range(sub):
        cache, nf = {}, []

        def mid(a, b):
            key = tuple(sorted((a, b)))
            if key not in cache:
                m = v[a] + v[b]
                v.append(m / np.linalg.norm(m))
                cache[key] = len(v) - 1
            return cache[key]
        for a, b, c in f:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
            nf += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        f = nf
    return np.array(v), f


class Snow:
    """Marine snow: small emissive specks scattered in a box around the camera target."""

    def __init__(self, n=700, box=((-3, 3), (-2, 6), (-3, 3)), size=(0.004, 0.012), material=None):
        sv, sf = icosphere(1)
        self.sv = sv
        self.n = n
        self.p0 = np.column_stack([rng.uniform(*box[0], n), rng.uniform(*box[1], n), rng.uniform(*box[2], n)])
        self.sz = rng.uniform(*size, n)
        self.vel = np.column_stack([rng.normal(0, 0.01, n), rng.normal(0, 0.01, n), rng.uniform(-0.03, -0.008, n)])
        self.box = box
        faces = []
        for k in range(n):
            faces += [tuple(np.array(f) + k * len(sv)) for f in sf]
        self.obj = mesh_obj("snow", np.zeros((n * len(sv), 3)), faces, material, smooth=False)

    def update(self, t, offset=(0, 0, 0), speed=1.0):
        p = self.p0 + self.vel * t * speed
        # wrap vertically
        lo, hi = self.box[2]
        p[:, 2] = lo + (p[:, 2] - lo) % (hi - lo)
        p = p + np.array(offset)
        v = (self.sv[None, :, :] * self.sz[:, None, None] + p[:, None, :]).reshape(-1, 3)
        set_verts(self.obj, v)


def make_camera(lens=85, fstop=1.8, sensor=36):
    cd = bpy.data.cameras.new("cam")
    cd.lens = lens
    cd.sensor_width = sensor
    cd.sensor_fit = "VERTICAL"
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = fstop
    cam = link(bpy.data.objects.new("cam", cd))
    sc.camera = cam
    return cam


def look_at(cam, eye, target, roll=0.0):
    from mathutils import Vector
    cam.location = eye
    d = Vector(target) - Vector(eye)
    q = d.to_track_quat("-Z", "Y")
    cam.rotation_euler = q.to_euler()
    cam.rotation_euler.rotate_axis("Z", roll)
    cam.data.dof.focus_distance = d.length


def area_light(name, loc, target, energy, size, color=(1, 1, 1)):
    from mathutils import Vector
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy
    ld.size = size
    ld.color = color
    lo = link(bpy.data.objects.new(name, ld))
    lo.location = loc
    lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return lo


def core_material(name, dark=(0.22, 0.004, 0.006), mid=(0.75, 0.025, 0.03), hot=(1.0, 0.18, 0.08),
                  strength=1.5, alpha=0.92, cells=0.08, contrast=0.5):
    """Glowing translucent organ: noise-varied red/orange emission, bright at the centre,
    see-through toward the silhouette (facing falloff) so it reads as a volume, not a sticker."""
    m, nt, out = node_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tex = nt.nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = 14.0
    tex.inputs["Detail"].default_value = 6.0
    tex.inputs["Roughness"].default_value = 0.5
    nt.links.new(tc.outputs["Object"], tex.inputs["Vector"])
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 26.0
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    mixv = nt.nodes.new("ShaderNodeMath")
    mixv.operation = "MULTIPLY_ADD"
    mixv.inputs[1].default_value = cells
    nt.links.new(vor.outputs["Distance"], mixv.inputs[0])
    nt.links.new(tex.outputs[0], mixv.inputs[2])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position = 0.5 - 0.5 * contrast
    cr.elements[0].color = (*dark, 1)
    cr.elements[1].position = 0.5 + 0.5 * contrast
    cr.elements[1].color = (*hot, 1)
    e = cr.elements.new(0.5)
    e.color = (*mid, 1)
    nt.links.new(mixv.outputs[0], ramp.inputs[0])
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.45
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs["Facing"], inv.inputs[1])
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 0.8
    nt.links.new(inv.outputs[0], pw.inputs[0])
    st = nt.nodes.new("ShaderNodeMath")
    st.operation = "MULTIPLY"
    st.inputs[1].default_value = strength
    nt.links.new(pw.outputs[0], st.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(ramp.outputs[0], em.inputs[0])
    nt.links.new(st.outputs[0], em.inputs[1])
    al = nt.nodes.new("ShaderNodeMath")
    al.operation = "MULTIPLY"
    al.inputs[1].default_value = alpha
    nt.links.new(pw.outputs[0], al.inputs[0])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(al.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    # soft wet highlight
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = 0.25
    add = nt.nodes.new("ShaderNodeAddShader")
    sc_g = nt.nodes.new("ShaderNodeMixShader")
    sc_g.inputs[0].default_value = 0.08
    nt.links.new(gl.outputs[0], sc_g.inputs[2])
    nt.links.new(mx.outputs[0], add.inputs[0])
    nt.links.new(sc_g.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    return m, st, al


def setup_compositor(glow=0.6, vignette=0.55, dispersion=0.012):
    """Lens look: fog glow bloom, slight chromatic dispersion, vignette."""
    sc.use_nodes = True
    tree = sc.node_tree if hasattr(sc, "node_tree") and sc.node_tree else None
    if tree is None:
        # Blender 5.x: compositor node group
        tree = bpy.data.node_groups.new("comp", "CompositorNodeTree")
        sc.compositing_node_group = tree
    for n in list(tree.nodes):
        tree.nodes.remove(n)
    rl = tree.nodes.new("CompositorNodeRLayers")
    gl = tree.nodes.new("CompositorNodeGlare")
    for attr, val in (("glare_type", "FOG_GLOW"), ("quality", "HIGH")):
        if hasattr(gl, attr):
            setattr(gl, attr, val)
    for key, val in (("Type", "Fog Glow"), ("Quality", "High")):
        if key in gl.inputs:
            try:
                gl.inputs[key].default_value = val
            except Exception:
                pass
    if "Threshold" in gl.inputs:
        gl.inputs["Threshold"].default_value = 0.6
    if "Strength" in gl.inputs:
        gl.inputs["Strength"].default_value = glow
    if "Size" in gl.inputs:
        try:
            gl.inputs["Size"].default_value = 0.6
        except Exception:
            pass
    tree.links.new(rl.outputs["Image"], gl.inputs["Image"])
    last = gl.outputs["Image"]
    ld = tree.nodes.new("CompositorNodeLensdist")
    if "Dispersion" in ld.inputs:
        ld.inputs["Dispersion"].default_value = dispersion
    tree.links.new(last, ld.inputs["Image"])
    last = ld.outputs["Image"]
    res = last
    outn = tree.nodes.new("NodeGroupOutput") if not hasattr(bpy.types, "CompositorNodeComposite") else tree.nodes.new("CompositorNodeComposite")
    if outn.bl_idname == "NodeGroupOutput":
        tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        tree.links.new(res, outn.inputs[0])
    else:
        tree.links.new(res, outn.inputs["Image"])
    return tree


def make_mats():
    gel, gel_rim, _ = gel_material("gel")
    gel_in, _, _ = gel_material("gel_in", rim=(0.5, 0.75, 1.0), rim_str=1.1, body_str=0.0)
    manu, manu_st, _ = core_material("manu")
    cyst, _, cyst_al = core_material("cyst", dark=(0.22, 0.02, 0.008), mid=(0.85, 0.17, 0.04),
                                     hot=(1.0, 0.42, 0.12), strength=0.65, alpha=0.7, cells=0.05, contrast=0.3)
    canal, _, _ = glow_material("canal", (0.9, 0.7, 0.6), 0.5, alpha=0.16)
    bulb, _, _ = glow_material("bulb", (1.0, 0.75, 0.55), 1.6, alpha=0.8)
    tent, _, _ = glow_material("tent", (0.85, 0.93, 1.0), 0.8, alpha=0.4)
    snowm, _, _ = glow_material("snowm", (0.7, 0.85, 1.0), 1.2, alpha=0.8)
    polyp, _, _ = core_material("polyp", dark=(0.25, 0.03, 0.01), mid=(0.9, 0.22, 0.06),
                                hot=(1.0, 0.55, 0.25), strength=1.1, alpha=0.8, cells=0.1, contrast=0.6)
    stolon, _, _ = core_material("stolon", dark=(0.06, 0.035, 0.02), mid=(0.4, 0.25, 0.13),
                                 hot=(0.75, 0.55, 0.35), strength=0.5, alpha=0.7, cells=0.05, contrast=0.6)
    return dict(gel=gel, gel_in=gel_in, manu=manu, cyst=cyst, _cyst_al=cyst_al, canal=canal,
                bulb=bulb, tent=tent, snow=snowm, rock=rock_material(), polyp=polyp, stolon=stolon,
                _gel_rim=gel_rim, _manu_st=manu_st)


def seafloor(material, center=(0, 0, 0), size=6.0, res=130, seed=3, height=0.25):
    """Displaced rocky ground: fractal ridges plus scattered pebbles."""
    r = np.random.default_rng(seed)
    xs = np.linspace(-size / 2, size / 2, res)
    X, Y = np.meshgrid(xs, xs)
    Z = np.zeros_like(X)
    amp, fq = height, 0.9
    for o in range(6):
        ph = r.uniform(0, 10, 4)
        Z += amp * (np.sin(X * fq + ph[0]) * np.cos(Y * fq * 1.3 + ph[1])
                    + 0.5 * np.sin((X + Y) * fq * 0.7 + ph[2]))
        amp *= 0.48
        fq *= 2.1
    # a gentle mound under the subject
    Z += 0.25 * np.exp(-((X) ** 2 + (Y) ** 2) / 1.2)
    verts = np.stack([X + center[0], Y + center[1], Z + center[2]], -1).reshape(-1, 3)
    faces = grid_faces(res, res, wrap_u=False)
    o = mesh_obj("floor", verts, faces, material)
    return o, (X, Y, Z)


def floor_height(fdata, x, y, center=(0, 0, 0)):
    X, Y, Z = fdata
    xs = X[0]
    i = int(np.clip(np.searchsorted(xs, x - center[0]), 1, len(xs) - 1))
    j = int(np.clip(np.searchsorted(xs, y - center[1]), 1, len(xs) - 1))
    return float(Z[j, i]) + center[2]


def tissue_material(name="tissue"):
    """Illustration: tissue made of cells (voronoi), each with a nucleus and a glowing membrane.
    A wave (value node 'wave', in object-space x) switches cells from type A (red) to B (teal) or C (gold)."""
    m, nt, out = node_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 13.0
    vor.inputs["Randomness"].default_value = 0.9
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    edge = nt.nodes.new("ShaderNodeTexVoronoi")
    edge.feature = "DISTANCE_TO_EDGE"
    edge.inputs["Scale"].default_value = 13.0
    edge.inputs["Randomness"].default_value = 0.9
    nt.links.new(tc.outputs["Object"], edge.inputs["Vector"])
    # per-cell random from voronoi color
    sepc = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(vor.outputs["Color"], sepc.inputs[0])
    # wave front with per-cell jitter: switched = (wave - cellx + jitter*0.3) > 0
    sepp = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(vor.outputs["Position"], sepp.inputs[0])
    wave = nt.nodes.new("ShaderNodeValue")
    wave.name = "wave"
    wave.outputs[0].default_value = -2.0
    sub = nt.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"
    nt.links.new(wave.outputs[0], sub.inputs[0]); nt.links.new(sepp.outputs["X"], sub.inputs[1])
    jit = nt.nodes.new("ShaderNodeMath"); jit.operation = "MULTIPLY_ADD"
    jit.inputs[1].default_value = 0.35
    nt.links.new(sepc.outputs[1], jit.inputs[0]); nt.links.new(sub.outputs[0], jit.inputs[2])
    sw = nt.nodes.new("ShaderNodeMapRange")
    sw.inputs["From Min"].default_value = 0.0
    sw.inputs["From Max"].default_value = 0.12
    nt.links.new(jit.outputs[0], sw.inputs[0])
    # colours
    def rgb(c):
        n = nt.nodes.new("ShaderNodeRGB")
        n.outputs[0].default_value = (*c, 1)
        return n
    cA = rgb((0.85, 0.09, 0.02))
    cB = rgb((0.05, 0.6, 0.8))
    cC = rgb((0.95, 0.7, 0.2))
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.5
    nt.links.new(sepc.outputs[0], gt.inputs[0])
    mBC = nt.nodes.new("ShaderNodeMix"); mBC.data_type = "RGBA"
    nt.links.new(gt.outputs[0], mBC.inputs["Factor"])
    nt.links.new(cB.outputs[0], mBC.inputs["A"]); nt.links.new(cC.outputs[0], mBC.inputs["B"])
    mA = nt.nodes.new("ShaderNodeMix"); mA.data_type = "RGBA"
    nt.links.new(sw.outputs[0], mA.inputs["Factor"])
    nt.links.new(cA.outputs[0], mA.inputs["A"]); nt.links.new(mBC.outputs["Result"], mA.inputs["B"])
    # flash at the moment of switching: 1 - |jit - 0.06|*k
    fl = nt.nodes.new("ShaderNodeMath"); fl.operation = "SUBTRACT"; fl.inputs[1].default_value = 0.06
    nt.links.new(jit.outputs[0], fl.inputs[0])
    fla = nt.nodes.new("ShaderNodeMath"); fla.operation = "ABSOLUTE"
    nt.links.new(fl.outputs[0], fla.inputs[0])
    flm = nt.nodes.new("ShaderNodeMapRange")
    flm.inputs["From Min"].default_value = 0.0; flm.inputs["From Max"].default_value = 0.15
    flm.inputs["To Min"].default_value = 2.2; flm.inputs["To Max"].default_value = 1.0
    nt.links.new(fla.outputs[0], flm.inputs[0])
    # nucleus + cytoplasm brightness from F1 distance
    nuc = nt.nodes.new("ShaderNodeMapRange")
    nuc.inputs["From Min"].default_value = 0.05; nuc.inputs["From Max"].default_value = 0.18
    nuc.inputs["To Min"].default_value = 1.6; nuc.inputs["To Max"].default_value = 0.55
    nt.links.new(vor.outputs["Distance"], nuc.inputs[0])
    # membrane from edge distance
    mem = nt.nodes.new("ShaderNodeMapRange")
    mem.inputs["From Min"].default_value = 0.0; mem.inputs["From Max"].default_value = 0.025
    mem.inputs["To Min"].default_value = 0.75; mem.inputs["To Max"].default_value = 0.0
    nt.links.new(edge.outputs["Distance"], mem.inputs[0])
    br = nt.nodes.new("ShaderNodeMath"); br.operation = "MULTIPLY"
    nt.links.new(nuc.outputs[0], br.inputs[0]); nt.links.new(flm.outputs[0], br.inputs[1])
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(mA.outputs["Result"], em.inputs[0])
    st = nt.nodes.new("ShaderNodeMath"); st.operation = "MULTIPLY"; st.inputs[1].default_value = 1.1
    nt.links.new(br.outputs[0], st.inputs[0])
    nt.links.new(st.outputs[0], em.inputs[1])
    em2 = nt.nodes.new("ShaderNodeEmission")
    em2.inputs[0].default_value = (0.85, 0.92, 1.0, 1)
    em2.inputs[1].default_value = 0.7
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mem.outputs[0], mx.inputs[0])
    nt.links.new(em.outputs[0], mx.inputs[1]); nt.links.new(em2.outputs[0], mx.inputs[2])
    # slight translucency at grazing angles
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.3
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], mx2.inputs[0])
    nt.links.new(mx.outputs[0], mx2.inputs[1]); nt.links.new(tr.outputs[0], mx2.inputs[2])
    nt.links.new(mx2.outputs[0], out.inputs["Surface"])
    return m, wave
