#!/usr/bin/env python3
"""S1 opening (~30 s): "Why You Keep Breaking Promises to Yourself". $0 pipeline:
rig2d (articulated 2D character) + Kokoro narration + original code score + ffmpeg.

  KOKORO_DIR=/tmp/claude-0/kokoro python3 production/engine/s1_opening.py OUT.mp4
"""
import math
import os
import subprocess
import sys

import cairo
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig2d as r  # noqa: E402
from rig2d import Track, ease, hexc  # noqa: E402

FPS = 24
WALL, FLOOR, LAMP, BLUE, NOTE, RED, CREAM = "#132634", "#0B151D", "#F2B35E", "#1B3550", "#F5D04A", "#E5484D", "#F3E9D8"
LINES = [
    (1, "How many times have you started over on a Monday?"),
    (2, "Jonah's doing it again. Gym at six. No phone in bed."),
    (3, "He sticks it to the mirror. Right on top of the last one."),
    (4, "And the one before that. And the one before that."),
    (5, "Here's the truth. You don't break these promises because you're lazy."),
    (6, "You break them because they were never built to be kept."),
    (7, "By the end of this, you'll have one you can keep. Tonight."),
]


def room(ctx, lamp_on=1.0, lamp_x=0.5, floor_y=900):
    ctx.set_source_rgba(*hexc(WALL))
    ctx.paint()
    ctx.set_source_rgba(*hexc(FLOOR))
    ctx.rectangle(0, floor_y, r.W, r.H - floor_y)
    ctx.fill()
    if lamp_on > 0:
        r.radial_light(ctx, lamp_x * r.W, 380, 900, LAMP, 0.32 * lamp_on)
    if lamp_on < 1:
        r.radial_light(ctx, 1500, 200, 1400, BLUE, 0.35 * (1 - lamp_on))


def desk(ctx, x=960, y=700, w=900):
    ctx.set_source_rgba(*hexc("#3A2A20"))
    ctx.rectangle(x - w / 2, y, w, 26)
    ctx.fill()
    ctx.set_source_rgba(*hexc("#2E2119"))  # solid front panel hides the legs of a seated character
    ctx.rectangle(x - w / 2 + 10, y + 26, w - 20, 210)
    ctx.fill()
    ctx.set_source_rgba(*hexc("#2A1E17"))
    ctx.rectangle(x - w / 2 + 30, y + 26, 30, 300)
    ctx.rectangle(x + w / 2 - 60, y + 26, 30, 300)
    ctx.fill()


def desk_lamp(ctx, x, y, on=1.0):
    ctx.set_source_rgba(*hexc("#22303A"))
    ctx.set_line_width(14)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x, y)
    ctx.line_to(x + 40, y - 180)
    ctx.line_to(x - 60, y - 260)
    ctx.stroke()
    ctx.move_to(x - 120, y - 230)
    ctx.line_to(x - 20, y - 300)
    ctx.line_to(x + 10, y - 250)
    ctx.close_path()
    ctx.fill()
    if on > 0:
        ctx.set_source_rgba(*hexc(LAMP, 0.12 * on))
        ctx.move_to(x - 115, y - 228)
        ctx.line_to(x + 8, y - 248)
        ctx.line_to(x + 60, y + 2)
        ctx.line_to(x - 240, y + 2)
        ctx.close_path()
        ctx.fill()


def mirror(ctx, x, y, w, h, notes=0, seed=3, fade=0.55, new_note=None, glow=0.0):
    ctx.set_source_rgba(*hexc("#0E1A24"))
    ctx.rectangle(x - 14, y - 14, w + 28, h + 28)
    ctx.fill()
    g = cairo.LinearGradient(x, y, x + w, y + h)
    g.add_color_stop_rgba(0, 0.36, 0.47, 0.55, 1)
    g.add_color_stop_rgba(1, 0.16, 0.24, 0.31, 1)
    ctx.set_source(g)
    ctx.rectangle(x, y, w, h)
    ctx.fill()
    rng = np.random.default_rng(seed)
    for i in range(notes):
        nx, ny = x + rng.uniform(0.08, 0.92) * w, y + rng.uniform(0.08, 0.92) * h
        r.sticky(ctx, nx, ny, rng.uniform(70, 100), rot=rng.uniform(-14, 14), color="#D9C27A", alpha=fade + rng.uniform(-0.1, 0.1))
    if new_note:
        if glow > 0:
            r.radial_light(ctx, new_note[0], new_note[1], 220, NOTE, 0.45 * glow)
        r.sticky(ctx, new_note[0], new_note[1], 110, rot=-4, text="GYM 6AM\nNO PHONE", font_size=26)


