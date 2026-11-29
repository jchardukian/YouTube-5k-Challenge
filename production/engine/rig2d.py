#!/usr/bin/env python3
"""rig2d: a small 2D vector character-animation toolkit (cairo), $0, original designs only.

A character is a jointed skeleton (torso, head, two 2-segment arms, two 2-segment legs) plus a face rig
(eyes with pupils and blinks, angled brows, curved mouth). Poses are dicts of angles/params; keyframes
are interpolated with easing, so motion is genuinely articulated (not pan/zoom on a still).
"""
import math

import cairo

W, H = 1920, 1080


def hexc(h, a=1.0):
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)


def ease(p):
    p = min(max(p, 0.0), 1.0)
    return p * p * (3 - 2 * p)


def lerp(a, b, p):
    return a + (b - a) * p


# --------------------------------------------------------------------------- keyframes
class Track:
    """keys: list of (time, {param: value}). Each param interpolates between the keys that define it."""

    def __init__(self, keys):
        self.keys = sorted(keys, key=lambda k: k[0])

    def at(self, t):
        params = set()
        for _, d in self.keys:
            params |= set(d)
        out = {}
        for p in params:
            ks = [(tt, d[p]) for tt, d in self.keys if p in d]
            if t <= ks[0][0]:
                out[p] = ks[0][1]
                continue
            if t >= ks[-1][0]:
                out[p] = ks[-1][1]
                continue
            for (t0, v0), (t1, v1) in zip(ks, ks[1:]):
                if t0 <= t <= t1:
                    out[p] = lerp(v0, v1, ease((t - t0) / max(t1 - t0, 1e-6))) if isinstance(v0, (int, float)) else (v0 if (t - t0) < (t1 - t0) / 2 else v1)
                    break
        return out


# --------------------------------------------------------------------------- character
JONAH = dict(skin="#8B5A3C", skin_shade="#6E4430", hair="#17110E", hoodie="#E8772E", hoodie_shade="#B95A1F",
             string="#F3E9D8", pants="#25313A", shoe="#F3E9D8", eye="#F7F1E6", pupil="#17110E", brow="#17110E",
             mouth="#3A1F16")

BASE_POSE = dict(x=960, y=900, s=1.0, lean=0.0, head_tilt=0.0, head_turn=0.0,
                 l_sh=14, l_el=-6, r_sh=-14, r_el=6,       # shoulder angle from straight down (deg, +ccw), elbow relative
                 l_hip=4, l_kn=-4, r_hip=-4, r_kn=4,
                 sit=0.0,                                       # 0 standing, 1 seated (hips bent 90)
                 brow=0.0, brow_y=0.0, eye_open=1.0, look_x=0.0, look_y=0.0, mouth=0.0, mouth_open=0.0,
                 breathe=0.0, facing=1.0)


def _limb(ctx, x, y, a1, a2, l1, l2, width, color, end_r=None, end_color=None):
    ex = x + math.sin(math.radians(a1)) * l1
    ey = y + math.cos(math.radians(a1)) * l1
    hx = ex + math.sin(math.radians(a1 + a2)) * l2
    hy = ey + math.cos(math.radians(a1 + a2)) * l2
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_source_rgba(*hexc(color))
    ctx.set_line_width(width)
    ctx.move_to(x, y)
    ctx.line_to(ex, ey)
    ctx.line_to(hx, hy)
    ctx.stroke()
    if end_r:
        ctx.set_source_rgba(*hexc(end_color or color))
        ctx.arc(hx, hy, end_r, 0, 2 * math.pi)
        ctx.fill()
    return hx, hy


