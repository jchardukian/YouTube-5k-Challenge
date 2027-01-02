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


def ease_back(p, k=1.4):
    """overshoot-and-settle (cartoon follow-through)."""
    p = min(max(p, 0.0), 1.0) - 1
    return p * p * ((k + 1) * p + k) + 1


def lerp(a, b, p):
    return a + (b - a) * p


# --------------------------------------------------------------------------- keyframes
BACK_EASE = {"head_tilt", "head_turn"}  # arms/lean never overshoot (owner QA: arm flailing)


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
                    out[p] = lerp(v0, v1, (ease_back if p in BACK_EASE else ease)((t - t0) / max(t1 - t0, 1e-6))) if isinstance(v0, (int, float)) else (v0 if (t - t0) < (t1 - t0) / 2 else v1)
                    break
        return out


# --------------------------------------------------------------------------- character
JONAH = dict(skin="#7A4E36", skin_shade="#5E3A28", hair="#120D0B", hoodie="#C9612C", hoodie_shade="#9A4720",
             string="#E9DCC6", pants="#1E2830", shoe="#D9CCB6", eye="#E9DFCF", pupil="#120D0B", brow="#120D0B",
             mouth="#2E1810", lid="#5E3A28")

BASE_POSE = dict(x=960, y=900, s=1.0, lean=0.0, head_tilt=0.0, head_turn=0.0,
                 l_sh=14, l_el=-6, r_sh=-14, r_el=6,       # shoulder angle from straight down (deg, +ccw), elbow relative
                 l_hip=4, l_kn=-4, r_hip=-4, r_kn=4,
                 sit=0.0,                                       # 0 standing, 1 seated (hips bent 90)
                 brow=0.0, brow_y=0.0, eye_open=1.0, lid=0.0, look_x=0.0, look_y=0.0, mouth=0.0, mouth_open=0.0, slump=0.0,
                 breathe=0.0, facing=1.0, idle=1.0, shoulder_drop=0.0,
                 tear=0.0, swallow=0.0, crumple=0.0, worry=0.0, clench=0.0)  # expression library (0..1, keyframable)


# --------------------------------------------------------------------------- idle life (v3, review round 2)
def _seed(pal):
    """per-character phase seed, so two characters on screen never breathe or blink in sync."""
    if "seed" in pal:
        return float(pal["seed"])
    return (sum(ord(c) for c in pal.get("hoodie", "") + pal.get("hair_style", "curly")) % 97) / 97.0 * 6.283


def _hash01(n, seed):
    v = math.sin(n * 12.9898 + seed * 78.233) * 43758.5453
    return v - math.floor(v)


def blink_amount(t, seed, period=3.6):
    """0 open .. 1 shut: irregular natural blinks (2.5-5 s apart, ~0.16 s, occasional double blink)."""
    u = t + seed * 3.0
    k = math.floor(u / period)
    out = 0.0
    for kk in (k - 1, k):
        start = kk * period + _hash01(kk, seed) * period * 0.7
        for j, off in enumerate((0.0, 0.32)):
            if j == 1 and _hash01(kk + 0.5, seed) < 0.75:
                continue
            x = (u - start - off) / 0.16
            if 0 <= x <= 1:
                out = max(out, 1 - abs(2 * x - 1))
    return out


def idle_offsets(t, pal, amount=1.0, sit=0.0):
    """subtle secondary motion: breathing, head drift and tilt, a slow weight shift. Arms are never moved here."""
    sd = _seed(pal)
    a = amount
    return dict(
        breath=math.sin(t * 2 * math.pi / 3.9 + sd),                                    # -1..1
        head_tilt=a * (1.4 * math.sin(t * 0.53 + sd) + 0.6 * math.sin(t * 1.37 + 2 * sd)),
        head_turn=a * 0.035 * math.sin(t * 0.41 + 3 * sd),
        head_dy=a * 2.0 * math.sin(t * 0.8 + sd),
        lean=a * (1 - sit) * 0.8 * math.sin(t * 0.29 + 4 * sd),
        look_x=a * 0.06 * (1 if math.sin(t * 0.37 + 5 * sd) > 0.6 else 0),               # rare small saccade
    )


