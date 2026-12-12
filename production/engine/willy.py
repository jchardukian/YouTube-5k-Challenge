#!/usr/bin/env python3
"""Big Willy Doesn't Care: the stick-figure persona renderer (talk-to-camera). $0 pipeline.

  KOKORO_DIR=/tmp/claude-0/kokoro python3 production/engine/willy.py BEATS.json OUT.mp4 [--vertical]

BEATS.json: {"voice": "am_michael", "pitch": 0.94, "beats": [{"line": "...", "act": "point", "caption": "LAZY.",
"pre": 0.2, "post": 0.4}, ...]}
acts: idle, sip, point, lean, shrug, smirk, lower_mug. Captions are big punch words, shown while the line plays.

Design rules (owner, 2026-11-29): a plain stick figure, no clothes and no anatomy. His signatures are a backwards red cap,
an oversized gold "BIG W" chain, one giant eyebrow and a cracked coffee mug. Nothing sexual is ever drawn; the name
carries the joke.
"""
import json
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import cairo
import numpy as np

FPS = 30
INK = (0.07, 0.07, 0.08)
PAPER = (0.957, 0.945, 0.918)
GOLD, GOLD_D = (0.96, 0.76, 0.22), (0.72, 0.52, 0.10)
CAP, CAP_D = (0.85, 0.16, 0.18), (0.58, 0.08, 0.10)
RED = (0.86, 0.13, 0.16)


def ease(p):
    p = max(0.0, min(1.0, p))
    return p * p * (3 - 2 * p)


def win(t, a, b):
    return ease((t - a) / (b - a)) if b > a else float(t >= a)


def lerp(a, b, p):
    return a + (b - a) * p


class Pose(dict):
    pass


def act_pose(act, u, d):
    """pose params for an act at local time u of a beat lasting d (seconds)."""
    p = dict(brow=0.0, brow_tilt=0.0, lean=0.0, arm_r=0.0, arm_l=0.0, mug=0.0, head_tilt=0.0, smirk=0.3, zoom=1.0,
             look=0.0)
    a = win(u, 0.0, 0.35)
    r = 1 - win(u, d - 0.3, d)
    if act == "sip":
        p.update(mug=a * r, brow=0.4 * a, look=-0.3 * a)
    elif act == "lower_mug":
        p.update(mug=1 - a, brow=0.5, brow_tilt=0.4, smirk=0.2)
    elif act == "point":
        p.update(arm_r=a * r, brow=-0.6 * a, lean=0.15 * a, smirk=0.0)
    elif act == "lean":
        p.update(lean=0.6 * a, brow=-1.0 * a, zoom=1.0 + 0.18 * a, smirk=-0.2, head_tilt=-4 * a)
    elif act == "shrug":
        bump = math.sin(math.pi * min(1.0, u / max(0.6, d * 0.6)))
        p.update(arm_r=-0.9 * bump, arm_l=0.9 * bump, brow=0.9 * bump, head_tilt=6 * bump, smirk=0.1)
    elif act == "smirk":
        p.update(smirk=1.0, brow=0.6 * a, brow_tilt=0.9 * a, head_tilt=-5 * a, mug=0.0)
    return p


def stroke(ctx, w, col=INK):
    ctx.set_source_rgb(*col)
    ctx.set_line_width(w)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke()


