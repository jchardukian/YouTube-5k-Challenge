#!/usr/bin/env python3
"""E2 thumbnails from the film's own rig, so the thumbnail matches what the viewer gets.

  python3 production/engine/thumbs_s2.py OUTDIR
"""
import math
import os
import sys

import cairo
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig2d as r  # noqa: E402
import s2_episode as e  # noqa: E402
from thumbs_s1 import headline, tears  # noqa: E402

W, H = e.W, e.H


def surface():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    return s, cairo.Context(s)


def she_waited(path):
    """Jonah in the doorway, close and guilty, phone glowing on its cord; Mari alone with the boxes behind."""
    s, ctx = surface()
    e.father_room(ctx, squares=True, window_at=(1300, 90, 460, 600))
    e.box(ctx, 1250, 800, 260, 170, tape=True)
    e.box(ctx, 1560, 640, 260, 270, tape=True, label="DAD")
    pm = dict(x=1600, y=1120, s=0.85, sit=1, head_tilt=-4, look_y=0.9, look_x=-0.3, lid=0.5, brow=0.6, mouth=-0.5,
              l_sh=24, l_el=82, r_sh=-24, r_el=-82)
    e.mari(ctx, pm, 0.3, key=(0.8, -0.6), key_color=e.SUN, shade=0.6, rim=0.8, floor_shadow=False)
    e.rect(ctx, 0, 0, W, H, "#000000", 0.18)  # push the background back
    p = dict(x=560, y=2620, s=3.4, head_tilt=-6, brow=1.0, lid=0.35, mouth=-1.0, mouth_open=0.05, look_x=0.55,
             look_y=0.35, r_sh=8, r_el=-70)
    e.jonah(ctx, p, 0.3, key=(1, -0.4), key_color=e.SUN, floor_shadow=False, shade=0.6, rim=0.9)
    r.radial_light(ctx, 930, 960, 420, e.CORD_C, 0.22)
    e.phone(ctx, 930, 980, 130, 235, rot=0.18, screen=e.scr_feed(3.0), glow=0.9)
    e.cord(ctx, (900, 1080), (990, 1090), sag=30, width=6)
    tears(ctx, 425, 400, 1.6, n=1)
    r.vignette(ctx, 0.45)
    s.write_to_png(path)


def hooked(path):
    """Jonah in bed in the dark, eyes wide on the phone, face lit blue; the cord coiled tight on his wrist."""
    s, ctx = surface()
    e.rect(ctx, 0, 0, W, H, "#0B121C")
    r.radial_light(ctx, 700, 500, 900, "#5E9BDB", 0.3)
    p = dict(x=560, y=2600, s=3.4, brow=-0.2, lid=0.0, eye_open=1.15, look_x=0.65, look_y=0.55, mouth=-0.4,
             mouth_open=0.1, r_sh=8, r_el=-70)
    e.jonah(ctx, p, 0.3, key=(1, -0.2), key_color="#8CC8FF", key_strength=0.7, floor_shadow=False,
                    shade=0.6, rim=0.9)
    r.radial_light(ctx, 950, 960, 500, e.CORD_C, 0.25)
    e.phone(ctx, 950, 980, 140, 250, rot=-0.2, screen=e.scr_feed(5.0), glow=1.0)
    e.coil(ctx, (820, 1080), (930, 1075), turns=6, amp=14, width=5, glow=1.2)
    r.vignette(ctx, 0.5)
    s.write_to_png(path)


def frame(fn, t, d, path):
    s, ctx = surface()
    fn(ctx, t, d, t)
    s.write_to_png(path)


def fit(path):
    return Image.open(path).convert("RGB").resize((1280, 720), Image.LANCZOS)


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    tmp = os.path.join(out, "_tmp.png")
    she_waited(tmp)
    headline(fit(tmp), ["SHE", "WAITED."], 700, 40, size=150).save(os.path.join(out, "T1-she-waited.jpg"), quality=92)
    frame(e.s26, 2.0, 4.0, tmp)  # clock vs phone in one frame
    headline(fit(tmp), ["8:00.", "PROMISED."], 40, 40, size=130).save(os.path.join(out, "T2-promised.jpg"), quality=92)
    hooked(tmp)
    headline(fit(tmp), ["HOOKED."], 640, 60, size=160).save(os.path.join(out, "T3-hooked.jpg"), quality=92)
    os.remove(tmp)
    names = ["T1-she-waited.jpg", "T2-promised.jpg", "T3-hooked.jpg"]
    ims = [Image.open(os.path.join(out, n)) for n in names]
    sheet = Image.new("RGB", (1280 * 3 + 40, 720 + 20 + 94), (30, 30, 30))
    for i, im in enumerate(ims):
        sheet.paste(im, (i * 1300, 0))
        sheet.paste(im.resize((168, 94), Image.LANCZOS), (i * 1300, 740))  # phone feed size
    sheet.save(os.path.join(out, "compare-sheet.jpg"), quality=88)


if __name__ == "__main__":
    main()