def sag(pose, amount):
    """reaction helper: head drops, shoulders fall, eyes go down (amount 0..1, drive with ease over ~0.8 s)."""
    a = max(0.0, min(1.0, amount))
    out = dict(pose)
    out["slump"] = out.get("slump", 0.0) + 0.35 * a
    out["shoulder_drop"] = out.get("shoulder_drop", 0.0) + a
    out["head_tilt"] = out.get("head_tilt", 0.0) - 3 * a
    out["look_y"] = min(1.0, out.get("look_y", 0.0) + 0.5 * a)
    out["lid"] = min(1.0, out.get("lid", 0.0) + 0.25 * a)
    return out


def walk_cycle(T, amp=1.0, freq=7.0, arms=True):
    """legs, opposed small arm swing and a body bob. amp 0..1 (ease it to 0 for the stop). Returns (pose_part, dy)."""
    st = math.sin(T * freq) * amp
    part = dict(l_hip=18 * st, r_hip=-18 * st, l_kn=10 + 9 * st + 6 * amp * max(0, math.sin(T * freq + 1.2)),
                r_kn=10 - 9 * st + 6 * amp * max(0, -math.sin(T * freq + 1.2)), lean=-2.5 * amp)
    if arms:
        part.update(l_sh=14 - 9 * st, r_sh=-14 - 9 * st, l_el=-10 * amp, r_el=10 * amp)
    dy = -7 * amp * abs(math.cos(T * freq))  # body rises over the passing leg
    return part, dy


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
        ctx.save()
        ctx.translate(hx, hy)
        ctx.rotate(-math.radians(a1 + a2))
        ctx.set_source_rgba(*hexc(end_color or color))
        ctx.save()
        ctx.scale(end_r * 0.95, end_r * 1.35)
        ctx.arc(0, 0.35, 1, 0, 2 * math.pi)
        ctx.restore()
        ctx.fill()
        ctx.save()  # thumb
        ctx.translate(end_r * 0.75, -end_r * 0.1)
        ctx.rotate(0.5)
        ctx.scale(end_r * 0.38, end_r * 0.7)
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.restore()
        ctx.fill()
        ctx.restore()
    return hx, hy


def draw_character(ctx, pose, pal=JONAH, t=0.0, hair_style=None):
    """hair_style: None -> pal.get('hair_style', 'curly'); also 'bun' (low bun + pencil), 'bob', 'hood'.
    Returns hand positions: 'l'/'r' in torso-local units, 'L'/'R' in device pixels, 'k' = device px per unit."""
    hair_style = hair_style or pal.get("hair_style", "curly")
    p = dict(BASE_POSE)
    p.update(pose)
    # joint limits (owner QA): no impossible or whipping arm angles
    for k in ("l_sh", "r_sh"):
        p[k] = max(-170.0, min(170.0, p[k]))
    for k in ("l_el", "r_el"):
        p[k] = max(-140.0, min(140.0, p[k]))
    for k in ("l_hip", "r_hip"):
        p[k] = max(-45.0, min(45.0, p[k]))
    for k in ("l_kn", "r_kn"):
        p[k] = max(-10.0, min(60.0, p[k]))
    s = p["s"]
    idl = idle_offsets(t, pal, p["idle"], p["sit"]) if p["idle"] > 0 else None
    if idl:
        p["head_tilt"] += idl["head_tilt"]
        p["head_turn"] += idl["head_turn"]
        p["lean"] += idl["lean"]
        p["look_x"] += idl["look_x"]
    p["_blink"] = blink_amount(t, _seed(pal)) if p["idle"] > 0 else (1.0 if (t % 4.3) < 0.12 else 0.0)
    ctx.save()
    ctx.translate(p["x"], p["y"])
    ctx.scale(s * p["facing"], s)
    br = (idl["breath"] if idl else math.sin(t * 2 * math.pi / 3.6)) * 3.5 * (1 + p["breathe"])  # breathing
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
    ctx.rotate(math.radians(-p["lean"] - 6 * p["slump"]))
    ctx.translate(0, br * 0.3)
    top = -265
    ctx.set_source_rgba(*hexc(pal["hoodie"]))
    ctx.move_to(-62, 10)
    ctx.curve_to(-78, -120, -80, top + 20, -48, top)
    ctx.line_to(48, top)
    ctx.curve_to(80, top + 20, 78, -120, 62, 10)
    ctx.close_path()
    ctx.fill()
    if pal.get("inner"):  # open cardigan / blazer over a shirt
        ctx.set_source_rgba(*hexc(pal["inner"]))
        ctx.move_to(-30, top)
        ctx.line_to(30, top)
        ctx.line_to(20, 8)
        ctx.line_to(-20, 8)
        ctx.close_path()
        ctx.fill()
        ctx.set_source_rgba(*hexc(pal["hoodie_shade"]))
        ctx.set_line_width(6)
        for sx in (-1, 1):
            ctx.move_to(sx * 30, top + 4)
            ctx.line_to(sx * 21, 8)
            ctx.stroke()
    else:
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
    sh_y = top + 30 + 14 * p["shoulder_drop"] - br * 0.5  # shoulders rise on the in-breath, fall when he sags
    hands = {}
    for side, sh, el, name in ((-1, p["l_sh"], p["l_el"], "l"), (1, p["r_sh"], p["r_el"], "r")):
        hx, hy = _limb(ctx, side * 70, sh_y, sh, el, 118, 112, 40, pal["hoodie"], 22, pal["skin"])
        hands[name] = (hx, hy)
        hands[name.upper()] = ctx.user_to_device(hx, hy)
    dk = ctx.user_to_device_distance(1.0, 0.0)
    hands["k"] = math.hypot(*dk)
    # neck + head
    ctx.translate(0, top - 6 + br * 0.4 + 26 * p["slump"] + 10 * p["shoulder_drop"] + (idl["head_dy"] if idl else 0))
    ctx.rotate(math.radians(-p["head_tilt"] - 10 * p["slump"]))
    ctx.set_source_rgba(*hexc(pal["skin_shade"]))
    ctx.rectangle(-18, -22, 36, 30)
    ctx.fill()
    _head(ctx, p, pal, t, hair_style)
    ctx.restore()
    ctx.restore()
    return hands


