#!/usr/bin/env python3
"""Same history Short, fully programmatic (code-drawn characters and sets, $0): the challenger to hist_hybrid.py.

  KOKORO_DIR=/tmp/claude-0/kokoro python3 production/engine/hist_code.py OUT.mp4
"""
import math
import os
import sys

import cairo
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.argv = [sys.argv[0], "."] + sys.argv[1:]
import hist_hybrid as HH  # noqa: E402
import arena as A  # noqa: E402

PERCY = dict(skin="#F1D3BC", hair="#8A7A6A", style="messy", top="#B58A3A", glasses=True, num=45)
W, H = HH.W, HH.H


def machine(ctx, x, y, w, h, glow=0.0, t=0.0):
    ctx.rectangle(x, y, w, h)
    A.fillstroke(ctx, (0.55, 0.60, 0.58), 10)
    for j in range(3):
        ctx.arc(x + w * (0.25 + 0.25 * j), y + h * 0.3, w * 0.08, 0, 2 * math.pi)
        A.fillstroke(ctx, (0.85, 0.85, 0.8), 7)
    if glow:
        g = cairo.RadialGradient(x + w / 2, y + h * 0.65, 10, x + w / 2, y + h * 0.65, w)
        g.add_color_stop_rgba(0, 1, 0.6, 0.2, 0.55 * glow * (0.8 + 0.2 * math.sin(t * 9)))
        g.add_color_stop_rgba(1, 1, 0.6, 0.2, 0)
        ctx.set_source(g)
        ctx.paint()


def scene(ctx, i, u, d, t):
    k = u / max(d, 0.1)
    if i == 1:
        A.room(ctx, tint=(0.16, 0.30, 0.32), floor=(0.12, 0.22, 0.24), lights=False)
        A.draw_char(ctx, W / 2, 2050, 2.4, PERCY, "neutral", t, look=(0, 0))
        ctx.save()
        ctx.translate(250, 1250)
        ctx.rotate(-0.25)
        ctx.rectangle(-110, -60, 220, 120)
        A.fillstroke(ctx, (0.55, 0.78, 0.45), 8)
        ctx.restore()
    elif i == 2:
        A.room(ctx, tint=(0.25, 0.30, 0.28), floor=(0.20, 0.22, 0.20), lights=True)
        machine(ctx, 80, 900, 520, 600, glow=1.0, t=t)
        A.draw_char(ctx, 760, 1950, 1.6, PERCY, "neutral", t, look=(-0.8, 0.4))
    elif i == 3:
        A.room(ctx, tint=(0.80, 0.76, 0.66), floor=(0.6, 0.55, 0.45), lights=False)
        A.draw_char(ctx, W / 2, 2100, 2.6, PERCY, "shocked", t, look=(0, 0.9))
        ctx.set_source_rgb(0.36, 0.20, 0.10)
        ctx.rectangle(W / 2 - 300, 1560, 120, 70)
        ctx.fill()
        for j in range(4):
            ctx.rectangle(W / 2 - 290 + j * 28, 1620, 18, 40 + 140 * min(1, k * 1.5) * (0.5 + 0.5 * ((j * 37) % 5) / 4))
            ctx.fill()
    elif i == 4:
        A.room(ctx, tint=(0.95, 0.93, 0.86), floor=(0.82, 0.78, 0.70), lights=False)
        machine(ctx, 60, 1000, 440, 520, glow=1.0, t=t)
        A.draw_char(ctx, 760, 1950, 1.7, PERCY, "smug", t, look=(-0.5, 0), shake=max(0, 1 - u / 1.2))
    elif i == 5:
        A.room(ctx, tint=(0.70, 0.72, 0.72), floor=(0.5, 0.52, 0.52), lights=True)
        oy = (1 - HH.ease(k)) * -150
        machine(ctx, 430, 300 + oy, 560, 1500, glow=0.3, t=t)
        A.draw_char(ctx, 230, 1820 + oy, 0.75, PERCY, "neutral", t, look=(0.7, -0.8))
    else:
        A.room(ctx, tint=(0.14, 0.16, 0.30), floor=(0.35, 0.25, 0.18), lights=False)
        ctx.rectangle(0, 1400, W, 520)
        A.fillstroke(ctx, (0.55, 0.38, 0.24), 10)
        A.draw_char(ctx, W / 2, 1560, 1.7, PERCY, "smug", t, look=(0, 0))
        ctx.rectangle(W / 2 + 120, 1460, 200, 90)
        A.fillstroke(ctx, (0.55, 0.78, 0.45), 7)


def render(args):
    n, plan, out = args
    t = n / HH.FPS
    b = plan[-1]
    for p in plan:
        if p["t0"] <= t < p["t1"]:
            b = p
            break
    u, d = t - b["t0"], b["t1"] - b["t0"]
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    scene(ctx, b["scene"], u, d, t)
    img = Image.frombuffer("RGBA", (W, H), bytes(surf.get_data()), "raw", "BGRA", 0, 1).convert("RGB")
    draw = ImageDraw.Draw(img)
    if b["opt"].get("pop"):
        HH.popcorn(draw, t, u)
    if b["scene"] == 1:
        HH.stamp(img, "$2", (u - 1.6) / 0.6, y=1180, col=(60, 160, 80), size=220, rot=-10)
    if b["opt"].get("end"):
        HH.stamp(img, "THANK PERCY", (u - (d - 2.6)) / 0.6, y=420, col=(255, 205, 60), size=110, rot=-4)
    HH.caption(img, b["line"].split(), b["t0"] + b["pre"], b["t0"] + b["pre"] + b["dur"], t)
    img.save(os.path.join(out, f"f{n:05d}.png"))


HH.render = render

if __name__ == "__main__":
    HH.main()
