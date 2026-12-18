#!/usr/bin/env python3
"""Prototype: serialized animated competition Short ("100 strangers, 30 days, no phones"). Fully programmatic, $0.

  KOKORO_DIR=/tmp/claude-0/kokoro python3 production/engine/arena.py OUT.mp4

Vertical 1080x1920, 30 fps. Original characters, story, music and sound effects, all generated in code. The look is
deliberately simple (big heads, thick outlines, flat colour), the style that serialized competition accounts use.
Tests whether code-drawn characters can carry that format.
"""
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import cairo
import numpy as np

W, H, FPS = 1080, 1920, 30
INK = (0.07, 0.07, 0.09)
FONT = "Inter"
RED = (0.90, 0.16, 0.20)
GOLD = (1.0, 0.80, 0.22)


def ease(p):
    p = max(0.0, min(1.0, p))
    return p * p * (3 - 2 * p)


def win(t, a, b):
    return ease((t - a) / (b - a)) if b > a else float(t >= a)


def lerp(a, b, p):
    return a + (b - a) * p


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


# ------------------------------------------------------------------ cast (original)
CAST = {
    "marcus": dict(skin="#F3D9C4", hair="#2B1D14", style="messy", top="#3D4A5C", glasses=True, num=88),
    "p47": dict(skin="#E9C3A0", hair="#C9852E", style="spiky", top="#D9534F", glasses=False, num=47),
    "p12": dict(skin="#8D5A3B", hair="#141010", style="bun", top="#5FA35A", glasses=False, num=12),
    "stranger": dict(skin="#F1D3BC", hair="#101010", style="slick", top="#141414", glasses=False, num=3),
}
CROWD = [dict(skin=s, hair=h, style=st, top=tp, glasses=g, num=n) for n, (s, h, st, tp, g) in enumerate(
    [(s, h, st, tp, g) for s, h, st, tp, g in zip(
        ["#F3D9C4", "#E9C3A0", "#8D5A3B", "#C68B62", "#F1D3BC", "#6B4430"] * 20,
        ["#2B1D14", "#C9852E", "#141010", "#6E4B2A", "#101010", "#D8C9A0", "#7A2E1E"] * 20,
        ["messy", "spiky", "bun", "slick", "bald", "messy", "spiky"] * 20,
        ["#3D4A5C", "#D9534F", "#5FA35A", "#E7B23C", "#7B5EA7", "#2F8FB0", "#E07A3F", "#9AA3AD"] * 20,
        [False, False, True, False, False, False, True, False, False] * 20)][:100], start=1)]


def stroke(ctx, w=10, col=INK):
    ctx.set_source_rgb(*col)
    ctx.set_line_width(w)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()


def fillstroke(ctx, col, w=10):
    ctx.set_source_rgb(*col)
    ctx.fill_preserve()
    stroke(ctx, w)


def ellipse(ctx, x, y, rx, ry):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()