def window(ctx, x, y, w, h, moon=True):
    ctx.set_source_rgba(*hexc("#0A1622"))
    ctx.rectangle(x, y, w, h)
    ctx.fill()
    if moon:
        ctx.set_source_rgba(*hexc(CREAM, 0.85))
        ctx.arc(x + w * 0.7, y + h * 0.3, 28, 0, 2 * math.pi)
        ctx.fill()
    ctx.set_source_rgba(*hexc("#24384A"))
    ctx.set_line_width(10)
    ctx.rectangle(x, y, w, h)
    ctx.move_to(x + w / 2, y)
    ctx.line_to(x + w / 2, y + h)
    ctx.stroke()


def camera(ctx, z, cx, cy):
    ctx.translate(r.W / 2, r.H / 2)
    ctx.scale(z, z)
    ctx.translate(-cx, -cy)


# ------------------------------------------------------------------ shots: f(ctx, t, dur, T) ; T = time
def s1(ctx, t, dur, T):
    ctx.set_source_rgba(*hexc("#2B1F18"))
    ctx.paint()
    r.radial_light(ctx, 800, 300, 1300, LAMP, 0.45)
    txt = "GYM 6AM\nNO PHONE"
    n = int(len(txt) * ease(min(1, max(0, (t - 0.4) / (dur * 0.7)))))
    r.sticky(ctx, 900, 560, 620, rot=-3, text=txt[:n], font_size=120)
    # writing hand with marker follows the text
    k = n % 9
    hx = 760 + k * 55 + 6 * math.sin(T * 40)
    hy = 520 + (180 if n > 8 else 0) + 8 * math.cos(T * 33)
    ctx.set_source_rgba(*hexc("#1D2A33"))
    ctx.set_line_width(22)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(hx, hy)
    ctx.line_to(hx + 70, hy + 150)
    ctx.stroke()
    ctx.set_source_rgba(*hexc(r.JONAH["skin"]))
    ctx.arc(hx + 85, hy + 175, 70, 0, 2 * math.pi)
    ctx.fill()
    ctx.set_source_rgba(*hexc(r.JONAH["hoodie"]))
    ctx.move_to(hx + 110, hy + 220)
    ctx.line_to(hx + 520, hy + 700)
    ctx.line_to(hx + 760, hy + 500)
    ctx.line_to(hx + 170, hy + 130)
    ctx.close_path()
    ctx.fill()
    r.vignette(ctx, 0.6)


def s2(ctx, t, dur, T):
    room(ctx, lamp_x=0.42)
    window(ctx, 1350, 180, 300, 360)
    tr = Track([
        (0.0, dict(sit=1.0, y=900, r_sh=-40, r_el=-80, l_sh=30, l_el=70, head_tilt=8, brow=0.2, look_y=0.8, mouth=-0.2)),
        (0.9, dict(r_sh=-150, r_el=-30, look_y=-0.2, look_x=0.4)),       # reaches to peel the note
        (1.5, dict(r_sh=-120, r_el=-60)),
        (1.9, dict(sit=1.0, y=900, lean=10)),
        (2.9, dict(sit=0.0, y=900, lean=0, head_tilt=0, brow=-0.3, mouth=0.1, look_y=0.0)),  # stands up, determined
        (3.6, dict(head_turn=0.6, look_x=0.8, l_hip=10, r_hip=-12, r_kn=12)),               # turns toward the door
    ])
    p = tr.at(t)
    p.update(x=900, s=1.0)
    hands = r.draw_character(ctx, p, t=T)
    desk(ctx, 900, 720, 820)
    desk_lamp(ctx, 640, 720)
    if t < 1.2:
        r.sticky(ctx, 1080, 700, 70, rot=8)
    r.hud(ctx, "PROMISES KEPT", "0", alpha=min(1, t / 0.6))
    r.vignette(ctx)