def draw_willy(ctx, p, mouth, t, blink):
    """Big Willy at origin = his hips; units ~ px at 1080p, figure ~ 820 px tall."""
    breathe = math.sin(t * 2.2) * 4
    ctx.save()
    ctx.rotate(math.radians(p["lean"] * 6))
    # legs: wide, planted (he owns the floor)
    ctx.move_to(0, 0)
    ctx.line_to(-120, 330)
    ctx.line_to(-170, 335)
    ctx.move_to(0, 0)
    ctx.line_to(120, 330)
    ctx.line_to(170, 335)
    stroke(ctx, 18)
    # spine
    nx, ny = 0, -330 + breathe
    ctx.move_to(0, 0)
    ctx.line_to(nx, ny)
    stroke(ctx, 18)
    sx, sy = nx, ny + 40
    # left arm (screen right): idle hand on hip, or shrug out
    al = p["arm_l"]
    ex, ey = sx + lerp(110, 150, al), sy + lerp(110, -10, al)
    hx, hy = ex + lerp(-30, 110, al), ey + lerp(90, -60, al)
    ctx.move_to(sx, sy)
    ctx.line_to(ex, ey)
    ctx.line_to(hx, hy)
    stroke(ctx, 16)
    # right arm (screen left): mug arm, or the point straight at camera
    ar, mg = p["arm_r"], p["mug"]
    mug_at = None
    if ar > 0:  # point: forearm foreshortened toward camera, big fist + finger
        ex, ey = sx - lerp(120, 90, ar), sy + lerp(120, 40, ar)
        hx, hy = ex - lerp(40, -10, ar), ey + lerp(110, -30, ar)
    elif ar < 0:  # shrug out
        k = -ar
        ex, ey = sx - lerp(120, 150, k), sy + lerp(120, -10, k)
        hx, hy = ex - lerp(40, 110, k), ey + lerp(110, -60, k)
    else:  # mug: hand comes up toward the mouth with mg
        ex, ey = sx - 130, sy + lerp(120, 60, mg)
        hx, hy = ex + lerp(30, 120, mg), ey + lerp(60, -150, mg)
    ctx.move_to(sx, sy)
    ctx.line_to(ex, ey)
    ctx.line_to(hx, hy)
    stroke(ctx, 16)
    if ar > 0:
        ctx.arc(hx, hy, 30 + 22 * ar, 0, 2 * math.pi)  # fist, foreshortened toward the lens
        ctx.set_source_rgb(*INK)
        ctx.fill()
        ctx.arc(hx + 4, hy - 4, 14 + 16 * ar, 0, 2 * math.pi)  # fingertip pointing straight at you
        ctx.set_source_rgb(*PAPER)
        ctx.fill_preserve()
        stroke(ctx, 9)
    else:
        mug_at = (hx, hy - 20, mg < 0.5)
    # the chain: oversized, hangs on the chest, swings a little
    sw = math.sin(t * 1.7) * 3 + p["lean"] * 10
    ctx.move_to(sx - 70, sy - 30)
    ctx.curve_to(sx - 60, sy + 70, sx + 60, sy + 70, sx + 70, sy - 30)
    for col, w in ((GOLD_D, 16), (GOLD, 10)):
        ctx.set_source_rgb(*col)
        ctx.set_line_width(w)
        ctx.stroke_preserve()
    ctx.new_path()
    for i in range(9):  # chain links
        u = i / 8
        lx = (1 - u) ** 3 * (sx - 70) + 3 * (1 - u) ** 2 * u * (sx - 60) + 3 * (1 - u) * u ** 2 * (sx + 60) + u ** 3 * (sx + 70)
        ly = (1 - u) ** 3 * (sy - 30) + 3 * (1 - u) ** 2 * u * (sy + 70) + 3 * (1 - u) * u ** 2 * (sy + 70) + u ** 3 * (sy - 30)
        ctx.arc(lx, ly, 6, 0, 2 * math.pi)
        ctx.set_source_rgb(*GOLD_D)
        ctx.fill()
    px, py = sx + sw, sy + 98
    ctx.save()
    ctx.translate(px, py)
    ctx.rotate(math.radians(sw * 1.5))
    ctx.rectangle(-62, -8, 124, 70)
    ctx.set_source_rgb(*GOLD_D)
    ctx.fill()
    ctx.rectangle(-56, -2, 112, 58)
    ctx.set_source_rgb(*GOLD)
    ctx.fill()
    ctx.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(38)
    ctx.set_source_rgb(*GOLD_D)
    e = ctx.text_extents("BIG W")
    ctx.move_to(-e.width / 2 - e.x_bearing, 40)
    ctx.show_text("BIG W")
    ctx.new_path()
    ctx.restore()
    # head
    ctx.save()
    ctx.translate(nx, ny - 120)
    ctx.rotate(math.radians(p["head_tilt"]))
    ctx.arc(0, 0, 120, 0, 2 * math.pi)
    ctx.set_source_rgb(*PAPER)
    ctx.fill_preserve()
    stroke(ctx, 16)
    # backwards cap: brim behind, sticking up-left; dome; snapback gap on the forehead
    ctx.save()
    ctx.move_to(-40, -100)
    ctx.curve_to(-150, -150, -230, -120, -250, -70)
    ctx.line_to(-200, -60)
    ctx.curve_to(-170, -95, -110, -110, -60, -80)
    ctx.close_path()
    ctx.set_source_rgb(*CAP_D)
    ctx.fill_preserve()
    stroke(ctx, 8)
    ctx.restore()
    ctx.move_to(-128, -30)
    ctx.curve_to(-125, -175, 125, -175, 128, -30)
    ctx.curve_to(60, -50, -60, -50, -128, -30)
    ctx.set_source_rgb(*CAP)
    ctx.fill_preserve()
    stroke(ctx, 10)
    ctx.move_to(-28, -44)
    ctx.curve_to(-24, -70, 24, -70, 28, -44)
    ctx.set_source_rgb(*PAPER)
    ctx.fill_preserve()
    stroke(ctx, 6)
    ctx.arc(0, -150, 9, 0, 2 * math.pi)
    ctx.set_source_rgb(*CAP_D)
    ctx.fill()
    # the eyebrow: one, huge, does all the acting
    b, bt = p["brow"], p["brow_tilt"]
    by = -2 - 22 * b
    ctx.move_to(-78, by + 6 - 10 * bt + (10 if b < 0 else 0))
    ctx.curve_to(-30, by - 18 - (14 * b if b < 0 else 0), 30, by - 18 - (14 * b if b < 0 else 0), 80, by + 6 + 26 * bt + (10 if b < 0 else 0))
    stroke(ctx, 22)
    # eyes
    lx = p["look"] * 8
    for ex_ in (-42, 42):
        if blink > 0.5:
            ctx.move_to(ex_ - 14 + lx, 34)
            ctx.line_to(ex_ + 14 + lx, 34)
            stroke(ctx, 7)
        else:
            ctx.arc(ex_ + lx, 34, 12, 0, 2 * math.pi)
            ctx.set_source_rgb(*INK)
            ctx.fill()
    # mouth: flat smirk line that opens with the voice
    sm = p["smirk"]
    mx, my = 6, 78
    if mouth > 0.08:
        ctx.save()
        ctx.translate(mx + 4 * sm, my)
        ctx.scale(38, 4 + 30 * mouth)
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.restore()
        ctx.set_source_rgb(*INK)
        ctx.fill()
    else:
        ctx.move_to(mx - 40, my + 6 * sm)
        ctx.curve_to(mx - 10, my + 6, mx + 20, my - 2 - 4 * sm, mx + 42, my - 14 * sm)
        stroke(ctx, 9)
    ctx.restore()
    if mug_at:
        mug(ctx, mug_at[0] + 20 * mg, mug_at[1] + 55 * mg, t, steam=mug_at[2])
    ctx.restore()