def draw_char(ctx, x, y, s, c, expr="neutral", t=0.0, look=(0.0, 0.0), talk=0.0, shake=0.0, sweat=0.0, blink_seed=0):
    """big-head cartoon person, origin at the base of the torso (bottom of frame usually). s = scale (1 = head r 150)."""
    ctx.save()
    ctx.translate(x + shake * math.sin(t * 60) * 6, y)
    ctx.scale(s, s)
    bob = math.sin(t * 2.4 + blink_seed) * 4
    lw = 11
    # torso / hoodie
    ctx.move_to(-190, 40)
    ctx.curve_to(-185, -150, -120, -230, 0, -232)
    ctx.curve_to(120, -230, 185, -150, 190, 40)
    ctx.close_path()
    fillstroke(ctx, hexc(c["top"]), lw)
    ctx.move_to(-40, -225)
    ctx.curve_to(-30, -180, 30, -180, 40, -225)
    stroke(ctx, 7)
    # number badge
    ctx.arc(70, -120, 34, 0, 2 * math.pi)
    fillstroke(ctx, (1, 1, 1), 6)
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(34)
    txt = str(c["num"])
    e = ctx.text_extents(txt)
    ctx.move_to(70 - e.width / 2 - e.x_bearing, -120 + e.height / 2)
    ctx.set_source_rgb(*INK)
    ctx.show_text(txt)
    ctx.new_path()
    # head
    hy = -400 + bob
    ctx.save()
    ctx.translate(0, hy)
    ellipse(ctx, 0, 0, 150, 158)
    fillstroke(ctx, hexc(c["skin"]), lw)
    # ears
    for sx in (-1, 1):
        ellipse(ctx, sx * 150, 20, 22, 30)
        fillstroke(ctx, hexc(c["skin"]), 8)
    ellipse(ctx, 0, 0, 150, 158)
    ctx.set_source_rgb(*hexc(c["skin"]))
    ctx.fill()
    ellipse(ctx, 0, 0, 150, 158)
    stroke(ctx, lw)
    # hair
    hc = hexc(c["hair"])
    st = c["style"]
    if st == "messy":
        ctx.move_to(-152, -10)
        ctx.curve_to(-170, -150, -60, -200, 10, -180)
        ctx.curve_to(90, -210, 175, -140, 152, -20)
        ctx.curve_to(120, -90, 80, -60, 40, -95)
        ctx.curve_to(10, -60, -40, -95, -70, -70)
        ctx.curve_to(-100, -90, -120, -40, -152, -10)
        ctx.close_path()
        fillstroke(ctx, hc, 9)
    elif st == "spiky":
        ctx.move_to(-150, -30)
        for i, (px, py) in enumerate([(-150, -150), (-95, -110), (-60, -205), (-15, -120), (30, -215), (65, -115),
                                      (120, -190), (110, -95), (155, -120), (150, -30)]):
            ctx.line_to(px, py)
        ctx.curve_to(90, -80, -60, -80, -150, -30)
        ctx.close_path()
        fillstroke(ctx, hc, 9)
    elif st == "bun":
        ctx.arc(0, -175, 48, 0, 2 * math.pi)
        fillstroke(ctx, hc, 9)
        ctx.move_to(-150, -10)
        ctx.curve_to(-160, -170, 160, -170, 150, -10)
        ctx.curve_to(100, -110, -100, -110, -150, -10)
        ctx.close_path()
        fillstroke(ctx, hc, 9)
    elif st == "slick":
        ctx.move_to(-150, -20)
        ctx.curve_to(-155, -175, 140, -190, 152, -40)
        ctx.curve_to(60, -130, -60, -90, -150, -20)
        ctx.close_path()
        fillstroke(ctx, hc, 9)
    # face
    blink = 1.0 if ((t * 0.37 + blink_seed * 0.13) % 1.0) < 0.035 else 0.0
    ex, ey = 55, 10
    lx, ly = look
    big = {"shocked": 1.35, "scared": 1.2}.get(expr, 1.0)
    for sx in (-1, 1):
        if blink:
            ctx.move_to(sx * ex - 28, ey)
            ctx.line_to(sx * ex + 28, ey)
            stroke(ctx, 9)
            continue
        ellipse(ctx, sx * ex, ey, 34 * big, 40 * big)
        fillstroke(ctx, (1, 1, 1), 8)
        pr = 15 if expr != "shocked" else 10
        ctx.arc(sx * ex + lx * 12, ey + ly * 12, pr, 0, 2 * math.pi)
        ctx.set_source_rgb(*INK)
        ctx.fill()
    if c["glasses"]:
        for sx in (-1, 1):
            ctx.rectangle(sx * ex - 50, ey - 42, 100, 82)
            stroke(ctx, 9)
        ctx.move_to(-5, ey - 10)
        ctx.line_to(5, ey - 10)
        stroke(ctx, 9)
    # brows
    bro = {"angry": (-22, 0.45), "smug": (-8, -0.25), "scared": (-40, -0.35), "shocked": (-55, 0.0),
           "neutral": (-30, 0.0), "worried": (-38, -0.3)}.get(expr, (-30, 0.0))
    for sx in (-1, 1):
        by = ey - 62 + bro[0] + (bro[1] * 18 if sx == 1 else 0) * (1 if expr != "smug" else -1)
        tilt = bro[1] * 22
        ctx.move_to(sx * ex - 32, by + (tilt if sx == -1 else -tilt) * (-1 if expr == "angry" else 1))
        ctx.line_to(sx * ex + 32, by - (tilt if sx == -1 else -tilt) * (-1 if expr == "angry" else 1))
        stroke(ctx, 13)
    # mouth
    my = 95
    if talk > 0.08:
        ellipse(ctx, 0, my, 34, 8 + 26 * talk)
        fillstroke(ctx, (0.45, 0.10, 0.12), 8)
    elif expr in ("smug",):
        ctx.move_to(-35, my + 6)
        ctx.curve_to(-5, my + 16, 25, my + 6, 42, my - 14)
        stroke(ctx, 9)
    elif expr in ("scared", "worried"):
        ctx.move_to(-35, my + 10)
        ctx.curve_to(-15, my - 6, 15, my - 6, 35, my + 10)
        stroke(ctx, 9)
    elif expr == "shocked":
        ellipse(ctx, 0, my + 5, 22, 28)
        fillstroke(ctx, (0.45, 0.10, 0.12), 8)
    elif expr == "angry":
        ctx.move_to(-38, my + 4)
        ctx.line_to(38, my + 4)
        stroke(ctx, 10)
    else:
        ctx.move_to(-30, my)
        ctx.curve_to(-10, my + 8, 10, my + 8, 30, my)
        stroke(ctx, 9)
    if sweat > 0:
        for i, (sx_, sy_) in enumerate(((165, -60), (-170, -20))):
            k = min(1.0, sweat * 2 - i * 0.6)
            if k <= 0:
                continue
            yy = sy_ + 30 * ((t * 1.3 + i * 0.5) % 1.0)
            ctx.move_to(sx_, yy - 26)
            ctx.curve_to(sx_ + 16, yy, sx_ + 14, yy + 18, sx_, yy + 20)
            ctx.curve_to(sx_ - 14, yy + 18, sx_ - 16, yy, sx_, yy - 26)
            ctx.set_source_rgba(0.55, 0.80, 1.0, k)
            ctx.fill_preserve()
            ctx.set_source_rgba(*INK, k)
            ctx.set_line_width(5)
            ctx.stroke()
    ctx.restore()
    ctx.restore()