def s3(ctx, t, dur, T):
    room(ctx, lamp_x=0.8)
    mirror(ctx, 260, 150, 520, 640, notes=6, seed=1, new_note=(500, 420) if t > 1.8 else None)
    tr = Track([
        (0.0, dict(x=1150, facing=-1, r_sh=-20, r_el=10, l_sh=20, head_turn=0.3, brow=0.1)),
        (1.6, dict(x=1000, r_sh=-95, r_el=-10, lean=8, look_x=0.6)),       # arm extends to the mirror
        (2.2, dict(r_sh=-98, r_el=-4)),
        (2.6, dict(r_sh=-92, r_el=-14)),                                    # palm smooths the note
        (3.0, dict(r_sh=-98, r_el=-4)),
        (3.6, dict(r_sh=-20, r_el=10, lean=0, brow=0.5, mouth=-0.3)),
    ])
    p = tr.at(t)
    p.update(s=1.05)
    r.draw_character(ctx, p, t=T)
    r.hud(ctx, "PROMISES KEPT", "0")
    r.vignette(ctx)


def s4(ctx, t, dur, T):
    z = 1.7 - 0.7 * ease(t / dur)
    ctx.save()
    camera(ctx, z, 820, 480)
    room(ctx, lamp_x=0.75)
    mirror(ctx, 330, 90, 900, 720, notes=46, seed=7, fade=0.5, new_note=(620, 380))
    r.draw_character(ctx, dict(x=1450, facing=-1, s=0.9, brow=0.6, mouth=-0.5, head_tilt=6, look_x=0.7, look_y=0.3), t=T)
    ctx.restore()
    r.hud(ctx, "PROMISES KEPT", "0")
    if t > dur * 0.55:
        r.caption_word(ctx, "and the one before that.", 1080, 1000, size=70, alpha=min(1, (t - dur * 0.55) / 0.4))
    r.vignette(ctx)


def s5(ctx, t, dur, T):
    ctx.set_source_rgba(*hexc("#0E1A24"))
    ctx.paint()
    g = cairo.LinearGradient(0, 0, r.W, 0)
    g.add_color_stop_rgba(0, 0.55, 0.42, 0.24, 1)
    g.add_color_stop_rgba(1, 0.12, 0.2, 0.3, 1)
    ctx.set_source(g)
    ctx.rectangle(120, 60, r.W - 240, r.H - 120)
    ctx.fill()
    tr = Track([
        (0.0, dict(brow=0.0, look_y=0.6, mouth=0.0, head_tilt=0)),
        (1.4, dict(brow=0.2, look_y=0.6)),
        (2.4, dict(look_y=-0.1, brow=0.7, mouth=-0.5)),          # eyes lift to the reflection; brows pinch
        (3.2, dict(head_tilt=-4, mouth_open=0.0)),
        (3.5, dict(head_tilt=2)),                                 # swallow (small dip)
        (4.5, dict(brow=0.9, mouth=-0.7)),
    ])
    p = tr.at(t)
    p.update(x=960, y=2330, s=2.9)
    r.draw_character(ctx, p, t=T)
    rng = np.random.default_rng(5)
    for i in range(14):
        side = i % 2
        r.sticky(ctx, (rng.uniform(170, 520) if side == 0 else rng.uniform(1400, 1750)), rng.uniform(120, 960), rng.uniform(120, 170),
                 rot=rng.uniform(-15, 15), color="#D9C27A", alpha=0.75)
    r.vignette(ctx, 0.65)


def s6(ctx, t, dur, T):
    ctx.set_source_rgba(*hexc("#1A2C3B"))
    ctx.paint()
    r.radial_light(ctx, 600, 300, 1200, LAMP, 0.25)
    curl = 0.35 * ease(t / (dur * 0.35))
    fall = max(0.0, t - dur * 0.35)
    y = 470 + 0.5 * 900 * fall * fall
    rot = -6 + 140 * fall
    x = 960 + 160 * math.sin(fall * 2.4)
    r.sticky(ctx, x, y, 520, rot=rot, color="#D9C27A", curl=curl, text="START\nMONDAY", font_size=110, ink="#5A5040")
    if t > dur * 0.45:
        r.caption_word(ctx, "never built to be kept.", 1100, 230, size=88, alpha=min(1, (t - dur * 0.45) / 0.4))
    r.vignette(ctx, 0.6)


