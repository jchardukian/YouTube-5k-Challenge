import sys, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
from look import *
args = sys.argv[sys.argv.index("--") + 1:]
out = args[0]; samples = int(args[1]); collapse = float(args[2]); tt = float(args[3])
setup_render(samples); setup_world()
M = make_mats()
med = Medusa(mats=M)
fl, fd = seafloor(M["rock"], center=(0, 0.4, -0.05))
gz = floor_height(fd, 0, 0, (0, 0.4, -0.05))
med.update(tt, origin=(0, 0, gz + 0.9 * (1 - collapse) ** 1.5), collapse=collapse, tilt=(0.25 * (1 - collapse), 0.05))
snow = Snow(n=600, size=(0.003, 0.009), box=((-2.5, 2.5), (-1.5, 6), (-2.5, 3.5)), material=M["snow"]); snow.update(0)
setup_compositor()
cam = make_camera(lens=70, fstop=0.6)
tz = gz + 0.25 + 0.5 * (1 - collapse)
look_at(cam, (0.0, -3.2 + 1.2 * collapse, tz + 0.35), (0, 0, tz))
area_light("key", (0.6, 1.5, 3.5), (0, 0, gz), 30, 2.5, (0.7, 0.85, 1.0))
None and area_light("rim", (-1.5, 1.8, 0.8), (0, 0, gz + 0.3), 35, 1.0, (0.6, 0.8, 1.0))
None and area_light("fill", (1.5, -2.5, 1.0), (0, 0, gz + 0.3), 5, 3.0, (0.5, 0.6, 0.8))
sc.render.filepath = out
t0 = time.time(); bpy.ops.render.render(write_still=True); print("RENDER_SEC", round(time.time() - t0, 1))
