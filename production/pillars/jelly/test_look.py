import sys, time, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
import importlib, look
importlib.reload(look)
from look import *

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = args[0] if args else "/tmp/look.png"
samples = int(args[1]) if len(args) > 1 else 32
collapse = float(args[2]) if len(args) > 2 else 0.0
tt = float(args[3]) if len(args) > 3 else 0.3
setup_render(samples)
setup_world()
gel, _, _ = gel_material("gel")
gel_in, _, _ = gel_material("gel_in", rim=(0.5, 0.75, 1.0), rim_str=1.1, body_str=0.0)
manu, _, _ = core_material("manu")
cyst_m, _, cyst_mix = glow_material("cyst", (1.0, 0.45, 0.2), 1.6, alpha=0.85, noise=0.6)
bulb, _, _ = glow_material("bulb", (1.0, 0.75, 0.55), 1.6, alpha=0.8)
tent, _, _ = glow_material("tent", (0.85, 0.93, 1.0), 0.8, alpha=0.4)
snowm, _, _ = glow_material("snowm", (0.7, 0.85, 1.0), 1.2, alpha=0.8)
canal, _, _ = glow_material("canal", (0.9, 0.7, 0.6), 0.5, alpha=0.16)
mats = dict(canal=canal, gel=gel, gel_in=gel_in, manu=manu, cyst=cyst_m, bulb=bulb, tent=tent, _cyst_mix=cyst_mix)
med = Medusa(mats=mats)
med.update(tt, origin=(0, 0, 0.9 - 0.8 * collapse), collapse=collapse, tilt=(0.32, 0.08))
snow = Snow(n=600, size=(0.003, 0.009), box=((-2.5, 2.5), (-1.5, 6), (-2.5, 3.5)), material=snowm)
snow.update(0)
setup_compositor()
# rock
rv, rf = icosphere(5)
rv = rv * [1.6, 1.2, 0.5]
import numpy as np
rv = rv * (1 + 0.12 * np.sin(rv[:, 0] * 7) * np.cos(rv[:, 1] * 5) + 0.05 * np.sin(rv[:, 0] * 23 + rv[:, 1] * 17))[:, None]
rock = None and mesh_obj("rock", rv + [0, 0.3, -0.42], rf, rock_material())
cam = make_camera(lens=70, fstop=0.22)
look_at(cam, (0.0, -8.0, 1.2), (0, 0, 0.55 - 0.5 * collapse))
area_light("key", (0.8, 2.5, 3.0), (0, 0, 0.5), 60, 2.0, (0.7, 0.85, 1.0))
area_light("rim", (-1.5, 1.5, 0.6), (0, 0, 0.5), 30, 1.0, (0.6, 0.8, 1.0))
area_light("fill", (1.5, -2.5, 1.0), (0, 0, 0.5), 6, 3.0, (0.5, 0.6, 0.8))
sc.render.filepath = out
t0 = time.time()
bpy.ops.render.render(write_still=True)
print("RENDER_SEC", round(time.time() - t0, 1))