def s7(ctx, t, dur, T):
    off = ease(min(1, max(0, (t - 1.6) / 0.25)))
    room(ctx, lamp_on=1 - off, lamp_x=0.3)
    mirror(ctx, 1100, 150, 520, 640, notes=20, seed=9, fade=0.45, new_note=(1360, 420), glow=off)
    # wall switch
    ctx.set_source_rgba(*hexc(CREAM, 0.9))
    ctx.rectangle(760, 470, 50, 80)
    ctx.fill()
    tr = Track([
        (0.0, dict(x=560, r_sh=-20, r_el=10, brow=0.3, mouth=0.0)),
        (1.2, dict(r_sh=-75, r_el=-25, look_x=0.8)),            # reaches for the switch
        (1.7, dict(r_sh=-78, r_el=-30)),
        (2.4, dict(r_sh=-20, r_el=10, head_turn=0.5, look_x=1.0, brow=-0.2, mouth=0.3)),   # looks at the glowing note, small resolve
    ])
    p = tr.at(t)
    p.update(s=1.0)
    r.draw_character(ctx, p, t=T, pal=dict(r.JONAH, hoodie="#E8772E" if off < 0.5 else "#B5602A"))
    if t > 2.6:
        r.caption_word(ctx, "tonight.", 1240, 900, size=96, color=NOTE, alpha=min(1, (t - 2.6) / 0.4))
    r.hud(ctx, "PROMISES KEPT", "0")
    r.vignette(ctx, 0.6)


SHOTS = {1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7}


def main():
    out = sys.argv[1]
    work = out + "_work"
    os.makedirs(work, exist_ok=True)
    from kokoro_onnx import Kokoro
    import soundfile as sf
    kd = os.environ.get("KOKORO_DIR", "/tmp/claude-0/kokoro")
    k = Kokoro(os.path.join(kd, "model.onnx"), os.path.join(kd, "voices.npz"))
    audio, plan, tcur = [np.zeros(int(24000 * 0.4), np.float32)], [], 0.4
    for shot, text in LINES:
        s, sr = k.create(text, voice="am_michael", speed=1.0, lang="en-us")
        dur = len(s) / sr + 0.55
        plan.append((shot, tcur - (0.4 if shot == 1 else 0), dur + (0.4 if shot == 1 else 0)))
        audio += [s, np.zeros(int(sr * 0.55), np.float32)]
        tcur += dur
    audio.append(np.zeros(int(24000 * 1.0), np.float32))
    voice = np.concatenate(audio)
    sf.write(os.path.join(work, "voice.wav"), voice, 24000)
    total = len(voice) / 24000
    plan[-1] = (plan[-1][0], plan[-1][1], total - plan[-1][1])
    frame = 0
    for shot, st, dur in plan:
        for i in range(int(round(dur * FPS))):
            t = i / FPS
            surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, r.W, r.H)
            ctx = cairo.Context(surf)
            SHOTS[shot](ctx, t, dur, st + t)
            if shot == 1 and t < 0.5:  # fade in
                ctx.set_source_rgba(0, 0, 0, 1 - t / 0.5)
                ctx.paint()
            surf.write_to_png(os.path.join(work, f"f{frame:05d}.png"))
            frame += 1
    vid = frame / FPS
    score = os.path.join(work, "score.wav")
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "score.py"), score, f"{vid:.2f}", "--seed", "8"],
                   check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(work, "f%05d.png"),
                    "-i", os.path.join(work, "voice.wav"), "-i", score,
                    "-filter_complex", "[1:a]aresample=48000,apad,asplit=2[v][sc];[2:a]aresample=48000,volume=0.5[m];"
                    "[m][sc]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=600[md];"
                    f"[v][md]amix=inputs=2:duration=first:normalize=0,afade=t=out:st={vid - 1.0:.2f}:d=1.0[a]",
                    "-map", "0:v", "-map", "[a]", "-t", f"{vid:.2f}", "-c:v", "libx264", "-preset", "slow", "-crf", "20",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out], check=True)
    subprocess.run(["rm", "-rf", work])
    print(out, f"{vid:.1f}s")


if __name__ == "__main__":
    main()
