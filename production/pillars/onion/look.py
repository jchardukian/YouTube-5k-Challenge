"""Look library for ONION1 (copied from MANCH1 + onion/cell/eye materials).

Real-world scale in metres (fruit ~3.6 cm across). Blender via the bpy module, Cycles CPU."""
import math

import bpy
import numpy as np
from mathutils import Vector

sc = bpy.context.scene
col = sc.collection


# ---------------------------------------------------------------- render / world
def setup_render(samples=32, scale=1.0):
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.04
    sc.cycles.max_bounces = 12
    sc.cycles.diffuse_bounces = 1
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 10
    sc.cycles.transparent_max_bounces = 8
    sc.cycles.volume_bounces = 0
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 0.8
    sc.render.use_persistent_data = True
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.resolution_percentage = int(scale * 100)
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = -0.25
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_depth = "8"


def setup_world(zenith=(0.32, 0.38, 0.46), horizon=(0.62, 0.66, 0.68), strength=1.0, light_tint=None):
    """Overcast sky gradient (camera and lighting)."""
    w = bpy.data.worlds.new("sky")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -0.1
    mr.inputs["From Max"].default_value = 0.9
    nt.links.new(sep.outputs["Z"], mr.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*horizon, 1)
    ramp.color_ramp.elements[1].color = (*zenith, 1)
    nt.links.new(mr.outputs[0], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = strength
    return w


def link(o):
    if o.name not in col.objects:
        col.objects.link(o)
    return o


def mesh_obj(name, verts, faces, material=None, smooth=True, uvs=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in verts], [], [tuple(f) for f in faces])
    me.update()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    if uvs is not None:
        uv = me.uv_layers.new(name="UVMap")
        loops = np.zeros(len(me.loops) * 2, np.float32)
        vi = np.zeros(len(me.loops), np.int64)
        me.loops.foreach_get("vertex_index", vi)
        loops[:] = np.asarray(uvs, np.float32)[vi].ravel()
        uv.data.foreach_set("uv", loops)
    o = link(bpy.data.objects.new(name, me))
    if material:
        me.materials.append(material)
    return o


def set_verts(o, verts):
    o.data.vertices.foreach_set("co", np.asarray(verts, dtype=np.float32).ravel())
    o.data.update()


def grid_faces(nu, nv, wrap_u=False):
    faces = []
    for j in range(nv - 1):
        for i in range(nu if wrap_u else nu - 1):
            a = j * nu + i
            b = j * nu + (i + 1) % nu
            faces.append((a, b, b + nu, a + nu))
    return faces


def make_camera(lens=100, fstop=2.8, sensor=36):
    cd = bpy.data.cameras.new("cam")
    cd.lens = lens
    cd.sensor_width = sensor
    cd.sensor_fit = "VERTICAL"
    cd.clip_start = 0.002
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = fstop
    cd.dof.aperture_blades = 7
    cam = link(bpy.data.objects.new("cam", cd))
    sc.camera = cam
    return cam


def look_at(cam, eye, target, roll=0.0, focus=None):
    cam.location = eye
    d = Vector(target) - Vector(eye)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam.rotation_euler.rotate_axis("Z", roll)
    cam.data.dof.focus_distance = focus if focus else d.length