def _head(ctx, p, pal, t, hair_style="curly"):
    turn = p["head_turn"]  # -1..1 shifts features sideways (3/4 view)
    hw, hh = 82, 98
    cy = -hh - 10
    # hair that sits BEHIND the face
    if hair_style == "bun":  # low bun peeking out behind the head, pencil through it
        ctx.set_source_rgba(*hexc(pal.get("pencil", "#E0A93A")))
        ctx.set_line_width(9)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(hw * 0.55 - turn * 20, cy - 10)
        ctx.line_to(hw * 1.75 - turn * 20, cy + 70)
        ctx.stroke()
        ctx.set_source_rgba(*hexc(pal["hair"]))
        ctx.arc(hw * 0.98 - turn * 20, cy + 36, 40, 0, 2 * math.pi)
        ctx.fill()
        ctx.set_source_rgba(*hexc(pal.get("pencil", "#E0A93A")))  # pencil end in front of the bun
        ctx.move_to(hw * 1.2 - turn * 20, cy + 41)
        ctx.line_to(hw * 1.75 - turn * 20, cy + 70)
        ctx.stroke()
        ctx.set_source_rgba(*hexc(pal.get("mouth", "#2B1E1A")))
        ctx.arc(hw * 1.78 - turn * 20, cy + 72, 4.5, 0, 2 * math.pi)
        ctx.fill()
    elif hair_style == "bob":
        ctx.set_source_rgba(*hexc(pal["hair"]))
        ctx.move_to(-hw * 1.2, cy + hh * 0.62)
        ctx.curve_to(-hw * 1.35, cy - hh * 1.3, hw * 1.35, cy - hh * 1.3, hw * 1.2, cy + hh * 0.62)
        ctx.close_path()
        ctx.fill()
    elif hair_style == "hood":
        ctx.set_source_rgba(*hexc(pal["hoodie_shade"]))
        ctx.save()
        ctx.translate(0, cy + 6)
        ctx.scale(hw * 1.34, hh * 1.28)
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.restore()
        ctx.fill()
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
    # hair cap over the top of the head (drawn after the face)
    ctx.set_source_rgba(*hexc(pal["hair"]))
    if hair_style in ("bun", "bob"):
        sweep = 1 if hair_style == "bun" else -1
        ctx.move_to(-hw * 1.04, cy + (hh * 0.35 if hair_style == "bob" else 4))
        ctx.curve_to(-hw * 1.12, cy - hh * 1.22, hw * 1.12, cy - hh * 1.22, hw * 1.04, cy + (hh * 0.35 if hair_style == "bob" else 4))
        ctx.curve_to(hw * 0.92, cy - hh * 0.3, hw * 0.5, cy - hh * 0.62, sweep * hw * 0.12 - turn * 10, cy - hh * 0.66)
        ctx.curve_to(-hw * 0.5, cy - hh * 0.58, -hw * 0.9, cy - hh * 0.3, -hw * 1.04, cy + (hh * 0.35 if hair_style == "bob" else 4))
        ctx.close_path()
        ctx.fill()
    elif hair_style == "hood":
        ctx.set_source_rgba(*hexc(pal["hoodie"]))
        ctx.move_to(-hw * 1.3, cy + hh * 0.9)
        ctx.curve_to(-hw * 1.45, cy - hh * 1.5, hw * 1.45, cy - hh * 1.5, hw * 1.3, cy + hh * 0.9)
        ctx.line_to(hw * 1.0, cy + hh * 0.75)
        ctx.curve_to(hw * 1.05, cy - hh * 0.3, hw * 0.6, cy - hh * 0.92, 0, cy - hh * 0.92)
        ctx.curve_to(-hw * 0.6, cy - hh * 0.92, -hw * 1.05, cy - hh * 0.3, -hw * 1.0, cy + hh * 0.75)
        ctx.close_path()
        ctx.fill()
        ctx.set_source_rgba(*hexc(pal["hair"]))
        for dx in (-30, 0, 30):
            ctx.arc(dx - turn * 8, cy - hh * 0.8, 18, 0, 2 * math.pi)
            ctx.fill()
    for i in range(9 if hair_style == "curly" else 0):
        a = math.radians(212 + i * 14.5)
        rx, ry = math.cos(a) * hw * 0.95 - turn * 8, cy + math.sin(a) * hh * 0.95 - 14
        ctx.arc(rx, ry, 27 + (i % 3) * 4, 0, 2 * math.pi)
        ctx.fill()
    for dx, dy, rr in ((-30, -hh - 14, 30), (8, -hh - 22, 32), (44, -hh - 8, 28), (-58, -hh + 6, 24), (64, -hh + 10, 22)) if hair_style == "curly" else ():
        ctx.arc(dx - turn * 8, cy + dy + 22, rr, 0, 2 * math.pi)
        ctx.fill()
    # features
    fx = turn * 26
    blink = p["eye_open"] * (1 - 0.92 * p.get("_blink", 0.0))  # natural irregular blinks (idle_offsets)
    for side in (-1, 1):
        ex, ey = fx + side * 30, cy - 4
        w_, h_ = 15, max(1.5, 13 * blink)
        ctx.save()
        ctx.translate(ex, ey)
        ctx.save()
        ctx.scale(w_, h_)
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.restore()
        ctx.clip_preserve()
        ctx.set_source_rgba(*hexc(pal["eye"]))
        ctx.fill()
        if blink > 0.25:
            ctx.set_source_rgba(*hexc(pal["pupil"]))
            ctx.arc(p["look_x"] * 6 + turn * 4, p["look_y"] * 5, 9.5, 0, 2 * math.pi)
            ctx.fill()
            ctx.set_source_rgba(1, 1, 1, 0.0 if pal.get("eye") == "#05090D" else 0.8)  # catch-light
            ctx.arc(p["look_x"] * 6 + turn * 4 + 3, p["look_y"] * 5 - 3, 2.4, 0, 2 * math.pi)
            ctx.fill()
        # upper lid: lid 0 open .. 1 heavy; tilts with brow for worry/anger
        lid = min(1.0, max(0.0, p["lid"]))
        if lid > 0.01:
            ctx.set_source_rgba(*hexc(pal.get("lid", pal["skin_shade"])))
            tilt = side * p["brow"] * 0.35
            ctx.move_to(-w_ - 2, -h_ - 2)
            ctx.line_to(w_ + 2, -h_ - 2)
            ctx.line_to(w_ + 2, -h_ + 2 * h_ * lid + tilt * h_ * 2)
            ctx.line_to(-w_ - 2, -h_ + 2 * h_ * lid - tilt * h_ * 2)
            ctx.close_path()
            ctx.fill()
        ctx.restore()
        # brows: brow>0 = worried (inner up), brow<0 = angry (inner down); stronger range
        ang = side * p["brow"] * 26
        by = ey - 30 - p["brow_y"] * 12 - (6 * p["brow"] if p["brow"] > 0 else 0)
        ctx.save()
        ctx.translate(ex, by)
        ctx.rotate(math.radians(ang))
        ctx.set_source_rgba(*hexc(pal["brow"]))
        ctx.set_line_width(11)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(-19, 0)
        ctx.curve_to(-6, -4, 6, -4, 19, 0)
        ctx.stroke()
        ctx.restore()
    if pal.get("glasses"):  # reading glasses on a beaded chain
        ctx.set_source_rgba(*hexc(pal["glasses"]))
        ctx.set_line_width(4)
        for side in (-1, 1):
            ctx.rectangle(fx + side * 30 - 22, cy - 18, 44, 30)
            ctx.stroke()
        ctx.move_to(fx - 8, cy - 6)
        ctx.line_to(fx + 8, cy - 6)
        ctx.stroke()
        ctx.set_source_rgba(1, 1, 1, 0.0 if pal.get("eye") == "#05090D" else 0.55)  # strip of light across the lenses
        ctx.set_line_width(5)
        for side in (-1, 1):
            ctx.move_to(fx + side * 30 - 16, cy + 6)
            ctx.line_to(fx + side * 30 + 4, cy - 14)
            ctx.stroke()
        ctx.set_source_rgba(*hexc(pal.get("beads", "#C9B48A")))
        for side in (-1, 1):
            for i in range(9):
                u = i / 8
                ctx.arc(fx + side * (52 + 22 * u) , cy - 6 + u * 150 + 18 * math.sin(u * math.pi), 2.6, 0, 2 * math.pi)
                ctx.fill()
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
        ctx.set_line_width(6)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(mx - 16, my - c * 0.3)
        ctx.curve_to(mx - 6, my + c, mx + 6, my + c, mx + 16, my - c * 0.3)
        ctx.stroke()
    _expressions(ctx, p, pal, fx, cy, hw, hh, blink)