def draw_character(ctx, pose, pal=JONAH, t=0.0):
    p = dict(BASE_POSE)
    p.update(pose)
    s = p["s"]
    ctx.save()
    ctx.translate(p["x"], p["y"])
    ctx.scale(s * p["facing"], s)
    br = math.sin(t * 2 * math.pi / 3.6) * 3 * (1 + p["breathe"])  # idle breathing
    sit = p["sit"]
    hip_y = -260 + 110 * sit
    # legs
    thigh, shin = 125, 130
    for side, hip, kn in ((-1, p["l_hip"], p["l_kn"]), (1, p["r_hip"], p["r_kn"])):
        hip_a = hip + 80 * sit * (1 if True else 0)
        kn_a = kn - 85 * sit
        fx, fy = _limb(ctx, side * 26, hip_y, hip_a, kn_a, thigh, shin, 46, pal["pants"])
        ctx.set_source_rgba(*hexc(pal["shoe"]))
        ctx.save()
        ctx.translate(fx, fy)
        ctx.scale(1.0, 0.55)
        ctx.arc(14, 0, 30, 0, 2 * math.pi)
        ctx.restore()
        ctx.fill()
    # torso (hoodie), leaning around hips
    ctx.save()
    ctx.translate(0, hip_y)
    ctx.rotate(math.radians(-p["lean"]))
    ctx.translate(0, br * 0.3)
    top = -265
    ctx.set_source_rgba(*hexc(pal["hoodie"]))
    ctx.move_to(-62, 10)
    ctx.curve_to(-78, -120, -80, top + 20, -48, top)
    ctx.line_to(48, top)
    ctx.curve_to(80, top + 20, 78, -120, 62, 10)
    ctx.close_path()
    ctx.fill()
    ctx.set_source_rgba(*hexc(pal["hoodie_shade"]))  # pocket
    ctx.rectangle(-44, -70, 88, 42)
    ctx.fill()
    ctx.set_source_rgba(*hexc(pal["string"]))
    ctx.set_line_width(5)
    for sx in (-14, 14):
        ctx.move_to(sx, top + 30)
        ctx.line_to(sx * 1.1, top + 95)
        ctx.stroke()
    # arms from shoulders
    sh_y = top + 30
    hands = {}
    for side, sh, el, name in ((-1, p["l_sh"], p["l_el"], "l"), (1, p["r_sh"], p["r_el"], "r")):
        hx, hy = _limb(ctx, side * 70, sh_y, sh, el, 118, 112, 40, pal["hoodie"], 22, pal["skin"])
        hands[name] = (hx, hy)
    # neck + head
    ctx.translate(0, top - 6 + br * 0.4)
    ctx.rotate(math.radians(-p["head_tilt"]))
    ctx.set_source_rgba(*hexc(pal["skin_shade"]))
    ctx.rectangle(-18, -22, 36, 30)
    ctx.fill()
    _head(ctx, p, pal, t)
    ctx.restore()
    ctx.restore()
    return hands


def _head(ctx, p, pal, t):
    turn = p["head_turn"]  # -1..1 shifts features sideways (3/4 view)
    hw, hh = 82, 98
    cy = -hh - 10
    # face
    ctx.set_source_rgba(*hexc(pal["skin"]))
    ctx.save()
    ctx.translate(0, cy)
    ctx.scale(hw, hh)
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()
    ctx.fill()
    # ear
    ctx.arc(-hw + 4 + turn * 30, cy + 8, 16, 0, 2 * math.pi)
    ctx.fill()
    # curly hair cap over the top of the head (drawn after the face)
    ctx.set_source_rgba(*hexc(pal["hair"]))
    for i in range(9):
        a = math.radians(212 + i * 14.5)
        rx, ry = math.cos(a) * hw * 0.95 - turn * 8, cy + math.sin(a) * hh * 0.95 - 14
        ctx.arc(rx, ry, 27 + (i % 3) * 4, 0, 2 * math.pi)
        ctx.fill()
    for dx, dy, rr in ((-30, -hh - 14, 30), (8, -hh - 22, 32), (44, -hh - 8, 28), (-58, -hh + 6, 24), (64, -hh + 10, 22)):
        ctx.arc(dx - turn * 8, cy + dy + 22, rr, 0, 2 * math.pi)
        ctx.fill()
    # features
    fx = turn * 26
    blink = p["eye_open"]
    if (t % 4.3) < 0.12:  # periodic blink
        blink = min(blink, 0.08)
    for side in (-1, 1):
        ex, ey = fx + side * 32, cy - 6
        ctx.set_source_rgba(*hexc(pal["eye"]))
        ctx.save()
        ctx.translate(ex, ey)
        ctx.scale(17, max(1.5, 21 * blink))
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.restore()
        ctx.fill()
        if blink > 0.25:
            ctx.set_source_rgba(*hexc(pal["pupil"]))
            ctx.arc(ex + p["look_x"] * 7 + turn * 4, ey + p["look_y"] * 7, 8.5, 0, 2 * math.pi)
            ctx.fill()
        # brows: brow>0 = worried (inner up), brow<0 = angry (inner down)
        ang = side * p["brow"] * 18
        by = ey - 34 - p["brow_y"] * 10
        ctx.save()
        ctx.translate(ex, by)
        ctx.rotate(math.radians(ang))
        ctx.set_source_rgba(*hexc(pal["brow"]))
        ctx.set_line_width(10)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(-17, 0)
        ctx.line_to(17, 0)
        ctx.stroke()
        ctx.restore()
    # mouth: mouth>0 smile, <0 frown; mouth_open opens it
    mx, my = fx, cy + 48
    ctx.set_source_rgba(*hexc(pal["mouth"]))
    if p["mouth_open"] > 0.15:
        ctx.save()
        ctx.translate(mx, my)
        ctx.scale(16, 14 * p["mouth_open"])
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.restore()
        ctx.fill()
    else:
        c = p["mouth"] * 14
        ctx.set_line_width(7)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(mx - 20, my - c * 0.3)
        ctx.curve_to(mx - 8, my + c, mx + 8, my + c, mx + 20, my - c * 0.3)
        ctx.stroke()


