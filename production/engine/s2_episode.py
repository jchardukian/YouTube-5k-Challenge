#!/usr/bin/env python3
"""S2 short film: "The First Thing You Touch Every Morning" (~3:50). $0 pipeline.

  KOKORO_DIR=/tmp/claude-0/kokoro python3 production/engine/s2_episode.py OUT.mp4 [--only 1,2,3]
  python3 production/engine/s2_episode.py --sheet OUT.jpg            # contact sheet: every shot at 70%
  python3 production/engine/s2_episode.py --audit OUT.jpg [--shots 2,5]  # 6-frame motion audit per character shot

Lines = the `line` column of production/pilots/S2-phone-first-touch/shotlist.csv, voiced per the `speaker` column:
narrator am_michael, Jonah am_adam, Mari af_heart, Ruth bf_emma (all local Kokoro). Mouths move only on a character's
own on-screen line, driven by that line's audio envelope. The voicemail (14) is Mari's voice through a phone band-pass,
no lip-sync.

Motion rules (owner QA, see pilots/S1-selfimprovement/qa-v2.md): resting pose by default; arms move only inside one
keyframed gesture window tied to the beat (0.6-1.5 s, plain ease, no overshoot); no idle arm loops; feet planted
when standing; props sit in the hands that hold them (the rig returns hand positions in device pixels).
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
from rig2d import Track, ease, hexc, lerp  # noqa: E402
from s1_episode import cam, push, rect, circle, text, window  # noqa: E402

FPS = 24
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PILOT = os.path.join(ROOT, "pilots", "S2-phone-first-touch")
W, H = r.W, r.H
LAMP, CREAM, RED, NOTE = "#F2B35E", "#F3E9D8", "#E5484D", "#F5D04A"
WARM_KEY, COLD_KEY, SUN, SODIUM = "#F2B35E", "#7FB2E5", "#FFD58A", "#F09A3E"
CORD_C, CORD_CORE = "#3FA9FF", "#D8F0FF"
SKIN = r.JONAH["skin"]
OLIVE = "#5E6B3A"

MARI = dict(r.JONAH, hoodie=OLIVE, hoodie_shade="#48522C", inner="#EADFC6", hair="#17100C", pants="#2B3340",
            shoe="#2A2018", pencil="#E0A93A", hair_style="bun")
RUTH = dict(r.JONAH, skin="#C08A6A", skin_shade="#9A6A50", lid="#9A6A50", hair="#C9CCCF", brow="#8C8F93",
            hoodie="#4A525A", hoodie_shade="#383E45", inner="#E8E4DC", pants="#2E343A", shoe="#15181B",
            glasses="#2A2E33", hair_style="bob")

MOUTH = {}   # shot -> per-frame mouth_open envelope (only shots where an on-screen character speaks)


def win(t, a, b):
    """0 before a, eased 0..1 between a and b, 1 after b."""
    return ease((t - a) / max(b - a, 1e-6))


CUR = [0]  # shot number being drawn (set by frame())


def talk(sid, t):
    env = MOUTH.get(CUR[0])
    if env is None:
        return 0.0
    i = int(t * FPS)
    return float(env[i]) if 0 <= i < len(env) else 0.0


def jonah(ctx, pose, T, **kw):
    kw.setdefault("key_color", WARM_KEY)
    return r.draw_lit(ctx, pose, t=T, pal=r.JONAH, **kw)


def mari(ctx, pose, T, **kw):
    kw.setdefault("key_color", WARM_KEY)
    return r.draw_lit(ctx, pose, t=T, pal=MARI, **kw)


def ruth(ctx, pose, T, **kw):
    kw.setdefault("key_color", COLD_KEY)
    return r.draw_lit(ctx, pose, t=T, pal=RUTH, **kw)


def grouped(ctx, fn):
    """draw fn() into a group; return (pattern, result) so it can be re-painted (e.g. hands over a prop)."""
    ctx.push_group()
    res = fn()
    pat = ctx.pop_group()
    return pat, res


def repaint_around(ctx, pat, pts, rad):
    """re-paint the pattern inside circles (device px) around pts: hands that rest ON a foreground prop."""
    ctx.save()
    ctx.identity_matrix()
    for (x, y) in pts:
        ctx.new_sub_path()
        ctx.arc(x, y, rad, 0, 2 * math.pi)
    ctx.clip()
    ctx.set_source(pat)
    ctx.paint()
    ctx.restore()


def device(ctx):
    ctx.save()
    ctx.identity_matrix()


ARM_KEYS = ("l_sh", "l_el", "r_sh", "r_el")


class _Walk(dict):
    """walk part that never overrides arms a shot has posed (props stay in hands); adds lean and knee lift."""


def walk(T, amp=1.0, freq=7.0):
    part, dy = r.walk_cycle(T, amp, freq)
    st = math.sin(T * freq) * amp
    return _Walk(part), st


def apply_walk(p, wk):
    for k_, v in wk.items():
        if k_ in ARM_KEYS and k_ in p:
            continue
        if k_ == "lean":
            p["lean"] = p.get("lean", 0.0) + v
            continue
        p[k_] = v
    return p


def rrect(ctx, x, y, w, h, rad):
    rad = min(rad, w / 2, h / 2)
    ctx.new_sub_path()
    ctx.arc(x + w - rad, y + rad, rad, -math.pi / 2, 0)
    ctx.arc(x + w - rad, y + h - rad, rad, 0, math.pi / 2)
    ctx.arc(x + rad, y + h - rad, rad, math.pi / 2, math.pi)
    ctx.arc(x + rad, y + rad, rad, math.pi, 1.5 * math.pi)
    ctx.close_path()


def ctext(ctx, s, x, y, size, c=CREAM, a=1.0, font="JetBrains Mono", bold=True):
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    ext = ctx.text_extents(s)
    ctx.set_source_rgba(*hexc(c, a))
    ctx.move_to(x - ext.width / 2 - ext.x_bearing, y)
    ctx.show_text(s)


def stamp(ctx, s, a=1.0):
    """timestamp label, bottom-left, same place in every shot"""
    if not s:
        return
    ctx.select_font_face("JetBrains Mono", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(54)
    ext = ctx.text_extents(s)
    ctx.set_source_rgba(0, 0, 0, 0.45 * a)
    rrect(ctx, 96, 958, ext.width + 48, 80, 10)
    ctx.fill()
    ctx.set_source_rgba(*hexc(CREAM, 0.9 * a))
    ctx.move_to(120, 1016)
    ctx.show_text(s)


def grade(ctx, color, a):
    ctx.set_source_rgba(*hexc(color, a))
    ctx.paint()


# ---------------------------------------------------------------- the cord (recurring metaphor)
def cord(ctx, a, b, sag=120, width=6, glow=1.0, bow=0.0):
    """one self-lit bezier stroke from a (wrist) to b (phone), device px. sag = slack, width = thickness."""
    device(ctx)
    (x0, y0), (x1, y1) = a, b
    dx = x1 - x0
    c1 = (x0 + dx * 0.25 - bow, y0 + sag)
    c2 = (x1 - dx * 0.25 - bow, y1 + sag)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    c = hexc(CORD_C)
    for wmul, al in ((7.0, 0.06), (4.0, 0.12), (2.2, 0.25)):
        ctx.move_to(x0, y0)
        ctx.curve_to(*c1, *c2, x1, y1)
        ctx.set_source_rgba(c[0], c[1], c[2], al * glow)
        ctx.set_line_width(width * wmul)
        ctx.stroke()
    ctx.move_to(x0, y0)
    ctx.curve_to(*c1, *c2, x1, y1)
    ctx.set_source_rgba(*hexc(CORD_C, min(1, 0.9 * glow + 0.1)))
    ctx.set_line_width(width)
    ctx.stroke()
    ctx.move_to(x0, y0)
    ctx.curve_to(*c1, *c2, x1, y1)
    ctx.set_source_rgba(*hexc(CORD_CORE, min(1, glow)))
    ctx.set_line_width(max(1.0, width * 0.35))
    ctx.stroke()
    ctx.restore()


def coil(ctx, a, b, turns=7, amp=26, width=9, glow=1.0, T=0.0):
    device(ctx)
    (x0, y0), (x1, y1) = a, b
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux
    pts = []
    for i in range(241):
        u = i / 240
        off = math.sin(u * turns * 2 * math.pi + T * 0.8) * amp * math.sin(math.pi * u) ** 0.4
        pts.append((x0 + ux * L * u + nx * off, y0 + uy * L * u + ny * off))
    c = hexc(CORD_C)
    for wmul, al, col in ((5.0, 0.10, c), (2.4, 0.3, c), (1.0, 1.0, c), (0.4, 1.0, hexc(CORD_CORE))):
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        ctx.set_source_rgba(col[0], col[1], col[2], al * glow)
        ctx.set_line_width(width * wmul)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()
    ctx.restore()


# ---------------------------------------------------------------- props
def hand(ctx, x, y, ang, size, skin=SKIN, sleeve=r.JONAH["hoodie"], forearm=1.3, sleeve_len=900, grip=0.3,
         flip=False, thumb=0.0, light=None):
    """a big insert hand: wrist at (x, y), fingers pointing along ang (radians). flip mirrors (other hand)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    if flip:
        ctx.scale(1, -1)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if sleeve:
        ctx.set_source_rgba(*hexc(sleeve))
        ctx.set_line_width(size * 0.95)
        ctx.move_to(-sleeve_len, 0)
        ctx.line_to(-size * forearm, 0)
        ctx.stroke()
    ctx.set_source_rgba(*hexc(skin))
    ctx.set_line_width(size * 0.62)
    ctx.move_to(-size * forearm - 10, 0)
    ctx.line_to(0, 0)
    ctx.stroke()
    ctx.save()
    ctx.translate(size * 0.48, 0)
    ctx.scale(size * 0.56, size * 0.44)
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()
    ctx.fill()
    L = size * (0.6 - 0.3 * grip)
    ctx.set_line_width(size * 0.18)
    for i in range(4):
        fy = (-0.27 + 0.18 * i) * size
        ctx.move_to(size * 0.85, fy)
        ctx.line_to(size * 0.85 + L * (1 - 0.1 * abs(i - 1.5)), fy + L * grip * 0.6)
        ctx.stroke()
    ta = -0.75 + thumb
    ctx.set_line_width(size * 0.21)
    ctx.move_to(size * 0.3, -size * 0.3)
    ctx.line_to(size * 0.3 + size * 0.48 * math.cos(ta), -size * 0.3 + size * 0.48 * math.sin(ta))
    ctx.stroke()
    ctx.set_source_rgba(*hexc(r.JONAH["skin_shade"], 0.7))  # knuckle creases
    ctx.set_line_width(2.5)
    for i in range(3):
        fy = (-0.18 + 0.18 * i) * size
        ctx.move_to(size * 0.82, fy)
        ctx.line_to(size * 0.95, fy)
        ctx.stroke()
    ctx.restore()
    if light:  # (color, alpha): self-coloured wash on the hand from a screen/lamp
        r.radial_light(ctx, x + math.cos(ang) * size * 0.6, y + math.sin(ang) * size * 0.6, size * 1.6, light[0], light[1])