def area_light(name, loc, target, energy, size, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy
    ld.size = size
    ld.color = color
    lo = link(bpy.data.objects.new(name, ld))
    lo.location = loc
    lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return lo


def sun_light(name, direction, energy, color=(1, 0.95, 0.85), angle=0.02):
    ld = bpy.data.lights.new(name, "SUN")
    ld.energy = energy
    ld.color = color
    ld.angle = angle
    lo = link(bpy.data.objects.new(name, ld))
    lo.rotation_euler = Vector(direction).normalized().to_track_quat("-Z", "Y").to_euler()
    return lo


# ---------------------------------------------------------------- material helpers
def node_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    return m, nt, out


def P(nt, **kw):
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    for k, v in kw.items():
        key = k.replace("_", " ")
        if isinstance(v, tuple) and len(v) == 3:
            v = (*v, 1.0)
        b.inputs[key].default_value = v
    return b


def noise(nt, scale, detail=4.0, rough=0.55, coord=None, mapping="Object"):
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = min(detail, float(__import__("os").environ.get("DETAILCAP", 99)))
    n.inputs["Roughness"].default_value = rough
    if coord is not None:
        nt.links.new(coord, n.inputs["Vector"])
    else:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(tc.outputs[mapping], n.inputs["Vector"])
    return n


def ramp(nt, fac, stops):
    r = nt.nodes.new("ShaderNodeValToRGB")
    el = r.color_ramp.elements
    el[0].position, el[0].color = stops[0][0], (*stops[0][1], 1)
    el[1].position, el[1].color = stops[-1][0], (*stops[-1][1], 1)
    for p, c in stops[1:-1]:
        e = el.new(p)
        e.color = (*c, 1)
    nt.links.new(fac, r.inputs[0])
    return r


def math_node(nt, op, a=None, b=None, va=None, vb=None, clamp=False):
    m = nt.nodes.new("ShaderNodeMath")
    m.operation = op
    m.use_clamp = clamp
    if a is not None:
        nt.links.new(a, m.inputs[0])
    elif va is not None:
        m.inputs[0].default_value = va
    if b is not None:
        nt.links.new(b, m.inputs[1])
    elif vb is not None:
        m.inputs[1].default_value = vb
    return m


def bump(nt, height, strength, distance=0.001, normal=None):
    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = strength
    b.inputs["Distance"].default_value = distance
    nt.links.new(height, b.inputs["Height"])
    if normal is not None:
        nt.links.new(normal, b.inputs["Normal"])
    return b


# ---------------------------------------------------------------- materials
def leaf_material(name, seed=0.0, base=(0.20, 0.42, 0.07), light=(0.42, 0.62, 0.14), yellow=0.0, back=0.35, coat=0.85):
    """Glossy manchineel leaf: two-tone green, pale yellow midrib and faint lateral veins (from UV), wet coat,
    translucency for backlight. UV: u along the blade 0..1, v across -1..1."""
    m, nt, out = node_mat(name)
    uvn = nt.nodes.new("ShaderNodeUVMap")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uvn.outputs["UV"], sep.inputs[0])
    av = math_node(nt, "ABSOLUTE", sep.outputs["Y"])
    # midrib mask
    mid = math_node(nt, "SUBTRACT", va=1.0, b=math_node(nt, "SMOOTH_MAX", av.outputs[0], vb=0.0).outputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.035
    mr.inputs["From Max"].default_value = 0.0
    nt.links.new(av.outputs[0], mr.inputs[0])
    # lateral veins: arcs running from midrib toward the margin and tip
    vline = math_node(nt, "MULTIPLY_ADD", av.outputs[0], vb=0.55)
    vline.inputs[2].default_value = 0.0
    nt.links.new(sep.outputs["X"], vline.inputs[2])
    vs = math_node(nt, "MULTIPLY", vline.outputs[0], vb=22.0)
    vsin = math_node(nt, "SINE", vs.outputs[0])
    vpow = math_node(nt, "POWER", math_node(nt, "ABSOLUTE", vsin.outputs[0]).outputs[0], vb=28.0)
    fadev = math_node(nt, "MULTIPLY", vpow.outputs[0], math_node(nt, "SUBTRACT", va=1.0, b=av.outputs[0]).outputs[0])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (seed * 7.1, seed * 3.3, seed)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    n1 = noise(nt, 6.0, 6.0, 0.6, coord=mp.outputs[0])
    col_ = ramp(nt, n1.outputs["Fac"], [(0.3, base), (0.72, light)])
    # yellowing toward the tip/edge (old leaves)
    if yellow > 0:
        yr = nt.nodes.new("ShaderNodeMix")
        yr.data_type = "RGBA"
        yr.inputs["Factor"].default_value = yellow
        nt.links.new(col_.outputs[0], yr.inputs[6])
        yr.inputs[7].default_value = (0.72, 0.62, 0.08, 1)
        col_ = yr
    mixm = nt.nodes.new("ShaderNodeMix")
    mixm.data_type = "RGBA"
    nt.links.new(mr.outputs[0], mixm.inputs["Factor"])
    nt.links.new(col_.outputs[0], mixm.inputs[6])
    mixm.inputs[7].default_value = (0.78, 0.76, 0.34, 1)
    mixv = nt.nodes.new("ShaderNodeMix")
    mixv.data_type = "RGBA"
    fv = math_node(nt, "MULTIPLY", fadev.outputs[0], vb=0.35)
    nt.links.new(fv.outputs[0], mixv.inputs["Factor"])
    nt.links.new(mixm.outputs[2], mixv.inputs[6])
    mixv.inputs[7].default_value = (0.62, 0.66, 0.26, 1)
    # surface: midrib raised, veins slightly sunken, fine micro noise
    h = math_node(nt, "ADD", mr.outputs[0], math_node(nt, "MULTIPLY", fadev.outputs[0], vb=-0.25).outputs[0])
    n2 = noise(nt, 900.0, 3.0, 0.5)
    h2 = math_node(nt, "MULTIPLY_ADD", n2.outputs["Fac"], vb=0.08)
    nt.links.new(h.outputs[0], h2.inputs[2])
    bp = bump(nt, h2.outputs[0], 0.25, 0.0004)
    b = P(nt, Roughness=0.32 if coat > 0.3 else 0.7, Coat_Weight=coat, Coat_Roughness=0.06, IOR=1.45,
          Subsurface_Weight=0.06, Specular_IOR_Level=0.5)
    nt.links.new(mixv.outputs[2], b.inputs["Base Color"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    nt.links.new(bp.outputs[0], b.inputs["Coat Normal"])
    tl = nt.nodes.new("ShaderNodeBsdfTranslucent")
    hs = nt.nodes.new("ShaderNodeHueSaturation")
    hs.inputs["Value"].default_value = 1.25
    hs.inputs["Saturation"].default_value = 1.2
    nt.links.new(mixv.outputs[2], hs.inputs["Color"])
    nt.links.new(hs.outputs[0], tl.inputs[0])
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.inputs[0].default_value = back
    nt.links.new(b.outputs[0], mx.inputs[1])
    nt.links.new(tl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def fruit_material(name="fruit", seed=0.0):
    """Glossy green 'beach apple': green to yellow-green blush, fine pale lenticels, wet coat, a little SSS."""
    m, nt, out = node_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (seed, seed * 2.0, 0)
    mp.inputs["Scale"].default_value = (60, 60, 60)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    n1 = noise(nt, 1.0, 5.0, 0.55, coord=mp.outputs[0])
    blush = ramp(nt, n1.outputs["Fac"], [(0.3, (0.20, 0.38, 0.05)), (0.5, (0.34, 0.50, 0.08)),
                                          (0.68, (0.55, 0.56, 0.14)), (0.8, (0.52, 0.42, 0.14))])
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 40.0
    nt.links.new(mp.outputs[0], vo.inputs["Vector"])
    dots = math_node(nt, "LESS_THAN", vo.outputs["Distance"], vb=0.06)
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    f = math_node(nt, "MULTIPLY", dots.outputs[0], vb=0.45)
    nt.links.new(f.outputs[0], mx.inputs["Factor"])
    nt.links.new(blush.outputs[0], mx.inputs[6])
    mx.inputs[7].default_value = (0.62, 0.66, 0.36, 1)
    n2 = noise(nt, 4.0, 4.0, 0.6, coord=mp.outputs[0])
    hgt = math_node(nt, "MULTIPLY_ADD", n2.outputs["Fac"], vb=0.6)
    nt.links.new(math_node(nt, "MULTIPLY", dots.outputs[0], vb=-0.3).outputs[0], hgt.inputs[2])
    bp = bump(nt, hgt.outputs[0], 0.12, 0.0006)
    b = P(nt, Roughness=0.5, Coat_Weight=0.7, Coat_Roughness=0.14, Subsurface_Weight=0.0,
          Subsurface_Scale=0.004, Specular_IOR_Level=0.5)
    b.inputs["Subsurface Radius"].default_value = (0.8, 1.0, 0.3)
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def flesh_material(name="flesh"):
    m, nt, out = node_mat(name)
    n1 = noise(nt, 900.0, 6.0, 0.6)
    c = ramp(nt, n1.outputs["Fac"], [(0.3, (0.50, 0.55, 0.26)), (0.7, (0.62, 0.64, 0.34))])
    bp = bump(nt, n1.outputs["Fac"], 0.5, 0.0005)
    b = P(nt, Roughness=0.22, Subsurface_Weight=0.6, Subsurface_Scale=0.003, Coat_Weight=0.5, Coat_Roughness=0.1)
    nt.links.new(c.outputs[0], b.inputs["Base Color"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def milkywater_material(name="milkywater"):
    """Raindrop carrying a little sap: mostly clear with a faint milky body."""
    m, nt, out = node_mat(name)
    b = P(nt, Base_Color=(0.95, 0.96, 0.93), Roughness=0.02, Transmission_Weight=0.75, IOR=1.33,
          Subsurface_Weight=0.25, Subsurface_Scale=0.0006, Coat_Weight=1.0, Coat_Roughness=0.0)
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def glint_material(name="glint"):
    """Small surface droplets: clear with bright highlights, no dark refraction."""
    m, nt, out = node_mat(name)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = 0.0
    fr = nt.nodes.new("ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.6
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fr.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(gl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def twig_material(name="twig"):
    m, nt, out = node_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (900, 120, 900)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    n1 = noise(nt, 1.0, 6.0, 0.6, coord=mp.outputs[0])
    c = ramp(nt, n1.outputs["Fac"], [(0.3, (0.07, 0.06, 0.045)), (0.6, (0.15, 0.13, 0.09)), (0.8, (0.24, 0.22, 0.16))])
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 0.35
    nt.links.new(mp.outputs[0], vo.inputs["Vector"])
    len_ = math_node(nt, "LESS_THAN", vo.outputs["Distance"], vb=0.1)
    cm = nt.nodes.new("ShaderNodeMix")
    cm.data_type = "RGBA"
    nt.links.new(math_node(nt, "MULTIPLY", len_.outputs[0], vb=0.6).outputs[0], cm.inputs["Factor"])
    nt.links.new(c.outputs[0], cm.inputs[6])
    cm.inputs[7].default_value = (0.62, 0.58, 0.45, 1)
    bp = bump(nt, n1.outputs["Fac"], 1.0, 0.0006)
    b = P(nt, Roughness=0.8, Coat_Weight=0.0)
    nt.links.new(cm.outputs[2], b.inputs["Base Color"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def sapwood_material(name="sapwood"):
    m, nt, out = node_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    r2 = math_node(nt, "ADD", math_node(nt, "MULTIPLY", sep.outputs["X"], sep.outputs["X"]).outputs[0],
                   math_node(nt, "MULTIPLY", sep.outputs["Z"], sep.outputs["Z"]).outputs[0])
    r = math_node(nt, "SQRT", r2.outputs[0])
    rings = math_node(nt, "SINE", math_node(nt, "MULTIPLY", r.outputs[0], vb=2600.0).outputs[0])
    c = ramp(nt, rings.outputs[0], [(0.0, (0.58, 0.55, 0.36)), (1.0, (0.70, 0.66, 0.46))])
    b = P(nt, Roughness=0.35, Coat_Weight=0.6, Coat_Roughness=0.1)
    nt.links.new(c.outputs[0], b.inputs["Base Color"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def water_material(name="water"):
    m, nt, out = node_mat(name)
    b = P(nt, Base_Color=(1, 1, 1), Roughness=0.0, Transmission_Weight=1.0, IOR=1.333, Specular_IOR_Level=0.5)
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def latex_material(name="latex", milk=0.97):
    """Milky manchineel sap: white, glossy, partly translucent."""
    m, nt, out = node_mat(name)
    b = P(nt, Base_Color=(0.97, 0.96, 0.92), Roughness=0.1, Subsurface_Weight=0.6, Subsurface_Scale=0.0008,
          Coat_Weight=1.0, Coat_Roughness=0.03, Transmission_Weight=1.0 - milk, IOR=1.4)
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.95, 0.8)
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def rain_material(name="rain"):
    """Rain streaks: faint bright water read against foliage (camera sees, lighting ignores)."""
    m, nt, out = node_mat(name)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (0.85, 0.9, 0.95, 1)
    em.inputs[1].default_value = 0.55
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], mx.inputs[0])
    nt.links.new(em.outputs[0], mx.inputs[1])
    nt.links.new(tr.outputs[0], mx.inputs[2])
    lp = nt.nodes.new("ShaderNodeLightPath")
    mx2 = nt.nodes.new("ShaderNodeMixShader")
    tr2 = nt.nodes.new("ShaderNodeBsdfTransparent")
    nt.links.new(lp.outputs["Is Camera Ray"], mx2.inputs[0])
    nt.links.new(tr2.outputs[0], mx2.inputs[1])
    nt.links.new(mx.outputs[0], mx2.inputs[2])
    nt.links.new(mx2.outputs[0], out.inputs["Surface"])
    return m


def sand_material(name="sand", wet=0.8, scale=1.0):
    m, nt, out = node_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 1400.0
    nt.links.new(mp.outputs[0], vo.inputs["Vector"])
    grains = ramp(nt, vo.outputs["Color"], [(0.0, (0.34, 0.24, 0.12)), (0.4, (0.66, 0.50, 0.30)),
                                            (0.75, (0.82, 0.68, 0.46)), (0.9, (0.96, 0.92, 0.82)),
                                            (1.0, (0.10, 0.08, 0.07))])
    n1 = noise(nt, 6.0, 5.0, 0.6, coord=mp.outputs[0])
    patches = ramp(nt, n1.outputs["Fac"], [(0.38, (0.0, 0.0, 0.0)), (0.62, (1.0, 1.0, 1.0))])
    wetf = math_node(nt, "MULTIPLY", patches.outputs[0], vb=wet)
    dark = nt.nodes.new("ShaderNodeMix")
    dark.data_type = "RGBA"
    nt.links.new(wetf.outputs[0], dark.inputs["Factor"])
    nt.links.new(grains.outputs[0], dark.inputs[6])
    hs = nt.nodes.new("ShaderNodeHueSaturation")
    hs.inputs["Value"].default_value = 0.55
    hs.inputs["Saturation"].default_value = 1.15
    nt.links.new(grains.outputs[0], hs.inputs["Color"])
    nt.links.new(hs.outputs[0], dark.inputs[7])
    rough = math_node(nt, "MULTIPLY_ADD", wetf.outputs[0], vb=-0.4)
    rough.inputs[2].default_value = 0.92
    vo2 = nt.nodes.new("ShaderNodeTexVoronoi")
    vo2.inputs["Scale"].default_value = 260.0
    nt.links.new(mp.outputs[0], vo2.inputs["Vector"])
    hgt = math_node(nt, "ADD", vo.outputs["Distance"], math_node(nt, "MULTIPLY", vo2.outputs["Distance"], vb=0.6).outputs[0])
    bp = bump(nt, hgt.outputs[0], 1.0, 0.0016)
    b = P(nt, Specular_IOR_Level=0.4)
    nt.links.new(dark.outputs[2], b.inputs["Base Color"])
    nt.links.new(rough.outputs[0], b.inputs["Roughness"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def bark_material(name="bark", paint_band=None, wet=0.5):
    """Grey-brown fissured bark with lichen flecks; optional red painted band (z range in object space)."""
    m, nt, out = node_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = noise(nt, 18.0, 8.0, 0.65, coord=tc.outputs["Object"])
    mpst = nt.nodes.new("ShaderNodeMapping")
    mpst.inputs["Scale"].default_value = (22, 22, 4)
    nt.links.new(tc.outputs["Object"], mpst.inputs["Vector"])
    n2 = noise(nt, 3.0, 8.0, 0.7, coord=mpst.outputs[0])
    fis = ramp(nt, n2.outputs["Fac"], [(0.36, (0.0, 0.0, 0.0)), (0.46, (1.0, 1.0, 1.0))])
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 35.0
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    lich = math_node(nt, "LESS_THAN", vo.outputs["Distance"], vb=0.12)
    c0 = ramp(nt, n1.outputs["Fac"], [(0.3, (0.10, 0.085, 0.07)), (0.55, (0.24, 0.21, 0.17)),
                                      (0.75, (0.36, 0.33, 0.28))])
    cm = nt.nodes.new("ShaderNodeMix")
    cm.data_type = "RGBA"
    nt.links.new(fis.outputs[0], cm.inputs["Factor"])
    cm.inputs[6].default_value = (0.03, 0.025, 0.02, 1)
    nt.links.new(c0.outputs[0], cm.inputs[7])
    c = nt.nodes.new("ShaderNodeMix")
    c.data_type = "RGBA"
    nt.links.new(math_node(nt, "MULTIPLY", lich.outputs[0], vb=0.5).outputs[0], c.inputs["Factor"])
    nt.links.new(cm.outputs[2], c.inputs[6])
    c.inputs[7].default_value = (0.55, 0.56, 0.48, 1)
    rough = 0.75 - 0.4 * wet
    hgt = math_node(nt, "ADD", n1.outputs["Fac"], math_node(nt, "MULTIPLY", fis.outputs[0], vb=1.5).outputs[0])
    bp = bump(nt, hgt.outputs[0], 1.0, 0.008)
    b = P(nt, Roughness=rough, Coat_Weight=0.4 * wet, Coat_Roughness=0.15)
    base = c.outputs[2]
    if paint_band:
        z0, z1 = paint_band
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Object"], sep.inputs[0])
        edge = noise(nt, 14.0, 4.0, 0.6, coord=tc.outputs["Object"])
        zz = math_node(nt, "MULTIPLY_ADD", edge.outputs["Fac"], vb=0.05)
        nt.links.new(sep.outputs["Z"], zz.inputs[2])
        inb = math_node(nt, "MULTIPLY", math_node(nt, "GREATER_THAN", zz.outputs[0], vb=z0).outputs[0],
                        math_node(nt, "LESS_THAN", zz.outputs[0], vb=z1).outputs[0])
        # worn paint: bark texture shows through a little
        wear = math_node(nt, "GREATER_THAN", n1.outputs["Fac"], vb=0.68)
        pm = math_node(nt, "MULTIPLY", inb.outputs[0], math_node(nt, "SUBTRACT", va=1.0, b=wear.outputs[0]).outputs[0])
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        nt.links.new(pm.outputs[0], mx.inputs["Factor"])
        nt.links.new(base, mx.inputs[6])
        mx.inputs[7].default_value = (0.55, 0.03, 0.02, 1)
        base = mx.outputs[2]
        rr = math_node(nt, "MULTIPLY_ADD", pm.outputs[0], vb=-0.35)
        rr.inputs[2].default_value = rough
        nt.links.new(rr.outputs[0], b.inputs["Roughness"])
    nt.links.new(base, b.inputs["Base Color"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def paleBark_material(name="palebark", paint_band=None):
    """Manchineel-like bark: smooth pale grey-brown, mottled with lighter/darker flakes and lichen; wet sheen.
    Optional red painted band (object z range)."""
    m, nt, out = node_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 45.0
    vo.inputs["Randomness"].default_value = 1.0
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    n1 = noise(nt, 4.0, 8.0, 0.68, coord=tc.outputs["Object"])
    n3 = noise(nt, 60.0, 4.0, 0.6, coord=tc.outputs["Object"])
    c0 = ramp(nt, vo.outputs["Color"], [(0.0, (0.36, 0.33, 0.29)), (0.5, (0.44, 0.41, 0.36)),
                                        (0.85, (0.52, 0.50, 0.45)), (1.0, (0.40, 0.35, 0.29))])
    cm = nt.nodes.new("ShaderNodeMix")
    cm.data_type = "RGBA"
    cm.blend_type = "MULTIPLY"
    cm.inputs["Factor"].default_value = 0.85
    nt.links.new(c0.outputs[0], cm.inputs[6])
    nt.links.new(ramp(nt, n1.outputs["Fac"], [(0.25, (0.45, 0.43, 0.40)), (0.5, (0.8, 0.8, 0.78)), (0.75, (1.0, 1.0, 1.0))]).outputs[0], cm.inputs[7])
    edges = math_node(nt, "LESS_THAN", vo.outputs["Distance"], vb=0.08)
    hgt = math_node(nt, "ADD", math_node(nt, "MULTIPLY", n3.outputs["Fac"], vb=0.4).outputs[0],
                    math_node(nt, "MULTIPLY", edges.outputs[0], vb=-0.5).outputs[0])
    bp = bump(nt, hgt.outputs[0], 0.7, 0.004)
    b = P(nt, Roughness=0.55, Coat_Weight=0.35, Coat_Roughness=0.2)
    base = cm.outputs[2]
    if paint_band:
        z0, z1 = paint_band
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Object"], sep.inputs[0])
        edge = noise(nt, 14.0, 4.0, 0.6, coord=tc.outputs["Object"])
        zz = math_node(nt, "MULTIPLY_ADD", edge.outputs["Fac"], vb=0.04)
        nt.links.new(sep.outputs["Z"], zz.inputs[2])
        inb = math_node(nt, "MULTIPLY", math_node(nt, "GREATER_THAN", zz.outputs[0], vb=z0).outputs[0],
                        math_node(nt, "LESS_THAN", zz.outputs[0], vb=z1).outputs[0])
        wear = math_node(nt, "GREATER_THAN", n3.outputs["Fac"], vb=0.7)
        pm = math_node(nt, "MULTIPLY", inb.outputs[0], math_node(nt, "SUBTRACT", va=1.0, b=wear.outputs[0]).outputs[0])
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        nt.links.new(pm.outputs[0], mx.inputs["Factor"])
        nt.links.new(base, mx.inputs[6])
        mx.inputs[7].default_value = (0.6, 0.035, 0.025, 1)
        base = mx.outputs[2]
    nt.links.new(base, b.inputs["Base Color"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def wood_material(name="wood"):
    """Sawn manchineel-like hardwood: warm walnut-brown, ring/grain stripes distorted by noise."""
    m, nt, out = node_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 14.0, 14.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "RINGS"
    wv.rings_direction = "X"
    wv.inputs["Scale"].default_value = 2.2
    wv.inputs["Distortion"].default_value = 9.0
    wv.inputs["Detail"].default_value = 6.0
    wv.inputs["Detail Scale"].default_value = 1.2
    nt.links.new(mp.outputs[0], wv.inputs["Vector"])
    c = ramp(nt, wv.outputs["Fac"], [(0.0, (0.18, 0.09, 0.045)), (0.45, (0.36, 0.2, 0.1)),
                                     (0.8, (0.52, 0.32, 0.17)), (1.0, (0.42, 0.25, 0.13))])
    n1 = noise(nt, 300.0, 4.0, 0.6)
    bp = bump(nt, math_node(nt, "ADD", wv.outputs["Fac"], n1.outputs["Fac"]).outputs[0], 0.15, 0.0005)
    b = P(nt, Roughness=0.42, Coat_Weight=0.15, Coat_Roughness=0.3)
    nt.links.new(c.outputs[0], b.inputs["Base Color"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def sea_material(name="sea"):
    m, nt, out = node_mat(name)
    n1 = noise(nt, 40.0, 4.0, 0.6)
    bp = bump(nt, n1.outputs["Fac"], 0.3, 0.02)
    b = P(nt, Base_Color=(0.03, 0.18, 0.2), Roughness=0.08, IOR=1.33, Specular_IOR_Level=0.6)
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


# ---------------------------------------------------------------- geometry builders
def uv_sphere(nu=64, nv=40):
    verts, uvs = [], []
    for j in range(nv + 1):
        th = math.pi * j / nv
        for i in range(nu):
            ph = 2 * math.pi * i / nu
            verts.append((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
            uvs.append((i / nu, j / nv))
    faces = []
    for j in range(nv):
        for i in range(nu):
            a = j * nu + i
            b = j * nu + (i + 1) % nu
            faces.append((a, b, b + nu, a + nu))
    return np.array(verts), faces, uvs


def fruit(name, loc, r=0.018, mat=None, rot=0.0, bite=None):
    """Slightly flattened sphere with a stalk dimple on top. bite: (dir_vec, depth) carves a bite."""
    v, f, uv = uv_sphere(256 if bite is not None else 72, 176 if bite is not None else 48)
    v = v.copy()
    z = v[:, 2]
    v[:, 2] = z * 0.9
    dimple = np.exp(-((1 - z) / 0.05) ** 2) * 0.10
    v[:, 2] -= dimple
    bot = np.exp(-((1 + z) / 0.08) ** 2) * 0.05
    v[:, 2] += bot
    rng = np.random.default_rng(int(abs(rot) * 1000) + 3)
    lumps = np.zeros(len(v))
    for _ in range(5):
        d = rng.normal(size=3)
        d /= np.linalg.norm(d)
        lumps += 0.015 * np.exp(-((1 - v @ d) / 0.35) ** 2)
    v *= (1 + lumps)[:, None]
    flesh_mask = None
    if bite is not None:
        bd, depth = np.asarray(bite[0], float), bite[1]
        bd /= np.linalg.norm(bd)
        e1 = np.cross(bd, [0, 0, 1.0])
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(bd, e1)
        h = v @ bd
        a1, a2 = v @ e1, v @ e2
        ang = np.arctan2(a2, a1)
        # incisor scallops: the cut plane bulges slightly inward between tooth marks
        plane = (1.0 - depth) - 0.035 * (1 - np.abs(np.sin(ang * 3.0))) ** 2.0
        inside = h > plane
        # gently concave bite face
        rr = np.sqrt(a1 ** 2 + a2 ** 2)
        newh = plane - 0.08 * (1 - np.clip(rr / 0.9, 0, 1) ** 2)
        v[inside] = v[inside] - np.outer(h[inside] - newh[inside], bd)
        flesh_mask = inside
    cs, sn = math.cos(rot), math.sin(rot)
    R = np.array([[cs, -sn, 0], [sn, cs, 0], [0, 0, 1]])
    v = (v @ R.T) * r + np.asarray(loc)
    o = mesh_obj(name, v, f, mat, uvs=uv)
    return o, flesh_mask


def leaf_geom(L=0.09, W=0.06, fold=0.25, curl=0.18, twist=0.0, wave=0.004, nu=36, nv=15, seed=0):
    """Ovate manchineel leaf (rounded base, acute tip). Local frame: base at origin, blade along +Y, up +Z.
    Returns verts, faces, uvs (u along 0..1, v across -1..1)."""
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 6.28, 3)
    verts, uvs = [], []
    for j in range(nu):
        u = j / (nu - 1)
        hw = 0.5 * W * (np.sin(np.pi * min(1.0, u ** 0.78)) ** 0.75) * (1.0 - 0.15 * u)
        hw = max(hw, 0.0004)
        for i in range(nv):
            vv = -1 + 2 * i / (nv - 1)
            x = vv * hw
            y = u * L
            zz = fold * abs(x)                                   # V fold along midrib
            zz += -curl * (u ** 2) * L                           # blade droops toward tip
            zz += wave * np.sin(u * 9 + ph[0]) * abs(vv) ** 1.5  # margin ripple
            zz += 0.25 * wave * np.sin(vv * 3 + u * 5 + ph[1])
            ang = twist * u
            xr = x * math.cos(ang) - zz * math.sin(ang)
            zr = x * math.sin(ang) + zz * math.cos(ang)
            verts.append((xr, y, zr))
            uvs.append((u, vv))
    return np.array(verts), grid_faces(nv, nu), uvs


def place(v, loc, yaw=0.0, pitch=0.0, roll=0.0):
    """Rotate local verts (Y forward, Z up) by yaw (about Z), pitch (about X, positive = tip up), roll (about Y)."""
    cy, sy = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    cr, sr = math.cos(roll), math.sin(roll)
    Ry = np.array([[cr, 0, sr], [0, 1, 0], [-sr, 0, cr]])
    Rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
    Rz = np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]])
    return v @ (Rz @ Rx @ Ry).T + np.asarray(loc)


def tube(name, pts, radii, mat, nseg=10, cap=True):
    """Tube along a polyline (parallel-transport frames, no twisting) with per-point radius."""
    pts = np.asarray(pts, float)
    n = len(pts)
    radii = np.broadcast_to(np.asarray(radii, float), (n,))
    verts, faces = [], []
    t0 = pts[1] - pts[0]
    t0 /= np.linalg.norm(t0) + 1e-12
    ref = np.array([0, 0, 1.0]) if abs(t0[2]) < 0.9 else np.array([1.0, 0, 0])
    nv = np.cross(t0, ref)
    nv /= np.linalg.norm(nv)
    for k in range(n):
        t = pts[min(k + 1, n - 1)] - pts[max(k - 1, 0)]
        t /= np.linalg.norm(t) + 1e-12
        nv = nv - t * (nv @ t)
        nv /= np.linalg.norm(nv) + 1e-12
        b = np.cross(t, nv)
        for i in range(nseg):
            th = 2 * math.pi * i / nseg
            verts.append(pts[k] + radii[k] * (math.cos(th) * nv + math.sin(th) * b))
    for k in range(n - 1):
        for i in range(nseg):
            a0 = k * nseg + i
            b0 = k * nseg + (i + 1) % nseg
            faces.append((a0, b0, b0 + nseg, a0 + nseg))
    if cap:
        c0 = len(verts)
        verts.append(pts[0])
        verts.append(pts[-1])
        last = (n - 1) * nseg
        for i in range(nseg):
            faces.append((c0, (i + 1) % nseg, i))
            faces.append((c0 + 1, last + i, last + (i + 1) % nseg))
    return mesh_obj(name, verts, faces, mat)


def icosphere(sub=2):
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


ICO = icosphere(3)


def drop(name, loc, r, mat, squash=0.8, stretch=1.0, axis=(0, 0, 1)):
    """A water/latex droplet: sphere flattened along 'axis' (surface normal) by squash, optionally stretched."""
    v, f = ICO
    v = v.copy()
    ax = np.asarray(axis, float)
    ax /= np.linalg.norm(ax)
    comp = v @ ax
    v = v + np.outer(comp, ax) * (squash - 1)
    v = v * r
    if stretch != 1.0:
        v[:, 2] *= stretch
    return mesh_obj(name, v + np.asarray(loc), f, mat)


def sand_ground(name, mat, size=0.5, res=160, seed=1, amp=0.0015, center=(0, 0, 0)):
    rng = np.random.default_rng(seed)
    xs = np.linspace(-size / 2, size / 2, res)
    X, Y = np.meshgrid(xs, xs)
    Z = np.zeros_like(X)
    for k in range(6):
        f = rng.uniform(4, 40)
        a = rng.uniform(0, 6.28)
        Z += amp * np.sin(f * (X * np.cos(a) + Y * np.sin(a)) + rng.uniform(0, 6.28)) / (1 + k * 0.6)
    verts = np.stack([X.ravel() + center[0], Y.ravel() + center[1], Z.ravel() + center[2]], 1)
    return mesh_obj(name, verts, grid_faces(res, res), mat), (xs, Z)


# ================================================================ ONION1 additions
def _polar_r(nt, plane=("X", "Z"), center=(0.0, 0.0)):
    """Object-space distance from an axis (in the given plane) -> socket."""
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    a = math_node(nt, "SUBTRACT", sep.outputs[plane[0]], vb=center[0])
    b = math_node(nt, "SUBTRACT", sep.outputs[plane[1]], vb=center[1])
    a2 = math_node(nt, "MULTIPLY", a.outputs[0], a.outputs[0])
    b2 = math_node(nt, "MULTIPLY", b.outputs[0], b.outputs[0])
    r = math_node(nt, "SQRT", math_node(nt, "ADD", a2.outputs[0], b2.outputs[0]).outputs[0])
    return r.outputs[0], tc


def onion_face_material(name="onionface", R=0.04, rings=(0.0, 0.0065, 0.0125, 0.0178, 0.0226, 0.0268, 0.0305, 0.0337, 0.0364, 0.0386)):
    """Cut face of an onion (rings centred on the object's Y axis, face in the XZ plane): wet, translucent cream
    layers separated by thin glassy membranes; brown papery skin at the rim."""
    m, nt, out = node_mat(name)
    r, tc = _polar_r(nt)
    # wobble the radius a little so rings are not perfect circles
    nz = noise(nt, 60.0, 3.0, 0.5)
    rr = math_node(nt, "ADD", r, math_node(nt, "MULTIPLY", nz.outputs["Fac"], vb=0.0012).outputs[0])
    # membrane mask: sum of narrow bumps at ring radii
    acc = None
    for k, rk in enumerate(rings[1:]):
        d = math_node(nt, "ABSOLUTE", math_node(nt, "SUBTRACT", rr.outputs[0], vb=rk + 0.0006).outputs[0])
        bmp = math_node(nt, "SUBTRACT", vb=1.0, va=None)
        g = math_node(nt, "DIVIDE", d.outputs[0], vb=0.00035)
        g2 = math_node(nt, "MINIMUM", g.outputs[0], vb=1.0)
        one = math_node(nt, "SUBTRACT", va=1.0, b=g2.outputs[0])
        nt.nodes.remove(bmp)
        acc = one if acc is None else math_node(nt, "ADD", acc.outputs[0], one.outputs[0], clamp=True)
    # skin at rim
    skin = math_node(nt, "GREATER_THAN", rr.outputs[0], vb=R - 0.0009)
    # flesh colour varies slightly per layer (fine radial streaks)
    n2 = noise(nt, 2200.0, 5.0, 0.6)
    flesh = ramp(nt, n2.outputs["Fac"], [(0.3, (0.86, 0.84, 0.70)), (0.7, (0.93, 0.92, 0.80))])
    memb = (0.62, 0.66, 0.50)
    mix1 = nt.nodes.new("ShaderNodeMix")
    mix1.data_type = "RGBA"
    nt.links.new(acc.outputs[0], mix1.inputs[0])
    nt.links.new(flesh.outputs[0], mix1.inputs[6])
    mix1.inputs[7].default_value = (*memb, 1)
    mix2 = nt.nodes.new("ShaderNodeMix")
    mix2.data_type = "RGBA"
    nt.links.new(skin.outputs[0], mix2.inputs[0])
    nt.links.new(mix1.outputs[2], mix2.inputs[6])
    mix2.inputs[7].default_value = (0.42, 0.22, 0.08, 1)
    # surface: wet, micro-cellular bump
    cell = nt.nodes.new("ShaderNodeTexVoronoi")
    cell.inputs["Scale"].default_value = 1400.0
    nt.links.new(tc.outputs["Object"], cell.inputs["Vector"])
    h = math_node(nt, "ADD", cell.outputs["Distance"], math_node(nt, "MULTIPLY", acc.outputs[0], vb=-0.6).outputs[0])
    bp = bump(nt, h.outputs[0], 0.25, 0.0003)
    b = P(nt, Roughness=0.12, Subsurface_Weight=0.85, Subsurface_Scale=0.004,
          Coat_Weight=0.9, Coat_Roughness=0.03, Specular_IOR_Level=0.55, Transmission_Weight=0.1)
    nt.links.new(mix2.outputs[2], b.inputs["Base Color"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def onion_skin_material(name="onionskin"):
    """Dry papery golden-brown outer skin with fine longitudinal veins (axis = object Y)."""
    m, nt, out = node_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    ang = math_node(nt, "ARCTAN2", sep.outputs["Z"], sep.outputs["X"])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(math_node(nt, "MULTIPLY", ang.outputs[0], vb=40.0).outputs[0], comb.inputs[0])
    nt.links.new(math_node(nt, "MULTIPLY", sep.outputs["Y"], vb=30.0).outputs[0], comb.inputs[1])
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = "X"
    wv.inputs["Scale"].default_value = 1.6
    wv.inputs["Distortion"].default_value = 3.0
    wv.inputs["Detail"].default_value = 4.0
    nt.links.new(comb.outputs[0], wv.inputs["Vector"])
    n1 = noise(nt, 90.0, 6.0, 0.62)
    n2 = noise(nt, 12.0, 3.0, 0.5)
    f = math_node(nt, "ADD", math_node(nt, "MULTIPLY", wv.outputs["Fac"], vb=0.35).outputs[0],
                  math_node(nt, "MULTIPLY", n2.outputs["Fac"], vb=0.65).outputs[0])
    c = ramp(nt, f.outputs[0], [(0.25, (0.30, 0.13, 0.04)), (0.5, (0.55, 0.29, 0.09)), (0.72, (0.72, 0.45, 0.18)),
                                 (0.9, (0.80, 0.58, 0.30))])
    bp = bump(nt, math_node(nt, "ADD", wv.outputs["Fac"], n1.outputs["Fac"]).outputs[0], 0.35, 0.0004)
    b = P(nt, Roughness=0.48, Sheen_Weight=0.4, Sheen_Roughness=0.4, Subsurface_Weight=0.25, Subsurface_Scale=0.002,
          Coat_Weight=0.25, Coat_Roughness=0.35)
    nt.links.new(c.outputs[0], b.inputs["Base Color"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def steel_material(name="steel"):
    """Brushed stainless blade: anisotropic streaks along object X, faint smudges."""
    m, nt, out = node_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (8.0, 2500.0, 2500.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 1.0
    n.inputs["Detail"].default_value = 6.0
    nt.links.new(mp.outputs[0], n.inputs["Vector"])
    sm = noise(nt, 40.0, 4.0, 0.6)
    rough = ramp(nt, math_node(nt, "ADD", math_node(nt, "MULTIPLY", n.outputs["Fac"], vb=0.5).outputs[0],
                               math_node(nt, "MULTIPLY", sm.outputs["Fac"], vb=0.5).outputs[0]).outputs[0],
                 [(0.35, (0.06, 0.06, 0.06)), (0.65, (0.2, 0.2, 0.2))])
    b = P(nt, Base_Color=(0.78, 0.79, 0.8), Metallic=1.0, Anisotropic=0.7)
    nt.links.new(rough.outputs[0], b.inputs["Roughness"])
    bp = bump(nt, n.outputs["Fac"], 0.05, 0.0002)
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def board_material(name="board"):
    """End-grain-free maple cutting board: pale warm wood, fine grain + knife scratches."""
    m, nt, out = node_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.0, 40.0, 40.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "RINGS"
    wv.rings_direction = "X"
    wv.inputs["Scale"].default_value = 1.0
    wv.inputs["Distortion"].default_value = 6.0
    wv.inputs["Detail"].default_value = 5.0
    nt.links.new(mp.outputs[0], wv.inputs["Vector"])
    c = ramp(nt, wv.outputs["Fac"], [(0.0, (0.22, 0.12, 0.06)), (0.5, (0.33, 0.20, 0.10)), (1.0, (0.40, 0.26, 0.14))])
    mp2 = nt.nodes.new("ShaderNodeMapping")
    mp2.inputs["Scale"].default_value = (3000.0, 6.0, 1.0)
    mp2.inputs["Rotation"].default_value = (0, 0, 0.3)
    nt.links.new(tc.outputs["Object"], mp2.inputs["Vector"])
    sc_ = nt.nodes.new("ShaderNodeTexNoise")
    sc_.inputs["Scale"].default_value = 1.0
    nt.links.new(mp2.outputs[0], sc_.inputs["Vector"])
    scr = ramp(nt, sc_.outputs["Fac"], [(0.7, (0, 0, 0)), (0.78, (1, 1, 1))])
    n1 = noise(nt, 400.0, 4.0, 0.6)
    bp = bump(nt, math_node(nt, "ADD", n1.outputs["Fac"], math_node(nt, "MULTIPLY", scr.outputs[0], vb=-0.5).outputs[0]).outputs[0], 0.2, 0.0004)
    b = P(nt, Roughness=0.55, Coat_Weight=0.1, Coat_Roughness=0.4)
    nt.links.new(c.outputs[0], b.inputs["Base Color"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def vapor_material(name="vapor", density=6.0, color=(0.9, 0.95, 1.0), seed=0.0):
    """Faint animated vapour: 4D noise density shaped by a mask from object Z/radius. Returns (mat, w_socket_node)."""
    m, nt, out = node_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.noise_dimensions = "4D"
    n.inputs["Scale"].default_value = 3.0
    n.inputs["Detail"].default_value = 6.0
    n.inputs["Roughness"].default_value = 0.6
    n.inputs["Distortion"].default_value = 1.2
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    n.inputs["W"].default_value = seed
    # mask: Gradient (spherical) from object generated coords -> soft blob
    gr = nt.nodes.new("ShaderNodeTexGradient")
    gr.gradient_type = "SPHERICAL"
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (0.0, 0.0, 0.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs[0], gr.inputs["Vector"])
    wisp = ramp(nt, n.outputs["Fac"], [(0.5, (0, 0, 0)), (0.68, (1, 1, 1))])
    d = math_node(nt, "MULTIPLY", wisp.outputs[0], gr.outputs["Fac"])
    d2 = math_node(nt, "MULTIPLY", d.outputs[0], vb=density)
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (*color, 1)
    vol.inputs["Anisotropy"].default_value = 0.55
    nt.links.new(d2.outputs[0], vol.inputs["Density"])
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    m["noise"] = n.name
    m["dens"] = d2.name
    return m


def emissive(name, color, strength):
    m, nt, out = node_mat(name)
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*color, 1)
    e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], out.inputs["Surface"])
    return m


def glass_material(name="glass", tint=(0.97, 0.99, 0.98), rough=0.0):
    m, nt, out = node_mat(name)
    b = P(nt, Base_Color=tint, Roughness=rough, Transmission_Weight=1.0, IOR=1.47, Coat_Weight=0.3)
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def cell_wall_material(name="cellwall"):
    """Onion epidermis cell wall: thin, glassy, faintly straw-coloured (brightfield micrograph feel)."""
    m, nt, out = node_mat(name)
    n = noise(nt, 18.0, 4.0, 0.55)
    c = ramp(nt, n.outputs["Fac"], [(0.3, (0.86, 0.82, 0.62)), (0.7, (0.95, 0.92, 0.76))])
    b = P(nt, Roughness=0.18, Transmission_Weight=0.88, IOR=1.4, Subsurface_Weight=0.2, Subsurface_Scale=0.05,
          Coat_Weight=0.4, Coat_Roughness=0.05)
    nt.links.new(c.outputs[0], b.inputs["Base Color"])
    bp = bump(nt, n.outputs["Fac"], 0.12, 0.01)
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def goo_material(name, color, emit=0.0, trans=0.6, sss=0.6):
    """Translucent cytoplasm-like jelly; optional faint glow so the 'ingredient' reads."""
    m, nt, out = node_mat(name)
    n = noise(nt, 25.0, 4.0, 0.55)
    c = ramp(nt, n.outputs["Fac"], [(0.3, tuple(x * 0.8 for x in color)), (0.7, color)])
    b = P(nt, Roughness=0.15, Transmission_Weight=trans, IOR=1.36, Subsurface_Weight=sss, Subsurface_Scale=0.05,
          Coat_Weight=0.6, Coat_Roughness=0.05, Emission_Strength=emit)
    nt.links.new(c.outputs[0], b.inputs["Base Color"])
    nt.links.new(c.outputs[0], b.inputs["Emission Color"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def protein_material(name="protein", color=(0.55, 0.32, 0.75), emit=0.4):
    """Lumpy enzyme blob: waxy subsurface with fine bump."""
    m, nt, out = node_mat(name)
    n = noise(nt, 60.0, 5.0, 0.6)
    c = ramp(nt, n.outputs["Fac"], [(0.3, tuple(x * 0.7 for x in color)), (0.7, color)])
    b = P(nt, Roughness=0.35, Subsurface_Weight=0.8, Subsurface_Scale=0.02, Coat_Weight=0.3, Emission_Strength=emit)
    nt.links.new(c.outputs[0], b.inputs["Base Color"])
    nt.links.new(c.outputs[0], b.inputs["Emission Color"])
    bp = bump(nt, n.outputs["Fac"], 0.4, 0.005)
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def onion_flesh_material(name, color, seed=0):
    """Fleshy onion layer seen in section: milky-translucent (deep scatter, low diffuse), wet coat, fine cell
    texture and the row of tiny vascular dots each layer shows when cut."""
    m, nt, out = node_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 2600.0
    vo.inputs["Randomness"].default_value = 0.9
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    vd = nt.nodes.new("ShaderNodeTexVoronoi")
    vd.inputs["Scale"].default_value = 420.0
    vd.inputs["Randomness"].default_value = 1.0
    nt.links.new(tc.outputs["Object"], vd.inputs["Vector"])
    dots = ramp(nt, vd.outputs["Distance"], [(0.0, (1, 1, 1)), (0.09, (0, 0, 0)), (1.0, (0, 0, 0))])
    n = noise(nt, 300.0 + 40 * seed, 4.0, 0.6)
    c = ramp(nt, n.outputs["Fac"], [(0.3, tuple(x * 0.9 for x in color)), (0.7, color)])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(math_node(nt, "MULTIPLY", dots.outputs[0], vb=0.55).outputs[0], mx.inputs[0])
    nt.links.new(c.outputs[0], mx.inputs[6])
    mx.inputs[7].default_value = (0.45, 0.50, 0.25, 1)
    bp = bump(nt, math_node(nt, "ADD", vo.outputs["Distance"], math_node(nt, "MULTIPLY", n.outputs["Fac"], vb=0.6).outputs[0]).outputs[0], 0.22, 0.0002)
    b = P(nt, Roughness=0.22, Subsurface_Weight=1.0, Subsurface_Scale=0.008, Coat_Weight=1.0, Coat_Roughness=0.015,
          IOR=1.36, Specular_IOR_Level=0.6)
    b.subsurface_method = "BURLEY"
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.9, 0.6)
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    nt.links.new(bp.outputs[0], b.inputs["Coat Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def membrane_material(name="memb"):
    m, nt, out = node_mat(name)
    b = P(nt, Base_Color=(0.40, 0.42, 0.26), Roughness=0.1, Subsurface_Weight=0.5, Subsurface_Scale=0.003,
          Coat_Weight=1.0, Coat_Roughness=0.02)
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def slate_material(name="slate"):
    """Dark slate serving board: charcoal, fine mineral speckle, slightly glossy worn patches."""
    m, nt, out = node_mat(name)
    n1 = noise(nt, 900.0, 6.0, 0.65)
    n2 = noise(nt, 18.0, 4.0, 0.55)
    c = ramp(nt, math_node(nt, "ADD", math_node(nt, "MULTIPLY", n1.outputs["Fac"], vb=0.5).outputs[0],
                           math_node(nt, "MULTIPLY", n2.outputs["Fac"], vb=0.5).outputs[0]).outputs[0],
             [(0.35, (0.018, 0.019, 0.021)), (0.55, (0.035, 0.036, 0.04)), (0.75, (0.05, 0.05, 0.055))])
    r = ramp(nt, n2.outputs["Fac"], [(0.4, (0.32, 0.32, 0.32)), (0.65, (0.55, 0.55, 0.55))])
    bp = bump(nt, n1.outputs["Fac"], 0.3, 0.0003)
    b = P(nt, Specular_IOR_Level=0.5)
    nt.links.new(c.outputs[0], b.inputs["Base Color"])
    nt.links.new(r.outputs[0], b.inputs["Roughness"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def peeled_material(name="peeled"):
    """Outside of a peeled onion: glossy ivory-yellow fleshy layer with fine longitudinal veins (axis = object Y)."""
    m, nt, out = node_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    ang = math_node(nt, "ARCTAN2", sep.outputs["Z"], sep.outputs["X"])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(math_node(nt, "MULTIPLY", ang.outputs[0], vb=30.0).outputs[0], comb.inputs[0])
    nt.links.new(math_node(nt, "MULTIPLY", sep.outputs["Y"], vb=3.0).outputs[0], comb.inputs[1])
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = "X"
    wv.inputs["Scale"].default_value = 1.0
    wv.inputs["Distortion"].default_value = 2.5
    wv.inputs["Detail"].default_value = 3.0
    nt.links.new(comb.outputs[0], wv.inputs["Vector"])
    vein = ramp(nt, wv.outputs["Fac"], [(0.0, (1, 1, 1)), (0.22, (0, 0, 0)), (1.0, (0, 0, 0))])
    n1 = noise(nt, 30.0, 4.0, 0.55)
    base = ramp(nt, n1.outputs["Fac"], [(0.3, (0.50, 0.42, 0.20)), (0.7, (0.60, 0.50, 0.26))])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(math_node(nt, "MULTIPLY", vein.outputs[0], vb=0.8).outputs[0], mx.inputs[0])
    nt.links.new(base.outputs[0], mx.inputs[6])
    mx.inputs[7].default_value = (0.36, 0.30, 0.12, 1)
    n2 = noise(nt, 600.0, 5.0, 0.6)
    bp = bump(nt, math_node(nt, "ADD", vein.outputs[0], math_node(nt, "MULTIPLY", n2.outputs["Fac"], vb=0.3).outputs[0]).outputs[0], 0.3, 0.0003)
    b = P(nt, Roughness=0.25, Subsurface_Weight=0.6, Subsurface_Scale=0.002, Coat_Weight=1.0, Coat_Roughness=0.03)
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.7, 0.4)
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


# ================================================================ ONION1b: translucent flesh + papery skin
def onion_flesh2_material(name="flesh2", R=0.04, seed=0):
    """Single SSS material for a closed onion solid (axis = object Y). Rings come from thin translucent membranes at
    irregular radii (wobbled), not dark lines: membranes are clearer (less scatter, a little transmission), faintly
    greener, and sit in a hair-fine groove. Pale white centre to faint green-yellow outer layers. Wet coat with an
    uneven juice film."""
    rng = np.random.default_rng(seed)
    m, nt, out = node_mat(name)
    r, tc = _polar_r(nt)
    wob = noise(nt, 140.0, 3.0, 0.5)
    wob2 = noise(nt, 35.0, 2.0, 0.5)
    rr = math_node(nt, "ADD", r, math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", wob.outputs["Fac"], vb=0.5).outputs[0], vb=0.0016).outputs[0])
    rr = math_node(nt, "ADD", rr.outputs[0], math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", wob2.outputs["Fac"], vb=0.5).outputs[0], vb=0.0022).outputs[0])
    # membrane radii: irregular spacing, thicker outer layers
    fr = [0.06, 0.125, 0.20, 0.28, 0.365, 0.45, 0.54, 0.63, 0.715, 0.80, 0.875, 0.94]
    acc = None
    acc2 = None
    k2 = None
    for f in fr:
        rk = R * (f + rng.uniform(-0.012, 0.012))
        wdt = R * rng.uniform(0.0045, 0.0085)
        d = math_node(nt, "ABSOLUTE", math_node(nt, "SUBTRACT", rr.outputs[0], vb=rk).outputs[0])
        g = math_node(nt, "SUBTRACT", va=1.0, b=math_node(nt, "MINIMUM", math_node(nt, "DIVIDE", d.outputs[0], vb=wdt).outputs[0], vb=1.0).outputs[0])
        g = math_node(nt, "POWER", g.outputs[0], vb=1.5)
        acc = g if acc is None else math_node(nt, "MAXIMUM", acc.outputs[0], g.outputs[0])
        # soft translucent band just inside each membrane (inner edge of the layer looks glassier)
        d2 = math_node(nt, "ABSOLUTE", math_node(nt, "SUBTRACT", rr.outputs[0], vb=rk - wdt * 2.6).outputs[0])
        g2 = math_node(nt, "SUBTRACT", va=1.0, b=math_node(nt, "MINIMUM", math_node(nt, "DIVIDE", d2.outputs[0], vb=wdt * 2.4).outputs[0], vb=1.0).outputs[0])
        acc2 = g2 if k2 is None else math_node(nt, "MAXIMUM", acc2.outputs[0], g2.outputs[0])
        k2 = 1
    memb = acc.outputs[0]
    band = acc2.outputs[0]
    # radial colour gradient
    rn = math_node(nt, "DIVIDE", r, vb=R, clamp=True)
    grad = ramp(nt, rn.outputs[0], [(0.0, (0.93, 0.92, 0.80)), (0.55, (0.92, 0.89, 0.72)), (1.0, (0.90, 0.85, 0.60))])
    n2 = noise(nt, 900.0, 4.0, 0.6)
    tint = math_node(nt, "ADD", math_node(nt, "MULTIPLY", n2.outputs["Fac"], vb=0.08).outputs[0], vb=0.96)
    flesh = nt.nodes.new("ShaderNodeMix")
    flesh.data_type = "RGBA"
    flesh.blend_type = "MULTIPLY"
    flesh.inputs[0].default_value = 1.0
    nt.links.new(grad.outputs[0], flesh.inputs[6])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    for i in range(3):
        nt.links.new(tint.outputs[0], comb.inputs[i])
    nt.links.new(comb.outputs[0], flesh.inputs[7])
    col = nt.nodes.new("ShaderNodeMix")
    col.data_type = "RGBA"
    nt.links.new(math_node(nt, "MULTIPLY", band, vb=0.35).outputs[0], col.inputs[0])
    nt.links.new(flesh.outputs[2], col.inputs[6])
    col.inputs[7].default_value = (0.78, 0.80, 0.60, 1)
    col2 = nt.nodes.new("ShaderNodeMix")
    col2.data_type = "RGBA"
    nt.links.new(memb, col2.inputs[0])
    nt.links.new(col.outputs[2], col2.inputs[6])
    col2.inputs[7].default_value = (0.66, 0.70, 0.48, 1)
    col = col2
    # surface relief: hair-fine groove at membranes, faint cell texture, juice film ripples
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 2200.0
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    film = noise(nt, 260.0, 3.0, 0.5)
    h = math_node(nt, "ADD", math_node(nt, "MULTIPLY", memb, vb=-1.0).outputs[0],
                  math_node(nt, "MULTIPLY", vo.outputs["Distance"], vb=0.25).outputs[0])
    bp = bump(nt, h.outputs[0], 0.35, 0.0002)
    bpc = bump(nt, film.outputs["Fac"], 0.12, 0.0003)
    b = P(nt, Roughness=0.32, Subsurface_Weight=1.0, Subsurface_Scale=0.0045, IOR=1.36, Specular_IOR_Level=0.55,
          Coat_Weight=1.0, Coat_Roughness=0.025, Coat_IOR=1.33)
    b.subsurface_method = "RANDOM_WALK"
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.95, 0.72)
    nt.links.new(col.outputs[2], b.inputs["Base Color"])
    tr = math_node(nt, "ADD", math_node(nt, "MULTIPLY", memb, vb=0.12).outputs[0], math_node(nt, "MULTIPLY", band, vb=0.04).outputs[0])
    nt.links.new(tr.outputs[0], b.inputs["Transmission Weight"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    nt.links.new(bpc.outputs[0], b.inputs["Coat Normal"])
    # coat thinner in patches (juice film not uniform)
    cw = ramp(nt, film.outputs["Fac"], [(0.3, (0.55, 0.55, 0.55)), (0.65, (1, 1, 1))])
    nt.links.new(cw.outputs[0], b.inputs["Coat Weight"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def papery_skin_material(name="paper", face_y=None, recede=0.0012, lo_y=None):
    """Dry golden-brown papery outer skin, fine longitudinal veins (axis = object Y), thin and translucent, with a
    ragged torn edge that stops short of the cut face at face_y (alpha)."""
    m, nt, out = node_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    ang = math_node(nt, "ARCTAN2", sep.outputs["Z"], sep.outputs["X"])
    # veins: thin lines of constant angle (wobbling slowly along Y)
    wn = noise(nt, 25.0, 2.0, 0.5)
    a2 = math_node(nt, "ADD", math_node(nt, "MULTIPLY", ang.outputs[0], vb=70.0).outputs[0],
                   math_node(nt, "MULTIPLY", wn.outputs["Fac"], vb=3.0).outputs[0])
    sn = math_node(nt, "SINE", a2.outputs[0])
    vein = math_node(nt, "POWER", math_node(nt, "ABSOLUTE", sn.outputs[0]).outputs[0], vb=18.0)
    n1 = noise(nt, 60.0, 5.0, 0.6)
    n3 = noise(nt, 9.0, 3.0, 0.5)
    base = ramp(nt, math_node(nt, "ADD", math_node(nt, "MULTIPLY", n3.outputs["Fac"], vb=0.7).outputs[0],
                              math_node(nt, "MULTIPLY", n1.outputs["Fac"], vb=0.3).outputs[0]).outputs[0],
                [(0.3, (0.62, 0.34, 0.12)), (0.5, (0.78, 0.50, 0.22)), (0.7, (0.86, 0.62, 0.32))])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(math_node(nt, "MULTIPLY", vein.outputs[0], vb=0.6).outputs[0], mx.inputs[0])
    nt.links.new(base.outputs[0], mx.inputs[6])
    mx.inputs[7].default_value = (0.45, 0.22, 0.07, 1)
    crink = noise(nt, 180.0, 4.0, 0.6)
    bp = bump(nt, math_node(nt, "ADD", vein.outputs[0], math_node(nt, "MULTIPLY", crink.outputs["Fac"], vb=0.6).outputs[0]).outputs[0], 0.3, 0.0003)
    b = P(nt, Roughness=0.45, Sheen_Weight=0.5, Sheen_Roughness=0.35, Subsurface_Weight=0.35, Subsurface_Scale=0.0008,
          Coat_Weight=0.2, Coat_Roughness=0.25, Transmission_Weight=0.1)
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    if face_y is not None:
        # alpha: 1 where y < face_y - recede*(0.5..1.5) (ragged), else 0; works for faces at +y side
        rag = noise(nt, 300.0, 3.0, 0.6)
        lim = math_node(nt, "SUBTRACT", va=face_y, b=math_node(nt, "MULTIPLY", rag.outputs["Fac"], vb=recede * 2.0).outputs[0])
        a = math_node(nt, "LESS_THAN", sep.outputs["Y"], lim.outputs[0])
        if lo_y is not None:
            rag2 = noise(nt, 310.0, 3.0, 0.6)
            lim2 = math_node(nt, "ADD", va=lo_y, b=math_node(nt, "MULTIPLY", rag2.outputs["Fac"], vb=recede * 2.0).outputs[0])
            a = math_node(nt, "MULTIPLY", a.outputs[0], math_node(nt, "GREATER_THAN", sep.outputs["Y"], lim2.outputs[0]).outputs[0])
        nt.links.new(a.outputs[0], b.inputs["Alpha"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def onion_layer_material(name, color, seed=0):
    """One fleshy onion layer as a closed solid: strong random-walk subsurface (milky, translucent), faint cell
    texture, a few vascular dots, wet coat with patchy juice film."""
    m, nt, out = node_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 2400.0
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    n = noise(nt, 500.0 + 37 * seed, 4.0, 0.6)
    c = ramp(nt, n.outputs["Fac"], [(0.3, tuple(x * 0.95 for x in color)), (0.7, color)])
    film = noise(nt, 240.0 + 11 * seed, 3.0, 0.5)
    bp = bump(nt, math_node(nt, "ADD", vo.outputs["Distance"], math_node(nt, "MULTIPLY", n.outputs["Fac"], vb=0.5).outputs[0]).outputs[0], 0.15, 0.0002)
    bpc = bump(nt, film.outputs["Fac"], 0.1, 0.0003)
    b = P(nt, Roughness=0.3, Subsurface_Weight=1.0, Subsurface_Scale=0.0035, IOR=1.36, Specular_IOR_Level=0.55,
          Coat_Roughness=0.02, Coat_IOR=1.33)
    b.subsurface_method = "RANDOM_WALK"
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.92, 0.65)
    cw = ramp(nt, film.outputs["Fac"], [(0.3, (0.5, 0.5, 0.5)), (0.65, (1, 1, 1))])
    nt.links.new(cw.outputs[0], b.inputs["Coat Weight"])
    nt.links.new(c.outputs[0], b.inputs["Base Color"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    nt.links.new(bpc.outputs[0], b.inputs["Coat Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m