# --------------------------------------------------------------------------- props / light
def radial_light(ctx, x, y, r, color, alpha):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    c = hexc(color)
    g.add_color_stop_rgba(0, c[0], c[1], c[2], alpha)
    g.add_color_stop_rgba(1, c[0], c[1], c[2], 0)
    ctx.set_source(g)
    ctx.paint()


def vignette(ctx, strength=0.55):
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, W * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0, 0, 0, strength)
    ctx.set_source(g)
    ctx.paint()


def sticky(ctx, x, y, size, rot=0.0, color="#F5D04A", alpha=1.0, curl=0.0, text=None, font_size=None, ink="#1D2A33"):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(math.radians(rot))
    r, g, b, _ = hexc(color)
    ctx.set_source_rgba(0, 0, 0, 0.25 * alpha)
    ctx.rectangle(-size / 2 + 6, -size / 2 + 8, size, size)
    ctx.fill()
    ctx.set_source_rgba(r, g, b, alpha)
    ctx.move_to(-size / 2, -size / 2)
    ctx.line_to(size / 2, -size / 2)
    ctx.line_to(size / 2, size / 2 - curl * size)
    ctx.line_to(size / 2 - curl * size, size / 2)
    ctx.line_to(-size / 2, size / 2)
    ctx.close_path()
    ctx.fill()
    ctx.set_source_rgba(r * 0.8, g * 0.8, b * 0.8, alpha)
    ctx.rectangle(-size / 2, -size / 2, size, size * 0.12)
    ctx.fill()
    if curl > 0:
        ctx.set_source_rgba(r * 0.7, g * 0.7, b * 0.6, alpha)
        ctx.move_to(size / 2, size / 2 - curl * size)
        ctx.line_to(size / 2 - curl * size * 0.9, size / 2 - curl * size * 0.9)
        ctx.line_to(size / 2 - curl * size, size / 2)
        ctx.close_path()
        ctx.fill()
    if text:
        ctx.set_source_rgba(*hexc(ink, alpha))
        ctx.select_font_face("Caveat", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(font_size or size * 0.22)
        for i, line in enumerate(text.split("\n")):
            ctx.move_to(-size / 2 + size * 0.1, -size / 2 + size * (0.38 + i * 0.26))
            ctx.show_text(line)
    ctx.restore()


def hud(ctx, label, value, x=60, y=80, color="#F3E9D8", accent="#F28C38", alpha=1.0):
    ctx.select_font_face("JetBrains Mono", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(30)
    ctx.set_source_rgba(*hexc(color, 0.75 * alpha))
    ctx.move_to(x, y)
    ctx.show_text(label)
    ctx.set_font_size(64)
    ctx.set_source_rgba(*hexc(accent, alpha))
    ctx.move_to(x, y + 70)
    ctx.show_text(str(value))


def caption_word(ctx, text, x, y, size=84, color="#E5484D", alpha=1.0, rot=-4):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(math.radians(rot))
    ctx.select_font_face("Caveat", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    ctx.set_source_rgba(*hexc(color, alpha))
    ctx.move_to(0, 0)
    ctx.show_text(text)
    ctx.restore()