# ------------------------------------------------------------------ sets and graphics
def room(ctx, tint=(0.93, 0.93, 0.95), floor=(0.78, 0.80, 0.84), lights=True):
    ctx.set_source_rgb(*tint)
    ctx.paint()
    ctx.rectangle(0, 1300, W, H - 1300)
    ctx.set_source_rgb(*floor)
    ctx.fill()
    ctx.set_source_rgba(0, 0, 0, 0.08)
    for i in range(0, W, 120):
        ctx.move_to(i, 1300)
        ctx.line_to(i * 1.6 - W * 0.3, H)
    ctx.set_line_width(4)
    ctx.stroke()
    if lights:
        for x in (200, 540, 880):
            ctx.rectangle(x - 90, 80, 180, 26)
            ctx.set_source_rgb(1, 1, 0.92)
            ctx.fill_preserve()
            stroke(ctx, 6)
            g = cairo.RadialGradient(x, 120, 10, x, 120, 520)
            g.add_color_stop_rgba(0, 1, 1, 0.9, 0.35)
            g.add_color_stop_rgba(1, 1, 1, 0.9, 0)
            ctx.set_source(g)
            ctx.paint()


def dark(ctx, a=0.0):
    if a > 0:
        ctx.set_source_rgba(0.02, 0.02, 0.05, a)
        ctx.paint()