def _drop(ctx, x, y, r, rgba):
    ctx.set_source_rgba(*rgba)
    ctx.move_to(x, y - r * 1.8)
    ctx.curve_to(x + r * 1.1, y - r * 0.2, x + r, y + r, x, y + r)
    ctx.curve_to(x - r, y + r, x - r * 1.1, y - r * 0.2, x, y - r * 1.8)
    ctx.fill()


def _expressions(ctx, p, pal, fx, cy, hw, hh, blink):
    """Expression library, drawn in head space after the base features. All params 0..1 and keyframable:
    tear (welling: wet eye line, glossy highlight, then a tear down the cheek), swallow (throat bump + chin press),
    crumple (cheeks push the lower lids up: crying-smile / overwhelmed), worry (furrow lines + sweat drops),
    clench (jaw set: flat mouth with teeth, jaw muscle line)."""
    sil = pal.get("eye") == "#05090D"
    if sil:
        return
    tear, sw, cr, wo, cl = (max(0.0, min(1.0, p.get(k, 0.0))) for k in ("tear", "swallow", "crumple", "worry", "clench"))
    for side in (-1, 1):
        ex, ey = fx + side * 30, cy - 4
        h_ = max(1.5, 13 * blink)
        if tear > 0.02 and blink > 0.25:
            ctx.set_source_rgba(0.80, 0.93, 1.0, 0.85 * tear)  # water line along the lower lid
            ctx.set_line_width(3.2)
            ctx.arc(ex, ey - 2, 15, math.radians(20), math.radians(160))
            ctx.stroke()
            ctx.set_source_rgba(1, 1, 1, 0.9 * tear)  # extra glossy highlight
            ctx.arc(ex + p["look_x"] * 6 - 4, ey + p["look_y"] * 5 + 3, 2.2 + 2.2 * tear, 0, 2 * math.pi)
            ctx.fill()
        if tear > 0.55 and side == (1 if p.get("tear_side", 1) > 0 else -1):  # one tear runs down the cheek
            u = min(1.0, (tear - 0.55) / 0.45)
            ctx.set_source_rgba(0.80, 0.93, 1.0, 0.75)
            ctx.set_line_width(4.0)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.move_to(ex + 8 * side, ey + 12)
            ctx.curve_to(ex + 10 * side, ey + 12 + 25 * u, ex + 6 * side, ey + 12 + 45 * u, ex + 9 * side, ey + 14 + 58 * u)
            ctx.stroke()
            _drop(ctx, ex + 9 * side, ey + 20 + 58 * u, 4.5, (0.82, 0.94, 1.0, 0.95))
        if cr > 0.02 and blink > 0.25:  # cheeks push the lower lids up (overwhelmed / crying smile)
            ctx.set_source_rgba(*hexc(pal["skin"]))
            ctx.save()
            ctx.translate(ex, ey + 15 - 9 * cr)
            ctx.scale(19, 9 + 3 * cr)
            ctx.arc(0, 0, 1, math.pi, 2 * math.pi)
            ctx.restore()
            ctx.fill()
            ctx.set_source_rgba(*hexc(pal.get("lid", pal["skin_shade"]), 0.8 * cr))
            ctx.set_line_width(3)
            ctx.arc(ex, ey + 15 - 9 * cr, 17, math.radians(200), math.radians(340))
            ctx.stroke()
            ctx.set_source_rgba(0.85, 0.35, 0.35, 0.18 * cr)  # flush
            ctx.arc(ex + side * 18, ey + 32, 17, 0, 2 * math.pi)
            ctx.fill()
    if wo > 0.02:  # furrow lines between the brows + sweat
        ctx.set_source_rgba(*hexc(pal.get("lid", pal["skin_shade"]), 0.9 * wo))
        ctx.set_line_width(3.5)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for dx in (-5, 5):
            ctx.move_to(fx + dx, cy - 40)
            ctx.line_to(fx + dx * 1.4, cy - 24)
        ctx.stroke()
        for i, (dx, dy, r) in enumerate(((-hw * 0.82, -hh * 0.42, 6.5), (hw * 0.86, -hh * 0.2, 5.5))):
            k = min(1.0, max(0.0, wo * 1.6 - i * 0.5))
            if k > 0:
                _drop(ctx, fx * 0.5 + dx, cy + dy + 6 * k, r, (0.82, 0.94, 1.0, 0.9 * k))
    mx, my = fx, cy + 48
    if cl > 0.02:  # jaw set: teeth strip + jaw muscle
        ctx.set_source_rgba(*hexc(pal["mouth"]))
        ctx.rectangle(mx - 20, my - 6 * cl, 40, 12 * cl)
        ctx.fill()
        ctx.set_source_rgba(0.95, 0.93, 0.88, 1.0)
        ctx.rectangle(mx - 17, my - 4 * cl, 34, 8 * cl)
        ctx.fill()
        ctx.set_source_rgba(*hexc(pal["mouth"], 0.8))
        ctx.set_line_width(1.6)
        for dx in (-8, 0, 8):
            ctx.move_to(mx + dx, my - 4 * cl)
            ctx.line_to(mx + dx, my + 4 * cl)
        ctx.stroke()
        ctx.set_source_rgba(*hexc(pal.get("lid", pal["skin_shade"]), 0.7 * cl))
        ctx.set_line_width(3)
        for side in (-1, 1):
            ctx.move_to(fx + side * hw * 0.72, cy + 30)
            ctx.line_to(fx + side * hw * 0.62, cy + 52)
        ctx.stroke()
    if sw > 0.02:  # swallow: chin presses up (crease), throat bump travels
        ctx.set_source_rgba(*hexc(pal.get("lid", pal["skin_shade"]), 0.8 * sw))
        ctx.set_line_width(3)
        ctx.arc(mx, my + 30 - 4 * sw, 12, math.radians(200), math.radians(340))
        ctx.stroke()
        ctx.set_source_rgba(*hexc(pal["skin_shade"], 0.9))
        ctx.save()
        ctx.translate(fx * 0.4, cy + hh + 30 - 16 * sw)
        ctx.scale(9, 6)
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.restore()
        ctx.fill()


