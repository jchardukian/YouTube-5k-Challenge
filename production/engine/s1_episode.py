#!/usr/bin/env python3
"""S1 full episode: "Why You Keep Breaking Promises to Yourself" (~3:30). $0 pipeline.

  KOKORO_DIR=/tmp/claude-0/kokoro python3 production/engine/s1_episode.py OUT.mp4 [--only 1,2,3] [--preview]

Narration = the `line` column of production/pilots/S1-selfimprovement/shotlist.csv (third person, no lip-sync).
Each shot is a function (ctx, t, dur, T) built from reusable sets, the articulated rig (rig2d.draw_lit)
and a camera. Shot length follows its narration line.
"""
import argparse
import csv
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import cairo
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig2d as r  # noqa: E402
from rig2d import Track, ease, hexc  # noqa: E402

FPS = 24
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
WALL, FLOOR, LAMP, BLUE, NOTE, FADED, RED, CREAM, WOOD = ("#122431", "#0A141B", "#F2B35E", "#1B3550", "#F5D04A",
                                                         "#CDB774", "#E5484D", "#F3E9D8", "#3A2A20")
WARM_KEY, COLD_KEY = "#F2B35E", "#7FB2E5"


# ---------------------------------------------------------------- helpers
def cam(ctx, z=1.0, cx=960, cy=540, rot=0.0):
    ctx.translate(r.W / 2, r.H / 2)
    ctx.rotate(math.radians(rot))
    ctx.scale(z, z)
    ctx.translate(-cx, -cy)


def push(t, dur, z0, z1):
    return z0 + (z1 - z0) * ease(t / max(dur, 1e-6))


def room(ctx, wall=WALL, floor=FLOOR, floor_y=900, warm=(0.45, 0.35, 0.3), cold=0.0):
    ctx.set_source_rgba(*hexc(wall))
    ctx.paint()
    ctx.set_source_rgba(*hexc(floor))
    ctx.rectangle(-400, floor_y, r.W + 800, 800)
    ctx.fill()
    if warm:
        r.radial_light(ctx, warm[0] * r.W, warm[1] * r.H, 1000, LAMP, warm[2])
    if cold:
        r.radial_light(ctx, 0.85 * r.W, 0.2 * r.H, 1500, BLUE, cold)


def rect(ctx, x, y, w, h, c, a=1.0):
    ctx.set_source_rgba(*hexc(c, a))
    ctx.rectangle(x, y, w, h)
    ctx.fill()


def circle(ctx, x, y, rad, c, a=1.0):
    ctx.set_source_rgba(*hexc(c, a))
    ctx.arc(x, y, rad, 0, 2 * math.pi)
    ctx.fill()


def text(ctx, s, x, y, size, c=CREAM, a=1.0, font="Caveat", bold=True):
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    ctx.set_source_rgba(*hexc(c, a))
    ctx.move_to(x, y)
    ctx.show_text(s)


def window(ctx, x, y, w, h, sky="#0A1622", moon=True, dawn=0.0):
    rect(ctx, x, y, w, h, sky)
    if dawn:
        g = cairo.LinearGradient(x, y, x, y + h)
        g.add_color_stop_rgba(0, 0.25, 0.4, 0.6, dawn)
        g.add_color_stop_rgba(1, 0.9, 0.6, 0.4, dawn)
        ctx.set_source(g)
        ctx.rectangle(x, y, w, h)
        ctx.fill()
    if moon and not dawn:
        circle(ctx, x + w * 0.7, y + h * 0.3, 26, CREAM, 0.8)
    ctx.set_source_rgba(*hexc("#24384A"))
    ctx.set_line_width(10)
    ctx.rectangle(x, y, w, h)
    ctx.move_to(x + w / 2, y)
    ctx.line_to(x + w / 2, y + h)
    ctx.stroke()


def desk(ctx, x=960, y=700, w=900):
    rect(ctx, x - w / 2, y, w, 26, WOOD)
    rect(ctx, x - w / 2 + 10, y + 26, w - 20, 230, "#2C2018")


def lamp(ctx, x, y, on=1.0):
    ctx.set_source_rgba(*hexc("#1E2A33"))
    ctx.set_line_width(12)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x, y)
    ctx.line_to(x + 30, y - 150)
    ctx.line_to(x - 40, y - 210)
    ctx.stroke()
    ctx.move_to(x - 95, y - 185)
    ctx.line_to(x - 10, y - 245)
    ctx.line_to(x + 15, y - 205)
    ctx.close_path()
    ctx.fill()
    if on:
        r.radial_light(ctx, x - 40, y - 150, 420, LAMP, 0.5 * on)


def laptop(ctx, x, y, glow=1.0):
    rect(ctx, x - 130, y - 150, 260, 150, "#1A2228")
    rect(ctx, x - 118, y - 140, 236, 130, "#9EC6E8", 0.85 * glow)
    rect(ctx, x - 160, y, 320, 12, "#2A343C")
    if glow:
        r.radial_light(ctx, x, y - 80, 380, "#9EC6E8", 0.25 * glow)