def mug(ctx, x, y, t, steam=True):
    ctx.save()
    ctx.translate(x, y)
    ctx.rectangle(-34, -46, 68, 84)
    ctx.set_source_rgb(1, 1, 1)
    ctx.fill_preserve()
    stroke(ctx, 9)
    ctx.arc(40, -4, 20, -math.pi / 2, math.pi / 2)
    stroke(ctx, 9)
    ctx.move_to(-10, -46)  # the crack
    ctx.line_to(2, -24)
    ctx.line_to(-8, -10)
    ctx.line_to(6, 10)
    stroke(ctx, 4)
    if steam:
        for i, dx in enumerate((-14, 12)):
            ph = t * 2 + i
            ctx.move_to(dx, -58)
            ctx.curve_to(dx + 12 * math.sin(ph), -78, dx - 12 * math.sin(ph), -98, dx + 6 * math.sin(ph), -118)
            ctx.set_source_rgba(0.4, 0.4, 0.4, 0.5)
            ctx.set_line_width(5)
            ctx.stroke()
    ctx.restore()


def caption(ctx, W, H, text, a, vertical):
    if not text or a <= 0:
        return
    ctx.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    size = 150 if not vertical else 130
    ctx.set_font_size(size)
    e = ctx.text_extents(text)
    while e.width > W * 0.86:
        size -= 8
        ctx.set_font_size(size)
        e = ctx.text_extents(text)
    s = 0.85 + 0.15 * ease(min(1.0, a * 1.5))
    cx, cy = W / 2, (H * 0.86 if not vertical else H * 0.88)
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(math.radians(-3))
    ctx.scale(s, s)
    x, y = -e.width / 2 - e.x_bearing, -e.height / 2 - e.y_bearing
    ctx.move_to(x + 8, y + 8)
    ctx.text_path(text)
    ctx.set_source_rgba(0, 0, 0, 0.9 * a)
    ctx.fill()
    ctx.move_to(x, y)
    ctx.text_path(text)
    ctx.set_source_rgba(*RED, a)
    ctx.fill()
    ctx.restore()