def phone(ctx, x, y, w, h, rot=0.0, screen=None, lit=1.0, back=False, glow=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    if glow:
        r.radial_light(ctx, 0, 0, max(w, h) * 1.6, "#8CC8FF", 0.28 * glow)
    ctx.set_source_rgba(*hexc("#0D1014"))
    rrect(ctx, -w / 2, -h / 2, w, h, w * 0.13)
    ctx.fill()
    ctx.set_source_rgba(*hexc("#3A4450"))
    ctx.set_line_width(max(1.5, w * 0.012))
    rrect(ctx, -w / 2, -h / 2, w, h, w * 0.13)
    ctx.stroke()
    if back:
        ctx.set_source_rgba(*hexc("#20262C"))
        rrect(ctx, -w / 2 + w * 0.08, -h / 2 + w * 0.08, w * 0.3, w * 0.3, w * 0.07)
        ctx.fill()
        ctx.restore()
        return
    m = w * 0.05
    sw, sh = w - 2 * m, h - 2 * m
    ctx.translate(-w / 2 + m, -h / 2 + m)
    rrect(ctx, 0, 0, sw, sh, w * 0.1)
    ctx.clip()
    ctx.set_source_rgba(*hexc("#04070A"))
    ctx.paint()
    if screen and lit > 0:
        ctx.push_group()
        screen(ctx, sw, sh)
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(lit)
    ctx.restore()


def scr_feed(off=0.0, dim=1.0):
    def f(ctx, w, h):
        rect(ctx, 0, 0, w, h, "#0F161D")
        cols = ["#E07A5F", "#3D85C6", "#81B29A", "#F2CC8F", "#9B5DE5", "#2EC4B6"]
        ch = h * 0.34
        o = off % ch
        k = int(off // ch)
        for i in range(-1, 5):
            y0 = i * ch - o + h * 0.04
            col = cols[(i + k) % len(cols)]
            rrect(ctx, w * 0.05, y0, w * 0.9, ch * 0.66, w * 0.04)
            ctx.set_source_rgba(*hexc(col, 0.85 * dim))
            ctx.fill()
            circle(ctx, w * 0.5, y0 + ch * 0.33, w * 0.07, "#FFFFFF", 0.5 * dim)
            rect(ctx, w * 0.06, y0 + ch * 0.72, w * 0.6, h * 0.012, "#C8D2DC", 0.6 * dim)
            rect(ctx, w * 0.06, y0 + ch * 0.8, w * 0.4, h * 0.012, "#C8D2DC", 0.4 * dim)
    return f


def scr_lock(tstr, date="", notif=0.0, tap=0.0, sky=("#1B2C44", "#3B4F6E")):
    def f(ctx, w, h):
        g = cairo.LinearGradient(0, 0, 0, h)
        g.add_color_stop_rgb(0, *hexc(sky[0])[:3])
        g.add_color_stop_rgb(1, *hexc(sky[1])[:3])
        ctx.set_source(g)
        ctx.paint()
        ctext(ctx, tstr, w / 2, h * 0.3, w * 0.27, "#F4F1EA")
        if date:
            ctext(ctx, date, w / 2, h * 0.37, w * 0.065, "#DDE3EA", 0.85)
        if notif:
            rrect(ctx, w * 0.07, h * 0.5, w * 0.86, h * 0.1, w * 0.05)
            ctx.set_source_rgba(1, 1, 1, 0.2 * notif)
            ctx.fill()
            circle(ctx, w * 0.17, h * 0.55, w * 0.04, "#F28C38", notif)
            rect(ctx, w * 0.26, h * 0.535, w * 0.5, h * 0.012, "#FFFFFF", 0.7 * notif)
            rect(ctx, w * 0.26, h * 0.56, w * 0.35, h * 0.012, "#FFFFFF", 0.5 * notif)
        if tap:
            circle(ctx, w * 0.5, h * 0.55, w * 0.12 + w * 0.3 * tap, "#FFFFFF", 0.35 * (1 - tap))
    return f


def scr_weather(a=1.0):
    def f(ctx, w, h):
        g = cairo.LinearGradient(0, 0, 0, h)
        g.add_color_stop_rgb(0, 0.42, 0.52, 0.62)
        g.add_color_stop_rgb(1, 0.65, 0.7, 0.74)
        ctx.set_source(g)
        ctx.paint()
        for dx, rr in ((-0.12, 0.13), (0.05, 0.17), (0.2, 0.12)):
            circle(ctx, w * (0.5 + dx), h * 0.25, w * rr, "#EEF2F5")
        ctext(ctx, "12°", w / 2, h * 0.5, w * 0.3, "#FFFFFF")
        ctext(ctx, "SAT  cloudy", w / 2, h * 0.58, w * 0.07, "#FFFFFF", 0.85)
        for i in range(5):
            rect(ctx, w * 0.1, h * (0.66 + i * 0.06), w * 0.8, 2, "#FFFFFF", 0.4)
    return f


def bubble_lines(ctx, lines, x, y, size, ink, lh=1.15):
    ctx.select_font_face("Caveat", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    ctx.set_source_rgba(*hexc(ink))
    for i, ln in enumerate(lines):
        ctx.move_to(x, y + i * size * lh)
        ctx.show_text(ln)


def brass_clock(ctx, x, y, s=1.0, hh=8, mm=0, key=0.0, glow=0.0, lum=0.0, dark=0.0):
    """Dad's twin-bell wind-up alarm clock. key = winding-key turns (float)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    if glow:
        r.radial_light(ctx, 0, 0, 420, "#FFC46B", 0.35 * glow)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    # winding key behind, right side
    ka = key * 2 * math.pi
    ctx.set_source_rgba(*hexc("#A87A2C"))
    ctx.set_line_width(10)
    ctx.move_to(80, -20)
    ctx.line_to(128, -20)
    ctx.stroke()
    ww = 34 * abs(math.cos(ka)) + 6
    ctx.save()
    ctx.translate(134, -20)
    ctx.scale(1, 1)
    ctx.set_source_rgba(*hexc("#D6A84E" if math.cos(ka) > 0 else "#9A7030"))
    for sgn in (-1, 1):
        ctx.save()
        ctx.translate(0, sgn * 18)
        ctx.scale(10, ww / 2 if True else 1)
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.restore()
        ctx.fill()
    ctx.restore()
    # feet, bells, hammer, handle
    ctx.set_source_rgba(*hexc("#5A3E18"))
    ctx.set_line_width(14)
    for sx in (-1, 1):
        ctx.move_to(sx * 55, 80)
        ctx.line_to(sx * 72, 118)
        ctx.stroke()
    for sx in (-1, 1):
        g = cairo.RadialGradient(sx * 62 - 12, -100, 4, sx * 62, -88, 44)
        g.add_color_stop_rgb(0, 1.0, 0.88, 0.55)
        g.add_color_stop_rgb(1, 0.6, 0.42, 0.14)
        ctx.set_source(g)
        ctx.arc(sx * 62, -88, 40, math.pi, 2 * math.pi)
        ctx.close_path()
        ctx.fill()
    ctx.set_source_rgba(*hexc("#7A5720"))
    ctx.set_line_width(7)
    ctx.move_to(0, -100)
    ctx.line_to(0, -128)
    ctx.stroke()
    circle(ctx, 0, -130, 9, "#B88A3A")
    ctx.set_line_width(9)
    ctx.arc(0, -96, 40, math.pi * 1.15, math.pi * 1.85)
    ctx.stroke()
    # body
    g = cairo.RadialGradient(-40, -40, 10, 0, 0, 110)
    g.add_color_stop_rgb(0, 1.0, 0.86, 0.5)
    g.add_color_stop_rgb(0.6, 0.78, 0.58, 0.22)
    g.add_color_stop_rgb(1, 0.45, 0.3, 0.1)
    ctx.set_source(g)
    ctx.arc(0, 0, 100, 0, 2 * math.pi)
    ctx.fill()
    face = "#F1E6CC" if not lum else "#BFE3C9"
    circle(ctx, 0, 0, 80, face)
    if lum:
        r.radial_light(ctx, 0, 0, 120, "#9FF0C0", 0.25 * lum)
    ctx.set_source_rgba(*hexc("#3A2C1C"))
    for i in range(12):
        a = i * math.pi / 6
        ctx.set_line_width(6 if i % 3 == 0 else 3)
        ctx.move_to(math.sin(a) * 66, -math.cos(a) * 66)
        ctx.line_to(math.sin(a) * 76, -math.cos(a) * 76)
        ctx.stroke()
    ha = (hh % 12 + mm / 60) * math.pi / 6
    ma = mm * math.pi / 30
    ctx.set_line_width(8)
    ctx.move_to(0, 0)
    ctx.line_to(math.sin(ha) * 40, -math.cos(ha) * 40)
    ctx.stroke()
    ctx.set_line_width(5)
    ctx.move_to(0, 0)
    ctx.line_to(math.sin(ma) * 62, -math.cos(ma) * 62)
    ctx.stroke()
    circle(ctx, 0, 0, 7, "#8A5A20")
    ctx.set_source_rgba(1, 1, 1, 0.35)  # glass glint
    ctx.set_line_width(6)
    ctx.arc(0, 0, 70, math.pi * 1.1, math.pi * 1.4)
    ctx.stroke()
    if dark:
        ctx.set_operator(cairo.OPERATOR_ATOP)
    ctx.restore()


def box(ctx, x, y, w, h, flaps=False, tape=True, shade=0.0, label=None):
    """a taped moving box; (x, y) = top-left of the front face."""
    top = h * 0.18
    ctx.set_source_rgba(*hexc("#B48A58"))
    ctx.move_to(x, y)
    ctx.line_to(x + w * 0.12, y - top)
    ctx.line_to(x + w * 1.12, y - top)
    ctx.line_to(x + w, y)
    ctx.close_path()
    ctx.fill()
    rect(ctx, x, y, w, h, "#9A7148")
    ctx.set_source_rgba(*hexc("#7A5634"))
    ctx.move_to(x + w, y)
    ctx.line_to(x + w * 1.12, y - top)
    ctx.line_to(x + w * 1.12, y + h - top)
    ctx.line_to(x + w, y + h)
    ctx.close_path()
    ctx.fill()
    if tape:
        rect(ctx, x + w * 0.44, y, w * 0.12, h * 0.3, "#D9C9A0", 0.85)
        ctx.set_source_rgba(*hexc("#D9C9A0", 0.85))
        ctx.move_to(x + w * 0.5, y - top)
        ctx.line_to(x + w * 0.62, y - top)
        ctx.line_to(x + w * 0.56, y)
        ctx.line_to(x + w * 0.44, y)
        ctx.close_path()
        ctx.fill()
    if flaps:
        ctx.set_source_rgba(*hexc("#C49A66"))
        ctx.move_to(x, y)
        ctx.line_to(x - w * 0.1, y - h * 0.32)
        ctx.line_to(x + w * 0.1, y - top - h * 0.3)
        ctx.line_to(x + w * 0.12, y - top)
        ctx.close_path()
        ctx.fill()
        ctx.move_to(x + w, y)
        ctx.line_to(x + w * 1.22, y - h * 0.34)
        ctx.line_to(x + w * 1.3, y - top - h * 0.2)
        ctx.line_to(x + w * 1.12, y - top)
        ctx.close_path()
        ctx.fill()
        rect(ctx, x + w * 0.12, y - top, w, top * 0.6, "#2A1C10")
    if label:
        text(ctx, label, x + w * 0.1, y + h * 0.62, h * 0.18, "#2A1C10", 0.8)
    if shade:
        rect(ctx, x, y - top, w * 1.12, h + top, "#000000", shade)


def rain(ctx, T, n=140, seed=1, a=0.35, slant=0.25, speed=1800, length=46, x0=0, x1=W, y0=0, y1=H, width=2):
    rng = np.random.default_rng(seed)
    ctx.set_line_width(width)
    ctx.set_source_rgba(0.75, 0.85, 1.0, a)
    hgt = y1 - y0
    for i in range(n):
        x = rng.uniform(x0, x1)
        ph = rng.uniform(0, 1)
        sp = speed * rng.uniform(0.8, 1.2)
        yy = y0 + ((ph * hgt + T * sp) % hgt)
        xx = x - (yy - y0) * slant
        ctx.move_to(xx, yy)
        ctx.line_to(xx - length * slant, yy + length)
    ctx.stroke()


def streaks(ctx, x, y, w, h, T, n=40, seed=2):
    """rain running down a window pane"""
    rng = np.random.default_rng(seed)
    ctx.save()
    ctx.rectangle(x, y, w, h)
    ctx.clip()
    for i in range(n):
        sx = x + rng.uniform(0, w)
        sp = rng.uniform(40, 140)
        ln = rng.uniform(30, 120)
        sy = y + ((rng.uniform(0, h) + T * sp) % (h + ln)) - ln
        ctx.set_source_rgba(0.8, 0.88, 1.0, 0.22)
        ctx.set_line_width(rng.uniform(1.5, 3.5))
        ctx.move_to(sx, sy)
        ctx.curve_to(sx + 3, sy + ln * 0.3, sx - 3, sy + ln * 0.6, sx + 1, sy + ln)
        ctx.stroke()
        circle(ctx, sx + 1, sy + ln, 3.5, "#DDE8F5", 0.35)
    ctx.restore()


def bokeh(ctx, T, seed=3, n=18, cols=(SODIUM, "#7FB2E5", "#F2B35E"), a=0.22, drift=30):
    rng = np.random.default_rng(seed)
    for i in range(n):
        x = (rng.uniform(-100, W + 100) - T * drift * rng.uniform(0.5, 1.5)) % (W + 200) - 100
        y = rng.uniform(0, H)
        rr = rng.uniform(40, 120)
        r.radial_light(ctx, x, y, rr, cols[i % len(cols)], a)


# ---------------------------------------------------------------- sets
def bedroom_dark(ctx, blue=0.25, dawn=0.0):
    rect(ctx, 0, 0, W, H, "#06090D")
    if dawn:
        r.radial_light(ctx, 200, 200, 1300, "#8FA6BC", 0.3 * dawn)
    if blue:
        r.radial_light(ctx, 1300, 700, 900, "#4E86C6", blue)


def office(ctx, T, dead=True):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.09, 0.15, 0.15)
    g.add_color_stop_rgb(0.65, 0.12, 0.19, 0.19)
    g.add_color_stop_rgb(0.66, 0.07, 0.1, 0.1)
    g.add_color_stop_rgb(1, 0.05, 0.07, 0.07)
    ctx.set_source(g)
    ctx.paint()
    rect(ctx, 0, 0, W, 150, "#0A1111")
    flick = 1.0
    if dead:
        flick = 0.15 if (int(T * 11) % 5 in (0, 3) or int(T * 3) % 4 == 0) else 0.9
    for row, (y, hh, sx) in enumerate(((40, 18, 1.0), (100, 14, 0.8))):
        for i in range(5):
            x = 160 + i * 400 * sx + (1 - sx) * 400
            al = flick if (dead and row == 0 and i == 3) else 1.0
            rect(ctx, x, y, 240 * sx, hh, "#E6FFF4", 0.9 * al)
            r.radial_light(ctx, x + 120 * sx, y + 80, 380, "#BFEFE0", 0.12 * al)
    # back wall: sign (v2: the wall clock disc read as a moon; removed)
    text(ctx, "IT HELP DESK", 760, 250, 38, "#9FC7BF", 0.7, font="JetBrains Mono")
    # back row of desks
    for i in range(6):
        x = 60 + i * 320
        rect(ctx, x, 560, 280, 140, "#2A3A3A")
        rect(ctx, x + 90, 500, 110, 70, "#0E1616")
        rect(ctx, x + 96, 506, 98, 56, "#7FC8D8", 0.5)
    rect(ctx, 0, 690, W, 10, "#334646")


def help_desk(ctx, x, y, chair=True, monitor_on=True):
    """front desk at (x, y) = centre of desk top edge"""
    if chair:
        rect(ctx, x - 70, y - 190, 140, 170, "#1B2426")
    rect(ctx, x - 260, y - 150, 170, 110, "#0E1616")
    rect(ctx, x - 252, y - 142, 154, 94, "#8FD4E4" if monitor_on else "#1D2B33", 0.7)
    rect(ctx, x - 185, y - 40, 20, 40, "#0E1616")
    rect(ctx, x - 340, y, 680, 24, "#4A5A58")
    rect(ctx, x - 330, y + 24, 660, 260, "#263232")


def father_room(ctx, sun=1.0, squares=True, window_at=(1240, 200, 360, 440), floor_y=820):
    rect(ctx, 0, 0, W, H, "#6E6050")
    g = cairo.LinearGradient(0, 0, W, 0)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.45)
    g.add_color_stop_rgba(1, 0, 0, 0, 0.0)
    ctx.set_source(g)
    ctx.paint()
    wx, wy, ww, wh = window_at
    if squares:
        for (sx, sy, sw, shh) in ((240, 260, 150, 190), (430, 300, 110, 140), (600, 240, 200, 150), (300, 500, 120, 90)):
            rect(ctx, sx, sy, sw, shh, "#8C7D68", 0.9)
            ctx.set_source_rgba(0, 0, 0, 0.12)
            ctx.set_line_width(3)
            ctx.rectangle(sx, sy, sw, shh)
            ctx.stroke()
    rect(ctx, wx - 16, wy - 16, ww + 32, wh + 32, "#3A3026")
    g = cairo.LinearGradient(wx, wy, wx, wy + wh)
    g.add_color_stop_rgb(0, 1.0, 0.95, 0.82)
    g.add_color_stop_rgb(1, 1.0, 0.86, 0.62)
    ctx.set_source(g)
    ctx.rectangle(wx, wy, ww, wh)
    ctx.fill()
    rect(ctx, wx + ww / 2 - 5, wy, 10, wh, "#3A3026")
    rect(ctx, wx, wy + wh / 2 - 5, ww, 10, "#3A3026")
    rect(ctx, 0, floor_y, W, H - floor_y, "#4A3828")
    ctx.set_source_rgba(0, 0, 0, 0.18)
    ctx.set_line_width(2)
    for i in range(12):
        ctx.move_to(0, floor_y + i * 26 + i * i * 1.5)
        ctx.line_to(W, floor_y + i * 26 + i * i * 1.5)
    ctx.stroke()
    # sunbeam from the window onto the floor
    ctx.set_source_rgba(1.0, 0.86, 0.55, 0.22 * sun)
    ctx.move_to(wx, wy + wh)
    ctx.line_to(wx + ww, wy + wh)
    ctx.line_to(wx + ww - 420, floor_y + 240)
    ctx.line_to(wx - 600, floor_y + 240)
    ctx.close_path()
    ctx.fill()
    r.radial_light(ctx, wx + ww / 2, wy + wh / 2, 900, SUN, 0.35 * sun)


def motes(ctx, T, x0, y0, x1, y1, n=40, seed=5, a=0.5):
    rng = np.random.default_rng(seed)
    for i in range(n):
        x = x0 + (rng.uniform(0, 1) * (x1 - x0) + T * rng.uniform(-8, 8)) % (x1 - x0)
        y = y0 + (rng.uniform(0, 1) * (y1 - y0) - T * rng.uniform(4, 14)) % (y1 - y0)
        circle(ctx, x, y, rng.uniform(1.5, 3.5), "#FFF2D0", a * rng.uniform(0.3, 1))


def door_frame(ctx, c="#0B0907", left=170, right=170, top=80):
    rect(ctx, 0, 0, left, H, c)
    rect(ctx, W - right, 0, right, H, c)
    rect(ctx, 0, 0, W, top, c)


def car(ctx, x, y, s=1.0, facing=-1, lights=1.0, body="#7C8288", T=0.0):
    """small grey hatchback, (x, y) = ground centre. facing -1 = nose to the left."""
    ctx.save()
    ctx.translate(x, y + 1.5 * math.sin(T * 30) * lights * 0.5)  # idling shiver
    ctx.scale(s * -facing, s)
    ctx.set_source_rgba(*hexc(body))
    ctx.move_to(-300, -40)
    ctx.line_to(-300, -150)
    ctx.curve_to(-280, -170, -200, -175, -150, -180)
    ctx.line_to(-90, -290)
    ctx.curve_to(0, -300, 140, -300, 200, -280)
    ctx.line_to(290, -170)
    ctx.line_to(300, -40)
    ctx.close_path()
    ctx.fill()
    ctx.set_source_rgba(*hexc("#1A2430"))
    ctx.move_to(-130, -180)
    ctx.line_to(-80, -270)
    ctx.line_to(60, -275)
    ctx.line_to(60, -180)
    ctx.close_path()
    ctx.fill()
    ctx.move_to(80, -180)
    ctx.line_to(80, -275)
    ctx.line_to(190, -265)
    ctx.line_to(260, -180)
    ctx.close_path()
    ctx.fill()
    for wx in (-190, 190):
        circle(ctx, wx, -40, 58, "#111418")
        circle(ctx, wx, -40, 26, "#5A6066")
    # light ends: headlights at the -x (nose) end after the flip
    rect(ctx, 270, -150, 30, 30, "#C0392B", 0.9)
    rect(ctx, -300, -150, 34, 30, "#FFF2C8" if lights else "#8A8A80")
    ctx.restore()


def headlight_beam(ctx, x, y, length, a=0.3, spread=120, facing=-1):
    g = cairo.LinearGradient(x, y, x + facing * length, y)
    g.add_color_stop_rgba(0, 1.0, 0.93, 0.7, a)
    g.add_color_stop_rgba(1, 1.0, 0.93, 0.7, 0)
    ctx.set_source(g)
    ctx.move_to(x, y - 12)
    ctx.line_to(x + facing * length, y - spread)
    ctx.line_to(x + facing * length, y + spread * 1.4)
    ctx.line_to(x, y + 12)
    ctx.close_path()
    ctx.fill()


def nightstand(ctx, top_y=700, x0=600, x1=1920, c="#1E1712"):
    rect(ctx, x0, top_y, x1 - x0, H - top_y, c)
    rect(ctx, x0, top_y, x1 - x0, 8, "#3A2C20")


def back_of_head(ctx, x, y, s=1.0, tilt=0.0, light=WARM_KEY):
    """Mari seen from behind (over-shoulder / hug): cardigan shoulders, hair, low bun with the pencil."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.set_source_rgba(*hexc(MARI["hoodie_shade"]))
    ctx.move_to(-260, 520)
    ctx.curve_to(-250, 120, -180, 60, -70, 40)
    ctx.line_to(70, 40)
    ctx.curve_to(180, 60, 250, 120, 260, 520)
    ctx.close_path()
    ctx.fill()
    ctx.set_source_rgba(*hexc(MARI["hoodie"]))
    ctx.move_to(-230, 520)
    ctx.curve_to(-225, 140, -170, 80, -60, 60)
    ctx.line_to(60, 60)
    ctx.curve_to(170, 80, 225, 140, 230, 520)
    ctx.close_path()
    ctx.fill()
    rect(ctx, -34, -10, 68, 70, MARI["skin_shade"])
    ctx.rotate(math.radians(tilt))
    ctx.translate(0, -110)
    ctx.set_source_rgba(*hexc(MARI["hair"]))
    ctx.save()
    ctx.scale(86, 100)
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()
    ctx.fill()
    circle(ctx, 0, 92, 44, MARI["hair"])
    ctx.set_source_rgba(*hexc(MARI["pencil"]))
    ctx.set_line_width(10)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(-70, 60)
    ctx.line_to(80, 130)
    ctx.stroke()
    ctx.set_source_rgba(*hexc(light, 0.45))  # rim on the hair
    ctx.set_line_width(6)
    ctx.arc(0, 0, 96, math.pi * 1.1, math.pi * 1.6)
    ctx.stroke()
    ctx.restore()


# ---------------------------------------------------------------- shots
def s01(ctx, t, d, T):  # ECU: the hand finds the phone in the dark
    bedroom_dark(ctx, blue=0.0)
    lit = win(t, 1.55, 1.75)
    rect(ctx, 0, 0, W, H, "#070B10")
    nightstand(ctx, 0, 560, W, "#130F0C")  # top-down onto the nightstand
    rect(ctx, 560, 0, 8, H, "#2A2018")
    ctx.set_source_rgba(*hexc("#1A2633"))  # duvet edge
    ctx.move_to(0, 0)
    ctx.line_to(620, 0)
    ctx.curve_to(560, 300, 680, 600, 600, 1080)
    ctx.line_to(0, 1080)
    ctx.close_path()
    ctx.fill()
    phone(ctx, 1240, 560, 300, 560, rot=math.radians(-12), screen=scr_lock("6:58", "MON"), lit=lit, glow=lit)
    reach = win(t, 0.3, 1.5)
    hx = lerp(-160, 1010, reach)
    hand(ctx, hx, 640 - 40 * reach, math.radians(-8), 230, grip=0.15 + 0.45 * win(t, 1.4, 1.8),
         light=("#7FB2E5", 0.35 * lit) if lit else None)
    r.radial_light(ctx, 1240, 560, 700, "#5E9BE0", 0.35 * lit)
    rect(ctx, 0, 0, W, H, "#000000", 0.35 * (1 - lit))
    r.vignette(ctx, 0.8)


def s02(ctx, t, d, T):  # top-down: eyes shut, thumb already scrolling
    rect(ctx, 0, 0, W, H, "#0B1118")
    ctx.save()
    cam(ctx, push(t, d, 1.0, 1.08), 960, 540)
    rect(ctx, -200, 150, W + 400, 800, "#1C2733")  # mattress
    ctx.set_source_rgba(*hexc("#C9C2B4", 0.22))  # pillow
    rrect(ctx, 160, 300, 520, 520, 90)
    ctx.fill()
    ctx.save()
    ctx.translate(1560, 560)
    ctx.rotate(-math.pi / 2)
    pose = dict(x=0, y=0, s=1.7, eye_open=0.05, brow=0.1, mouth=0.0, r_sh=-22, r_el=-62, l_sh=40, l_el=120)
    hands = jonah(ctx, pose, T, key=(1.0, 0.0), key_color="#7FB2E5", floor_shadow=False, shade=0.75, rim=0.5)
    ctx.restore()
    ctx.set_source_rgba(*hexc("#2A3E52"))  # duvet over the legs
    ctx.move_to(1120, 100)
    ctx.curve_to(1080, 400, 1150, 700, 1100, 1000)
    ctx.line_to(2200, 1000)
    ctx.line_to(2200, 100)
    ctx.close_path()
    ctx.fill()
    ctx.restore()
    hx, hy = hands["R"]
    k = hands["k"]
    flick = (T * 0.8) % 1.0
    phone(ctx, hx - 10 * k, hy - 40 * k, 120 * k, 220 * k, rot=-math.pi / 2, screen=scr_feed(T * 260), glow=0.8)
    # thumb flick (only the thumb moves)
    tx = hx - 10 * k + (60 - 120 * ease(min(1, flick / 0.35))) * k
    ctx.set_source_rgba(*hexc(SKIN))
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(26 * k)
    ctx.move_to(hx + 10 * k, hy + 40 * k)
    ctx.line_to(tx, hy - 20 * k)
    ctx.stroke()
    r.radial_light(ctx, hx - 150 * k, hy, 520, "#6FA8E8", 0.3)
    r.vignette(ctx, 0.85)


def s03(ctx, t, d, T):  # insert along the forearm: the cord is revealed, ratchets a notch
    rect(ctx, 0, 0, W, H, "#06090D")
    notch_t = d * 0.62
    ctx.save()
    cam(ctx, push(t, d, 1.0, 1.3), lerp(820, 1080, ease(t / d)), 600)
    r.radial_light(ctx, 1150, 560, 900, "#3E6EA8", 0.3)
    flick = win(t, notch_t - 0.35, notch_t)
    phone(ctx, 1180, 560, 300, 540, rot=math.radians(-8), screen=scr_feed(400 * flick + 20 * t), glow=0.7)
    hand(ctx, 900, 640, math.radians(-14), 210, grip=0.65, light=("#7FB2E5", 0.25))
    ctx.set_source_rgba(*hexc(SKIN))  # thumb on the screen
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(46)
    ctx.move_to(1000, 600)
    ctx.line_to(1150, 650 - 120 * flick)
    ctx.stroke()
    ctx.restore()
    sag = lerp(360, 250, win(t, notch_t, notch_t + 0.22))
    # cord endpoints in device space (same cam transform)
    ctx.save()
    cam(ctx, push(t, d, 1.0, 1.3), lerp(820, 1080, ease(t / d)), 600)
    a = ctx.user_to_device(870, 700)
    b = ctx.user_to_device(1200, 830)
    z = push(t, d, 1.0, 1.3)
    ctx.restore()
    cord(ctx, a, b, sag=sag * z, width=5 * z, glow=0.9 + 0.3 * math.exp(-max(0, t - notch_t) * 4) * (t > notch_t))
    r.vignette(ctx, 0.85)


def s04(ctx, t, d, T):  # ECU phone, push-in: Mari's message lands big and readable; the thumb stops
    rect(ctx, 0, 0, W, H, "#0B1016")
    bokeh(ctx, T, seed=4, n=10, cols=("#2A4A70", "#1B3550"), a=0.25, drift=5)
    arrive = win(t, 0.25, 0.8)
    stop = t > 0.25
    off = (T * 300 if not stop else 0.25 * 300 + (T - t) * 300)

    def scr(ctx2, w, h):
        scr_feed(off, dim=1 - 0.6 * arrive)(ctx2, w, h)
        by = lerp(-h * 0.6, h * 0.1, arrive)
        rrect(ctx2, w * 0.03, by, w * 0.94, h * 0.62, w * 0.06)
        ctx2.set_source_rgba(*hexc("#F2A65A", 0.98))
        ctx2.fill()
        circle(ctx2, w * 0.13, by + h * 0.06, w * 0.06, "#7A3E12")
        text(ctx2, "M", w * 0.1, by + h * 0.075, w * 0.08, CREAM, font="JetBrains Mono")
        text(ctx2, "MARI", w * 0.24, by + h * 0.08, w * 0.09, "#4A2408", font="JetBrains Mono")
        bubble_lines(ctx2, ["Sat 8am.", "Dad's house.", "I can't do his", "room alone."],
                     w * 0.08, by + h * 0.2, w * 0.135, "#2A1404", lh=1.1)
    ctx.save()
    cam(ctx, push(t, d, 1.0, 1.08), 960, 520)
    phone(ctx, 960, 560, 700, 1250, rot=math.radians(-2), screen=scr, glow=0.6)
    r.radial_light(ctx, 960, 400, 700, "#F2A65A", 0.2 * arrive)
    th = 0 if stop else ease((T * 1.2) % 1.0)
    ctx.set_source_rgba(*hexc(SKIN))
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(90)
    ctx.move_to(1500, 1300)
    ctx.line_to(1200, 1050 - 120 * th)
    ctx.stroke()
    ctx.restore()
    r.vignette(ctx, 0.6)


def bed_cu(ctx, t, T, light=0.0, pose=None, phone_scr=None, cord_sag=None, stamp_s=None, dawn=0.6):
    """CU Jonah half-sitting in bed; light 0 grey pre-dawn .. 1 full yellow sun."""
    sky = (lerp(0.32, 0.95, light), lerp(0.38, 0.8, light), lerp(0.46, 0.45, light))
    rect(ctx, 0, 0, W, H, "#141B22")
    rect(ctx, 80, 140, 420, 520, "#0C1218")
    ctx.set_source_rgb(*sky)
    ctx.rectangle(100, 160, 380, 480)
    ctx.fill()
    rect(ctx, 285, 160, 10, 480, "#0C1218")
    r.radial_light(ctx, 290, 400, 1300, "#FFD27A" if light > 0.5 else "#9FB4C8", 0.25 + 0.3 * light)
    if light:
        ctx.set_source_rgba(1.0, 0.85, 0.45, 0.25 * light)  # hard sun shaft across him
        ctx.move_to(500, 160)
        ctx.line_to(500, 640)
        ctx.line_to(1500, 1080)
        ctx.line_to(1500, 300)
        ctx.close_path()
        ctx.fill()
    rect(ctx, 620, 380, 760, 700, "#1B232B")  # headboard
    p = dict(x=980, y=1900, s=2.2, brow=0.0, look_y=0.7, look_x=0.1, lid=0.25, r_sh=-30, r_el=-115)
    p.update(pose or {})
    key = (-1.0, 0.1)
    kc = r.lerp(0, 1, 0)
    hands = jonah(ctx, p, T, key=key, key_color="#FFD27A" if light > 0.5 else "#9FB4C8",
                  floor_shadow=False, shade=0.7 - 0.25 * light, rim=0.5 + 0.3 * light)
    rect(ctx, 0, 1010, W, 80, "#2E4A5E")  # duvet edge
    hx, hy = hands["R"]
    k = hands["k"]
    px, py = hx + 10 * k, hy - 25 * k
    phone(ctx, px, py, 64 * k, 115 * k, rot=math.radians(4), back=True)
    r.radial_light(ctx, px, py - 80 * k, 500, "#7FB2E5", 0.35 * (1 - 0.6 * light))
    if cord_sag is not None:
        cord(ctx, (hx - 18 * k, hy + 14 * k), (px + 20 * k, py + 62 * k), sag=cord_sag * k, width=2.6 * k)
    if phone_scr:
        phone_scr(ctx, px, py, k)
    r.vignette(ctx, 0.7)
    stamp(ctx, stamp_s)
    return hands


def s05(ctx, t, d, T):  # CU: he types two words, sends, rests the phone on his chest
    rest = win(t, 3.7, 4.8)
    pose = dict(brow=0.35, brow_y=0.6, lid=0.05, look_y=0.7 - 0.4 * rest, mouth=0.1 + 0.15 * rest,
                r_sh=lerp(-28, -22, rest), r_el=lerp(-92, -62, rest))
    bed_cu(ctx, t, T, light=0.0, pose=pose, cord_sag=60)
    sent = t > 3.0
    if t > 1.2:
        a = min(1, (t - 1.2) / 0.3)
        typed = "I'll be there."[:int(min(1, (t - 1.2) / 1.6) * 14)]
        bx, by = 1180, 260 - 30 * win(t, 3.0, 3.4)
        ctx.set_source_rgba(*hexc("#3D85C6" if sent else "#2B4F73", 0.95 * a))
        rrect(ctx, bx, by, 560, 130, 34)
        ctx.fill()
        text(ctx, typed, bx + 36, by + 88, 76, CREAM, a)
        if sent:
            text(ctx, "sent", bx + 440, by + 168, 40, CREAM, 0.7 * min(1, (t - 3.0) / 0.3), font="JetBrains Mono")


def s06(ctx, t, d, T):  # ECU: 7:02, one notification; the thumb taps it
    rect(ctx, 0, 0, W, H, "#4A5258")
    r.radial_light(ctx, 400, 200, 1400, "#B9C4CC", 0.35)
    tap = win(t, 2.2, 2.6)
    phone(ctx, 960, 540, 520, 940, rot=math.radians(4), screen=scr_lock("7:02", "MONDAY", notif=1.0, tap=win(t, 2.6, 3.1) if t < 3.1 else 0),
          glow=0.4)
    ctx.set_source_rgba(*hexc(SKIN))
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(84)
    ctx.move_to(1500, 1250)
    ctx.line_to(lerp(1250, 980, tap), lerp(1000, 650, tap))
    ctx.stroke()
    r.vignette(ctx, 0.6)
    stamp(ctx, "MON")


def s07(ctx, t, d, T):  # MCU locked off: same pose, the light jumps from grey to hard sun
    light = win(t, 0.6, 2.2)
    pose = dict(brow=-0.05, lid=0.45, look_y=0.75, mouth_open=0.0, mouth=-0.05, r_sh=-26, r_el=-88)
    hands = bed_cu(ctx, t, T, light=light, pose=pose, cord_sag=30)
    # bedside digital clock, jumps 7:02 -> 7:51
    rect(ctx, 1500, 860, 420, 220, "#1A1410")
    rect(ctx, 1560, 760, 280, 110, "#0E1216")
    text(ctx, "7:02" if t < 0.6 else "7:51", 1585, 845, 84, RED, font="JetBrains Mono")


def s08(ctx, t, d, T):  # WS office: Jonah hurries in; Ruth waits at his chair, arms folded
    office(ctx, T)
    help_desk(ctx, 820, 800)
    folded = dict(l_sh=10, l_el=100, r_sh=-10, r_el=-100)
    ruth(ctx, dict(x=640, y=930, s=0.85, head_turn=0.5, look_x=0.8, brow=-0.1, mouth=-0.1, **folded), T,
         key=(0.3, -1), shade=0.5, rim=0.5)
    arrive = win(t, 0.0, 2.6)
    wk, st = walk(T, amp=1.0 - win(t, 2.0, 2.6))
    x = lerp(2150, 1330, arrive)
    p = dict(x=x, y=940 - 8 * abs(st), s=0.85, facing=-1, head_turn=0.3, look_x=0.8, brow=0.5, lid=0.0,
             mouth=-0.2, r_sh=-25, r_el=-110, l_sh=14 + 6 * st * (1 - win(t, 2.0, 2.6)), l_el=-10, lean=6 * (1 - win(t, 2.0, 2.8)))
    apply_walk(p, wk)
    hands = jonah(ctx, p, T, key=(0.3, -1), key_color="#BFEFE0", shade=0.5, rim=0.4)
    # bag strap across the body, hand gripping it
    hx, hy = hands["R"]
    k = hands["k"]
    device(ctx)
    ctx.set_source_rgba(*hexc("#22201C"))
    ctx.set_line_width(12 * k)
    ctx.move_to(hx, hy - 10 * k)
    ctx.line_to(hx + 80 * k, hy - 130 * k)
    ctx.move_to(hx, hy)
    ctx.line_to(x - 60 * k, 940 - 250 * k)
    ctx.stroke()
    rect(ctx, x - 100 * k, 940 - 300 * k, 90 * k, 110 * k, "#2E3A44")
    ctx.restore()
    r.vignette(ctx, 0.6)
    stamp(ctx, "MON 9:20")


def s09(ctx, t, d, T):  # MS two-shot: Ruth taps her watch once, refolds; Jonah eyes down
    ctx.save()
    cam(ctx, push(t, d, 1.0, 1.12), 980, 560)
    office(ctx, T)
    ctx.save()
    cam(ctx, 1.55, 960, 520)
    help_desk(ctx, 980, 800, chair=True)
    ctx.restore()
    rect(ctx, 0, 0, W, H, "#0A1414", 0.35)
    tap = win(t, 0.15, 0.75) - win(t, 1.1, 1.9)
    pose = dict(x=600, y=1300, s=1.45, head_turn=0.45, look_x=0.7, brow=0.35, lid=0.3, mouth=-0.15,
                l_sh=lerp(10, 22, tap), l_el=lerp(100, 120, tap), r_sh=lerp(-10, -2, tap), r_el=lerp(-100, -70, tap),
                mouth_open=talk(9, t))
    hands = ruth(ctx, pose, T, key=(0.4, -1), shade=0.5, rim=0.55)
    lx, ly = hands["L"]
    k = hands["k"]
    device(ctx)
    circle(ctx, lx - 6 * k, ly - 20 * k, 13 * k, "#C9A55A")
    circle(ctx, lx - 6 * k, ly - 20 * k, 8 * k, "#F3E9D8")
    ctx.restore()
    jp = dict(x=1380, y=1310, s=1.45, facing=-1, brow=1.0, lid=0.35, look_y=0.9 - 0.6 * win(t, 0.2, 0.7) + 0.6 * win(t, 1.6, 2.2),
              look_x=0.3 - 0.9 * win(t, 0.2, 0.7) * (1 - win(t, 1.6, 2.2)), mouth=-0.7, mouth_open=0.12, head_tilt=4,
              slump=0.15 * win(t, 1.6, 2.4), r_sh=-25, r_el=-110)
    hands = jonah(ctx, jp, T, key=(0.4, -1), key_color="#BFEFE0", shade=0.6, rim=0.4)
    hx, hy = hands["R"]
    k = hands["k"]
    device(ctx)
    ctx.set_source_rgba(*hexc("#22201C"))
    ctx.set_line_width(12 * k)
    ctx.move_to(hx, hy)
    ctx.line_to(hx + 60 * k, hy + 200 * k)
    ctx.stroke()
    ctx.restore()
    ctx.restore()
    r.vignette(ctx, 0.5)
    stamp(ctx, "MON 9:20")


def s10(ctx, t, d, T):  # CU: he nods and sits; tilt down: under the desk the thumb unlocks the phone
    tilt = win(t, 2.4, 4.0)
    notch = 5.4
    ctx.save()
    cam(ctx, 1.0, 960, lerp(540, 1620, tilt))
    office(ctx, T)
    nod = win(t, 0.5, 1.0) - win(t, 1.0, 1.6)
    p = dict(x=960, y=2200, s=2.6, slump=0.3 * nod, look_y=0.4 + 0.4 * nod, brow=0.5, lid=0.3, mouth=-0.2)
    jonah(ctx, p, T, key=(0.4, -1), key_color="#BFEFE0", floor_shadow=False, shade=0.6, rim=0.4)
    rect(ctx, -100, 1050, W + 200, 30, "#4A5A58")     # desk top
    rect(ctx, -100, 1080, W + 200, 260, "#263232")    # desk front
    rect(ctx, -100, 1340, W + 200, 900, "#05080A")    # under the desk
    rect(ctx, 500, 1700, 920, 600, r.JONAH["pants"])  # lap
    unlock = win(t, 4.4, 5.0)
    phone(ctx, 980, 1640, 230, 410, rot=math.radians(-6),
          screen=scr_lock("9:23", "", notif=0) if unlock < 0.5 else scr_feed(T * 80), glow=1.0)
    hand(ctx, 760, 1760, math.radians(-40), 150, grip=0.7, light=("#7FB2E5", 0.25))
    hand(ctx, 1220, 1800, math.radians(-150), 150, grip=0.6, flip=True, thumb=-0.3 * unlock)
    ctx.restore()
    if tilt > 0.5:
        z = 1.0
        ctx.save()
        cam(ctx, 1.0, 960, lerp(540, 1620, tilt))
        a = ctx.user_to_device(1150, 1760)
        b = ctx.user_to_device(1010, 1850)
        ctx.restore()
        sag = lerp(120, 80, win(t, notch, notch + 0.2))
        cord(ctx, a, b, sag=sag, width=4.5, glow=0.9 + 0.3 * (t > notch) * math.exp(-max(0, t - notch) * 4))
        r.radial_light(ctx, 980, 540, 700, "#5E9BE0", 0.18 * tilt)
    r.vignette(ctx, 0.7)


def bus_inside(ctx, T, cam_x=0):
    rect(ctx, 0, 0, W, H, "#0B1119")
    rect(ctx, 0, 0, W, 150, "#070B10")
    # windows band with the city sliding past
    ctx.save()
    ctx.rectangle(0, 170, W, 400)
    ctx.clip()
    rect(ctx, 0, 170, W, 400, "#0D1520")
    rng = np.random.default_rng(8)
    for i in range(16):
        x = (rng.uniform(0, W + 600) - T * 420 * rng.uniform(0.6, 1.4)) % (W + 600) - 300
        y = rng.uniform(200, 540)
        r.radial_light(ctx, x, y, rng.uniform(60, 160), SODIUM if i % 3 else "#8FB8E8", 0.35)
    streaks(ctx, 0, 170, W, 400, T, n=70)
    ctx.restore()
    for px in range(-40, W + 100, 480):
        rect(ctx, px, 160, 50, 420, "#121A24")
    rect(ctx, 0, 570, W, 30, "#18222E")
    # sodium light sliding across the ceiling
    for k_ in range(2):
        x = ((T * 520 + k_ * 1100) % (W + 1200)) - 600
        r.radial_light(ctx, W - x, 80, 420, SODIUM, 0.22)


def bus_seat(ctx, x, y, w=380, h=380, c="#1C3A40"):
    ctx.set_source_rgba(*hexc(c))
    rrect(ctx, x - w / 2, y - h, w, h, 40)
    ctx.fill()
    rect(ctx, x - w / 2 + 20, y - h + 20, w - 40, 30, "#2A5058", 0.6)


def s11(ctx, t, d, T):  # MS night bus top deck: slumped against the glass, phone in both hands
    ctx.save()
    cam(ctx, push(t, d, 1.45, 1.6), 830, 600)
    bus_inside(ctx, T)
    bus_seat(ctx, 820, 880, 420, 470)
    bus_seat(ctx, 1500, 880, 420, 470, c="#17313A")
    p = dict(x=820, y=980, s=0.95, sit=1, slump=0.35, head_tilt=14, lid=0.5, look_y=0.8, brow=0.1, mouth=-0.05,
             l_sh=34, l_el=75, r_sh=-34, r_el=-75)
    hands = jonah(ctx, p, T, key=(0.0, 1.0), key_color="#7FB2E5", shade=0.65, rim=0.5, floor_shadow=False)
    (lx, ly), (rx, ry), k = hands["L"], hands["R"], hands["k"]
    px, py = (lx + rx) / 2, (ly + ry) / 2 - 30 * k
    device(ctx)
    phone(ctx, px, py, 70 * k, 120 * k, back=True)
    r.radial_light(ctx, px, py - 150 * k, 380, "#7FB2E5", 0.3)
    ctx.restore()
    cord(ctx, (rx + 10 * k, ry + 10 * k), (px + 20 * k, py + 60 * k), sag=30 * k, width=3 * k)
    rect(ctx, 520, 900, 700, 200, "#14282E")  # seat back in front
    rect(ctx, 1200, 900, 700, 200, "#11232A")
    ctx.restore()
    r.vignette(ctx, 0.75)
    stamp(ctx, "WED 23:40")


def s12(ctx, t, d, T):  # ECU: MARI calling... pulses; his thumb swipes it away
    rect(ctx, 0, 0, W, H, "#06090D")
    bokeh(ctx, T, seed=12, n=22, a=0.25, drift=60)
    sw = win(t, 2.6, 3.1)

    def scr(c2, w, h):
        rect(c2, 0, 0, w, h, "#1B1030")
        for i in range(6):  # the video underneath
            r.radial_light(c2, w * (0.5 + 0.4 * math.sin(T * 1.3 + i)), h * (0.5 + 0.3 * math.cos(T * 0.9 + i * 2)),
                           w * 0.6, ["#E07A5F", "#9B5DE5", "#2EC4B6"][i % 3], 0.5)
        cx = lerp(0, -w * 1.2, sw)
        rrect(c2, w * 0.05 + cx, h * 0.12, w * 0.9, h * 0.36, w * 0.06)
        c2.set_source_rgba(0.12, 0.14, 0.18, 0.92)
        c2.fill()
        pulse = 0.5 + 0.5 * math.sin(T * 5)
        circle(c2, w * 0.5 + cx, h * 0.23, w * (0.11 + 0.03 * pulse), "#F2A65A", 0.35)
        circle(c2, w * 0.5 + cx, h * 0.23, w * 0.1, "#F2A65A")
        ctext(c2, "M", w * 0.5 + cx, h * 0.255, w * 0.1, "#4A2408")
        ctext(c2, "MARI", w * 0.5 + cx, h * 0.36, w * 0.11, CREAM)
        ctext(c2, "calling...", w * 0.5 + cx, h * 0.42, w * 0.065, "#BFC7D0", font="Caveat")
        if sw > 0.9:
            ctext(c2, "declined", w * 0.5, h * 0.2, w * 0.07, "#E5484D", min(1, (t - 3.1) / 0.3) if t > 3.1 else 0)
    phone(ctx, 960, 540, 560, 1000, rot=math.radians(2), screen=scr, glow=0.5)
    ctx.set_source_rgba(*hexc(SKIN))
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(84)
    ctx.move_to(1500, 1200)
    ctx.line_to(lerp(1180, 760, sw), lerp(520, 470, sw))
    ctx.stroke()
    r.vignette(ctx, 0.75)


def s13(ctx, t, d, T):  # WS from outside: the bus passes his stop; he doesn't look up
    rect(ctx, 0, 0, W, H, "#05080C")
    rect(ctx, 0, 860, W, 220, "#0A0F14")
    shift = T * 380
    for i in range(6):  # streetlights sliding by
        x = (i * 520 - shift) % (W + 600) - 300
        rect(ctx, x, 120, 12, 740, "#0E141A")
        r.radial_light(ctx, x + 6, 130, 300, SODIUM, 0.35)
        ctx.set_source_rgba(*hexc(SODIUM, 0.12))
        ctx.rectangle(x - 20, 880, 52, 200)
        ctx.fill()
    # the bus body (camera tracks with it)
    bob = 3 * math.sin(T * 7)
    rect(ctx, 120, 160 + bob, 1700, 700, "#5A1518")
    rect(ctx, 120, 520 + bob, 1700, 22, "#3A0E10")
    for i in range(6):
        wx = 170 + i * 275
        for row, wy in enumerate((200, 570)):
            rect(ctx, wx, wy + bob, 240, 200, "#B08A50" if row == 0 else "#6A5434")
            r.radial_light(ctx, wx + 120, wy + 100 + bob, 160, "#FFE0A0", 0.3)
    # Jonah: the silhouette in the 3rd upper window, head down, a speck of blue
    jx, jy = 170 + 2 * 275 + 120, 400 + bob
    ctx.save()
    ctx.rectangle(170 + 2 * 275, 200 + bob, 240, 200)
    ctx.clip()
    jonah(ctx, dict(x=jx, y=jy + 330, s=0.6, sit=0, slump=0.6, head_tilt=10), T, silhouette=True, floor_shadow=False)
    circle(ctx, jx + 10, jy - 10, 6, "#9FD0FF")
    r.radial_light(ctx, jx + 10, jy - 20, 60, "#7FB2E5", 0.5)
    ctx.restore()
    for wx in (380, 1540):
        circle(ctx, wx, 870 + bob, 80, "#0A0A0A")
    sx = lerp(2300, -400, win(t, 0.3, d - 0.3))  # the stop sign slides by
    rect(ctx, sx, 560, 18, 520, "#1A2028")
    ctx.set_source_rgba(*hexc("#F3E9D8"))
    rrect(ctx, sx - 140, 420, 296, 150, 14)
    ctx.fill()
    r.radial_light(ctx, sx + 8, 495, 360, "#F3E9D8", 0.3)
    ctext(ctx, "ELM ROAD", sx + 8, 512, 52, "#1D2A33")
    rain(ctx, T, n=160, a=0.3, seed=13)
    r.vignette(ctx, 0.7)


def s14(ctx, t, d, T):  # voicemail waveform, then CU: Jonah listens, eyes closing
    cut = 2.8
    if t < cut:
        rect(ctx, 0, 0, W, H, "#05080C")

        def scr(c2, w, h):
            rect(c2, 0, 0, w, h, "#0F161D")
            ctext(c2, "Voicemail", w / 2, h * 0.14, w * 0.08, "#BFC7D0")
            ctext(c2, "MARI", w / 2, h * 0.24, w * 0.13, CREAM)
            n = 22
            for i in range(n):
                amp = 0.25 + 0.75 * abs(math.sin(i * 1.7 + T * 6)) * (0.6 + 0.4 * math.sin(T * 3 + i))
                bh = h * 0.18 * amp
                rect(c2, w * 0.08 + i * w * 0.84 / n, h * 0.48 - bh / 2, w * 0.024, bh, "#F2A65A")
            rect(c2, w * 0.08, h * 0.62, w * 0.84, 6, "#333344")
            rect(c2, w * 0.08, h * 0.62, w * 0.84 * min(1, T % 30 / 8 + t / 8), 6, "#F2A65A")
        phone(ctx, 960, 540, 540, 960, rot=math.radians(-2), screen=scr, glow=0.5)
        r.vignette(ctx, 0.75)
        return
    bus_inside(ctx, T)
    rect(ctx, 0, 0, W, H, "#000000", 0.35)
    close = win(t, cut + 1.5, d - 0.5)
    p = dict(x=960, y=2280, s=2.8, head_tilt=-6, eye_open=lerp(1.0, 0.05, close), lid=lerp(0.3, 0.0, close),
             brow=0.7, look_y=0.4, mouth=-0.35, r_sh=130, r_el=104, l_sh=14)
    hands = jonah(ctx, p, T, key=(0.6, 0.6), key_color="#7FB2E5", floor_shadow=False, shade=0.7, rim=0.6)
    hx, hy = hands["R"]
    k = hands["k"]
    phone(ctx, hx + 40 * k, hy - 30 * k, 60 * k, 112 * k, rot=math.radians(24), back=True)
    r.radial_light(ctx, hx - 60 * k, hy, 420, "#7FB2E5", 0.3)
    r.vignette(ctx, 0.75)


def s15(ctx, t, d, T):  # WS tracking: walking back in the rain, hand in pocket, the cord short and bright
    rect(ctx, 0, 0, W, H, "#05080C")
    shift = T * 260
    rng = np.random.default_rng(15)
    widths = rng.uniform(260, 420, 12)
    xs = np.cumsum(widths)
    total = xs[-1]
    for i in range(12):
        x = ((xs[i] - shift) % total) - 400
        hgt = 380 + 200 * ((i * 37) % 5) / 5
        rect(ctx, x, 860 - hgt, widths[i] - 8, hgt, "#0C121A")
        for wy in range(int(900 - hgt), 820, 70):
            if (i + wy // 70) % 4 == 0:
                rect(ctx, x + 40, wy, 30, 38, SODIUM, 0.35)
    for i in range(4):
        x = (i * 640 - shift * 1.0) % (W + 640) - 320
        rect(ctx, x, 300, 12, 560, "#151C24")
        r.radial_light(ctx, x + 6, 310, 420, SODIUM, 0.28)
        ctx.set_source_rgba(*hexc(SODIUM, 0.12))  # pool + wet reflection
        ctx.save()
        ctx.translate(x + 6, 930)
        ctx.scale(260, 40)
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.restore()
        ctx.fill()
    rect(ctx, 0, 860, W, 220, "#0A1016", 0.85)
    wk, st = walk(T, freq=6.0)
    p = dict(x=900, y=930 - 8 * abs(st), s=0.95, head_turn=0.25, look_y=0.6, lid=0.4, brow=0.2, mouth=-0.1,
             r_sh=-4, r_el=-28, l_sh=14 + 5 * st, l_el=-8, lean=3)
    apply_walk(p, wk)
    hands = jonah(ctx, p, T, key=(-0.6, -1), key_color=SODIUM, shade=0.7, rim=0.5, hair_style="hood")
    hx, hy = hands["R"]
    k = hands["k"]
    pocket = (900 + 10 * k, 930 - 300 * k)
    cord(ctx, (hx - 10 * k, hy - 10 * k), pocket, sag=-18 * k, width=9 * k, glow=1.4, bow=10 * k)
    r.radial_light(ctx, hx, hy, 260, CORD_C, 0.35)
    rain(ctx, T, n=220, a=0.33, seed=15)
    r.vignette(ctx, 0.75)


def s16(ctx, t, d, T):  # ECU: Saturday 7:10, he just checks the weather
    rect(ctx, 0, 0, W, H, "#3A4148")
    r.radial_light(ctx, 300, 200, 1400, "#AEB8C2", 0.3)
    tap = win(t, 1.8, 2.2)
    opened = t > 2.3
    phone(ctx, 960, 540, 520, 940, rot=math.radians(-4),
          screen=scr_weather() if opened else scr_lock("7:10", "SATURDAY", notif=0), glow=0.4)
    if not opened:
        circle(ctx, 1080, 860, 48, "#6FA8DC", 0.9 * tap)
    ctx.set_source_rgba(*hexc(SKIN))
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(84)
    ctx.move_to(1520, 1250)
    ctx.line_to(lerp(1300, 1100, tap), lerp(1050, 880, tap))
    ctx.stroke()
    r.vignette(ctx, 0.6)
    stamp(ctx, "SAT")


def s17(ctx, t, d, T):  # ECU: 8:52. the thumb freezes mid-flick; the cord is a hand's width
    rect(ctx, 0, 0, W, H, "#BFAF96")
    r.radial_light(ctx, 400, 100, 1500, "#FFF4DC", 0.5)
    freeze = min(t, 0.5)
    phone(ctx, 1060, 500, 480, 860, rot=math.radians(6), screen=scr_feed(freeze * 600 + 3000), glow=0.2)
    hand(ctx, 700, 900, math.radians(-30), 200, grip=0.7)
    ctx.set_source_rgba(*hexc(SKIN))
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(70)
    ctx.move_to(900, 820)
    ctx.line_to(1080, 640 - 160 * ease(freeze / 0.5))
    ctx.stroke()
    cord(ctx, (640, 960), (900, 930), sag=40, width=10, glow=1.2)
    r.caption_word(ctx, "8:52", 160, 300, size=200, color=RED, rot=-5, alpha=min(1, t / 0.15))
    r.vignette(ctx, 0.45)
    stamp(ctx, "SAT")


def terrace(ctx, x, w, roof_y, ground, door_c, win_c="#9DB0BF"):
    rect(ctx, x, roof_y, w, ground - roof_y, "#8E6E5A")
    rect(ctx, x, roof_y - 30, w, 34, "#4A3A34")
    rect(ctx, x + w * 0.12, ground - 230, w * 0.26, 230, door_c)
    rect(ctx, x + w * 0.5, ground - 230, w * 0.38, 150, win_c)
    rect(ctx, x + w * 0.15, roof_y + 50, w * 0.3, 130, win_c)
    rect(ctx, x + w * 0.55, roof_y + 50, w * 0.3, 130, win_c)
    rect(ctx, x + w - 6, roof_y, 6, ground - roof_y, "#6A5040")


def s18(ctx, t, d, T):  # WS street pushing to MS: he runs in; the moving truck is already pulling away
    ctx.save()
    zz = win(t, 1.0, d)
    cam(ctx, lerp(1.0, 1.55, zz), lerp(960, 900, zz), lerp(540, 690, zz))
    g = cairo.LinearGradient(0, 0, 0, 700)
    g.add_color_stop_rgb(0, 0.78, 0.84, 0.9)
    g.add_color_stop_rgb(1, 0.93, 0.9, 0.84)
    ctx.set_source(g)
    ctx.paint()
    for i in range(7):
        terrace(ctx, -40 + i * 290, 290, 250, 760, ["#2E4A5E", "#7A2E2E", "#3E5E3A"][i % 3])
    rect(ctx, 0, 760, W, 320, "#8A8478")
    rect(ctx, 0, 760, W, 20, "#B5AE9E")
    for i in range(5):  # long morning shadows
        x = 120 + i * 420
        ctx.set_source_rgba(0, 0, 0, 0.2)
        ctx.move_to(x, 780)
        ctx.line_to(x + 14, 780)
        ctx.line_to(x + 460, 1080)
        ctx.line_to(x + 380, 1080)
        ctx.close_path()
        ctx.fill()
        rect(ctx, x, 420, 12, 360, "#3A3A3A")
    tx = lerp(1420, 2400, win(t, 0.3, d))  # moving truck, far end, pulling away
    ctx.save()
    ctx.translate(tx, 760)
    rect(ctx, -10, -250, 330, 220, "#E9E4DA")
    rect(ctx, -110, -170, 110, 140, "#C9612C")
    rect(ctx, -90, -155, 60, 50, "#2A3A48")
    text(ctx, "MOVERS", 40, -130, 44, "#3A3A3A", font="JetBrains Mono")
    circle(ctx, -50, -30, 32, "#151515")
    circle(ctx, 250, -30, 32, "#151515")
    ctx.restore()
    run = win(t, 0.0, 3.0)
    amp = 1.0 - win(t, 2.2, 3.1)
    st = math.sin(T * 9) * amp
    x = lerp(-150, 760, 1 - (1 - run) ** 2)
    p = dict(x=x, y=1010 - 16 * abs(st), s=0.95, lean=-10 * amp, l_hip=26 * st, r_hip=-26 * st,
             l_kn=20 + 18 * st, r_kn=20 - 18 * st,
             l_sh=14 - 14 * st, l_el=-6 - 60 * amp, r_sh=-14 - 14 * st, r_el=6 + 60 * amp,
             head_turn=0.5, look_x=0.9, brow=0.8 * win(t, 2.4, 3.2), lid=0.0, mouth_open=0.28 * win(t, 2.6, 3.2),
             mouth=-0.2)
    p.update(brow=1.0 * win(t, 2.4, 3.2), mouth=-0.6 * win(t, 2.4, 3.2))
    jonah(ctx, p, T, key=(-1, -0.6), key_color="#FFF0D0", shade=0.4, rim=0.4)
    ctx.restore()
    r.vignette(ctx, 0.35)
    stamp(ctx, "SAT 10:24")


def s19(ctx, t, d, T):  # doorway POV, push-in: Dad's room, packed; Mari on the floor with the tape gun
    ctx.save()
    cam(ctx, push(t, d, 1.2, 1.55), 860, 680)
    father_room(ctx)
    motes(ctx, T, 700, 200, 1600, 900)
    box(ctx, 1180, 640, 240, 180)
    box(ctx, 1460, 700, 200, 140)
    box(ctx, 1210, 500, 200, 140, label="DAD")
    box(ctx, 360, 690, 220, 150)
    pat, hands = grouped(ctx, lambda: mari(ctx, dict(x=840, y=930, s=0.72, sit=1, slump=0.4, head_tilt=-4, look_y=0.9,
                                                       lid=0.5, brow=0.4, mouth=-0.2, l_sh=26, l_el=72, r_sh=-26, r_el=-72),
                                           T, key=(1, -0.4), key_color=SUN, shade=0.55, rim=0.7, floor_shadow=False))
    ctx.set_source(pat)
    ctx.paint()
    box(ctx, 700, 830, 330, 120, tape=True)
    (lx, ly), (rx, ry), k = hands["L"], hands["R"], hands["k"]
    tg = ((lx + rx) / 2, (ly + ry) / 2 - 10 * k)
    device(ctx)
    rect(ctx, tg[0] - 40 * k, tg[1] - 30 * k, 80 * k, 40 * k, "#C0392B")
    circle(ctx, tg[0] - 46 * k, tg[1] - 10 * k, 22 * k, "#D9C9A0")
    ctx.restore()
    repaint_around(ctx, pat, [hands["L"], hands["R"]], 28 * k)
    ctx.restore()
    door_frame(ctx, left=120, right=120, top=50)
    r.vignette(ctx, 0.5)


def s20(ctx, t, d, T):  # MCU Mari: "It's fine, Jonah." Presses the last strip of tape flat
    father_room(ctx, squares=False, window_at=(1150, 120, 520, 620))
    rect(ctx, 0, 0, W, H, "#000000", 0.15)
    press = win(t, 0.35, 0.95)
    p = dict(x=900, y=1480, s=2.0, sit=1, head_tilt=-3, look_y=0.95, look_x=-0.2, lid=0.55, brow=0.35, mouth=-0.15,
             l_sh=24, l_el=82, r_sh=lerp(-24, -12, press), r_el=lerp(-82, -66, press), mouth_open=talk(20, t))
    pat, hands = grouped(ctx, lambda: mari(ctx, p, T, key=(0.8, -0.6), key_color=SUN, shade=0.65, rim=0.9,
                                           floor_shadow=False))
    ctx.set_source(pat)
    ctx.paint()
    box(ctx, 380, 1010, 1120, 300, tape=False)
    rect(ctx, 600, 968, 600, 28, "#D9C9A0", 0.9)  # the strip of tape on the lid
    repaint_around(ctx, pat, [hands["L"], hands["R"]], 34 * hands["k"])
    r.vignette(ctx, 0.6)


def s21(ctx, t, d, T):  # over Mari's shoulder, push-in: her eyes drop to the phone in his hand; he sees it
    ctx.save()
    cam(ctx, push(t, d, 1.3, 1.5), 900, 560)
    father_room(ctx, squares=True)
    rect(ctx, 820, 160, 640, 740, "#2A2018")  # doorway he stands in
    rect(ctx, 850, 180, 580, 720, "#4A4038")
    see = win(t, 2.4, 3.3)
    p = dict(x=1140, y=930, s=0.95, facing=-1, head_turn=0.2, look_x=lerp(0.6, 0.1, see), look_y=lerp(0.1, 0.9, see),
             brow=lerp(0.4, 1.0, see), lid=0.1, mouth=lerp(-0.3, -0.8, see), r_sh=-12, r_el=-55)
    hands = jonah(ctx, p, T, key=(-1, -0.4), key_color=SUN, shade=0.55, rim=0.6)
    hx, hy = hands["R"]
    k = hands["k"]
    device(ctx)
    phone(ctx, hx, hy - 18 * k, 50 * k, 90 * k, rot=0.2, screen=scr_feed(T * 40), glow=0.6)
    ctx.restore()
    cord(ctx, (hx + 12 * k, hy + 6 * k), (hx + 8 * k, hy + 26 * k), sag=26 * k, width=3 * k)
    back_of_head(ctx, 420, 760, s=1.5, tilt=-6 * win(t, 0.5, 1.6))
    ctx.restore()
    r.vignette(ctx, 0.55)


def s22(ctx, t, d, T):  # ECU on the wrist: the cord at its shortest and thickest, a tight coil
    rect(ctx, 0, 0, W, H, "#3A2C1E")
    r.radial_light(ctx, 1500, 200, 1400, SUN, 0.35)
    ctx.save()
    z = push(t, d, 1.0, 1.15)
    cam(ctx, z, 980, 600)
    phone(ctx, 1230, 620, 260, 470, rot=math.radians(-18), screen=scr_feed(T * 30, dim=0.7), glow=0.6)
    hand(ctx, 900, 660, math.radians(-10), 220, grip=0.6)
    a = ctx.user_to_device(830, 720)
    b = ctx.user_to_device(1150, 830)
    ctx.restore()
    r.radial_light(ctx, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 700, CORD_C, 0.35 + 0.05 * math.sin(T * 2))
    coil(ctx, a, b, turns=9, amp=30 * z, width=7 * z, glow=1.1, T=T)
    r.vignette(ctx, 0.8)


def s23(ctx, t, d, T):  # silhouette WS: the doorway, the bright empty room, Mari small on the floor
    rect(ctx, 0, 0, W, H, "#F3E4C4")
    r.radial_light(ctx, 1150, 380, 900, "#FFFFFF", 0.7)
    rect(ctx, 0, 760, W, 320, "#D8C49E")
    rect(ctx, 960, 180, 380, 420, "#FFFFFF")
    for bx, by in ((1500, 690), (1600, 720), (300, 700)):
        box(ctx, bx, by, 160, 90, tape=False, shade=0.75)
    mari(ctx, dict(x=1180, y=800, s=0.38, sit=1, slump=0.4, look_y=0.9), T, silhouette=True, floor_shadow=False)
    ctx.set_source_rgba(0, 0, 0, 0.55)  # his long shadow toward camera
    ctx.move_to(700, 1050)
    ctx.line_to(820, 1050)
    ctx.line_to(980, 1080)
    ctx.line_to(560, 1080)
    ctx.close_path()
    ctx.fill()
    jonah(ctx, dict(x=760, y=1060, s=1.3, slump=0.3, head_tilt=-3, l_sh=10, r_sh=-12, r_el=-30), T, silhouette=True,
          floor_shadow=False)
    door_frame(ctx, c="#050403", left=300, right=300, top=40)
    r.vignette(ctx, 0.5)


def s24(ctx, t, d, T):  # MS: Mari lifts Dad's wind-up clock out of the last box; three slow turns
    father_room(ctx, squares=False, window_at=(1300, 140, 420, 520))
    reach = win(t, 0.4, 1.4)
    lift = win(t, 2.0, 3.0)
    join = win(t, 3.0, 3.6)
    down = reach * (1 - lift)
    p = dict(x=1080, y=1290, s=1.4, sit=1, look_y=lerp(0.9, 0.5, lift), look_x=0.2, lid=0.3, brow=0.25,
             mouth=0.1 + 0.15 * lift, head_tilt=-4 * lift,
             r_sh=lerp(-14, 30, down) if lift < 0.01 else lerp(30, -30, lift), r_el=lerp(6, -10, down) if lift < 0.01 else lerp(-10, -105, lift),
             l_sh=lerp(14, 28, join), l_el=lerp(-6, 105, join))
    pat, hands = grouped(ctx, lambda: mari(ctx, p, T, key=(-1, -0.3), key_color=SUN, shade=0.6, rim=0.7, floor_shadow=False))
    ctx.set_source(pat)
    ctx.paint()
    hx, hy = hands["R"]
    k = hands["k"]
    turns = 3 * win(t, 3.8, d - 0.3)
    in_box = lift < 0.35
    if not in_box:
        brass_clock(ctx, hx - 20 * k, hy - 30 * k, 0.55 * k, 7, 40, key=turns, glow=0.6 * lift)
    box(ctx, 820, 920, 560, 260, flaps=True, tape=False)
    if in_box and reach > 0.9 and t > 1.5:
        brass_clock(ctx, hx - 40 * k, hy - 70 * k, 0.55 * k, 7, 40, glow=0.3)
        box(ctx, 820, 920, 560, 260, flaps=False, tape=False)
    if not in_box:
        repaint_around(ctx, pat, [hands["R"], hands["L"]], 26 * k)
    r.radial_light(ctx, hx, hy, 500, "#FFC46B", 0.2 * lift)
    r.vignette(ctx, 0.6)


def s25(ctx, t, d, T):  # MCU Mari: Dad's line about the first minute, thumb on the key
    father_room(ctx, squares=False, window_at=(1250, 100, 520, 620))
    rect(ctx, 0, 0, W, H, "#000000", 0.2)
    p = dict(x=860, y=1500, s=2.0, sit=1, look_y=0.85, look_x=0.15, lid=0.35, brow=0.3, mouth=0.25, head_tilt=-4,
             r_sh=-24, r_el=-84, l_sh=24, l_el=84, mouth_open=talk(25, t))
    hands = mari(ctx, p, T, key=(-1, -0.2), key_color=SUN, shade=0.55, rim=0.7, floor_shadow=False)
    (lx, ly), (rx, ry), k = hands["L"], hands["R"], hands["k"]
    cx, cy = (lx + rx) / 2, (ly + ry) / 2 + 10 * k
    brass_clock(ctx, cx, cy, 0.62 * k, 7, 41, key=0.1, glow=0.6)
    circle(ctx, cx + 88 * k, cy - 14 * k, 14 * k, SKIN)  # thumb on the key
    r.vignette(ctx, 0.6)


def s26(ctx, t, d, T):  # ECU two hands: clock (warm, heavy) and phone (cold, light) in one frame
    rect(ctx, 0, 0, W, H, "#1A1410")
    r.radial_light(ctx, 600, 500, 1000, "#FFB45A", 0.35)
    r.radial_light(ctx, 1400, 600, 900, "#4E86C6", 0.35)
    place = win(t, 0.3, 1.8)
    leave = win(t, 2.2, 3.4)
    dip = win(t, 1.8, 2.6)
    hy = 780 + 46 * dip
    hand(ctx, 560, hy + 80, math.radians(-62), 230, grip=0.25, thumb=0.3)  # Jonah's left hand, palm up
    cy = lerp(-260, hy - 230, place) if dip == 0 else hy - 230
    brass_clock(ctx, 700, cy, 1.15, 7, 42, glow=0.4)
    my = lerp(cy - 220, -500, leave) if t > 2.2 else cy - 220
    hand(ctx, 760, my, math.radians(70), 200, sleeve=OLIVE, grip=0.4 + 0.2 * (1 - leave), sleeve_len=900)
    phone(ctx, 1330, 620, 240, 430, rot=math.radians(10), screen=scr_feed(T * 20, dim=0.8), glow=0.7)
    hand(ctx, 1500, 860, math.radians(-120), 200, grip=0.7, flip=True)
    cord(ctx, (1560, 900), (1330, 840), sag=70, width=6)
    r.vignette(ctx, 0.75)


def s27(ctx, t, d, T):  # CU Jonah: clock to phone; he locks it and lays it face down on a box
    father_room(ctx, squares=True, window_at=(1300, 120, 420, 520))
    warm = win(t, 0.0, d)
    look = win(t, 1.4, 2.2)
    put = win(t, 3.6, 4.8)
    back = win(t, 5.4, 6.4)
    p = dict(x=860, y=1900, s=2.2, look_x=lerp(-0.6, 0.6, look) * (1 - win(t, 5.0, 5.8)), look_y=0.7 - 0.6 * win(t, 5.0, 5.8),
             brow=lerp(0.4, -0.25, win(t, 3.0, 4.0)), lid=0.15, mouth=-0.1,
             l_sh=24, l_el=108,
             r_sh=lerp(-24, 34, put) if back == 0 else lerp(34, -14, back),
             r_el=lerp(-108, -40, put) if back == 0 else lerp(-40, 6, back))
    pat, hands = grouped(ctx, lambda: jonah(ctx, p, T, key=(-1, -0.3), key_color=SUN, shade=0.7 - 0.3 * warm, rim=0.7,
                                            floor_shadow=False))
    ctx.set_source(pat)
    ctx.paint()
    (lx, ly), (rx, ry), k = hands["L"], hands["R"], hands["k"]
    brass_clock(ctx, lx + 10 * k, ly - 60 * k, 0.5 * k, 7, 44, glow=0.4)
    box(ctx, 1230, 930, 560, 200, tape=True)
    face_down = t > 4.6
    if put < 1 or back == 0:
        px, py = rx + 4 * k, ry - 40 * k
    if t < 4.8:
        phone(ctx, rx + 4 * k, ry - 40 * k, 60 * k, 110 * k, rot=lerp(0.1, 1.4, put), back=face_down,
              screen=scr_lock("10:41") if t < 3.2 else None, glow=0.5 * (1 - put))
        pend = (rx + 4 * k, ry + 10 * k)
    else:
        pend = (1500, 905)
        phone(ctx, 1500, 880, 60 * k, 110 * k, rot=1.45, back=True)
    repaint_around(ctx, pat, [hands["R"]], 30 * k)
    cord(ctx, (rx - 10 * k, ry + 10 * k), pend, sag=lerp(20, 70, back) * k, width=3 * k)
    r.vignette(ctx, 0.6)


def s28(ctx, t, d, T):  # tracking MS, his flat at night: the phone to the kitchen; the cord pulls; he keeps walking
    to_k = win(t, 0.0, 2.4)
    away = win(t, 3.1, d - 0.2)
    plug = win(t, 2.3, 3.0) - win(t, 3.1, 3.7)
    pull = win(t, 4.0, 4.6) - win(t, 5.6, 6.6)
    if t < 3.1:
        jx = lerp(700, 2350, to_k)
    else:
        jx = lerp(2350, 1350, away)
    walking = (0.0 < t < 2.4) or (3.1 < t)
    amp = (1 - win(t, 2.0, 2.4)) if t < 3.1 else win(t, 3.1, 3.5)
    camx = min(max(jx, 960), 2240)
    ctx.save()
    cam(ctx, 1.0, camx, 540)
    rect(ctx, -200, 0, 3400, H, "#0B1017")
    for dx in (300, 1100, 1800):  # hallway doors
        rect(ctx, dx, 260, 260, 620, "#121A24")
        circle(ctx, dx + 220, 590, 8, "#3A4450")
    rect(ctx, 2500, 520, 700, 40, "#2A2420")  # kitchen counter
    rect(ctx, 2500, 560, 700, 520, "#1A1612")
    r.radial_light(ctx, 3020, 700, 600, LAMP, 0.4)
    circle(ctx, 3020, 700, 12, "#FFD08A")
    rect(ctx, -200, 880, 3400, 200, "#080C11")
    ctx.restore()
    ctx.save()
    cam(ctx, 1.0, camx, 540)
    wk, st = walk(T, amp=amp)
    p = dict(x=jx, y=980 - 8 * abs(st), s=1.15, head_turn=0.35 if t < 3.1 else -0.4, look_x=0.6 if t < 3.1 else -0.8,
             brow=lerp(0.0, 0.6, pull), lid=0.1, mouth=-0.3 * pull, lean=10 * pull if t > 3.1 else 0,
             l_sh=14, l_el=-6,
             r_sh=lerp(-20, 60, plug) if t < 3.7 else lerp(-14, 70, pull),
             r_el=lerp(-90, -30, plug) if t < 3.7 else lerp(6, -4, pull))
    if t < 2.3:
        p.update(r_sh=-20, r_el=-90)
    apply_walk(p, wk)
    hands = jonah(ctx, p, T, key=(1, -0.3), key_color=LAMP, shade=0.7, rim=0.6)
    phone_pos = ctx.user_to_device(2580, 515)
    ctx.restore()
    hx, hy = hands["R"]
    k = hands["k"]
    if t < 2.7:
        phone(ctx, hx + 4 * k, hy - 40 * k, 50 * k, 90 * k, rot=0.1, back=True)
        cord(ctx, (hx - 10 * k, hy + 10 * k), (hx + 10 * k, hy + 6 * k), sag=30 * k, width=3 * k)
    else:
        px, py = phone_pos
        phone(ctx, px, py - 6, 110 * k, 50 * k, back=True)
        circle(ctx, px + 70 * k, py - 6, 4, "#5BE07A")
        dist = math.hypot(px - hx, py - hy)
        width = max(1.6, min(5.0, 5.0 * 160 / max(dist, 1)))
        sag = max(0.0, 90 - dist * 0.12) * (1 - pull)
        cord(ctx, (hx, hy), (px - 40 * k, py), sag=sag, width=width, glow=1.0 + 0.3 * pull)
    r.vignette(ctx, 0.75)


def s29(ctx, t, d, T):  # insert: the clock on the bare nightstand; one wind; lamp off
    off = win(t, 2.9, 3.1)
    rect(ctx, 0, 0, W, H, "#0A0806")
    nightstand(ctx, 700, 0, W, "#2A1D14")
    r.radial_light(ctx, 500, 300, 1200, LAMP, 0.5 * (1 - off))
    brass_clock(ctx, 960, 560, 1.4, 10, 50, key=win(t, 1.0, 1.9), glow=0.5 * (1 - off), lum=off)
    inn = win(t, 0.2, 1.0) - win(t, 1.9, 2.8)
    hand(ctx, lerp(2300, 1300, inn), 560, math.radians(180), 200, grip=0.6, flip=True)
    rect(ctx, 0, 0, W, H, "#020306", 0.6 * off)
    if off:
        r.radial_light(ctx, 960, 560, 200, "#9FF0C0", 0.12 * off)
    r.vignette(ctx, 0.8)


def s30(ctx, t, d, T):  # CU 6:30: the hand gropes the nightstand, finds the clock, winds it slowly
    rect(ctx, 0, 0, W, H, "#0A1220")
    r.radial_light(ctx, 1700, 200, 1100, "#5E7EA8", 0.35)
    ctx.set_source_rgba(*hexc("#C9C2B4", 0.12))  # pillow edge, out of focus
    rrect(ctx, -120, 160, 640, 380, 120)
    ctx.fill()
    nightstand(ctx, 720, 760, W, "#1A1712")
    brass_clock(ctx, 1450, 570, 1.25, 6, 30, key=0.5 * win(t, 3.2, 6.4), glow=0.25)
    r.radial_light(ctx, 1450, 520, 400, "#9FC0E8", 0.12)
    reach = win(t, 0.4, 1.6)
    slide = win(t, 2.0, 2.8)
    hx = lerp(-200, 1000, reach) + 160 * slide
    hand(ctx, hx, 640, math.radians(-8), 190, grip=0.15 + 0.4 * slide, light=("#5E7EA8", 0.15))
    r.vignette(ctx, 0.75)
    stamp(ctx, "MON 6:30")


def s31(ctx, t, d, T):  # MS two-shot office 8:21: at his desk first; Ruth stops, a small surprised nod
    ctx.save()
    cam(ctx, push(t, d, 1.35, 1.45), 1250, 640)
    office(ctx, T, dead=False)
    inn = win(t, 0.0, 1.2)
    out = win(t, d - 1.3, d)
    rx = lerp(600, 1020, inn) + lerp(0, 900, out)
    moving = (t < 1.2) or (t > d - 1.3)
    wk, st = walk(T, freq=6.5, amp=1.0 if moving else 0.0)
    glance = win(t, 1.1, 1.5) * (1 - win(t, d - 1.5, d - 1.1))
    nod = win(t, 1.9, 2.2) - win(t, 2.2, 2.6)
    rp = dict(x=rx, y=1000 - 6 * abs(st), s=0.95, head_turn=0.6 * glance, look_x=0.9 * glance, look_y=0.25 * glance,
              slump=0.2 * nod, brow=0.1 * glance, brow_y=0.6 * win(t, 1.1, 1.4) * (1 - win(t, 1.8, 2.2)), mouth=0.45 * glance,
              r_sh=-25, r_el=-118, l_sh=14 + 5 * st, l_el=-6)
    apply_walk(rp, wk)
    hands = ruth(ctx, rp, T, key=(0.3, -1), key_color="#DFF5EC", shade=0.45, rim=0.4)
    hx, hy = hands["R"]
    k = hands["k"]
    device(ctx)
    rect(ctx, hx - 16 * k, hy - 60 * k, 32 * k, 44 * k, "#F3E9D8")
    ctx.restore()
    p = dict(x=1500, y=1150, s=1.0, sit=1, brow=0.0, lid=0.0, mouth=0.35 + 0.2 * glance, look_x=-0.7 * glance, look_y=0.1,
             l_sh=24, l_el=80, r_sh=-24, r_el=-80)
    jonah(ctx, p, T, key=(0.3, -1), key_color="#DFF5EC", shade=0.45, rim=0.4, floor_shadow=False)
    help_desk(ctx, 1500, 960, chair=False)
    ctx.restore()
    r.vignette(ctx, 0.45)
    stamp(ctx, "MON 8:21")


def flat_front(ctx, T):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.04, 0.07, 0.14)
    g.add_color_stop_rgb(1, 0.08, 0.12, 0.22)
    ctx.set_source(g)
    ctx.paint()
    rect(ctx, 0, 80, 1100, 760, "#141C2A")
    for wx, wy in ((150, 180), (450, 180), (750, 180), (150, 460), (750, 460)):
        rect(ctx, wx, wy, 180, 200, "#0A0F18")
    rect(ctx, 450, 460, 180, 200, "#E8B86A")  # the one lit window
    r.radial_light(ctx, 540, 560, 340, "#E8B86A", 0.25)
    rect(ctx, 0, 840, W, 240, "#0B0F16")
    rect(ctx, 380, 800, 360, 44, "#2A3040")  # the step
    rect(ctx, 420, 540, 280, 262, "#1E2634")  # door recess


def s32(ctx, t, d, T):  # WS dark street 4:45: the car idles outside; Mari comes out, stops on the step
    flat_front(ctx, T)
    out = win(t, 0.5, 2.4)
    wk, st = walk(T, amp=1.0 - win(t, 1.9, 2.4))
    sup = win(t, 2.8, 3.6)
    soft = win(t, 5.0, 6.0)
    p = dict(x=lerp(500, 600, out), y=820 - 6 * abs(st) * (1 - out), s=0.62, head_turn=0.5 * sup, look_x=0.9 * sup,
             brow=0.5 * sup - 0.1 * soft, lid=0.0, mouth=0.35 * soft, r_sh=24, r_el=0, l_sh=14, l_el=-6)
    apply_walk(p, wk)
    hands = mari(ctx, p, T, key=(1, -0.2), key_color="#FFE2A8", shade=0.6, rim=0.6)
    hx, hy = hands["R"]
    k = hands["k"]
    rect(ctx, hx + 6 * k, hy + 120 * k, 150 * k, 200 * k, "#6A2A2A")  # suitcase
    ctx.set_source_rgba(*hexc("#20242A"))
    ctx.set_line_width(8 * k)
    ctx.move_to(hx, hy)
    ctx.line_to(hx + 60 * k, hy + 120 * k)
    ctx.stroke()
    headlight_beam(ctx, 1170, 790, 900, a=0.35, spread=150)
    car(ctx, 1460, 900, s=0.95, facing=-1, T=T)
    r.radial_light(ctx, 1180, 790, 160, "#FFF2C8", 0.6)
    for i in range(3):  # exhaust
        ph = (T * 0.6 + i / 3) % 1
        circle(ctx, 1770 + 80 * ph, 860 - 40 * ph, 20 + 40 * ph, "#9FB0C8", 0.12 * (1 - ph))
    r.vignette(ctx, 0.7)
    stamp(ctx, "SUN 4:45")


def s34(ctx, t, d, T):  # MCU Jonah leaning out of the car window: "Dad's clock. It's very loud."
    rect(ctx, 0, 0, W, H, "#0A1020")
    r.radial_light(ctx, 1600, 300, 1000, "#2A3E66", 0.4)
    rect(ctx, 300, 120, 1400, 760, "#1C2433")  # car interior beyond the window
    r.radial_light(ctx, 980, 700, 700, "#FFB45A", 0.25)
    shrug = win(t, 1.4, 2.0) - win(t, 2.0, 2.6)
    p = dict(x=980, y=1950 - 16 * shrug, s=2.4, head_tilt=-4 + 4 * shrug, brow=0.1 + 0.3 * shrug, brow_y=0.4 * shrug, lid=0.15,
             mouth=0.35, look_x=-0.3, head_turn=-0.15, mouth_open=talk(34, t), l_sh=40, l_el=30)
    jonah(ctx, p, T, key=(0.6, 0.5), key_color="#FFB45A", shade=0.4, rim=0.7, floor_shadow=False)
    ctx.set_source_rgba(*hexc("#5E646A"))  # door panel and window frame
    ctx.rectangle(0, 860, W, 220)
    ctx.fill()
    rect(ctx, 0, 850, W, 18, "#8A9096")
    rect(ctx, 240, 60, 70, 800, "#4A5056")
    rect(ctx, 240, 40, 1500, 60, "#4A5056")
    r.radial_light(ctx, 1200, 1000, 700, "#FFB45A", 0.2)
    r.vignette(ctx, 0.65)


def s35(ctx, t, d, T):  # airport curb at dawn: the hug, both hands free; ECU: the cord hair-thin and slack
    cut = d * 0.6
    if t < cut:
        g = cairo.LinearGradient(0, 0, 0, H)
        g.add_color_stop_rgb(0, 0.42, 0.5, 0.66)
        g.add_color_stop_rgb(0.55, 0.98, 0.72, 0.46)
        g.add_color_stop_rgb(1, 0.55, 0.42, 0.36)
        ctx.set_source(g)
        ctx.paint()
        r.radial_light(ctx, 1500, 520, 900, "#FFD58A", 0.5)
        rect(ctx, 0, 220, W, 520, "#2E3440", 0.85)  # terminal glass
        for gx in range(0, W, 160):
            rect(ctx, gx, 220, 10, 520, "#1A1E26")
        text(ctx, "DEPARTURES", 120, 200, 60, "#F3E9D8", 0.8, font="JetBrains Mono")
        rect(ctx, 0, 740, W, 40, "#9A9088")
        rect(ctx, 0, 780, W, 300, "#4A4440")
        car(ctx, 1660, 900, s=0.8, facing=-1, lights=0.0)
        rect(ctx, 1150, 690, 130, 190, "#6A2A2A")
        jp = dict(x=860, y=1000, s=1.02, eye_open=0.05, lid=0.0, brow=-0.1, mouth=0.25, head_tilt=6,
                  l_sh=-40, l_el=135, r_sh=40, r_el=-135)
        hands = jonah(ctx, jp, T, key=(1, -0.3), key_color="#FFD58A", shade=0.5, rim=0.7)
        back_of_head(ctx, 800, 600, s=0.7, tilt=-10, light="#FFD58A")
        k = hands["k"]
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for nm, ex in (("L", 860 - 146 * 1.02), ("R", 860 + 146 * 1.02)):
            hx, hy = hands[nm]
            ctx.set_source_rgba(*hexc(r.JONAH["hoodie"]))
            ctx.set_line_width(40 * k)
            ctx.move_to(ex, 1000 - 405 * 1.02)
            ctx.line_to(hx, hy)
            ctx.stroke()
            circle(ctx, hx, hy, 24 * k, SKIN)
        r.vignette(ctx, 0.5)
        return
    rect(ctx, 0, 0, W, H, OLIVE)
    ctx.set_source_rgba(0, 0, 0, 0.12)  # knit
    ctx.set_line_width(5)
    for y in range(0, H + 40, 36):
        for x in range(0, W, 40):
            ctx.move_to(x, y)
            ctx.line_to(x + 20, y + 20)
            ctx.line_to(x + 40, y)
    ctx.stroke()
    r.radial_light(ctx, 1500, 200, 1400, "#FFD58A", 0.35)
    tt = t - cut
    hand(ctx, 900, 520, math.radians(-10), 260, grip=0.2, light=("#FFD58A", 0.12))
    cord(ctx, (700, 600), (1300, 1150), sag=260 + 6 * math.sin(tt * 1.2), width=1.6, glow=0.55)
    r.vignette(ctx, 0.6)


def s36(ctx, t, d, T):  # CU eyes to lens, warm dawn, still
    g = cairo.LinearGradient(0, 0, W, H)
    g.add_color_stop_rgb(0, 0.95, 0.72, 0.45)
    g.add_color_stop_rgb(1, 0.3, 0.3, 0.38)
    ctx.set_source(g)
    ctx.paint()
    for gx in range(0, W, 220):
        rect(ctx, gx, 0, 18, H, "#000000", 0.12)
    ctx.save()
    cam(ctx, push(t, d, 1.0, 1.06), 960, 500)
    p = dict(x=960, y=2330, s=2.9, brow=-0.15, lid=0.05, mouth=0.2, look_x=0.0, look_y=0.0)
    jonah(ctx, p, T, key=(-1, -0.5), key_color="#FFD58A", floor_shadow=False, shade=0.45, rim=0.85)
    ctx.restore()
    r.vignette(ctx, 0.55)
    counter(ctx, 1)


def s37(ctx, t, d, T):  # end card: kitchen at night, phone charging; the clock through the bedroom door
    rect(ctx, 0, 0, W, H, "#0A0D12")
    rect(ctx, 160, 220, 360, 700, "#151A22")  # bedroom doorway
    rect(ctx, 180, 240, 320, 680, "#0E1116")
    rect(ctx, 220, 700, 240, 220, "#1C1610")
    brass_clock(ctx, 340, 630, 0.42, 6, 25, glow=0.35, lum=0.6)
    rect(ctx, 700, 0, W - 700, 200, "#11161C")  # cabinets
    rect(ctx, 700, 700, W - 700, 40, "#2A2420")  # counter
    rect(ctx, 700, 740, W - 700, 340, "#15120F")
    rect(ctx, 1500, 560, 60, 80, "#E8E4DC", 0.6)  # wall socket
    phone(ctx, 1200, 690, 200, 70, back=True)
    ctx.set_source_rgba(0.92, 0.92, 0.9, 0.85)  # real charging cable
    ctx.set_line_width(5)
    ctx.move_to(1300, 690)
    ctx.curve_to(1400, 720, 1480, 680, 1530, 610)
    ctx.stroke()
    circle(ctx, 1280, 690, 5, "#5BE07A")
    circle(ctx, 1760, 640, 14, "#FFD08A")  # nightlight
    r.radial_light(ctx, 1760, 640, 1100, LAMP, 0.45)
    r.radial_light(ctx, 1200, 690, 260, "#8CC8FF", 0.12)
    r.radial_light(ctx, 340, 630, 300, "#FFC46B", 0.2)
    r.vignette(ctx, 0.5)
    fade = win(t, d - 1.5, d)
    rect(ctx, 0, 0, W, H, "#000000", fade)



# ---------------------------------------------------------------- v2 shots (launch cut, after the independent review)
def counter(ctx, value, pop=0.0, a=1.0):
    """series counter, bottom-right, same place and style in every film: PROMISES KEPT n"""
    if a <= 0:
        return
    ctx.save()
    ctx.select_font_face("JetBrains Mono", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(30)
    lab = "PROMISES KEPT"
    lw = ctx.text_extents(lab).width
    x1, y0 = W - 96, 958
    bw = lw + 150
    ctx.set_source_rgba(0, 0, 0, 0.45 * a)
    rrect(ctx, x1 - bw, y0, bw, 80, 10)
    ctx.fill()
    ctx.set_source_rgba(*hexc(CREAM, 0.85 * a))
    ctx.move_to(x1 - bw + 24, y0 + 51)
    ctx.show_text(lab)
    sc = 1.0 + 0.45 * math.sin(math.pi * min(1.0, pop)) if 0 < pop < 1 else 1.0
    ctx.set_font_size(58 * sc)
    num = str(value)
    ext = ctx.text_extents(num)
    ctx.set_source_rgba(*hexc(NOTE if pop > 0 else CREAM, a))
    ctx.move_to(x1 - 62 - ext.width / 2, y0 + 40 + ext.height / 2)
    ctx.show_text(num)
    ctx.restore()


def hook_pillow(ctx, t, d, T, eyes=0.04):  # CU side, on the pillow: eyes shut, face lit by the phone, thumb already scrolling
    rect(ctx, 0, 0, W, H, "#0E1622")
    r.radial_light(ctx, 300, 120, 1100, "#3A5578", 0.35)  # pre-dawn window spill
    ctx.save()
    cam(ctx, push(t, d, 1.0, 1.1), 900, 560)
    ctx.set_source_rgba(*hexc("#B9C3CF"))  # pillow
    rrect(ctx, 120, 300, 1000, 470, 140)
    ctx.fill()
    ctx.set_source_rgba(*hexc("#8D99A8"))
    rrect(ctx, 120, 640, 1000, 130, 60)
    ctx.fill()
    rect(ctx, -200, 760, W + 400, 600, "#2F4A66")  # mattress / sheet
    ctx.save()
    ctx.translate(2650, 640)
    ctx.rotate(-math.pi / 2)
    pose = dict(x=0, y=0, s=2.9, eye_open=eyes, lid=0.0 if eyes < 0.5 else 0.15, brow=0.15 if eyes < 0.5 else -0.1,
                 look_x=0.0 if eyes < 0.5 else 0.9, look_y=0.0 if eyes < 0.5 else 0.5, mouth=-0.05, head_tilt=-4,
                r_sh=-34, r_el=-118, l_sh=20, l_el=40)
    hands = jonah(ctx, pose, T, key=(1.0, -0.2), key_color="#8CC8FF", key_strength=0.45, floor_shadow=False,
                  shade=0.45, rim=0.6)
    ctx.restore()
    ctx.set_source_rgba(*hexc("#3E5F80"))  # duvet over the shoulder and body
    ctx.move_to(1380, -100)
    ctx.curve_to(1300, 300, 1420, 700, 1340, 1300)
    ctx.line_to(2600, 1300)
    ctx.line_to(2600, -100)
    ctx.close_path()
    ctx.fill()
    ctx.set_source_rgba(*hexc("#4E7396", 0.8))
    ctx.set_line_width(10)
    ctx.move_to(1380, -100)
    ctx.curve_to(1300, 300, 1420, 700, 1340, 1300)
    ctx.stroke()
    ctx.restore()
    hx, hy = hands["R"]
    k = hands["k"]
    px, py = hx + 30 * k, hy - 10 * k
    r.radial_light(ctx, px - 120 * k, py, 700, "#7FB8FF", 0.3)  # the phone lights his face
    phone(ctx, px, py, 70 * k, 125 * k, rot=-math.pi / 2 + 0.25, back=True)
    flick = (T * 0.9) % 1.0
    th = ease(min(1, flick / 0.3))
    ctx.set_source_rgba(*hexc(SKIN))
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(14 * k)
    ctx.move_to(hx + 4 * k, hy + 14 * k)
    ctx.line_to(hx + (22 - 26 * th) * k, hy - (12 + 4 * th) * k)
    ctx.stroke()
    r.vignette(ctx, 0.6)


def react_room(ctx, z, warm=0.0):
    father_room(ctx, squares=True, window_at=(1320, 100, 460, 600))
    rect(ctx, 0, 0, W, H, "#000000", 0.12)


def react_hurt(ctx, t, d, T):  # CU Jonah: "It's fine, Jonah." lands; his face falls
    ctx.save()
    cam(ctx, push(t, d, 1.0, 1.1), 960, 520)
    react_room(ctx, 1.0)
    fall = win(t, 0.5, 1.4)
    down = win(t, 2.2, 3.0)
    p = dict(x=900, y=2250, s=2.8, head_tilt=lerp(0, -5, fall), brow=lerp(0.2, 1.0, fall), lid=lerp(0.05, 0.35, fall),
             mouth=lerp(-0.1, -0.85, fall), mouth_open=0.08 * fall, look_x=lerp(0.5, 0.35, fall), look_y=lerp(0.1, 0.75, down))
    p = r.sag(p, win(t, 0.4, 1.2))
    hands = jonah(ctx, p, T, key=(1, -0.4), key_color=SUN, floor_shadow=False, shade=0.6, rim=0.8)
    hx, hy = hands["R"]
    k = hands["k"]
    ctx.restore()
    r.vignette(ctx, 0.55)


def react_shame(ctx, t, d, T):  # CU Jonah, eyes down: he just reached, until the morning was gone
    ctx.save()
    cam(ctx, push(t, d, 1.05, 1.18), 1000, 500)
    react_room(ctx, 1.0)
    rect(ctx, 0, 0, W, H, "#1A1208", 0.1)
    drop = win(t, 0.4, 2.0)
    close = win(t, d - 1.8, d - 0.9)
    p = dict(x=1060, y=2250, s=2.8, facing=-1, head_tilt=lerp(2, 7, drop), brow=0.85, lid=lerp(0.4, 0.6, drop),
             eye_open=lerp(1.0, 0.1, close), mouth=-0.75, look_y=lerp(0.6, 1.0, drop), look_x=-0.2)
    p = r.sag(p, 0.6 + 0.4 * drop)
    jonah(ctx, p, T, key=(-1, -0.4), key_color=SUN, floor_shadow=False, shade=0.65, rim=0.75)
    ctx.restore()
    r.vignette(ctx, 0.6)


def door_front(ctx, T, door_open=1.0):
    """Mari's front door at blue hour: brick facade lit by a warm porch lamp, the hall light through the door."""
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.17, 0.24, 0.38)
    g.add_color_stop_rgb(1, 0.30, 0.36, 0.50)
    ctx.set_source(g)
    ctx.paint()
    rect(ctx, 0, 0, W, 900, "#6A4A3C")  # brick facade
    ctx.set_source_rgba(0, 0, 0, 0.12)
    ctx.set_line_width(3)
    for y in range(0, 900, 44):
        ctx.move_to(0, y)
        ctx.line_to(W, y)
        for x in range((y // 44) % 2 * 60, W, 120):
            ctx.move_to(x, y)
            ctx.line_to(x, y + 44)
    ctx.stroke()
    rect(ctx, 1300, 160, 380, 300, "#2A3550")  # front window, blue hour reflection
    rect(ctx, 1300, 160, 380, 300, "#8FA6C8", 0.25)
    rect(ctx, 1480, 160, 12, 300, "#3A2A22")
    rect(ctx, 620, 180, 500, 740, "#2A1C16")  # door surround
    ctx.set_source_rgba(*hexc("#FFE2A8"))  # warm hall light
    ctx.rectangle(650, 210, 440, 710)
    ctx.fill()
    r.radial_light(ctx, 870, 560, 600, "#FFD08A", 0.5)
    rect(ctx, 650, 210, 440 * (1 - 0.82 * door_open), 710, "#2E4A5E")  # the door, swung in
    rect(ctx, 0, 900, W, 180, "#5E5A56")  # pavement
    rect(ctx, 560, 900, 620, 40, "#8A8580")  # step
    circle(ctx, 560, 300, 26, "#FFE9B8")  # porch lamp
    r.radial_light(ctx, 560, 300, 900, "#FFC46B", 0.55)


def door_445(ctx, t, d, T):  # MS her front door: she opens it with her suitcase; Jonah is already on the step
    ctx.save()
    cam(ctx, push(t, d, 1.0, 1.12), 960, 560)
    op = win(t, 0.3, 1.2)
    door_front(ctx, T, door_open=op)
    out = win(t, 1.2, 2.4)
    sup = win(t, 2.4, 3.0)
    p = dict(x=lerp(820, 860, out), y=915, s=0.92, head_turn=0.5 * sup, look_x=0.9 * sup,
             brow=0.25 * sup, brow_y=0.7 * sup, lid=0.0, mouth=lerp(0.0, 0.25, sup), mouth_open=0.25 * sup * (1 - win(t, 3.6, 4.4)),
             r_sh=24, r_el=0, l_sh=14, l_el=-6)
    hands = mari(ctx, p, T, key=(-1, -0.4), key_color="#FFE2A8", shade=0.45, rim=0.6, floor_shadow=False)
    hx, hy = hands["R"]
    k = hands["k"]
    device(ctx)
    rect(ctx, hx + 6 * k, hy + 120 * k, 150 * k, 200 * k, "#6A2A2A")  # suitcase
    ctx.set_source_rgba(*hexc("#20242A"))
    ctx.set_line_width(8 * k)
    ctx.move_to(hx, hy)
    ctx.line_to(hx + 60 * k, hy + 120 * k)
    ctx.stroke()
    ctx.restore()
    jp = dict(x=1340, y=1010, s=1.02, facing=-1, head_turn=-0.4, look_x=-0.8, brow=0.1, lid=0.0, mouth=0.4,
              l_sh=14, l_el=-6, r_sh=-14, r_el=6)
    jonah(ctx, jp, T, key=(-1, -0.4), key_color="#FFD08A", shade=0.5, rim=0.6)
    ctx.restore()
    r.vignette(ctx, 0.5)
    stamp(ctx, "FRI 4:45")
    counter(ctx, 0, a=win(t, 0.8, 1.4))


def s33(ctx, t, d, T):  # MCU Mari: "You're early." half-laugh, eyes wet
    ctx.save()
    cam(ctx, 1.6, 860, 470)
    door_front(ctx, T)
    ctx.restore()
    rect(ctx, 0, 0, W, H, "#000000", 0.1)
    p = dict(x=900, y=1700, s=2.0, brow=0.45, brow_y=0.35, lid=0.2, mouth=0.6, look_x=0.4, head_turn=0.2, head_tilt=4,
             r_sh=22, r_el=0, mouth_open=talk(33, t))
    mari(ctx, p, T, key=(-1, -0.3), key_color="#FFE2A8", shade=0.5, rim=0.8, floor_shadow=False)
    r.vignette(ctx, 0.55)
    counter(ctx, 0)


def jonah_door(ctx, t, d, T):  # MCU Jonah on her step: "Dad's clock. It's very loud."
    ctx.save()
    cam(ctx, 1.5, 1150, 520)
    door_front(ctx, T)
    ctx.restore()
    rect(ctx, 0, 0, W, H, "#0A1020", 0.25)
    shrug = win(t, 1.4, 2.0) - win(t, 2.0, 2.6)
    p = dict(x=1000, y=2000 - 16 * shrug, s=2.4, head_tilt=-4 + 4 * shrug, brow=-0.1 + 0.4 * shrug, brow_y=0.4 * shrug,
             lid=0.1, mouth=0.55, look_x=-0.35, head_turn=-0.15, mouth_open=talk(0, t), l_sh=14, l_el=-6)
    jonah(ctx, p, T, key=(-1, -0.3), key_color="#FFD08A", shade=0.45, rim=0.8, floor_shadow=False)
    r.vignette(ctx, 0.55)
    counter(ctx, 0)


def taxi_hug_v2(ctx, t, d, T):  # MS at the taxi, dawn: a real hug, his hands on her back, no phone
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.45, 0.55, 0.72)
    g.add_color_stop_rgb(0.6, 0.98, 0.76, 0.52)
    g.add_color_stop_rgb(1, 0.6, 0.5, 0.45)
    ctx.set_source(g)
    ctx.paint()
    ctx.save()
    cam(ctx, push(t, d, 1.0, 1.1), 960, 560)
    for i in range(6):  # terraced street, warm dawn
        terrace(ctx, -120 + i * 380, 380, 120, 760, ["#2E4A5E", "#7A2E2E", "#3E5E3A"][i % 3], win_c="#FFD8A0")
    r.radial_light(ctx, 1500, 300, 1100, "#FFD58A", 0.45)
    rect(ctx, 0, 760, W, 40, "#9C968E")  # grey curb
    rect(ctx, 0, 800, W, 300, "#6E6A66")
    car(ctx, 1560, 930, s=1.15, facing=-1, lights=0.6, body="#E8B84A", T=T)
    ctx.save()  # roof sign
    ctx.translate(1560, 930)
    ctx.scale(1.15, 1.15)
    rect(ctx, -60, -335, 120, 40, "#F3E9D8")
    ctext(ctx, "TAXI", 0, -304, 30, "#2A2A2A")
    ctx.restore()
    rect(ctx, 1830, 760, 150, 200, "#6A2A2A")  # her suitcase by the boot
    # Jonah faces camera, Mari's back to camera
    jp = dict(x=1000, y=1820, s=1.85, eye_open=lerp(1.0, 0.05, win(t, 0.8, 1.6)), lid=0.0, brow=0.2, mouth=0.55,
              head_tilt=lerp(0, 8, win(t, 0.6, 1.6)), l_sh=14, l_el=-6, r_sh=-14, r_el=6)
    jonah(ctx, jp, T, key=(1, -0.4), key_color="#FFD58A", floor_shadow=False, shade=0.45, rim=0.8)
    back_of_head(ctx, 880, 820, s=1.05, tilt=-12, light="#FFD58A")
    # his forearms come round her sides; both hands flat on her back
    for side in (-1, 1):
        sx = 880 + side * 280
        hx_, hy_ = 880 + side * 110, 1010 + (20 if side > 0 else -20)
        ctx.set_source_rgba(*hexc(r.JONAH["hoodie"]))
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_width(62)
        ctx.move_to(sx, 1000)
        ctx.line_to(hx_ + side * 40, hy_)
        ctx.stroke()
        hand(ctx, hx_ + side * 40, hy_, math.pi if side > 0 else 0.0, 70, sleeve=None, grip=0.1, forearm=0.4)
    ctx.restore()
    r.vignette(ctx, 0.45)
    tick = win(t, 2.6, 3.2)
    counter(ctx, 1 if t > 2.9 else 0, pop=tick if 0 < tick < 1 else 0.0)


def end_card(ctx, t, d, T):  # end card, lit: the clock on the nightstand at dawn; channel name
    g = cairo.LinearGradient(0, 0, W, H)
    g.add_color_stop_rgb(0, 0.98, 0.84, 0.62)
    g.add_color_stop_rgb(1, 0.72, 0.5, 0.36)
    ctx.set_source(g)
    ctx.paint()
    r.radial_light(ctx, 520, 360, 900, "#FFF1D0", 0.6)
    rect(ctx, 0, 760, W, 320, "#5A3E2C")  # nightstand top
    rect(ctx, 0, 760, W, 14, "#7A5A40")
    brass_clock(ctx, 470, 600, 1.0, 6, 30, key=0.3 * win(t, 0.5, 2.5), glow=0.4)
    ctx.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    a = win(t, 0.2, 0.9)
    ctx.set_font_size(130)
    ctx.set_source_rgba(*hexc("#2A1A10", a))
    ctx.move_to(120, 250)
    ctx.show_text("STARTING MONDAY")
    ctx.set_font_size(84)
    ctx.set_source_rgba(*hexc("#6A3A1A", a))
    ctx.move_to(126, 360)
    ctx.show_text("FILMS")
    rect(ctx, 126, 390, 420, 18, NOTE, a)
    counter(ctx, 1, a=a)
    fade = win(t, d - 0.8, d)
    rect(ctx, 0, 0, W, H, "#000000", fade)


# ---------------------------------------------------------------- v3 shots (review round 2)
def hook_snap(ctx, t, d, T):  # first image, hard cut: the blue cord snaps a notch tight around his wrist
    rect(ctx, 0, 0, W, H, "#050A12")
    snap = 0.55
    k_ = win(t, snap, snap + 0.12)
    z = lerp(1.12, 1.3, ease(t / d)) + 0.04 * math.exp(-max(0.0, t - snap) * 9) * (t > snap)
    shake = 6 * math.exp(-max(0.0, t - snap) * 12) * math.sin(t * 90) * (t > snap)
    ctx.save()
    cam(ctx, z, 980 + shake, 600)
    r.radial_light(ctx, 1150, 560, 1000, "#2F6FC0", 0.45)
    phone(ctx, 1220, 560, 300, 540, rot=math.radians(-8), screen=scr_feed(30 * t + 200 * win(t, snap - 0.3, snap)), glow=0.9)
    hand(ctx, 930, 640, math.radians(-14), 210, grip=0.65, light=("#7FB2E5", 0.35))
    ctx.set_source_rgba(*hexc(SKIN))  # thumb mid-flick
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(46)
    ctx.move_to(1030, 600)
    ctx.line_to(1180, 650 - 120 * win(t, snap - 0.3, snap))
    ctx.stroke()
    a = ctx.user_to_device(760, 660)   # wrist ring centre
    b = ctx.user_to_device(1240, 830)  # phone port
    zz = math.hypot(*ctx.user_to_device_distance(1.0, 0.0))
    ctx.restore()
    ring_ry = lerp(128, 98, k_) * zz
    ring_rx = lerp(44, 34, k_) * zz
    flash = math.exp(-max(0.0, t - snap) * 6) * (t > snap)
    for i, (wd, al) in enumerate(((26, 0.18), (14, 0.35), (6, 1.0))):
        ctx.save()
        ctx.translate(*a)
        ctx.scale(ring_rx, ring_ry)
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.restore()
        ctx.set_source_rgba(*hexc(CORD_C if i < 2 else CORD_CORE, min(1.0, al * (1 + flash))))
        ctx.set_line_width((wd + 10 * flash) * zz)
        ctx.stroke()
    cord(ctx, (a[0] + ring_rx * 0.6, a[1] + ring_ry * 0.75), b, sag=lerp(220, 120, k_) * zz, width=6 * zz,
         glow=1.0 + 0.8 * flash)
    rect(ctx, 0, 0, W, H, "#9FD0FF", 0.18 * flash)
    r.vignette(ctx, 0.7)


def hook_face(ctx, t, d, T):  # CU on the pillow, eyes OPEN, face lit by the phone, thumb scrolling
    hook_pillow(ctx, t, d, T, eyes=1.0)


def dad_insert(ctx, t, d, T):  # the stake, shown: Dad's room, boxes, sun, his clock face-up on the top box
    ctx.save()
    cam(ctx, push(t, d, 1.0, 1.08), 960, 560)
    father_room(ctx, squares=True, window_at=(1240, 140, 420, 520))
    box(ctx, 260, 700, 420, 260, tape=True, label="DAD")
    box(ctx, 330, 520, 300, 190, tape=False, flaps=True)
    box(ctx, 1500, 760, 360, 220, tape=True)
    box(ctx, 900, 820, 300, 160, tape=True, label="BOOKS")
    motes(ctx, T, 1100, 200, 1800, 900, n=50)
    ctx.restore()
    r.vignette(ctx, 0.45)


def _hug_arm(ctx, sh, hand_pt, elbow_bias, w, sleeve=None, skin=SKIN, hand_size=64, ang=None):
    """two-segment arm overlay: shoulder -> elbow -> hand, hoodie sleeve, mitten hand flat on a back."""
    sleeve = sleeve or r.JONAH["hoodie"]
    ex = (sh[0] + hand_pt[0]) / 2 + elbow_bias[0]
    ey = (sh[1] + hand_pt[1]) / 2 + elbow_bias[1]
    ctx.set_source_rgba(*hexc(sleeve))
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_width(w)
    ctx.move_to(*sh)
    ctx.curve_to(ex, ey, ex, ey, hand_pt[0], hand_pt[1])
    ctx.stroke()
    a = ang if ang is not None else math.atan2(hand_pt[1] - ey, hand_pt[0] - ex)
    hand(ctx, hand_pt[0], hand_pt[1], a, hand_size, skin=skin, sleeve=None, grip=0.05, forearm=0.35)


def taxi_hug(ctx, t, d, T):  # v3: a real animated hug. A: the approach (both faces); B: the wrap, squeeze, settle
    CUT = 2.0
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.45, 0.55, 0.72)
    g.add_color_stop_rgb(0.6, 0.98, 0.76, 0.52)
    g.add_color_stop_rgb(1, 0.6, 0.5, 0.45)
    ctx.set_source(g)
    ctx.paint()
    if t < CUT:  # A: medium-wide, profile-ish: he walks in, she turns and steps to him, arms opening
        ctx.save()
        cam(ctx, 1.0, 960, 560)
        plate(ctx, "street", blur=2)
        rect(ctx, 0, 0, W, H, "#F2C890", 0.15)
        r.radial_light(ctx, 1500, 300, 1100, "#FFD58A", 0.45)
        car(ctx, 1640, 930, s=1.15, facing=-1, lights=0.6, body="#E8B84A", T=T)
        rect(ctx, 1880, 760, 150, 200, "#6A2A2A")
        arrive = win(t, 0.0, 1.5)
        amp = 1.0 - win(t, 1.0, 1.5)
        wk, st = walk(T, amp=amp, freq=7.5)
        openA = win(t, 1.1, CUT)
        jp = dict(x=lerp(1350, 1060, arrive), y=1010 - 8 * abs(st), s=1.05, facing=-1, head_turn=0.55, look_x=0.9,
                  brow=0.3, brow_y=0.3, mouth=0.5, l_sh=lerp(14, 70, openA), l_el=lerp(-6, 40, openA),
                  r_sh=lerp(-14, 30, openA), r_el=lerp(6, 50, openA))
        apply_walk(jp, wk)
        jonah(ctx, jp, T, key=(1, -0.4), key_color="#FFD58A", shade=0.45, rim=0.7)
        step = win(t, 0.8, 1.6)
        mp = dict(x=lerp(700, 790, step), y=1030 - 6 * math.sin(math.pi * step), s=0.95, head_turn=lerp(0.1, 0.6, step),
                  look_x=0.9, brow=0.45, brow_y=0.4, lid=0.1, mouth=0.6, eye_open=1.0,
                  l_sh=lerp(14, 30, openA), l_el=lerp(-6, -50, openA), r_sh=lerp(-14, -70, openA), r_el=lerp(6, -40, openA))
        mari(ctx, mp, T, key=(1, -0.4), key_color="#FFE2A8", shade=0.5, rim=0.6)
        ctx.restore()
        r.vignette(ctx, 0.45)
        counter(ctx, 0)
        return
    u = t - CUT
    wrap = win(u, 0.0, 0.7)
    squeeze = win(u, 0.7, 1.05) - 0.6 * win(u, 1.05, 1.6)   # compress, then settle at 40 %
    sway = math.sin(u * 1.6) * win(u, 1.4, 2.2)
    ctx.save()
    cam(ctx, 1.0 + 0.04 * win(u, 0, d - CUT), 960, 560)
    for i in range(6):
        terrace(ctx, -400 + i * 500, 500, -60, 900, ["#2E4A5E", "#7A2E2E", "#3E5E3A"][i % 3], win_c="#FFD8A0")
    r.radial_light(ctx, 1500, 260, 1300, "#FFD58A", 0.5)
    rect(ctx, 0, 0, W, H, "#F2C890", 0.18)  # soft, out-of-focus dawn behind them
    ctx.restore()
    ctx.save()
    ctx.translate(960, 1080)
    ctx.rotate(math.radians(0.8 * sway))
    ctx.scale(1.0 - 0.025 * squeeze, 1.0 + 0.012 * squeeze)
    ctx.translate(-960, -1080)
    # Jonah, facing camera, beside her head (never behind it); eyes close as he squeezes
    close = win(u, 0.5, 1.3)
    jp = dict(x=1170 - 25 * wrap, y=1500 + 12 * squeeze, s=1.6, head_tilt=lerp(0, 10, wrap) + 3 * squeeze,
              head_turn=-0.2, eye_open=lerp(1.0, 0.05, close), brow=lerp(0.4, 0.55, close), brow_y=0.3,
              mouth=lerp(0.3, 0.7, close), lid=0.0, look_x=-0.5,
              l_sh=lerp(14, -25, wrap), l_el=-10, r_sh=lerp(-14, -40, wrap), r_el=lerp(6, -20, wrap))
    jonah(ctx, jp, T, key=(1, -0.4), key_color="#FFD58A", floor_shadow=False, shade=0.45, rim=0.85)
    # Mari, back to camera and closer to it, lower-left; her head leans in toward his shoulder
    mx, my = 790 + 24 * wrap, 770 + 10 * squeeze
    back_of_head(ctx, mx, my, s=2.2, tilt=lerp(-2, -12, wrap) - 4 * squeeze, light="#FFD58A")
    # his forearms come round her back from both sides: hands flat on her back, pressing in on the squeeze
    l_edge, r_edge = (mx - 360, 1030), (mx + 440, 915)
    l_open, r_open = (mx - 560, 800), (mx + 560, 760)
    l_back = (mx - 160 + 22 * squeeze, 990)
    r_back = (mx + 150 - 22 * squeeze, 955)
    lh = (lerp(l_open[0], l_back[0], wrap), lerp(l_open[1], l_back[1], wrap))
    rh = (lerp(r_open[0], r_back[0], wrap), lerp(r_open[1], r_back[1], wrap))
    _hug_arm(ctx, l_edge, lh, (0, -40 * (1 - wrap)), 62, hand_size=70, ang=lerp(-0.9, 0.05, wrap))
    _hug_arm(ctx, r_edge, rh, (0, -40 * (1 - wrap)), 62, hand_size=70,
             ang=lerp(math.pi + 0.9, math.pi - 0.1, wrap))
    ctx.restore()
    r.vignette(ctx, 0.45)
    tick = win(t, 3.4, 4.0)
    counter(ctx, 1 if t > 3.7 else 0, pop=tick if 0 < tick < 1 else 0.0)


# ---------------------------------------------------------------- v4: painted master plates (local SDXL, one per set)
PLATE_DIR = os.path.join(PILOT, "plates")
PLATE_CFG = {}   # name -> dict(file, flip, scale, dx, dy, bright, tint, tint_a); filled from plates/plates.json
_PLATE_CACHE = {}


def _load_plate_cfg():
    import json
    f = os.path.join(PLATE_DIR, "plates.json")
    if os.path.exists(f):
        PLATE_CFG.update(json.load(open(f)))


_load_plate_cfg()


def _plate_surface(name, blur=0):
    key = (name, blur)
    if key in _PLATE_CACHE:
        return _PLATE_CACHE[key]
    from PIL import Image, ImageFilter, ImageEnhance
    cfg = PLATE_CFG[name]
    im = Image.open(os.path.join(PLATE_DIR, cfg["file"])).convert("RGB")
    if cfg.get("flip"):
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    ow, oh = int(W * 1.12), int(H * 1.12)
    im = im.resize((ow, oh), Image.LANCZOS)
    if cfg.get("bright", 1.0) != 1.0:
        im = ImageEnhance.Brightness(im).enhance(cfg["bright"])
    if cfg.get("sat", 1.0) != 1.0:
        im = ImageEnhance.Color(im).enhance(cfg["sat"])
    if cfg.get("tint"):
        tint = Image.new("RGB", im.size, cfg["tint"])
        im = Image.blend(im, tint, cfg.get("tint_a", 0.15))
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    a = np.asarray(im, np.uint8)
    bgra = np.zeros((oh, ow, 4), np.uint8)
    bgra[..., 0], bgra[..., 1], bgra[..., 2], bgra[..., 3] = a[..., 2], a[..., 1], a[..., 0], 255
    surf = cairo.ImageSurface.create_for_data(bytearray(bgra.tobytes()), cairo.FORMAT_ARGB32, ow, oh, ow * 4)
    _PLATE_CACHE[key] = surf
    return surf


def plate(ctx, name, blur=0, dim=0.0, z=1.0, fx=960, fy=540):
    """paint a painted master plate filling the frame (12% overscan for pushes), in the current camera space.
    z/fx/fy: extra zoom about a focus point (a crop into the same plate for closer shots)."""
    cfg = PLATE_CFG[name]
    surf = _plate_surface(name, blur)
    ctx.save()
    ctx.translate(fx, fy)
    ctx.scale(z * cfg.get("scale", 1.0), z * cfg.get("scale", 1.0))
    ctx.translate(-fx, -fy)
    ctx.translate(-W * 0.06 + cfg.get("dx", 0), -H * 0.06 + cfg.get("dy", 0))
    ctx.set_source_surface(surf, 0, 0)
    ctx.get_source().set_filter(cairo.FILTER_GOOD)
    ctx.paint()
    ctx.restore()
    if dim:
        rect(ctx, -400, -400, W + 800, H + 800, "#000000", dim)


def contact(ctx, x, y, w, a=0.4):
    """soft contact shadow under feet / objects on a painted floor."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(w, w * 0.14)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    g.add_color_stop_rgba(0, 0, 0, 0, a)
    g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(g)
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.fill()
    ctx.restore()


def rows():
    return list(csv.DictReader(open(os.path.join(PILOT, "shotlist.csv"))))


# v2: the shot table (fn column) decides which function draws each shot
SHOTS = {int(x["shot"]): globals().get(x["fn"]) for x in rows()}  # rebuilt at the end of the module (v4 overrides)
FN = {int(x["shot"]): x["fn"] for x in rows()}
CHARACTER_SHOTS = [sid for sid, fn in FN.items() if fn not in ("hook_snap", "dad_insert", "s03", "s04", "s12", "s17", "s22", "s26", "s30", "end_card")]
SFX = {"hook_snap": [(0.15, "tick")], "s03": [("notch", "tick")], "s10": [(5.4, "tick")], "s24": [("wind", "ratchet")],
       "s30": [(3.4, "ratchet"), (4.9, "ratchet")], "taxi_hug": [(3.7, "chime")]}
# exposure lift per shot (gamma < 1 lifts the mids/shadows). Darkness is kept only for the night bus.
GAMMA = {"hook_snap": 0.9, "hook_face": 0.7, "dad_insert": 0.9, "s11": 0.72, "s14": 0.75, "taxi_hug": 0.95, "s03": 0.8, "s04": 0.85, "s05": 0.75, "s07": 0.8, "s09": 0.8, "s10": 0.75, "s12": 0.9,
         "s14": 0.9, "s19": 0.9, "s20": 0.9, "react_hurt": 0.85, "s21": 0.9, "s22": 0.85, "react_shame": 0.85,
         "s24": 0.9, "s25": 0.9, "s26": 0.75, "s27": 0.85, "s28": 0.7, "s30": 0.7, "s31": 0.85, "door_445": 0.85,
         "s33": 0.85, "jonah_door": 0.85}
_LUT = {}


def lift(surf, g):
    if g not in _LUT:
        _LUT[g] = (255 * (np.arange(256) / 255.0) ** g).astype(np.uint8)
    buf = np.ndarray((H, W, 4), np.uint8, surf.get_data())
    buf[..., :3] = _LUT[g][buf[..., :3]]
    surf.mark_dirty()


_SCURVE = None


_RNG = np.random.default_rng(7)
_DITHER = (_RNG.random((H, W)) * 2.0 - 1.0).astype(np.float32)


def grade(surf, contrast=0.22, desat=0.14):
    """v3 film grade: gentle S-curve contrast and a pulled-back base palette. Saturated blues (the cord, screens) are
    protected by a smooth weight, so no hard mask edges; dither stops banding in big light gradients."""
    buf = np.ndarray((H, W, 4), np.uint8, surf.get_data())
    c = buf[..., :3].astype(np.float32)  # B, G, R
    y = c[..., 2] * 0.2126 + c[..., 1] * 0.7152 + c[..., 0] * 0.0722
    blue = np.clip((c[..., 0] - c[..., 2] - 25.0) / 70.0, 0, 1)
    f = (1 - desat) + desat * blue
    c = y[..., None] + (c - y[..., None]) * f[..., None]
    x = np.clip(c / 255.0, 0, 1)
    x = x + (x * x * (3 - 2 * x) - x) * contrast
    buf[..., :3] = np.clip(x * 255.0 + _DITHER[..., None], 0, 255).astype(np.uint8)
    surf.mark_dirty()


# ---------------------------------------------------------------- render
def frame(sid, t, d, T):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    CUR[0] = sid
    SHOTS[sid](ctx, t, d, T)
    surf.flush()
    g = GAMMA.get(FN[sid])
    if g:
        lift(surf, g)
    grade(surf)
    return surf


def render_chunk(args):
    work, plan, lo, hi, mouth = args
    MOUTH.update(mouth)
    for n in range(lo, hi):
        t = n / FPS
        cur = plan[-1]
        for item in plan:
            if item[1] <= t < item[1] + item[2]:
                cur = item
                break
        sid, st, dur = cur
        surf = frame(sid, t - st, dur, t)
        surf.write_to_png(os.path.join(work, f"f{n:05d}.png"))


def voice_for(speaker):
    s = speaker.upper()
    if s.startswith("MARI (V.O"):
        return "af_heart", "en-us", False, True
    if s.startswith("MARI"):
        return "af_heart", "en-us", True, False
    if s.startswith("RUTH"):
        return "bf_emma", "en-gb", True, False
    if s.startswith("JONAH"):
        return "am_adam", "en-us", True, False
    return "am_michael", "en-us", False, False


def phone_band(x, sr):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / sr)
    X *= ((f > 320) & (f < 3300)).astype(float)
    y = np.fft.irfft(X, len(x))
    return (np.tanh(y * 2.2) / 2.2 * 1.1).astype(np.float32)


def envelope(s, sr):
    hop = sr // FPS
    n = len(s) // hop + 1
    e = np.array([np.sqrt(np.mean(s[i * hop:(i + 1) * hop] ** 2)) if i * hop < len(s) else 0 for i in range(n)])
    e = e / (np.percentile(e[e > 0], 90) + 1e-9)
    e = np.convolve(e, [0.25, 0.5, 0.25], mode="same")
    m = np.clip(e * 0.7, 0, 0.75)
    m[m < 0.16] = 0.0
    return m


def sfx_track(kind, sr=24000):
    if kind == "tick":
        tt = np.arange(int(0.06 * sr)) / sr
        return (np.sin(2 * np.pi * 2300 * tt) * np.exp(-tt * 120) * 0.35 + np.sin(2 * np.pi * 180 * tt) * np.exp(-tt * 60) * 0.25).astype(np.float32)
    if kind == "ratchet":
        out = np.zeros(int(0.7 * sr), np.float32)
        tt = np.arange(int(0.03 * sr)) / sr
        click = np.sin(2 * np.pi * 1600 * tt) * np.exp(-tt * 220) * 0.22
        for i in range(8):
            st = int(i * 0.08 * sr)
            out[st:st + len(click)] += click.astype(np.float32)
        return out
    if kind == "chime":  # the PROMISES KEPT tick: a soft two-note bell
        tt = np.arange(int(1.2 * sr)) / sr
        out = np.zeros_like(tt)
        for f0, st, amp in ((1175, 0.0, 0.16), (1568, 0.09, 0.13)):
            m = tt >= st
            u = tt[m] - st
            out[m] += amp * np.exp(-u * 4.5) * (np.sin(2 * np.pi * f0 * u) + 0.3 * np.sin(2 * np.pi * 2 * f0 * u))
        return out.astype(np.float32)
    return np.zeros(10, np.float32)


def preview(out, shots, mode):
    from PIL import Image, ImageDraw
    rs = {int(x["shot"]): float(x["dur_s"]) for x in rows()}
    for sid, row in ((int(x["shot"]), x) for x in rows()):
        if voice_for(row["speaker"])[2]:
            MOUTH[sid] = np.array([0.5 * abs(math.sin(i * 0.9)) if i < 60 else 0 for i in range(400)])
    tw, th = 320, 180
    if mode == "sheet":
        cols = 6
        img = Image.new("RGB", (cols * tw, ((len(shots) + cols - 1) // cols) * (th + 22)), "black")
        for i, sid in enumerate(shots):
            d = rs[sid]
            surf = frame(sid, 0.7 * d, d, 10 + 0.7 * d)
            im = Image.frombuffer("RGBA", (W, H), bytes(surf.get_data()), "raw", "BGRA", 0, 1).convert("RGB").resize((tw, th))
            x, y = (i % cols) * tw, (i // cols) * (th + 22)
            img.paste(im, (x, y + 22))
            ImageDraw.Draw(img).text((x + 6, y + 4), f"{sid:02d}", fill="white")
        img.save(out, quality=88)
        return
    fr = [0.04, 0.22, 0.4, 0.58, 0.76, 0.95]
    tw, th = 384, 216
    img = Image.new("RGB", (6 * tw, len(shots) * (th + 18)), "black")
    for j, sid in enumerate(shots):
        d = rs[sid]
        for i, f in enumerate(fr):
            surf = frame(sid, f * d, d, 10 + f * d)
            im = Image.frombuffer("RGBA", (W, H), bytes(surf.get_data()), "raw", "BGRA", 0, 1).convert("RGB").resize((tw, th))
            img.paste(im, (i * tw, j * (th + 18) + 18))
            ImageDraw.Draw(img).text((i * tw + 6, j * (th + 18) + 3), f"{sid:02d} t={f * d:.1f}", fill="white")
    img.save(out, quality=88)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out", nargs="?")
    ap.add_argument("--only", default="")
    ap.add_argument("--sheet")
    ap.add_argument("--audit")
    ap.add_argument("--shots", default="")
    a = ap.parse_args()
    sel = [int(x) for x in a.shots.split(",") if x]
    if a.sheet:
        return preview(a.sheet, sel or sorted(SHOTS), "sheet")
    if a.audit:
        return preview(a.audit, sel or CHARACTER_SHOTS, "audit")
    only = {int(x) for x in a.only.split(",") if x}
    work = a.out + "_work"
    os.makedirs(work, exist_ok=True)
    from kokoro_onnx import Kokoro
    import soundfile as sf
    kd = os.environ.get("KOKORO_DIR", "/tmp/claude-0/kokoro")
    k = Kokoro(os.path.join(kd, "model.onnx"), os.path.join(kd, "voices.npz"))
    SR = 24000
    lead = 0.4
    audio, plan, tcur, sfx_at = [np.zeros(int(SR * lead), np.float32)], [], lead, []
    mouth, speech = {}, []
    for row in rows():
        sid = int(row["shot"])
        fn = row["fn"]
        if only and sid not in only:
            continue
        pre, post = float(row["pre_s"] or 0), float(row["post_s"] or 0)
        line = row["line"].replace("'", "").strip()
        if line:
            voice, lang, lips, vm = voice_for(row["speaker"])
            s_, sr = k.create(line, voice=voice, speed=1.0 if voice == "am_michael" else 1.02, lang=lang)
            s_ = s_.astype(np.float32)
            if vm:
                s_ = phone_band(s_, sr)
        else:
            s_, sr, lips = np.zeros(0, np.float32), SR, False
        s_ = np.concatenate([np.zeros(int(SR * pre), np.float32), s_])
        if lips:
            env = envelope(s_, sr)
            mouth[sid] = env if plan else np.concatenate([np.zeros(int(lead * FPS)), env])
        dur = max(len(s_) / SR + 0.35 + post, float(row["dur_s"]))
        st = tcur - (lead if not plan else 0)
        plan.append((sid, st, dur + (lead if not plan else 0)))
        if line:
            speech.append((tcur + pre, tcur + len(s_) / SR))
        for (when, kind) in SFX.get(fn, []):
            if when == "notch":
                sfx_at.append((tcur + dur * 0.62, kind))
            elif when == "wind":
                for q in range(3):
                    sfx_at.append((tcur + 3.8 + q * (dur - 4.1) / 3, kind))
            else:
                sfx_at.append((tcur + when, kind))
        audio += [s_, np.zeros(int(SR * (dur - len(s_) / SR)), np.float32)]
        tcur += dur
    audio.append(np.zeros(int(SR * 0.3), np.float32))
    voice = np.concatenate(audio)
    for when, kind in sfx_at:
        fx = sfx_track(kind)
        i0 = int(when * SR)
        voice[i0:i0 + len(fx)] += fx[:max(0, len(voice) - i0)]
    bus = [p_ for p_ in plan if FN[p_[0]] in ("s11", "s12", "s14")]
    if bus:  # rain bed under the night-bus scene
        b0, b1 = bus[0][1], bus[-1][1] + bus[-1][2]
        n0, n1 = int(b0 * SR), int(b1 * SR)
        rn = np.random.default_rng(1).normal(0, 1, n1 - n0).astype(np.float32)
        rn = np.convolve(rn, np.ones(12) / 12, mode="same") * 0.035
        fade = np.minimum(1, np.minimum(np.arange(n1 - n0), np.arange(n1 - n0)[::-1]) / (0.6 * SR))
        voice[n0:n1] += rn * fade
    sf.write(os.path.join(work, "voice.wav"), voice, SR)
    total = len(voice) / SR
    plan[-1] = (plan[-1][0], plan[-1][1], total - plan[-1][1])
    n = int(total * FPS)
    chunks = [(work, plan, i, min(n, i + 96), mouth) for i in range(0, n, 96)]
    with Pool(os.cpu_count() or 4) as p:
        p.map(render_chunk, chunks)
    score = os.path.join(work, "score.wav")
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "score.py"), score, f"{total:.2f}", "--seed", "21"],
                   check=True, stdout=subprocess.DEVNULL)
    # music: -15 dB or more under speech (gain automation from the speech map), fuller in the silent beats
    import soundfile as sf2
    m, msr = sf2.read(score, dtype="float32")
    if m.ndim > 1:
        m = m.mean(axis=1)
    gain = np.full(len(m), 0.55, np.float32)
    for a0, a1 in speech:
        gain[int(max(0, a0 - 0.25) * msr):int((a1 + 0.35) * msr)] = 0.16
    ker = np.ones(int(0.3 * msr), np.float32) / int(0.3 * msr)
    gain = np.convolve(gain, ker, mode="same")
    sf2.write(os.path.join(work, "music.wav"), m * gain, msr)
    mix = os.path.join(work, "mix.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(work, "voice.wav"), "-i", os.path.join(work, "music.wav"),
                    "-filter_complex", "[0:a]aresample=48000[v];[1:a]aresample=48000[m];"
                    f"[v][m]amix=inputs=2:duration=first:normalize=0,afade=t=out:st={total - 1.0:.2f}:d=1.0[a]",
                    "-map", "[a]", "-ac", "2", mix], check=True)
    # two-pass loudness normalisation: -15 LUFS integrated, -1 dBTP
    import json
    res = subprocess.run(["ffmpeg", "-hide_banner", "-i", mix, "-af", "loudnorm=I=-15:TP=-1.5:LRA=11:print_format=json",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    js = json.loads(res[res.rindex("{"):res.rindex("}") + 1])
    ln = (f"loudnorm=I=-15:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
          f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,"
          "alimiter=limit=0.89:level=false")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(work, "f%05d.png"),
                    "-i", mix, "-af", ln, "-ar", "48000",
                    "-map", "0:v", "-map", "1:a", "-t", f"{total:.2f}", "-c:v", "libx264", "-preset", "slow", "-crf", "20",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out], check=True)
    with open(a.out + ".plan.txt", "w") as f:
        for sid, st, dur in plan:
            f.write(f"{sid:02d} {FN[sid]:12s} {st:7.2f} {dur:5.2f}\n")
    subprocess.run(["rm", "-rf", work])
    print(a.out, f"{total:.1f}s")



# ---------------------------------------------------------------- v4: painted master plates replace the code-drawn sets
# One plate per location (production/pilots/S2-phone-first-touch/plates/, our own local SDXL output), reused by every
# shot in that location; shots keep their code-drawn props and characters on top. Late binding: shots call these names.
def father_room(ctx, sun=1.0, squares=True, window_at=None, floor_y=820):
    plate(ctx, "dad_room", z=1.0 + 0.0 * sun)


def office(ctx, T, dead=True):
    plate(ctx, "office")
    if dead:
        rect(ctx, 0, 0, W, H, "#0A1414", 0.12)


def bus_inside(ctx, T, cam_x=0):
    plate(ctx, "bus", fx=960 + cam_x)


def bedroom_dark(ctx, blue=0.25, dawn=0.0):
    plate(ctx, "bedroom")
    if dawn:
        rect(ctx, 0, 0, W, H, "#F2B35E", 0.12 * dawn)



# ---------------------------------------------------------------- v4 acting pass (review round 3): faces sell the peaks
def react_hurt(ctx, t, d, T):  # CU Jonah: "It's fine, Jonah." lands; eyes well, he swallows, can't hold her look
    ctx.save()
    cam(ctx, push(t, d, 1.0, 1.08), 960, 520)
    plate(ctx, "dad_room", blur=4)
    fall = win(t, 0.3, 1.2)
    sw = win(t, 1.6, 2.0) - win(t, 2.2, 2.7)
    down = win(t, 2.8, 3.6)
    p = dict(x=900, y=2250, s=2.8, head_tilt=lerp(0, -5, fall), look_x=lerp(0.5, 0.35, fall), look_y=lerp(0.1, 0.8, down),
             slump=0.12 * down, swallow=max(0.0, sw), tear_side=1)
    p = r.expr(p, "welling", fall)
    p["tear"] = 0.45 * fall + 0.5 * win(t, 2.4, 3.8)
    jonah(ctx, p, T, key=(1, -0.4), key_color=SUN, floor_shadow=False, shade=0.55, rim=0.85)
    ctx.restore()
    r.vignette(ctx, 0.5)


def react_shame(ctx, t, d, T):  # CU Jonah, eyes down; the tear goes; he wipes nothing, just looks at the phone
    ctx.save()
    cam(ctx, push(t, d, 1.04, 1.14), 1000, 500)
    plate(ctx, "dad_room", blur=4)
    rect(ctx, 0, 0, W, H, "#1A1208", 0.08)
    drop = win(t, 0.4, 2.0)
    close = win(t, d - 1.6, d - 0.8)
    p = dict(x=1060, y=2250, s=2.8, facing=-1, head_tilt=lerp(2, 7, drop), eye_open=lerp(1.0, 0.15, close), look_x=-0.2,
             slump=0.25 * drop, tear_side=-1)
    p = r.expr(p, "ashamed", 1.0)
    p["tear"] = 0.6 + 0.4 * drop
    jonah(ctx, p, T, key=(-1, -0.4), key_color=SUN, floor_shadow=False, shade=0.6, rim=0.8)
    ctx.restore()
    r.vignette(ctx, 0.55)


def mari_holding(ctx, t, d, T):  # CU Mari: her eyes drop from his face to the phone in his hand. "You're still holding it."
    ctx.save()
    cam(ctx, push(t, d, 1.0, 1.07), 900, 480)
    plate(ctx, "dad_room", blur=5)
    see = win(t, 0.5, 1.3)
    hurt = win(t, 1.2, 2.2)
    p = dict(x=820, y=2200, s=2.7, head_tilt=lerp(0, -4, hurt), look_x=lerp(0.55, 0.75, see), look_y=lerp(0.0, 0.95, see),
             mouth_open=talk(CUR[0], t), tear_side=1)
    p = r.expr(p, "hurt", hurt)
    p["tear"] = 0.5 * hurt
    p["mouth"] = lerp(0.0, -0.55, hurt)
    mari(ctx, p, T, key=(1, -0.4), key_color=SUN, floor_shadow=False, shade=0.5, rim=0.85)
    ctx.restore()
    # his hand and the lit phone, soft in the foreground, lower right: the thing she is looking at
    r.radial_light(ctx, 1520, 820, 640, CORD_C, 0.32)
    phone(ctx, 1540, 800, 260, 460, rot=math.radians(-12), screen=scr_feed(T * 20, dim=0.8), glow=0.8)
    hand(ctx, 1760, 1000, math.radians(-160), 340, grip=0.7, flip=True)
    cord(ctx, (1820, 1070), (1640, 1060), sag=40, width=9)
    r.vignette(ctx, 0.5)


def s20(ctx, t, d, T):  # MCU Mari: "It's fine, Jonah." Presses the tape flat, then looks up at him, eyes wet
    ctx.save()
    cam(ctx, push(t, d, 1.0, 1.06), 900, 520)
    plate(ctx, "dad_room", blur=3)
    ctx.restore()
    press = win(t, 0.2, 0.8)
    up = win(t, 1.0, 1.8)
    p = dict(x=900, y=1480, s=2.0, sit=1, head_tilt=-3, look_y=lerp(0.95, -0.1, up), look_x=lerp(-0.2, 0.4, up),
             l_sh=24, l_el=82, r_sh=lerp(-24, -12, press), r_el=lerp(-82, -66, press), mouth_open=talk(20, t), tear_side=-1)
    p = r.expr(p, "hurt", 0.4 + 0.5 * up)
    p["mouth"] = lerp(-0.1, 0.25, up) - 0.4 * win(t, 2.2, 3.0)  # a small brave smile that doesn't hold
    pat, hands = grouped(ctx, lambda: mari(ctx, p, T, key=(0.8, -0.6), key_color=SUN, shade=0.55, rim=0.9,
                                           floor_shadow=False))
    ctx.set_source(pat)
    ctx.paint()
    box(ctx, 380, 1010, 1120, 300, tape=False, label="DAD")
    rect(ctx, 600, 968, 600, 28, "#D9C9A0", 0.9)
    repaint_around(ctx, pat, [hands["L"], hands["R"]], 34 * hands["k"])
    r.vignette(ctx, 0.55)


_taxi_hug_v3 = taxi_hug


def taxi_hug(ctx, t, d, T):  # v4: A as v3 on the painted street; B: Mari faces us, crumpling into a smile, his back to camera
    CUT = 2.0
    if t < CUT:
        return _taxi_hug_v3(ctx, t, d, T)
    u = t - CUT
    wrap = win(u, 0.0, 0.8)
    squeeze = win(u, 0.8, 1.15) - 0.6 * win(u, 1.15, 1.8)
    sway = math.sin(u * 1.5) * win(u, 1.6, 2.6)
    ctx.save()
    cam(ctx, 1.0 + 0.05 * win(u, 0, d - CUT), 960, 520)
    plate(ctx, "street", blur=7)
    rect(ctx, 0, 0, W, H, "#F2C890", 0.22)
    r.radial_light(ctx, 1450, 260, 1300, "#FFD58A", 0.5)
    ctx.restore()
    ctx.save()
    ctx.translate(960, 1080)
    ctx.rotate(math.radians(0.8 * sway))
    ctx.scale(1.0 - 0.02 * squeeze, 1.0 + 0.01 * squeeze)
    ctx.translate(-960, -1080)
    # Mari faces camera over his shoulder: surprise -> crumple into a crying smile, eyes close on the squeeze
    feel = win(u, 0.3, 1.4)
    close = win(u, 1.0, 1.6) * (1 - win(u, 2.8, 3.3))
    mp = dict(x=1060 - 40 * wrap, y=1850 + 10 * squeeze, s=2.15, head_tilt=lerp(0, -12, wrap) - 3 * squeeze,
              eye_open=lerp(1.0, 0.12, close), look_x=-0.1, tear_side=1)
    mp = r.expr(mp, "overwhelmed_smile", feel)
    pat, hands = grouped(ctx, lambda: mari(ctx, mp, T, key=(1, -0.4), key_color="#FFD58A", floor_shadow=False, shade=0.4,
                                           rim=0.85))
    ctx.set_source(pat)
    ctx.paint()
    # Jonah from behind, nearer camera, lower left: curly head, orange hoodie shoulders
    jx, jy = 660 - 30 * wrap, 760 + 10 * squeeze
    ctx.save()
    ctx.translate(jx, jy)
    ctx.rotate(math.radians(lerp(0, 7, wrap) + 2 * squeeze))
    ctx.set_source_rgba(*hexc(r.JONAH["hoodie_shade"]))
    ctx.move_to(-430, 420)
    ctx.curve_to(-420, 120, -300, 40, -110, 20)
    ctx.line_to(110, 20)
    ctx.curve_to(300, 40, 420, 120, 430, 420)
    ctx.close_path()
    ctx.fill()
    ctx.set_source_rgba(*hexc(r.JONAH["hoodie"]))
    ctx.move_to(-330, 420)
    ctx.curve_to(-320, 160, -240, 70, -100, 50)
    ctx.line_to(100, 50)
    ctx.curve_to(240, 70, 320, 160, 330, 420)
    ctx.close_path()
    ctx.fill()
    ctx.set_source_rgba(*hexc(r.JONAH["skin_shade"]))
    ctx.rectangle(-55, -40, 110, 90)
    ctx.fill()
    ctx.set_source_rgba(*hexc(r.JONAH["hair"]))
    ctx.save()
    ctx.scale(1.0, 1.08)
    ctx.arc(0, -150, 165, 0, 2 * math.pi)
    ctx.restore()
    ctx.fill()
    for dx, dy, rr in ((-120, -250, 70), (-20, -300, 80), (100, -260, 72), (150, -150, 60), (-160, -140, 58)):
        ctx.arc(dx, dy, rr, 0, 2 * math.pi)
        ctx.fill()
    for side in (-1, 1):  # ears catch the dawn light
        ctx.set_source_rgba(*hexc(r.JONAH["skin"]))
        ctx.save()
        ctx.translate(side * 160, -110)
        ctx.scale(30, 44)
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.restore()
        ctx.fill()
    ctx.set_source_rgba(1.0, 0.85, 0.55, 0.35)  # rim on the hair
    ctx.set_line_width(10)
    ctx.arc(0, -165, 170, math.radians(-80), math.radians(10))
    ctx.stroke()
    ctx.restore()
    # her arms come round him: near forearm across his back, far hand on his shoulder; both press on the squeeze
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    sx0, sy0 = jx + 420, jy + 170            # her elbow, beside his body
    ex1 = lerp(jx + 330, jx - 40 + 14 * squeeze, wrap)
    ey1 = lerp(jy + 300, jy + 190, wrap)
    ctx.set_source_rgba(*hexc(MARI["hoodie_shade"]))
    ctx.set_line_width(96)
    ctx.move_to(sx0, sy0)
    ctx.line_to(ex1, ey1)
    ctx.stroke()
    ctx.set_source_rgba(*hexc(MARI["hoodie"]))
    ctx.set_line_width(80)
    ctx.move_to(sx0, sy0 - 6)
    ctx.line_to(ex1, ey1 - 6)
    ctx.stroke()
    for (hx, hy, rot) in ((ex1 - 50, ey1 - 4, 0.2),):
        ctx.save()
        ctx.translate(hx, hy)
        ctx.rotate(rot)
        ctx.set_source_rgba(*hexc(MARI["skin_shade"]))
        ctx.save()
        ctx.scale(66, 50)
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.restore()
        ctx.fill()
        ctx.set_source_rgba(*hexc(MARI["skin"]))
        ctx.save()
        ctx.scale(60, 44)
        ctx.arc(0, -3, 1, 0, 2 * math.pi)
        ctx.restore()
        ctx.fill()
        ctx.restore()
    ctx.restore()
    r.vignette(ctx, 0.4)
    tick = win(t, 3.4, 4.0)
    counter(ctx, 1 if t > 3.7 else 0, pop=tick if 0 < tick < 1 else 0.0)


SHOTS = {int(x["shot"]): globals()[x["fn"]] for x in rows()}  # v4: bind the final (overridden) shot functions


if __name__ == "__main__":
    main()