def mirror(ctx, x, y, w, h, notes=0, seed=3, fade=0.55, top_note=None, glow=0.0, ticks=0, flutter=0.0, T=0.0, clear=False):
    rect(ctx, x - 14, y - 14, w + 28, h + 28, "#0B1720")
    g = cairo.LinearGradient(x, y, x + w, y + h)
    g.add_color_stop_rgba(0, 0.34, 0.45, 0.53, 1)
    g.add_color_stop_rgba(1, 0.14, 0.22, 0.29, 1)
    ctx.set_source(g)
    ctx.rectangle(x, y, w, h)
    ctx.fill()
    if not clear:
        rng = np.random.default_rng(seed)
        for i in range(notes):
            nx, ny = x + rng.uniform(0.08, 0.92) * w, y + rng.uniform(0.08, 0.92) * h
            rot = rng.uniform(-14, 14) + flutter * 6 * math.sin(T * 9 + i)
            r.sticky(ctx, nx, ny, rng.uniform(70, 100), rot=rot, color=FADED, alpha=fade + rng.uniform(-0.1, 0.1),
                     curl=0.12 * flutter * (1 + math.sin(T * 7 + i)))
    if top_note:
        if glow > 0:
            r.radial_light(ctx, top_note[0], top_note[1], 220, NOTE, 0.45 * glow)
        r.sticky(ctx, top_note[0], top_note[1], top_note[2] if len(top_note) > 2 else 110, rot=-4,
                 text=top_note[3] if len(top_note) > 3 else "GYM 6AM\nNO PHONE", font_size=26)
        if ticks:
            for i in range(ticks):
                tick(ctx, top_note[0] - 45 + (i % 6) * 15, top_note[1] + 42 + (i // 6) * 18, 14, "#2E7D4F")


def tick(ctx, x, y, size, c="#3FA36B", a=1.0):
    ctx.set_source_rgba(*hexc(c, a))
    ctx.set_line_width(size * 0.16)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.move_to(x, y - size * 0.35)
    ctx.line_to(x + size * 0.3, y)
    ctx.line_to(x + size * 0.85, y - size * 0.8)
    ctx.stroke()


def hud(ctx, value, alpha=1.0, pulse=0.0):
    r.hud(ctx, "PROMISES KEPT", value, alpha=alpha, accent="#F28C38" if not pulse else "#F5D04A")


def jonah(ctx, pose, T, key=(-1.0, -0.4), key_color=WARM_KEY, **kw):
    r.draw_lit(ctx, pose, t=T, key=key, key_color=key_color, **kw)


def big_note(ctx, x, y, size, txt, n_chars=None, rot=-3, color=NOTE, curl=0.0, ink="#1D2A33", fs=None):
    shown = txt if n_chars is None else txt[:max(0, n_chars)]
    r.sticky(ctx, x, y, size, rot=rot, text=shown, font_size=fs or size * 0.19, color=color, curl=curl, ink=ink)


def pen_hand(ctx, hx, hy):
    ctx.set_source_rgba(*hexc("#1D2A33"))
    ctx.set_line_width(22)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(hx, hy)
    ctx.line_to(hx + 70, hy + 150)
    ctx.stroke()
    circle(ctx, hx + 85, hy + 175, 70, r.JONAH["skin"])
    ctx.set_source_rgba(*hexc(r.JONAH["hoodie"]))
    ctx.move_to(hx + 110, hy + 220)
    ctx.line_to(hx + 520, hy + 700)
    ctx.line_to(hx + 760, hy + 500)
    ctx.line_to(hx + 170, hy + 130)
    ctx.close_path()
    ctx.fill()


def writing(ctx, t, dur, txt, start=0.3, frac=0.75, x=900, y=560, size=620):
    n = int(len(txt) * ease(min(1, max(0, (t - start) / (dur * frac)))))
    big_note(ctx, x, y, size, txt, n_chars=n, fs=size * 0.19)
    line_i = txt[:n].count("\n")
    col = len(txt[:n].split("\n")[-1])
    pen_hand(ctx, x - 140 + col * 52 + 6 * math.sin(t * 40), y - 40 + line_i * 118 + 8 * math.cos(t * 33))
    return n


def bed(ctx, x, y):
    rect(ctx, x - 420, y - 40, 840, 120, "#1F2E3A")
    rect(ctx, x - 440, y - 220, 40, 300, "#18232C")
    rect(ctx, x + 400, y - 120, 30, 200, "#18232C")


def clock(ctx, x, y, hh, mm, s=1.0, ring=0.0, T=0.0):
    dx = 6 * math.sin(T * 60) * ring
    rect(ctx, x - 120 * s + dx, y - 70 * s, 240 * s, 140 * s, "#151C22")
    text(ctx, f"{hh}:{mm:02d}", x - 95 * s + dx, y + 30 * s, 92 * s, RED, font="JetBrains Mono")
    if ring:
        r.radial_light(ctx, x, y, 260 * s, RED, 0.25 * ring)


def gym_bag(ctx, x, y, s=1.0, buried=0.0):
    ctx.set_source_rgba(*hexc("#2E4A5E"))
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.move_to(-120, 0)
    ctx.curve_to(-130, -110, 130, -110, 120, 0)
    ctx.close_path()
    ctx.fill()
    ctx.set_source_rgba(*hexc("#1C3040"))
    ctx.set_line_width(10)
    ctx.arc(0, -70, 60, math.pi, 2 * math.pi)
    ctx.stroke()
    if buried:
        rect(ctx, -140, -100, 280, 40 * buried, "#4A3A2C")            # coat
        rect(ctx, -90, -60 - 30 * buried, 160, 18 * buried, CREAM, 0.9)  # mail
    ctx.restore()


def door(ctx, x, y, h=640, w=300, open_=0.0, outside="#3A5A7A"):
    rect(ctx, x, y, w, h, outside if open_ > 0 else "#0B1720")
    rect(ctx, x, y, w * (1 - open_), h, "#24333F")
    circle(ctx, x + w * (1 - open_) - 30, y + h * 0.55, 9, "#B9A88A")


def calendar(ctx, x, y, w=820, h=620, circled=0):
    rect(ctx, x, y, w, h, "#EDE3CF")
    rect(ctx, x, y, w, 90, "#C9612C")
    text(ctx, "MONTH", x + 30, y + 64, 56, CREAM, font="JetBrains Mono")
    cw, ch = w / 7, (h - 90) / 5
    for wk in range(5):
        for d in range(7):
            ctx.set_source_rgba(0.6, 0.55, 0.48, 1)
            ctx.set_line_width(2)
            ctx.rectangle(x + d * cw, y + 90 + wk * ch, cw, ch)
            ctx.stroke()
            if d == 0 and wk < circled:
                ctx.set_source_rgba(*hexc(NOTE))
                ctx.set_line_width(8)
                ctx.arc(x + cw / 2, y + 90 + wk * ch + ch / 2, ch * 0.38, 0, 2 * math.pi)
                ctx.stroke()


def street(ctx, dawn=1.0):
    g = cairo.LinearGradient(0, 0, 0, r.H)
    g.add_color_stop_rgba(0, 0.12, 0.2, 0.33, 1)
    g.add_color_stop_rgba(0.7, 0.55 * dawn + 0.1, 0.38 * dawn + 0.1, 0.32 * dawn + 0.12, 1)
    ctx.set_source(g)
    ctx.paint()
    rng = np.random.default_rng(4)
    x = -50
    while x < r.W + 50:
        w = rng.uniform(120, 260)
        h = rng.uniform(220, 520)
        rect(ctx, x, 860 - h, w, h, "#0E1A24")
        for wy in range(int(860 - h + 30), 840, 60):
            if rng.uniform() < 0.25:
                rect(ctx, x + 20, wy, 18, 26, NOTE, 0.6)
        x += w + 10
    rect(ctx, 0, 860, r.W, 220, "#0A1218")
    for lx in (300, 900, 1500):
        rect(ctx, lx, 520, 10, 340, "#0E1820")
        r.radial_light(ctx, lx + 5, 520, 220, LAMP, 0.35)


# ---------------------------------------------------------------- shots
def S(fn):
    return fn


def s01(ctx, t, d, T):
    rect(ctx, 0, 0, r.W, r.H, "#2B1F18")
    r.radial_light(ctx, 800, 300, 1300, LAMP, 0.45)
    writing(ctx, t, d, "GYM 6AM\nNO PHONE")
    r.vignette(ctx, 0.65)


def s02(ctx, t, d, T):
    room(ctx, warm=(0.36, 0.45, 0.45))
    window(ctx, 1350, 180, 300, 360)
    p = Track([(0, dict(sit=1, r_sh=-40, r_el=-80, l_sh=30, l_el=70, head_tilt=8, brow=0.2, lid=0.3, look_y=0.8)),
               (0.9, dict(r_sh=-150, r_el=-30, look_y=-0.2, look_x=0.4)), (1.5, dict(r_sh=-120, r_el=-60)),
               (1.9, dict(sit=1, lean=10)), (2.9, dict(sit=0, lean=0, head_tilt=0, brow=-0.4, lid=0.1, look_y=0)),
               (3.6, dict(head_turn=0.6, look_x=0.8, l_hip=10, r_hip=-12, r_kn=12))]).at(t)
    p.update(x=900)
    jonah(ctx, p, T, key=(-1, -0.5), wall_shadow=(140, 0, 1.0, -0.5, 0.3))
    desk(ctx, 900, 720, 820)
    lamp(ctx, 620, 720)
    if t < 1.2:
        r.sticky(ctx, 1080, 700, 70, rot=8)
    hud(ctx, "0", alpha=min(1, t / 0.6))
    r.vignette(ctx)


def s03(ctx, t, d, T):
    room(ctx, warm=(0.85, 0.3, 0.35))
    mirror(ctx, 260, 150, 520, 640, notes=6, seed=1, top_note=(500, 420) if t > 1.8 else None)
    p = Track([(0, dict(x=1150, facing=-1, head_turn=0.3, brow=0.1)), (1.6, dict(x=1000, r_sh=-95, r_el=-10, lean=8, look_x=0.6)),
               (2.2, dict(r_sh=-98, r_el=-4)), (2.6, dict(r_sh=-92, r_el=-14)), (3.0, dict(r_sh=-98, r_el=-4)),
               (3.6, dict(r_sh=-14, r_el=6, lean=0, brow=0.5, lid=0.3, mouth=-0.3))]).at(t)
    p.update(s=1.05)
    jonah(ctx, p, T, key=(1, -0.4))
    hud(ctx, "0")
    r.vignette(ctx)


def s04(ctx, t, d, T):
    ctx.save()
    cam(ctx, push(t, d, 1.8, 1.0), 820, 480)
    room(ctx, warm=(0.75, 0.3, 0.3))
    mirror(ctx, 330, 90, 900, 720, notes=46, seed=7, fade=0.5, top_note=(620, 380))
    jonah(ctx, dict(x=1450, facing=-1, s=0.9, brow=0.6, lid=0.35, mouth=-0.5, head_tilt=6, look_x=0.7, look_y=0.3, slump=0.4), T,
          key=(1, -0.3))
    ctx.restore()
    hud(ctx, "0")
    if t > d * 0.5:
        r.caption_word(ctx, "and the one before that.", 1060, 1010, size=70, alpha=min(1, (t - d * 0.5) / 0.4))
    r.vignette(ctx)


def s05(ctx, t, d, T):
    rect(ctx, 0, 0, r.W, r.H, "#0E1A24")
    g = cairo.LinearGradient(0, 0, r.W, 0)
    g.add_color_stop_rgba(0, 0.55, 0.42, 0.24, 1)
    g.add_color_stop_rgba(1, 0.1, 0.17, 0.26, 1)
    ctx.set_source(g)
    ctx.rectangle(120, 60, r.W - 240, r.H - 120)
    ctx.fill()
    p = Track([(0, dict(look_y=0.6, lid=0.3)), (2.4, dict(look_y=-0.1, brow=0.7, lid=0.15, mouth=-0.5)),
               (3.2, dict(head_tilt=-4)), (3.5, dict(head_tilt=2)), (4.5, dict(brow=0.9, mouth=-0.7, lid=0.25))]).at(t)
    p.update(x=960, y=2330, s=2.9)
    jonah(ctx, p, T, key=(-1, -0.2), floor_shadow=False, shade=0.7)
    rng = np.random.default_rng(5)
    for i in range(14):
        r.sticky(ctx, rng.uniform(170, 520) if i % 2 == 0 else rng.uniform(1400, 1750), rng.uniform(120, 960),
                 rng.uniform(120, 170), rot=rng.uniform(-15, 15), color=FADED, alpha=0.75)
    r.vignette(ctx, 0.7)


def s06(ctx, t, d, T):
    rect(ctx, 0, 0, r.W, r.H, "#1A2C3B")
    r.radial_light(ctx, 600, 300, 1200, LAMP, 0.25)
    fall = max(0.0, t - d * 0.35)
    big_note(ctx, 960 + 160 * math.sin(fall * 2.4), 470 + 450 * fall * fall, 520, "START\nMONDAY", rot=-6 + 140 * fall,
             color=FADED, curl=0.35 * ease(t / (d * 0.35)), ink="#5A5040", fs=110)
    if t > d * 0.45:
        r.caption_word(ctx, "never built to be kept.", 1100, 230, size=88, alpha=min(1, (t - d * 0.45) / 0.4))
    r.vignette(ctx, 0.6)


def s07(ctx, t, d, T):
    off = ease(min(1, max(0, (t - 1.6) / 0.25)))
    room(ctx, warm=(0.3, 0.35, 0.4 * (1 - off)), cold=0.4 * off)
    mirror(ctx, 1100, 150, 520, 640, notes=20, seed=9, fade=0.45, top_note=(1360, 420), glow=off)
    rect(ctx, 760, 470, 50, 80, CREAM, 0.9 - 0.5 * off)
    p = Track([(0, dict(x=560, brow=0.3)), (1.2, dict(r_sh=-75, r_el=-25, look_x=0.8)), (1.7, dict(r_sh=-78, r_el=-30)),
               (2.4, dict(r_sh=-14, r_el=6, head_turn=0.5, look_x=1.0, brow=-0.3, mouth=0.2))]).at(t)
    jonah(ctx, p, T, key=(1, -0.3) if off > 0.5 else (-1, -0.4), key_color=NOTE if off > 0.5 else WARM_KEY, shade=0.5 + 0.3 * off)
    if t > 2.6:
        r.caption_word(ctx, "tonight.", 1240, 900, size=96, color=NOTE, alpha=min(1, (t - 2.6) / 0.4))
    hud(ctx, "0")
    r.vignette(ctx, 0.6)


def s08(ctx, t, d, T):
    rect(ctx, 0, 0, r.W, r.H, "#0B1218")
    r.radial_light(ctx, 960, 540, 900, RED, 0.12)
    mm = 58 if t < d * 0.6 else 59
    clock(ctx, 960, 560, 5, mm, s=2.4)
    text(ctx, "MONDAY", 820, 300, 60, CREAM, 0.6, font="JetBrains Mono")
    r.vignette(ctx, 0.7)


def s09(ctx, t, d, T):
    ring = 1.0 if t < 1.4 else 0.0
    rect(ctx, 0, 0, r.W, r.H, "#0C1620")
    r.radial_light(ctx, 300, 700, 900, RED if ring else COLD_KEY, 0.28)
    rect(ctx, 0, 760, r.W, 320, "#1F2E3A")                         # mattress edge
    rect(ctx, 520, 470, 900, 300, "#E9DCC6", 0.18)                 # pillow
    clock(ctx, 260, 700, 6, 0, s=0.9, ring=ring, T=T)
    lift = ease(min(1, max(0, (t - 0.6) / 0.35))) - ease(min(1, max(0, (t - 1.1) / 0.3)))
    p = dict(x=980, y=1950, s=2.4, head_tilt=78, brow=0.4, lid=0.75, eye_open=0.45, look_x=-0.8,
             r_sh=-14, l_sh=14)
    if t > 1.4:
        p.update(lid=0.95, eye_open=0.25, brow=0.2)
    jonah(ctx, p, T, key=(-1, 0), key_color=RED if ring else COLD_KEY, floor_shadow=False, shade=0.6)
    # the arm: one reach and slap onto the clock, then rest
    ax, ay = 620 - 260 * lift, 760 - 60 * lift
    ctx.set_source_rgba(*hexc(r.JONAH["hoodie"]))
    ctx.set_line_width(70)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(820, 820)
    ctx.line_to(ax, ay)
    ctx.stroke()
    circle(ctx, ax - 20, ay - 10, 42, r.JONAH["skin"])
    duvet = ease(min(1, max(0, (t - 2.0) / 0.9)))
    rect(ctx, 0, 820 - 300 * duvet, r.W, 600, "#2E4A5E")          # duvet rises over him
    if t > d * 0.45:
        r.caption_word(ctx, "just today.", 1250, 330, size=84, color=RED, alpha=min(1, (t - d * 0.45) / 0.4))
    r.vignette(ctx, 0.7)


def s10(ctx, t, d, T):
    room(ctx, warm=(0.5, 0.2, 0.25))
    door(ctx, 1100, 260)
    gym_bag(ctx, 900, 900, s=1.2, buried=min(1, t / (d * 0.7)))
    text(ctx, ["MON", "TUE", "WED", "THU"][min(3, int(t / d * 4))], 120, 1000, 64, CREAM, 0.6, font="JetBrains Mono")
    hud(ctx, "0")
    r.vignette(ctx, 0.65)


def s11(ctx, t, d, T):
    room(ctx, warm=None)
    p = Track([(0, dict(sit=1, l_sh=40, l_el=70, r_sh=-40, r_el=-70, brow=-0.3, lid=0.1)),
               (1.2, dict(lean=-4, slump=0.0)), (2.0, dict(lean=2)),
               (2.4, dict(head_tilt=-6, look_y=0.6))]).at(t)
    p.update(x=960)
    jonah(ctx, p, T, key=(0.2, -1), key_color="#9EC6E8")
    desk(ctx, 960, 720, 900)
    laptop(ctx, 960, 720)
    text(ctx, "WED", 120, 1000, 64, CREAM, 0.6, font="JetBrains Mono")
    r.vignette(ctx, 0.7)


def s12(ctx, t, d, T):
    room(ctx, warm=None)
    p = Track([(0, dict(sit=1, slump=0.2, lid=0.3)), (1.5, dict(slump=0.9, lean=-12, lid=0.6, r_sh=-140, r_el=-150, head_tilt=10, mouth=-0.2))]).at(t)
    p.update(x=900, s=1.15, y=980)
    jonah(ctx, p, T, key=(0.4, -1), key_color="#9EC6E8")
    desk(ctx, 960, 780, 1000)
    laptop(ctx, 1150, 780)
    text(ctx, "+20 MIN", 1500, 160, 60, NOTE, 0.85, font="JetBrains Mono")
    r.vignette(ctx, 0.7)


def s13(ctx, t, d, T):
    rect(ctx, 0, 0, r.W, r.H, "#1A2731")
    ctx.save()
    cam(ctx, push(t, d, 1.0, 1.08), 960, 540)
    calendar(ctx, 550, 230, circled=min(5, 1 + int(t / d * 5)))
    ctx.restore()
    if t > d * 0.5:
        r.caption_word(ctx, "the fresh start effect", 520, 180, size=76, color=NOTE, alpha=min(1, (t - d * 0.5) / 0.4), rot=-2)
    r.vignette(ctx, 0.6)


def s14(ctx, t, d, T):
    room(ctx, warm=(0.8, 0.3, 0.3))
    mirror(ctx, 300, 120, 640, 720, notes=40, seed=11, fade=0.5)
    fall = max(0, t - 2.4)
    if t > 1.2:
        r.sticky(ctx, 620 + 30 * fall, 400 + 420 * fall * fall, 110, rot=-4 + 90 * fall, text="GYM 6AM", font_size=24)
    p = Track([(0, dict(x=1300, facing=-1, brow=0.2)), (1.0, dict(x=1180, r_sh=-95, r_el=-8, lean=8)),
               (1.6, dict(r_sh=-14, lean=0)), (2.8, dict(brow=0.8, lid=0.35, mouth=-0.6, look_y=0.7, slump=0.5))]).at(t)
    jonah(ctx, p, T, key=(1, -0.4))
    hud(ctx, "0")
    r.vignette(ctx)


def s15(ctx, t, d, T):
    room(ctx, wall="#1D2A33", warm=(0.2, 0.3, 0.35))
    rect(ctx, 0, 720, r.W, 40, "#2C2018")
    rect(ctx, 0, 760, r.W, 320, "#1A140F")
    window(ctx, 1300, 160, 380, 340)
    p = dict(x=900, r_sh=-160, r_el=-150, brow=0.2, lid=0.15, mouth=0.1, head_tilt=-4, look_x=0.5)
    jonah(ctx, p, T, key=(-1, -0.4))
    text(ctx, "FRI", 120, 1000, 64, CREAM, 0.6, font="JetBrains Mono")
    r.vignette(ctx, 0.65)


def s16(ctx, t, d, T):
    rect(ctx, 0, 0, r.W, r.H, "#1D2A33")
    p = Track([(0, dict(mouth=0.9, mouth_open=0.0, brow=0.3, look_x=0.0)), (1.2, dict(mouth=0.9, brow=0.6, look_x=-0.9, look_y=0.5))]).at(t)
    if 0.3 < t < 1.1:
        p["mouth_open"] = 0.4 + 0.3 * math.sin(T * 18)  # he speaks this line
    p.update(x=960, y=2330, s=2.9, r_sh=-160, r_el=-150)
    jonah(ctx, p, T, key=(-1, -0.3), floor_shadow=False, shade=0.6)
    r.caption_word(ctx, "\"going really well.\"", 1150, 250, size=80, color=CREAM, alpha=min(1, t / 0.4))
    r.vignette(ctx, 0.7)


def s17(ctx, t, d, T):
    ctx.save()
    cam(ctx, push(t, d, 1.0, 0.85), 960, 600)
    room(ctx, wall="#1D2A33", warm=(0.2, 0.3, 0.2))
    rect(ctx, -300, 720, r.W + 600, 40, "#2C2018")
    rect(ctx, -300, 760, r.W + 600, 600, "#1A140F")
    p = Track([(0, dict(r_sh=-160, r_el=-150)), (1.2, dict(r_sh=-14, r_el=6, slump=0.6, brow=0.7, lid=0.4, mouth=-0.5, look_y=0.6))]).at(t)
    p.update(x=960, s=0.8)
    jonah(ctx, p, T, key=(-1, -0.4))
    ctx.restore()
    r.vignette(ctx, 0.8)


def s18(ctx, t, d, T):
    rect(ctx, 0, 0, r.W, r.H, "#2B1F18")
    r.radial_light(ctx, 800, 300, 1300, LAMP, 0.35)
    writing(ctx, t, d, "STARTING\nMONDAY")
    text(ctx, "SUN", 120, 1000, 64, CREAM, 0.6, font="JetBrains Mono")
    r.vignette(ctx, 0.7)


def s19(ctx, t, d, T):
    rect(ctx, 0, 0, r.W, r.H, "#1A1410")
    r.radial_light(ctx, 700, 200, 1100, LAMP, 0.3)
    p = Track([(0, dict(look_y=0.9, lid=0.3, brow=0.2)), (2.0, dict(brow=0.9, lid=0.5, mouth=-0.6, look_y=0.9))]).at(t)
    p.update(x=1250, y=2330, s=2.9)
    jonah(ctx, p, T, key=(-1, -0.3), floor_shadow=False, shade=0.75)
    big_note(ctx, 520, 760, 420, "STARTING\nMON", fs=80)
    r.vignette(ctx, 0.75)


def s20(ctx, t, d, T):
    room(ctx, wall="#0F1E28", warm=(0.15, 0.2, 0.18))
    p = dict(x=980, y=1000, sit=1, lean=-10, slump=0.9, brow=0.8, lid=0.55, mouth=-0.5, look_y=0.8, r_sh=-40, r_el=-90,
             l_sh=40, l_el=90, facing=-1)
    jonah(ctx, p, T, key=(-1, -0.6), wall_shadow=(220, 0, 1.4, 0.5, 0.35))
    r.sticky(ctx, 1040, 760, 70, rot=20)
    if t > d * 0.45:
        r.caption_word(ctx, "don't trust yourself.", 300, 300, size=88, color=RED, alpha=min(1, (t - d * 0.45) / 0.4))
    r.vignette(ctx, 0.85)


def s21(ctx, t, d, T):
    rect(ctx, 0, 0, r.W, r.H, "#0E1A24")
    ctx.save()
    cam(ctx, push(t, d, 1.15, 1.3), 960, 540)
    mirror(ctx, 200, 60, 1520, 960, notes=70, seed=13, fade=0.6, flutter=1.0, T=T)
    ctx.restore()
    r.caption_word(ctx, "bigger.", 760, 560, size=120 + 80 * ease(t / d), color=RED, alpha=0.9)
    r.vignette(ctx, 0.7)


def s22(ctx, t, d, T):
    room(ctx, warm=(0.8, 0.3, 0.3))
    n_left = int(40 * (1 - ease(min(1, t / (d * 0.9)))))
    mirror(ctx, 300, 120, 640, 720, notes=n_left, seed=11, fade=0.5)
    p = Track([(0, dict(x=1200, facing=-1, brow=-0.5, lid=0.1)), (0.8, dict(r_sh=-98, r_el=-10, lean=6)),
               (2.4, dict(r_sh=-92, r_el=-18)), (3.4, dict(r_sh=-60, r_el=-50, lean=2)), (d, dict(r_sh=-60, r_el=-50))]).at(t)
    jonah(ctx, p, T, key=(1, -0.4))
    r.vignette(ctx)


def s23(ctx, t, d, T):
    rect(ctx, 0, 0, r.W, r.H, "#0C171F")
    r.radial_light(ctx, 960, 540, 900, LAMP, 0.25)
    rng = np.random.default_rng(17)
    for i in range(31):
        r.sticky(ctx, rng.uniform(150, 1770), rng.uniform(120, 960), 100, rot=rng.uniform(0, 360), color=FADED, alpha=0.85)
    ctx.save()  # top-down: the character seen from above = head and shoulders only
    circle(ctx, 960, 560, 120, r.JONAH["hoodie"])
    circle(ctx, 960, 520, 78, r.JONAH["hair"])
    ctx.restore()
    count = min(31, int(31 * ease(t / (d * 0.8))))
    text(ctx, f"{count}", 1500, 200, 140, NOTE, font="JetBrains Mono")
    text(ctx, "MONDAYS", 1500, 260, 40, CREAM, 0.7, font="JetBrains Mono")
    r.vignette(ctx, 0.7)


def s24(ctx, t, d, T):
    rect(ctx, 0, 0, r.W, r.H, "#0E1A24")
    g = cairo.LinearGradient(0, 0, r.W, 0)
    g.add_color_stop_rgba(0, 0.45, 0.5, 0.55, 1)
    g.add_color_stop_rgba(1, 0.2, 0.28, 0.36, 1)
    ctx.set_source(g)
    ctx.rectangle(120, 60, r.W - 240, r.H - 120)
    ctx.fill()
    p = Track([(0, dict(brow=0.3, lid=0.2)), (2.0, dict(brow=-0.1, lid=0.05, mouth=0.0, look_x=0, look_y=0))]).at(t)
    p.update(x=960, y=2330, s=2.9)
    jonah(ctx, p, T, key=(-0.6, -0.6), key_color=CREAM, floor_shadow=False, shade=0.45)
    if t > d * 0.5:
        r.caption_word(ctx, "the size of the promise.", 1120, 200, size=76, color=NOTE, alpha=min(1, (t - d * 0.5) / 0.4))
    r.vignette(ctx, 0.6)


def s25(ctx, t, d, T):
    room(ctx, warm=(0.5, 0.3, 0.4))
    p = Track([(0, dict(x=960, r_sh=-110, r_el=-40, l_sh=110, l_el=40, brow=-0.5)), (1.0, dict(r_sh=-80, r_el=-80, l_sh=80, l_el=80)),
               (1.8, dict(r_sh=-14, r_el=6, l_sh=14, l_el=-6, brow=0.0))]).at(t)
    jonah(ctx, p, T, key=(-1, -0.4))
    sz = 120 * (1 - 0.7 * ease(min(1, t / 1.6)))
    r.sticky(ctx, 960, 470, max(20, sz), rot=20 * t, color=FADED, text="GYM 6AM\nEVERY DAY" if sz > 60 else None, font_size=20)
    r.caption_word(ctx, "1. shrink it.", 1200, 250, size=90, color=NOTE, alpha=min(1, t / 0.4))
    r.vignette(ctx)


def s26(ctx, t, d, T):
    rect(ctx, 0, 0, r.W, r.H, "#14222D")
    rect(ctx, 0, 820, r.W, 260, "#0C151C")
    r.radial_light(ctx, 400, 200, 1000, COLD_KEY, 0.25)
    # low-angle insert: giant sneaker + hands tying the lace
    ctx.save()
    ctx.translate(960, 820)
    ctx.set_source_rgba(*hexc("#D9CCB6"))
    ctx.move_to(-420, 0)
    ctx.curve_to(-420, -220, 160, -260, 380, -90)
    ctx.line_to(420, 0)
    ctx.close_path()
    ctx.fill()
    tie = ease(min(1, t / (d * 0.7)))
    ctx.set_source_rgba(*hexc(RED))
    ctx.set_line_width(14)
    for k in range(3):
        ctx.move_to(-120 + k * 90, -150)
        ctx.line_to(-60 + k * 90, -190 + 20 * math.sin(T * 6 + k) * (1 - tie))
        ctx.stroke()
    for side in (-1, 1):
        circle(ctx, side * 140 + 40 * math.sin(T * 5) * (1 - tie), -250, 70, r.JONAH["skin"])
    ctx.restore()
    r.caption_word(ctx, "2 minutes.", 1250, 230, size=96, color=NOTE, alpha=min(1, t / 0.4))
    r.vignette(ctx, 0.6)


def s27(ctx, t, d, T):
    street(ctx, dawn=0.7 + 0.3 * ease(t / d))
    p = Track([(0, dict(x=500, l_hip=-20, r_hip=20, l_kn=20, r_kn=-10, l_sh=-20, r_sh=20)),
               (d, dict(x=1100, l_hip=20, r_hip=-20, l_kn=-10, r_kn=20, l_sh=20, r_sh=-20))]).at(t)
    step = math.sin(T * 6)
    p.update(l_hip=22 * step, r_hip=-22 * step, l_kn=12 + 10 * step, r_kn=12 - 10 * step, l_sh=-12 * step, r_sh=12 * step, l_el=-12, r_el=12,
             y=860 - 6 * abs(step), s=0.7, head_turn=0.4, mouth=0.2, brow=-0.1)
    jonah(ctx, p, T, key=(1, -0.4), key_color="#F2B38A")
    r.vignette(ctx, 0.5)


def s28(ctx, t, d, T):
    room(ctx, warm=(0.5, 0.25, 0.4))
    p = Track([(0, dict(sit=1, r_sh=-60, r_el=-60)), (1.2, dict(r_sh=-40, r_el=-80)), (2.2, dict(l_sh=60, l_el=60, look_y=0.5))]).at(t)
    p.update(x=960)
    jonah(ctx, p, T, key=(-1, -0.4))
    desk(ctx, 960, 720, 900)
    laptop(ctx, 1080, 720, glow=ease(min(1, max(0, t - 1.6))))
    mug_y = 600 + 120 * ease(min(1, t / 1.2))
    rect(ctx, 760, mug_y, 70, 90, CREAM)
    r.caption_word(ctx, "2. give it a trigger.", 1080, 220, size=84, color=NOTE, alpha=min(1, t / 0.4))
    r.vignette(ctx)


def s29(ctx, t, d, T):
    rect(ctx, 0, 0, r.W, r.H, "#2B1F18")
    r.radial_light(ctx, 800, 300, 1300, LAMP, 0.35)
    big_note(ctx, 960, 540, 640, "WHEN: coffee down\nTHEN: lesson 1", fs=72)
    a = ease(min(1, t / 1.5))
    ctx.set_source_rgba(*hexc(RED))
    ctx.set_line_width(12)
    ctx.move_to(760, 680)
    ctx.curve_to(860, 760, 1060, 760, 760 + 420 * a, 690)
    ctx.stroke()
    if t > d * 0.5:
        r.caption_word(ctx, "if-then plan", 1250, 200, size=84, color=NOTE, alpha=min(1, (t - d * 0.5) / 0.4))
    r.vignette(ctx, 0.6)


def s30(ctx, t, d, T):
    room(ctx, warm=(0.5, 0.25, 0.45))
    nod = math.sin(T * 2.2) * 2
    p = dict(sit=1, x=960, head_tilt=nod, l_sh=50, l_el=60, r_sh=-50, r_el=-60, brow=-0.2, lid=0.1, look_y=0.4, mouth=0.1)
    jonah(ctx, p, T, key=(-1, -0.4))
    desk(ctx, 960, 720, 900)
    laptop(ctx, 1080, 720)
    rect(ctx, 760, 630, 70, 90, CREAM)
    r.vignette(ctx)


def s31(ctx, t, d, T):
    rect(ctx, 0, 0, r.W, r.H, "#14222D")
    r.radial_light(ctx, 960, 400, 1000, LAMP, 0.35)
    big_note(ctx, 960, 540, 600, "SHOES ON.\n2 MIN.", fs=110)
    a = ease(min(1, max(0, t - 0.8) / 0.8))
    ctx.set_source_rgba(*hexc("#2E7D4F"))
    ctx.set_line_width(26)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(780, 690)
    ctx.line_to(780 + 50 * min(1, a * 2), 690 + 50 * min(1, a * 2))
    if a > 0.5:
        ctx.line_to(830 + 120 * (a - 0.5) * 2, 740 - 140 * (a - 0.5) * 2)
    ctx.stroke()
    r.caption_word(ctx, "3. count what you keep.", 1050, 200, size=80, color=NOTE, alpha=min(1, t / 0.4))
    hud(ctx, "1" if a >= 1 else "0", pulse=1 if a >= 1 else 0)
    r.vignette(ctx, 0.6)


def s32(ctx, t, d, T):
    rect(ctx, 0, 0, r.W, r.H, "#14222D")
    n = min(20, int(20 * ease(t / (d * 0.9))))
    for i in range(n):
        col, row = i % 7, i // 7
        if i == 9:
            text(ctx, "·", 420 + col * 160, 380 + row * 180, 120, CREAM, 0.4)
            continue
        tick(ctx, 400 + col * 160, 400 + row * 180, 110)
    r.caption_word(ctx, "never miss twice.", 1150, 950, size=90, color=NOTE, alpha=min(1, max(0, t - d * 0.5) / 0.4))
    hud(ctx, str(max(1, n - (1 if n > 9 else 0))))
    r.vignette(ctx, 0.6)


def s33(ctx, t, d, T):
    street(ctx, dawn=0.8)
    step = math.sin(T * 9)
    p = dict(x=960, y=860 - 10 * abs(step), s=0.75, l_hip=30 * step, r_hip=-30 * step, l_kn=25 + 20 * step, r_kn=25 - 20 * step,
             l_sh=-28 * step, l_el=-70, r_sh=28 * step, r_el=70, lean=10, mouth_open=0.3, brow=0.5, lid=0.3)
    jonah(ctx, p, T, key=(1, -0.4), key_color="#F2B38A")
    text(ctx, "WEEK 1", 120, 1000, 64, CREAM, 0.6, font="JetBrains Mono")
    hud(ctx, "6")
    r.vignette(ctx, 0.5)


def s34(ctx, t, d, T):
    ctx.save()
    cam(ctx, 1.0, 960 - 300 * ease(t / d), 540)
    street(ctx, dawn=1.0)
    ctx.restore()
    rect(ctx, 1500, 700, 8, 160, CREAM, 0.6)
    text(ctx, "TURN BACK", 1420, 680, 34, CREAM, 0.6, font="JetBrains Mono")
    step = math.sin(T * 9)
    p = dict(x=400 + 1200 * ease(t / d), y=860 - 10 * abs(step), s=0.7, l_hip=30 * step, r_hip=-30 * step, l_kn=25 + 20 * step,
             r_kn=25 - 20 * step, l_sh=-28 * step, l_el=-70, r_sh=28 * step, r_el=70, lean=8, brow=-0.2, mouth=0.3)
    jonah(ctx, p, T, key=(1, -0.4), key_color="#F2B38A")
    text(ctx, "WEEK 3", 120, 1000, 64, CREAM, 0.6, font="JetBrains Mono")
    hud(ctx, "19")
    r.vignette(ctx, 0.5)


def s35(ctx, t, d, T):
    room(ctx, warm=(0.3, 0.3, 0.3), cold=0.2)
    door(ctx, 1100, 260)
    breath = math.sin(T * 5)
    p = dict(x=1000, lean=-6 + 2 * breath, head_tilt=-8, mouth_open=0.25 + 0.1 * breath, lid=0.35, brow=0.1, l_sh=40, l_el=20,
             r_sh=-30, r_el=-30, facing=-1)
    jonah(ctx, p, T, key=(-1, -0.3))
    r.vignette(ctx)


def s36(ctx, t, d, T):
    rect(ctx, 0, 0, r.W, r.H, "#1A2731")
    r.radial_light(ctx, 500, 200, 1200, "#F2B38A", 0.35)
    p = dict(x=960, y=2330, s=2.9, brow=-0.15, lid=0.05, mouth=0.25, look_x=0.0, look_y=0.0)
    jonah(ctx, p, T, key=(-1, -0.5), key_color="#F2B38A", floor_shadow=False, shade=0.45, rim=0.8)
    if t > d * 0.55:
        r.caption_word(ctx, "to himself.", 1250, 250, size=90, color=NOTE, alpha=min(1, (t - d * 0.55) / 0.4))
    r.vignette(ctx, 0.6)


def s37(ctx, t, d, T):
    room(ctx, warm=(0.5, 0.2, 0.2), cold=0.15)
    door(ctx, 1100, 260)
    rect(ctx, 960, 380, 14, 40, "#7A6A50")
    text(ctx, "empty.", 820, 700, 60, CREAM, 0.0)
    hud(ctx, "23")
    r.vignette(ctx, 0.65)


def s38(ctx, t, d, T):
    rect(ctx, 0, 0, r.W, r.H, "#0E1A24")
    g = cairo.LinearGradient(0, 0, r.W, 0)
    g.add_color_stop_rgba(0, 0.6, 0.48, 0.3, 1)
    g.add_color_stop_rgba(1, 0.25, 0.33, 0.42, 1)
    ctx.set_source(g)
    ctx.rectangle(120, 60, r.W - 240, r.H - 120)
    ctx.fill()
    p = Track([(0, dict(look_y=0.5, lid=0.2)), (1.6, dict(look_y=0, brow=-0.1, lid=0.0, mouth=0.35))]).at(t)
    p.update(x=1180, y=2330, s=2.9)
    jonah(ctx, p, T, key=(-1, -0.4), key_color="#F2B38A", floor_shadow=False, shade=0.4)
    r.sticky(ctx, 420, 420, 220, rot=-5, text="SHOES ON", font_size=40)
    for i in range(11):
        tick(ctx, 340 + (i % 6) * 28, 470 + (i // 6) * 34, 26, "#2E7D4F")
    r.vignette(ctx, 0.6)


def s39(ctx, t, d, T):
    room(ctx, warm=(0.8, 0.3, 0.35))
    mirror(ctx, 300, 120, 640, 720, clear=True, top_note=(620, 420, 120, "SHOES ON"), ticks=11)
    p = Track([(0, dict(x=1200, facing=-1, r_sh=-95, r_el=-8, lean=6)), (1.2, dict(r_sh=-14, lean=0)),
               (2.2, dict(facing=1, x=1250, head_turn=0, look_x=0, mouth=0.3, brow=-0.2))]).at(t)
    p["facing"] = -1 if t < 2.0 else 1
    jonah(ctx, p, T, key=(1, -0.4))
    hud(ctx, "23")
    r.vignette(ctx)


def s40(ctx, t, d, T):
    rect(ctx, 0, 0, r.W, r.H, "#2B1F18")
    r.radial_light(ctx, 800, 300, 1300, LAMP, 0.4)
    big_note(ctx, 960, 560, 560, "", fs=90)
    ctx.set_source_rgba(*hexc("#1D2A33"))
    ctx.set_line_width(14)
    ctx.rectangle(820, 470, 160, 160)
    ctx.stroke()
    a = ease(min(1, max(0, t - 1.0) / 0.8))
    if a > 0:
        ctx.set_source_rgba(*hexc("#2E7D4F"))
        ctx.set_line_width(26)
        ctx.move_to(845, 550)
        ctx.line_to(845 + 35 * min(1, a * 2), 550 + 40 * min(1, a * 2))
        if a > 0.5:
            ctx.line_to(880 + 90 * (a - 0.5) * 2, 590 - 120 * (a - 0.5) * 2)
        ctx.stroke()
    text(ctx, "tonight", 1010, 590, 90, "#1D2A33")
    r.vignette(ctx, 0.6)


def s41(ctx, t, d, T):
    room(ctx, warm=(0.36, 0.45, 0.45))
    window(ctx, 1350, 180, 300, 360)
    p = dict(sit=1, x=760, r_sh=-40, r_el=-80, l_sh=30, l_el=70, brow=-0.1, lid=0.1, look_y=0.6, mouth=0.15)
    jonah(ctx, p, T, key=(-1, -0.5))
    desk(ctx, 760, 720, 700)
    lamp(ctx, 520, 720)
    text(ctx, "one story.", 1180, 760, 76, CREAM, min(1, t / 0.5))
    text(ctx, "one promise small enough to keep.", 1180, 840, 50, NOTE, min(1, max(0, t - 1.5) / 0.5))
    hud(ctx, "23")
    r.vignette(ctx, 0.55)


def s42(ctx, t, d, T):
    s41(ctx, t + 4, d, T)
    ctx.set_source_rgba(0, 0, 0, max(0, (t - (d - 1.2)) / 1.2))
    ctx.paint()


SHOTS = {i + 1: f for i, f in enumerate([s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16, s17,
                                         s18, s19, s20, s21, s22, s23, s24, s25, s26, s27, s28, s29, s30, s31, s32, s33,
                                         s34, s35, s36, s37, s38, s39, s40, s41, s42])}


def render_chunk(args):
    work, plan, lo, hi = args
    for n in range(lo, hi):
        t = n / FPS
        cur = plan[-1]
        for item in plan:
            if item[1] <= t < item[1] + item[2]:
                cur = item
                break
        shot, st, dur = cur
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, r.W, r.H)
        ctx = cairo.Context(surf)
        SHOTS[shot](ctx, t - st, dur, t)
        if t < 0.5:
            ctx.set_source_rgba(0, 0, 0, 1 - t / 0.5)
            ctx.paint()
        surf.write_to_png(os.path.join(work, f"f{n:05d}.png"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    rows = list(csv.DictReader(open(os.path.join(ROOT, "pilots", "S1-selfimprovement", "shotlist.csv"))))
    only = {int(x) for x in a.only.split(",") if x}
    work = a.out + "_work"
    os.makedirs(work, exist_ok=True)
    from kokoro_onnx import Kokoro
    import soundfile as sf
    kd = os.environ.get("KOKORO_DIR", "/tmp/claude-0/kokoro")
    k = Kokoro(os.path.join(kd, "model.onnx"), os.path.join(kd, "voices.npz"))
    audio, plan, tcur = [np.zeros(int(24000 * 0.4), np.float32)], [], 0.4
    for row in rows:
        sid = int(row["shot"])
        if only and sid not in only:
            continue
        line = row["line"].replace("'", "").strip()
        s, sr = k.create(line, voice="am_michael", speed=1.0, lang="en-us")
        dur = max(len(s) / sr + 0.6, 2.6)
        plan.append((sid, tcur - (0.4 if not plan else 0), dur + (0.4 if not plan else 0)))
        pad = dur - len(s) / sr
        audio += [s, np.zeros(int(sr * pad), np.float32)]
        tcur += dur
    audio.append(np.zeros(int(24000 * 1.2), np.float32))
    voice = np.concatenate(audio)
    sf.write(os.path.join(work, "voice.wav"), voice, 24000)
    total = len(voice) / 24000
    plan[-1] = (plan[-1][0], plan[-1][1], total - plan[-1][1])
    n = int(total * FPS)
    chunks = [(work, plan, i, min(n, i + 96)) for i in range(0, n, 96)]
    with Pool(os.cpu_count() or 4) as p:
        p.map(render_chunk, chunks)
    score = os.path.join(work, "score.wav")
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "score.py"), score, f"{total:.2f}", "--seed", "8"],
                   check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(work, "f%05d.png"),
                    "-i", os.path.join(work, "voice.wav"), "-i", score,
                    "-filter_complex", "[1:a]aresample=48000,apad,asplit=2[v][sc];[2:a]aresample=48000,volume=0.5[m];"
                    "[m][sc]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=600[md];"
                    f"[v][md]amix=inputs=2:duration=first:normalize=0,afade=t=out:st={total - 1.2:.2f}:d=1.2[a]",
                    "-map", "0:v", "-map", "[a]", "-t", f"{total:.2f}", "-c:v", "libx264", "-preset", "slow", "-crf", "21",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", a.out], check=True)
    with open(a.out + ".plan.txt", "w") as f:
        for sid, st, dur in plan:
            f.write(f"{sid:02d} {st:7.2f} {dur:5.2f}\n")
    subprocess.run(["rm", "-rf", work])
    print(a.out, f"{total:.1f}s")


if __name__ == "__main__":
    main()