def render_frame(args):
    n, plan, env, W, H, vertical, work = args
    t = n / FPS
    beat = plan[-1]
    for b in plan:
        if b["t0"] <= t < b["t1"]:
            beat = b
            break
    u, d = t - beat["t0"], beat["t1"] - beat["t0"]
    p = act_pose(beat["act"], u, d)
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(*PAPER)
    ctx.paint()
    rng = np.random.default_rng(1)
    ctx.set_source_rgba(0, 0, 0, 0.035)  # paper speckle, fixed per film
    for _ in range(260):
        ctx.arc(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(1, 3), 0, 2 * math.pi)
        ctx.fill()
    floor = H
    s = (1.75 if not vertical else 1.95) * p["zoom"]
    ctx.save()
    ctx.translate(W / 2 + (0 if vertical else 0), (H * 1.08 if not vertical else H * 0.80) + 335 * s)
    ctx.scale(s, s)
    ctx.translate(0, -335)
    ctx.save()  # contact shadow
    ctx.translate(0, 340)
    ctx.scale(260, 18)
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.12)
    ctx.fill()
    i = int(t * FPS)
    mouth = float(env[i]) if i < len(env) else 0.0
    blink = 1.0 if (t % 3.7) < 0.12 else 0.0
    draw_willy(ctx, p, mouth, t, blink)
    ctx.restore()
    a = win(u, beat["pre"], beat["pre"] + 0.12) * (1 - win(u, d - 0.15, d))
    caption(ctx, W, H, beat.get("caption"), a, vertical)
    surf.write_to_png(os.path.join(work, f"f{n:05d}.png"))


def main():
    spec = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    vertical = "--vertical" in sys.argv
    W, H = (1080, 1920) if vertical else (1920, 1080)
    from kokoro_onnx import Kokoro
    kd = os.environ.get("KOKORO_DIR", "/tmp/claude-0/kokoro")
    k = Kokoro(os.path.join(kd, "model.onnx"), os.path.join(kd, "voices.npz"))
    SR = 24000
    audio, plan, t = [], [], 0.0
    for b in spec["beats"]:
        if b["line"].strip():
            s, _ = k.create(b["line"], voice=spec.get("voice", "am_michael"), speed=spec.get("speed", 1.0), lang="en-us")
            s = s.astype(np.float32)
        else:
            s = np.zeros(1, np.float32)
        pre, post = b.get("pre", 0.15), b.get("post", 0.35)
        seg = np.concatenate([np.zeros(int(pre * SR), np.float32), s, np.zeros(int(post * SR), np.float32)])
        plan.append(dict(t0=t, t1=t + len(seg) / SR, act=b.get("act", "idle"), caption=b.get("caption"), pre=pre))
        audio.append(seg)
        t += len(seg) / SR
    voice = np.concatenate(audio)
    hop = SR // FPS
    env = np.array([np.sqrt(np.mean(voice[i * hop:(i + 1) * hop] ** 2)) for i in range(len(voice) // hop)])
    env = np.clip(env / (np.percentile(env[env > 0], 90) + 1e-9) * 0.8, 0, 1)
    env[env < 0.12] = 0
    import soundfile as sf
    work = out + "_work"
    os.makedirs(work, exist_ok=True)
    raw = os.path.join(work, "voice.wav")
    sf.write(raw, voice, SR)
    nframes = int(t * FPS)
    with Pool(os.cpu_count() or 4) as pool:
        pool.map(render_frame, [(n, plan, env, W, H, vertical, work) for n in range(nframes)], chunksize=8)
    pitch = spec.get("pitch", 1.0)  # <1 = deeper; tempo is restored so lip timing holds
    af = f"asetrate={int(SR * pitch)},aresample={SR},atempo={1 / pitch:.4f}," if pitch != 1.0 else ""
    af += "highpass=f=70,acompressor=threshold=-18dB:ratio=3:attack=5:release=80,loudnorm=I=-14:TP=-1.5"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(work, "f%05d.png"),
                    "-i", raw, "-af", af, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "aac",
                    "-b:a", "192k", "-shortest", out], check=True)
    print(out, f"{t:.1f}s")


if __name__ == "__main__":
    main()