def hud(ctx, days, players, flash=0.0):
    x, y = 46, 70
    ctx.rectangle(x, y, 400, 190)
    ctx.set_source_rgba(0, 0, 0, 0.72)
    ctx.fill()
    ctx.arc(x + 34, y + 40, 12, 0, 2 * math.pi)
    ctx.set_source_rgb(*RED)
    ctx.fill()
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(34)
    ctx.move_to(x + 58, y + 52)
    ctx.set_source_rgb(1, 1, 1)
    ctx.show_text(f"{days} DAYS LEFT")
    ctx.set_font_size(104)
    ctx.move_to(x + 22, y + 160)
    ctx.set_source_rgb(1, 1 - 0.8 * flash, 1 - 0.8 * flash)
    ctx.show_text(f"{players}")
    ctx.set_font_size(30)
    ctx.move_to(x + 220, y + 158)
    ctx.set_source_rgb(0.85, 0.85, 0.85)
    ctx.show_text("LEFT")
    ctx.move_to(x + 220, y + 124)
    ctx.show_text("PLAYERS")


def stamp(ctx, text, cx, cy, a, rot=-10, size=120, col=RED):
    if a <= 0:
        return
    s = 1.6 - 0.6 * ease(min(1.0, a * 2.5))
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(math.radians(rot))
    ctx.scale(s, s)
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    e = ctx.text_extents(text)
    pad = 26
    ctx.rectangle(-e.width / 2 - pad, -e.height / 2 - pad, e.width + 2 * pad, e.height + 2 * pad)
    ctx.set_source_rgba(*col, min(1.0, a * 3))
    ctx.set_line_width(14)
    ctx.stroke()
    ctx.move_to(-e.width / 2 - e.x_bearing, e.height / 2)
    ctx.show_text(text)
    ctx.restore()


def phone(ctx, x, y, s=1.0, rot=0.0, glow=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s, s)
    if glow:
        g = cairo.RadialGradient(0, 0, 10, 0, 0, 260)
        g.add_color_stop_rgba(0, 0.6, 0.85, 1, 0.45 * glow)
        g.add_color_stop_rgba(1, 0.6, 0.85, 1, 0)
        ctx.set_source(g)
        ctx.paint()
    ctx.rectangle(-60, -110, 120, 220)
    fillstroke(ctx, (0.12, 0.12, 0.14), 9)
    ctx.rectangle(-48, -95, 96, 180)
    ctx.set_source_rgb(0.55, 0.80, 1.0)
    ctx.fill()
    ctx.restore()


def cash(ctx, x, y, s=1.0, rot=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s, s)
    for i in range(4):
        ctx.rectangle(-120 + i * 6, -60 - i * 10, 240, 120)
        fillstroke(ctx, (0.55, 0.78, 0.45), 8)
    ctx.arc(0, -90, 36, 0, 2 * math.pi)
    stroke(ctx, 6, (0.2, 0.45, 0.2))
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(44)
    ctx.move_to(-14, -74)
    ctx.set_source_rgb(0.2, 0.45, 0.2)
    ctx.show_text("$")
    ctx.restore()