EXPRESSIONS = {
    "hurt": dict(brow=1.0, lid=0.35, mouth=-0.85, tear=0.45, look_y=0.6),
    "welling": dict(brow=0.95, lid=0.3, mouth=-0.7, tear=0.9, look_y=0.4),
    "ashamed": dict(brow=0.85, lid=0.55, mouth=-0.75, look_y=1.0, tear=0.35),
    "worried": dict(brow=0.9, lid=0.1, mouth=-0.45, worry=1.0, look_y=0.3),
    "set": dict(brow=-0.6, lid=0.25, mouth=0.0, clench=1.0),
    "overwhelmed_smile": dict(brow=0.8, lid=0.1, mouth=0.85, crumple=1.0, tear=0.7),
    "warm": dict(brow=0.25, lid=0.15, mouth=0.75, crumple=0.45),
}


def expr(pose, name, amount=1.0, base=None):
    """blend a named expression into pose by amount (0..1); numeric params lerp from base/pose."""
    out = dict(pose)
    for k, v in EXPRESSIONS[name].items():
        a0 = out.get(k, (base or BASE_POSE).get(k, 0.0))
        out[k] = a0 + (v - a0) * max(0.0, min(1.0, amount))
    return out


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


# --------------------------------------------------------------------------- cinematic lighting
SILHOUETTE = {k: "#05090D" for k in JONAH}