def caption(ctx, words, t0, t1, t, y=1560):
    """TikTok-style captions: the current phrase in big caps, the active word highlighted."""
    if not words or t < t0 or t > t1:
        return
    n = len(words)
    per = (t1 - t0) / n
    idx = min(n - 1, int((t - t0) / per))
    chunk0 = (idx // 3) * 3
    chunk = words[chunk0:chunk0 + 3]
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    size = 92
    ctx.set_font_size(size)
    widths = [ctx.text_extents(w_.upper() + " ").x_advance for w_ in chunk]
    total = sum(widths)
    while total > W * 0.9:
        size -= 6
        ctx.set_font_size(size)
        widths = [ctx.text_extents(w_.upper() + " ").x_advance for w_ in chunk]
        total = sum(widths)
    x = W / 2 - total / 2
    for i, w_ in enumerate(chunk):
        active = chunk0 + i == idx
        ctx.move_to(x, y)
        ctx.text_path(w_.upper())
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(16)
        ctx.stroke_preserve()
        ctx.set_source_rgb(*(GOLD if active else (1, 1, 1)))
        ctx.fill()
        x += widths[i]


# ------------------------------------------------------------------ the script (original)
BEATS = [
    # (line, voice, scene, extra)
    ("One hundred strangers. Thirty days. No phones.", "n", "open", {}),
    ("Touch a screen, and you're out.", "n", "rule", {}),
    ("Nine minutes in, player forty-seven checks the time.", "n", "p47", {}),
    ("Gone.", "n", "p47_out", {"post": 0.6}),
    ("By midnight, only seventy-one are left.", "n", "purge", {}),
    ("Day three. Player twelve hid a second phone in a cereal box.", "n", "p12", {}),
    ("The cameras saw everything.", "n", "p12_out", {"post": 0.4}),
    ("Day nine. Twenty-three left. Then a stranger offers Marcus a deal.", "n", "deal_wide", {}),
    ("Give me your spot, and I'll give you five thousand dollars. Cash.", "s", "deal_offer", {}),
    ("Marcus has four hundred dollars to his name.", "n", "marcus_sweat", {}),
    ("What would you do? Part two, tomorrow.", "n", "end", {"post": 1.2}),
]
COUNTS = {"open": (30, 100), "rule": (30, 100), "p47": (30, 100), "p47_out": (30, 99), "purge": (30, 71),
          "p12": (28, 71), "p12_out": (28, 58), "deal_wide": (22, 23), "deal_offer": (22, 23),
          "marcus_sweat": (22, 23), "end": (22, 23)}


def scene(ctx, name, u, d, t, talk, prev_count):
    days, players = COUNTS[name]
    flash = 0.0
    if name == "open":
        room(ctx)
        z = 1.0 + 0.06 * u / d
        ctx.save()
        ctx.translate(W / 2, 1500)
        ctx.scale(z, z)
        ctx.translate(-W / 2, -1500)
        for row in range(5):
            for col in range(8):
                i = row * 8 + col
                c = CROWD[i % 100]
                s = 0.22 + row * 0.05
                x = 70 + col * 135 + (row % 2) * 60
                y = 1000 + row * 190
                draw_char(ctx, x, y, s, c, "neutral", t, look=(0, 0.3), blink_seed=i)
        ctx.restore()
        if u > 1.2:
            stamp(ctx, "NO PHONES", W / 2, 640, (u - 1.2) / 0.5, rot=-6, size=110)
    elif name == "rule":
        room(ctx, tint=(0.90, 0.91, 0.94))
        ctx.rectangle(W / 2 - 230, 520, 460, 700)  # glass case
        ctx.set_source_rgba(0.75, 0.88, 1.0, 0.25)
        ctx.fill_preserve()
        stroke(ctx, 10)
        phone(ctx, W / 2, 880, 1.6, rot=math.sin(t * 2) * 0.05)
        a = win(u, 0.9, 1.3)
        if a:
            ctx.set_source_rgba(*RED, a)
            ctx.set_line_width(40)
            ctx.move_to(W / 2 - 260, 600)
            ctx.line_to(W / 2 + 260, 1160)
            ctx.move_to(W / 2 + 260, 600)
            ctx.line_to(W / 2 - 260, 1160)
            ctx.stroke()
    elif name in ("p47", "p47_out"):
        room(ctx, tint=(0.88, 0.89, 0.93))
        c = CAST["p47"]
        if name == "p47":
            sneak = win(u, 0.8, 1.6)
            look = (lerp(0, -0.9, win(u, 0.2, 0.6)) * (1 - win(u, 0.7, 0.9)), lerp(0, 0.8, sneak))
            draw_char(ctx, W / 2, 1900, 2.3, c, "worried", t, look=look, sweat=sneak, blink_seed=4)
            phone(ctx, W / 2 + 160, lerp(2100, 1550, sneak), 1.0, rot=-0.3, glow=sneak)
            ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            ctx.set_font_size(64)
            ctx.move_to(W / 2 + 70, 1380)
            ctx.set_source_rgba(1, 1, 1, sneak)
            ctx.show_text("9:41")
        else:
            draw_char(ctx, W / 2, 1900, 2.3, c, "shocked", t, look=(0, -0.4), shake=1.0, blink_seed=4)
            dark(ctx, 0.25)
            stamp(ctx, "ELIMINATED", W / 2, 760, u / 0.4)
            flash = max(0.0, 1 - u / 0.6)
    elif name == "purge":
        room(ctx, tint=(0.12, 0.13, 0.18), floor=(0.10, 0.10, 0.13), lights=False)
        n_out = int(lerp(1, 29, min(1.0, u / (d * 0.85))))
        idx = 0
        for row in range(6):
            for col in range(5):
                idx += 1
                c = CROWD[(idx * 7) % 100]
                x = 130 + col * 205
                y = 640 + row * 210
                ctx.save()
                ctx.rectangle(x - 95, y - 190, 190, 190)
                ctx.clip()
                ctx.set_source_rgb(0.85, 0.86, 0.9)
                ctx.paint()
                draw_char(ctx, x, y + 40, 0.42, c, "scared" if idx <= n_out else "neutral", t, blink_seed=idx)
                ctx.restore()
                ctx.rectangle(x - 95, y - 190, 190, 190)
                stroke(ctx, 6, (1, 1, 1))
                if idx <= n_out:
                    ctx.set_source_rgba(*RED, 0.9)
                    ctx.set_line_width(16)
                    ctx.move_to(x - 70, y - 165)
                    ctx.line_to(x + 70, y - 25)
                    ctx.move_to(x + 70, y - 165)
                    ctx.line_to(x - 70, y - 25)
                    ctx.stroke()
        players = int(lerp(99, 71, min(1.0, u / (d * 0.85))))
        flash = 0.6 if (u * 8) % 1 < 0.3 and u < d * 0.85 else 0.0
    elif name in ("p12", "p12_out"):
        room(ctx, tint=(0.30, 0.30, 0.40), floor=(0.22, 0.22, 0.28), lights=False)
        dark(ctx, 0.2)
        c = CAST["p12"]
        if name == "p12":
            ctx.rectangle(W / 2 + 60, 1250, 300, 420)  # cereal box
            fillstroke(ctx, (0.95, 0.62, 0.20), 10)
            ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            ctx.set_font_size(52)
            ctx.move_to(W / 2 + 90, 1340)
            ctx.set_source_rgb(1, 1, 1)
            ctx.show_text("CRUNCH")
            pull = win(u, 1.0, 2.0)
            phone(ctx, W / 2 + 210, lerp(1300, 1160, pull), 0.8, glow=pull)
            draw_char(ctx, W / 2 - 160, 1950, 2.0, c, "smug" if pull > 0.5 else "worried", t,
                      look=(0.8, 0.2), blink_seed=7)
        else:
            ctx.set_source_rgb(0.05, 0.05, 0.07)  # CCTV feed
            ctx.paint()
            draw_char(ctx, W / 2, 1650, 1.4, c, "shocked", t, look=(0, -0.5), blink_seed=7)
            ctx.set_source_rgba(0.2, 1.0, 0.3, 0.10)
            for yy in range(0, H, 8):
                ctx.rectangle(0, yy, W, 3)
            ctx.fill()
            ctx.select_font_face("monospace", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            ctx.set_font_size(44)
            ctx.set_source_rgb(1, 0.2, 0.2)
            ctx.move_to(60, 330)
            ctx.show_text("● REC  CAM 04")
            stamp(ctx, "ELIMINATED", W / 2, 980, (u - 0.3) / 0.4)
            players = 58 if u > 0.3 else 71
            flash = max(0.0, 1 - abs(u - 0.4) / 0.4) if u > 0.3 else 0
    elif name in ("deal_wide", "deal_offer", "marcus_sweat"):
        room(ctx, tint=(0.86, 0.84, 0.80), floor=(0.62, 0.56, 0.50))
        m, s_ = CAST["marcus"], CAST["stranger"]
        if name == "deal_wide":
            draw_char(ctx, 300, 1750, 1.15, m, "neutral", t, look=(0.7, 0), blink_seed=1)
            draw_char(ctx, 800, 1750, 1.2, s_, "smug", t, look=(-0.7, 0), blink_seed=3)
        elif name == "deal_offer":
            draw_char(ctx, W / 2 + 40, 1980, 2.2, s_, "smug", t, look=(-0.3, 0), talk=talk, blink_seed=3)
            cash(ctx, W / 2 + 240, lerp(2200, 1500, win(u, 1.6, 2.4)), 1.3, rot=-0.2)
        else:
            draw_char(ctx, W / 2, 1950, 2.3, m, "worried", t, look=(0, 0.4), sweat=win(u, 0.4, 1.5), blink_seed=1)
            ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            ctx.set_font_size(90)
            a = win(u, 0.8, 1.2)
            ctx.move_to(W / 2 - 230, 470)
            ctx.set_source_rgba(0.85, 0.1, 0.1, a)
            ctx.show_text("BANK: $400")
    elif name == "end":
        room(ctx, tint=(0.10, 0.10, 0.14), floor=(0.08, 0.08, 0.10), lights=False)
        m = CAST["marcus"]
        draw_char(ctx, W / 2, 1900, 2.0, m, "worried", t, look=(lerp(-0.8, 0.8, (math.sin(t * 1.5) + 1) / 2), 0),
                  sweat=1.0, blink_seed=1)
        cash(ctx, 190, 1000, 1.0, rot=0.2)
        ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(120)
        ctx.move_to(W - 250, 1000)
        ctx.set_source_rgb(1, 1, 1)
        ctx.show_text("23")
        ctx.set_font_size(36)
        ctx.move_to(W - 250, 1050)
        ctx.show_text("LEFT")
        a = win(u, 1.6, 2.0)
        stamp(ctx, "PART 2", W / 2, 640, a, rot=-4, size=130, col=GOLD)
    hud(ctx, days, players, flash)


def render(args):
    n, plan, env, work = args
    t = n / FPS
    b = plan[-1]
    for p in plan:
        if p["t0"] <= t < p["t1"]:
            b = p
            break
    u, d = t - b["t0"], b["t1"] - b["t0"]
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    i = int(t * FPS)
    talk = float(env[i]) if (b["voice"] == "s" and i < len(env)) else 0.0
    scene(ctx, b["scene"], u, d, t, talk, None)
    caption(ctx, b["line"].split(), b["t0"] + b["pre"], b["t0"] + b["pre"] + b["dur"], t)
    surf.write_to_png(os.path.join(work, f"f{n:05d}.png"))


# ------------------------------------------------------------------ sound
SR = 24000


def sfx(kind):
    t = np.arange(int(0.6 * SR)) / SR
    if kind == "buzz":
        return (0.35 * np.sign(np.sin(2 * np.pi * 110 * t)) * np.exp(-t * 3) * (t < 0.5)).astype(np.float32)
    if kind == "stamp":
        n = np.random.default_rng(1).standard_normal(len(t))
        return (0.5 * n * np.exp(-t * 35) + 0.4 * np.sin(2 * np.pi * 70 * t) * np.exp(-t * 12)).astype(np.float32)
    if kind == "tick":
        return (0.25 * np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 90)).astype(np.float32)
    if kind == "whoosh":
        n = np.random.default_rng(2).standard_normal(len(t))
        env_ = np.sin(np.pi * np.clip(t / 0.5, 0, 1))
        return (0.18 * n * env_).astype(np.float32)
    return np.zeros(10, np.float32)


SFX_AT = {"open": [(1.2, "stamp")], "rule": [(0.9, "buzz")], "p47_out": [(0.0, "stamp"), (0.05, "buzz")],
          "p12_out": [(0.3, "stamp"), (0.35, "buzz")], "deal_offer": [(1.6, "whoosh")], "end": [(1.6, "stamp")]}


def main():
    out = sys.argv[1]
    from kokoro_onnx import Kokoro
    import soundfile as sf
    kd = os.environ.get("KOKORO_DIR", "/tmp/claude-0/kokoro")
    k = Kokoro(os.path.join(kd, "model.onnx"), os.path.join(kd, "voices.npz"))
    voices = {"n": ("am_michael", 1.05), "s": ("bm_george", 0.98)}
    plan, audio, t = [], [], 0.0
    for line, v, sc, ex in BEATS:
        a, _ = k.create(line, voice=voices[v][0], speed=voices[v][1], lang="en-gb" if v == "s" else "en-us")
        a = a.astype(np.float32)
        pre, post = ex.get("pre", 0.12), ex.get("post", 0.25)
        seg = np.concatenate([np.zeros(int(pre * SR), np.float32), a, np.zeros(int(post * SR), np.float32)])
        plan.append(dict(line=line, voice=v, scene=sc, t0=t, t1=t + len(seg) / SR, pre=pre, dur=len(a) / SR))
        audio.append(seg)
        t += len(seg) / SR
    voice = np.concatenate(audio)
    fx = np.zeros_like(voice)
    for p in plan:
        for at, kind in SFX_AT.get(p["scene"], []):
            s0 = int((p["t0"] + at) * SR)
            clip = sfx(kind)
            fx[s0:s0 + len(clip)] += clip[:max(0, len(fx) - s0)]
    for p in plan:  # purge ticks
        if p["scene"] == "purge":
            for j in range(28):
                s0 = int((p["t0"] + j * (p["t1"] - p["t0"]) * 0.85 / 28) * SR)
                c = sfx("tick")
                fx[s0:s0 + len(c)] += c[:max(0, len(fx) - s0)]
    hop = SR // FPS
    env = np.array([np.sqrt(np.mean(voice[i * hop:(i + 1) * hop] ** 2)) for i in range(len(voice) // hop)])
    env = np.clip(env / (np.percentile(env[env > 0], 90) + 1e-9), 0, 1)
    work = out + "_work"
    os.makedirs(work, exist_ok=True)
    sf.write(os.path.join(work, "voice.wav"), voice, SR)
    sf.write(os.path.join(work, "fx.wav"), fx, SR)
    score = os.path.join(work, "score.wav")
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "score.py"), score,
                    str(int(t) + 2), "--seed", "9"], check=True, capture_output=True)
    with Pool(os.cpu_count() or 4) as pool:
        pool.map(render, [(n, plan, env, work) for n in range(int(t * FPS))], chunksize=8)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(work, "f%05d.png"),
                    "-i", os.path.join(work, "voice.wav"), "-i", os.path.join(work, "fx.wav"), "-i", score,
                    "-filter_complex",
                    "[1:a]asplit=2[v1][v2];[3:a]volume=0.55[m];"
                    "[m][v1]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[md];"
                    "[v2][2:a][md]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    print(out, f"{t:.1f}s")


if __name__ == "__main__":
    main()