def draw_lit(ctx, pose, t=0.0, pal=JONAH, key=(-1.0, -0.4), key_color="#F2B35E", key_strength=0.55,
             shade_color="#0A1420", shade=0.55, rim=0.6, floor_shadow=True, wall_shadow=None, silhouette=False, hair_style=None):
    """Draw the character with a key light: shadow side darkened, rim light on the lit edge, cast shadows.
    key = light direction (x, y) pointing FROM the character TOWARD the light."""
    p = dict(BASE_POSE)
    p.update(pose)
    sil = {k: ("#05090D" if isinstance(v, str) and v.startswith("#") else v) for k, v in pal.items()}
    if wall_shadow:  # (dx, dy, sx, skew, alpha) long shadow thrown on the wall
        dx, dy, sx, skew, a = wall_shadow
        ctx.save()
        ctx.translate(dx, dy)
        m = cairo.Matrix(sx, 0, skew, 1.0, 0, 0)
        ctx.transform(m)
        ctx.push_group()
        draw_character(ctx, pose, sil, t, hair_style)
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(a)
        ctx.restore()
    if floor_shadow:
        ctx.save()
        ctx.translate(p["x"] - key[0] * 60 * p["s"], p["y"] + 6)
        ctx.scale(150 * p["s"], 22 * p["s"])
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.restore()
        ctx.set_source_rgba(0, 0, 0, 0.45)
        ctx.fill()
    if silhouette:
        return draw_character(ctx, pose, sil, t, hair_style)
    ctx.push_group()
    hands = draw_character(ctx, pose, pal, t, hair_style)
    # shadow side: gradient from transparent (lit side) to shade_color (far side), painted ATOP the figure only
    cx, cy = p["x"], p["y"] - 330 * p["s"]
    L = 260 * p["s"]
    g = cairo.LinearGradient(cx + key[0] * L, cy + key[1] * L, cx - key[0] * L, cy - key[1] * L)
    sc = hexc(shade_color)
    g.add_color_stop_rgba(0.0, 0, 0, 0, 0)
    g.add_color_stop_rgba(0.45, sc[0], sc[1], sc[2], shade * 0.35)
    g.add_color_stop_rgba(1.0, sc[0], sc[1], sc[2], shade)
    ctx.set_operator(cairo.OPERATOR_ATOP)
    ctx.set_source(g)
    ctx.paint()
    # warm key wash on the lit side
    kc = hexc(key_color)
    g2 = cairo.LinearGradient(cx + key[0] * L, cy + key[1] * L, cx, cy)
    g2.add_color_stop_rgba(0, kc[0], kc[1], kc[2], 0.35 * key_strength)
    g2.add_color_stop_rgba(1, kc[0], kc[1], kc[2], 0)
    ctx.set_source(g2)
    ctx.paint()
    ctx.set_operator(cairo.OPERATOR_OVER)
    fig = ctx.pop_group()
    # rim light: the silhouette offset toward the light, in the key colour, under the figure
    if rim > 0:
        ctx.save()
        ctx.translate(key[0] * 5 * p["s"], key[1] * 5 * p["s"])
        ctx.set_source_rgba(kc[0], kc[1], kc[2], rim)
        ctx.mask(fig)
        ctx.restore()
    ctx.set_source(fig)
    ctx.paint()
    return hands
