#!/usr/bin/env python3
"""A1 animated opening ("Page Nine"): code-drawn 2D film with Kokoro narration.

  KOKORO_DIR=/path/with/model.onnx+voices.npz python3 production/engine/a1_render.py OUT.mp4

Style (production/pilots/A1-animated/opening/story.md): two inks on paper - ink blue and cream,
amber lamp, one red accent (her handwriting). Faceless narrow man whose glasses catch the light;
she is never shown. Handwriting font: Caveat (SIL OFL 1.1, production/engine/fonts/).
Shot timings follow the narration, so the picture always lands on the line it illustrates.
"""
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1920, 1080, 24
HERE = os.path.dirname(os.path.abspath(__file__))
INK, SHADOW, CREAM, AMBER, BLUE, GREEN, RED = "#1F2A44", "#141B2E", "#EFE6D2", "#F2B35E", "#6C8CA8", "#3F6B4F", "#C8443A"
NARR, HER = ("am_michael", 0.92), ("af_heart", 0.88)


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def hand(size, bold=False):
    return ImageFont.truetype(os.path.join(HERE, "fonts", f"caveat-latin-{700 if bold else 400}-normal.woff"), size)


# ------------------------------------------------------------------ script (segment -> shot)
SEGMENTS = [
    (1, NARR, "The notebook has been on the kitchen table for three days."),
    (2, NARR, "Green cover. Her handwriting on the spine."),
    (3, NARR, "Eleven years married, and you have never once opened it."),
    (4, NARR, "Tonight, she's asleep. The kettle is still warm."),
    (5, NARR, "You tell yourself you'll read one page. Just to know she's okay."),
    (6, NARR, "Page one is a shopping list."),
    (6, NARR, "Page two is a dream about the sea."),
    (7, NARR, "Page nine is about you."),
    (7, HER, "He says goodnight from the other room now."),
    (8, NARR, "You close it."),
    (8, NARR, "You open it again."),
    (9, NARR, "Every night that week, you read a little further."),
    (10, NARR, "And with every page, you get smaller."),
    (11, HER, "He used to ask me things."),
    (11, HER, "I laughed at dinner, and he didn't look up."),
    (11, HER, "I don't think he'd notice if I left."),
    (12, NARR, "You start listening for her footsteps."),
    (13, NARR, "You start rehearsing apologies you never say out loud. Because saying them would mean admitting you read it."),
    (14, NARR, "On the eighth night, you turn to the next page."),
    (15, NARR, "The ink is still wet."),
    (15, NARR, "It's dated today."),
    (16, NARR, "And it isn't written about you."),
    (16, NARR, "It's written to you."),
    (17, HER, "You've been reading since Tuesday. I know. I'm the one who left it out."),
    (17, HER, "Keep going."),
    (18, HER, "There's something I can't say out loud."),
]
GAP = 0.55  # silence after each segment


def make_audio(work):
    from kokoro_onnx import Kokoro
    import soundfile as sf
    kd = os.environ.get("KOKORO_DIR", "/tmp/claude-0/kokoro")
    k = Kokoro(os.path.join(kd, "model.onnx"), os.path.join(kd, "voices.npz"))
    sr, chunks, timeline, t = 24000, [np.zeros(int(24000 * 1.0), np.float32)], [], 1.0
    for shot, (voice, speed), text in SEGMENTS:
        s, sr = k.create(text, voice=voice, speed=speed, lang="en-us")
        gap = GAP + (0.35 if voice == "af_heart" else 0)
        timeline.append((shot, t, len(s) / sr, text))
        chunks += [s, np.zeros(int(sr * gap), np.float32)]
        t += len(s) / sr + gap
    chunks.append(np.zeros(int(sr * 1.6), np.float32))
    audio = np.concatenate(chunks)
    sf.write(os.path.join(work, "voice.wav"), audio, sr)
    return timeline, len(audio) / sr


# ------------------------------------------------------------------ drawing helpers
def canvas(color):
    return np.full((H, W, 3), rgb(color), np.float32)


YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)


def light(a, cx, cy, r, color, alpha):
    d = np.sqrt((XX - cx * W) ** 2 + (YY - cy * H) ** 2) / (r * W)
    m = np.clip(1 - d, 0, 1) ** 1.8 * alpha
    a += (np.array(rgb(color), np.float32) - a * 0.35) * m[..., None]
    return a


def linear_light(a, x0, x1, color, alpha):
    m = np.clip((XX / W - x1) / (x0 - x1), 0, 1) * alpha
    a += (np.array(rgb(color), np.float32) - a * 0.35) * m[..., None]
    return a


def vignette(a, strength=0.55):
    d = np.sqrt(((XX - W / 2) / (W / 2)) ** 2 + ((YY - H / 2) / (H / 2)) ** 2)
    return a * np.clip(1 - strength * np.clip(d - 0.45, 0, None) ** 1.5, 0.2, 1)[..., None]


def to_img(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def finish(img, seed):
    a = np.asarray(img, np.float32)
    rng = np.random.default_rng(seed)
    a += rng.normal(0, 6.5, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1)
    return to_img(a)


def camera(img, z, fx=0.5, fy=0.5, dx=0.0):
    if abs(z - 1) < 1e-3 and dx == 0:
        return img
    vw, vh = W / z, H / z
    cx = min(max(fx * W + dx * W, vw / 2), W - vw / 2)
    cy = min(max(fy * H, vh / 2), H - vh / 2)
    return img.resize((W, H), Image.BICUBIC, box=(cx - vw / 2, cy - vh / 2, cx + vw / 2, cy + vh / 2))


def ease(p):
    p = min(max(p, 0.0), 1.0)
    return p * p * (3 - 2 * p)


def P(x, y):
    return (x * W, y * H)


def man(d, x, foot_y, h, pose="stand", lit=1.0, facing=1):
    """Faceless narrow figure. h = standing height as fraction of frame height."""
    hh = h * H
    head_w, head_h = 0.045 * W * h / 0.42, 0.075 * H * h / 0.42
    if pose == "sit_front":
        top = foot_y * H - hh * 0.58
    else:
        top = foot_y * H - hh
    cx = x * W
    body_top = top + head_h * 1.05
    bw = head_w * 1.55
    if pose == "sit_front":
        d.rounded_rectangle([cx - bw, body_top, cx + bw, foot_y * H], radius=int(bw * 0.6), fill=BLUE)
    else:
        d.rounded_rectangle([cx - bw * 0.8, body_top, cx + bw * 0.8, body_top + hh * 0.45], radius=int(bw * 0.5), fill=BLUE)
        legw = bw * 0.33
        d.rectangle([cx - bw * 0.55, body_top + hh * 0.42, cx - bw * 0.55 + legw, foot_y * H], fill=SHADOW)
        d.rectangle([cx + bw * 0.55 - legw, body_top + hh * 0.42, cx + bw * 0.55, foot_y * H], fill=SHADOW)
    d.ellipse([cx - head_w / 2, top, cx + head_w / 2, top + head_h], fill=CREAM)
    if pose != "back":
        g = head_w * 0.27
        lens = tuple(int(c * (0.25 + 0.75 * lit) + 30 * (1 - lit)) for c in rgb(AMBER))
        off = head_w * 0.12 * facing if pose == "profile" else 0
        for sx in ((-0.22, 0.22) if pose != "profile" else (0.18 * facing,)):
            ex, ey = cx + sx * head_w + off, top + head_h * 0.42
            d.ellipse([ex - g / 2, ey - g / 2, ex + g / 2, ey + g / 2], fill=lens, outline=SHADOW, width=3)


def page(d, box, lines_from=0.18, spacing=0.06, tint=1.0):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=tuple(int(c * tint) for c in rgb(CREAM)))
    hgt = y1 - y0
    y = y0 + hgt * lines_from
    while y < y1 - 10:
        d.line([x0 + 30, y, x1 - 30, y], fill=tuple(int(c * tint) for c in (176, 192, 212)), width=2)
        y += hgt * spacing


def write(d, xy, text, size, frac=1.0, fill=RED, bold=False, alpha=255, slant=0):
    n = int(len(text) * min(max(frac, 0), 1))
    if n <= 0:
        return
    col = rgb(fill) + (alpha,)
    d.text(xy, text[:n], font=hand(size, bold), fill=col)


def kitchen(a_or_none=None, lamp=0.55, lamp_r=0.35, scale=1.0, cx=0.5):
    a = canvas(INK)
    a[int(0.78 * H):] = rgb(SHADOW)
    a = light(a, cx, 0.36, lamp_r, AMBER, lamp)
    img = to_img(vignette(a, 0.5))
    d = ImageDraw.Draw(img, "RGBA")
    return img, d


# ------------------------------------------------------------------ shots: f(t, dur, ev) -> Image
def s1(t, dur, ev):
    img, d = kitchen()
    d.line([P(0.5, 0), P(0.5, 0.27)], fill=SHADOW, width=4)
    d.polygon([P(0.46, 0.30), P(0.54, 0.30), P(0.52, 0.26), P(0.48, 0.26)], fill=SHADOW, outline=AMBER, width=4)
    d.rectangle([P(0.30, 0.62), P(0.70, 0.645)], fill="#2A2420")
    for x in (0.32, 0.67):
        d.rectangle([P(x, 0.645), P(x + 0.01, 0.90)], fill="#2A2420")
    d.polygon([P(0.46, 0.615), P(0.54, 0.615), P(0.545, 0.625), P(0.455, 0.625)], fill=GREEN)
    d.line([P(0.50, 0.625), P(0.503, 0.66)], fill=RED, width=4)
    d.rectangle([P(0.78, 0.20), P(0.92, 0.55)], fill=SHADOW, outline="#2A3552", width=6)
    for i, (x, y) in enumerate([(0.80, 0.27), (0.84, 0.33), (0.89, 0.30), (0.82, 0.45), (0.87, 0.41), (0.90, 0.48)]):
        if (int(t * 1.3) + i) % 7:
            d.ellipse([P(x, y), P(x + 0.004, y + 0.007)], fill=CREAM)
    d.line([P(0.15, 0.30), P(0.15, 0.33)], fill=SHADOW, width=5)
    d.rounded_rectangle([P(0.125, 0.33), P(0.175, 0.70)], radius=30, fill="#5A3A34")
    return camera(img, 1 + 0.06 * ease(t / dur), 0.5, 0.6)


def s2(t, dur, ev):
    a = canvas(SHADOW)
    a = light(a, 0.0, 0.0, 1.2, AMBER, 0.45)
    img = to_img(a)
    cover = Image.new("RGBA", (int(0.70 * W), int(0.62 * H)), rgb(GREEN) + (255,))
    cd = ImageDraw.Draw(cover)
    for k in range(-cover.height, cover.width, 14):
        cd.line([(k, 0), (k + cover.height, cover.height)], fill=(80, 128, 96, 90), width=2)
    cd.rectangle([0, 0, 46, cover.height], fill=(48, 86, 62, 255))
    cd.text((6, cover.height * 0.42), "I.", font=hand(70, True), fill=rgb(RED))
    cd.rectangle([cover.width * 0.62, cover.height - 8, cover.width * 0.64, cover.height], fill=rgb(RED))
    cover = cover.rotate(8, expand=True, resample=Image.BICUBIC)
    img.paste(cover, (int(W / 2 - cover.width / 2), int(H / 2 - cover.height / 2)), cover)
    d = ImageDraw.Draw(img, "RGBA")
    d.line([(W * 0.62, H * 0.86), (W * 0.64, H * 1.0)], fill=RED, width=10)
    return camera(img, 1.04, 0.5, 0.5, dx=-0.02 + 0.02 * ease(t / dur))


def s3(t, dur, ev):
    a = canvas(INK)
    a = light(a, 0.72, 0.45, 0.25, AMBER, 0.6)
    img = to_img(vignette(a))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([P(0.08, 0.15), P(0.26, 0.85)], fill=SHADOW, outline="#2A3552", width=8)
    man(d, 0.17, 0.85, 0.55, "profile", lit=0.9, facing=1)
    d.rectangle([P(0.60, 0.68), P(0.98, 0.70)], fill="#2A2420")
    d.polygon([P(0.70, 0.668), P(0.75, 0.668), P(0.755, 0.68), P(0.695, 0.68)], fill=GREEN)
    return img


def s4(t, dur, ev):
    a = canvas(INK)
    img = to_img(vignette(a))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([P(0.18, 0.20), P(0.30, 0.80)], fill="#2A3552")
    glow = int(255 * max(0.0, 1 - t / (dur * 0.8)))
    d.rectangle([P(0.18, 0.795), P(0.30, 0.80)], fill=rgb(AMBER) + (glow,))
    d.rectangle([P(0.60, 0.72), P(1.0, 0.74)], fill="#2A2420")
    kx, ky = 0.80, 0.72
    d.rounded_rectangle([P(kx - 0.05, ky - 0.11), P(kx + 0.05, ky)], radius=22, fill=SHADOW)
    d.arc([P(kx + 0.03, ky - 0.09), P(kx + 0.08, ky - 0.03)], 270, 90, fill=SHADOW, width=10)
    d.polygon([P(kx - 0.05, ky - 0.07), P(kx - 0.09, ky - 0.10), P(kx - 0.05, ky - 0.05)], fill=SHADOW)
    for i in range(3):
        pts = []
        for k in range(30):
            yy = ky - 0.13 - k * 0.006
            xx = kx - 0.02 + i * 0.02 + 0.008 * math.sin(k * 0.35 + t * 2.2 + i)
            pts.append(P(xx, yy))
        al = int(110 * (0.6 + 0.4 * math.sin(t * 1.5 + i)))
        d.line(pts, fill=rgb(CREAM) + (al,), width=3)
    return img


def table_front(t, dur, lamp=0.6, r=0.30, clock=None, pages=0, turn_at=None):
    a = canvas(INK)
    a = light(a, 0.5, 0.30, r, AMBER, lamp)
    a = vignette(a, 0.8)
    img = to_img(a)
    d = ImageDraw.Draw(img, "RGBA")
    man(d, 0.5, 0.66, 0.42, "sit_front", lit=0.8)
    d.rectangle([P(0.22, 0.66), P(0.78, 0.70)], fill="#2A2420")
    d.rectangle([P(0.22, 0.70), P(0.78, 1.0)], fill=SHADOW)
    d.polygon([P(0.44, 0.655), P(0.56, 0.655), P(0.565, 0.668), P(0.435, 0.668)], fill=CREAM)
    for k in range(pages):
        d.line([P(0.44 - 0.002 * k, 0.654 - 0.0015 * k), P(0.50, 0.654 - 0.0015 * k)], fill=(200, 190, 170), width=2)
    d.rounded_rectangle([P(0.515, 0.648), P(0.545, 0.662)], radius=8, fill=CREAM)
    if turn_at is not None and turn_at <= t < turn_at + 0.7:
        p = (t - turn_at) / 0.7
        x = 0.56 - 0.12 * p
        d.polygon([P(0.50, 0.655), P(x, 0.64 - 0.03 * math.sin(p * math.pi)), P(x, 0.665)], fill=(236, 226, 206))
    if clock:
        cx, cy, r2 = 0.82 * W, 0.22 * H, 0.025 * W
        d.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], fill=CREAM, outline=SHADOW, width=4)
        hh, mm = clock
        for ang, ln, wd in (((hh % 12 + mm / 60) * 30, 0.5, 6), (mm * 6, 0.8, 4)):
            rad = math.radians(ang - 90)
            d.line([(cx, cy), (cx + math.cos(rad) * r2 * ln, cy + math.sin(rad) * r2 * ln)], fill=SHADOW, width=wd)
    return img


def s5(t, dur, ev):
    return camera(table_front(t, dur), 1 + 0.10 * ease(t / dur), 0.5, 0.55)


def notebook_top(tint=1.0):
    a = canvas("#0E1322")
    img = to_img(a)
    d = ImageDraw.Draw(img, "RGBA")
    page(d, (int(0.06 * W), int(0.05 * H), int(0.495 * W), int(0.95 * H)), tint=tint)
    page(d, (int(0.505 * W), int(0.05 * H), int(0.94 * W), int(0.95 * H)), tint=tint)
    d.rectangle([P(0.488, 0.05), P(0.512, 0.95)], fill=(170, 160, 140, 120))
    return img, d


def s6(t, dur, ev):
    img, d = notebook_top()
    turn = ev[1] - 0.2
    items = ["milk", "lemons", "bin bags", "call mum"]
    for i, it in enumerate(items):
        write(d, P(0.10, 0.17 + i * 0.1), it, 74, frac=(t - 0.3 - i * 0.35) * 3)
    if t >= turn + 0.6:
        for k in range(3):
            pts = [P(0.56 + 0.32 * j / 40, 0.45 + k * 0.08 + 0.025 * math.sin(j * 0.6)) for j in range(41)]
            d.line(pts, fill=RED, width=5)
        d.ellipse([P(0.80, 0.20), P(0.86, 0.30)], outline=RED, width=5)
        write(d, P(0.56, 0.14), "the sea again", 64, frac=(t - turn - 0.7) * 2)
    elif t >= turn:
        p = (t - turn) / 0.6
        x = 0.94 - 0.88 * p
        d.polygon([P(0.5, 0.05), P(x, 0.05 + 0.04 * math.sin(p * math.pi)), P(x, 0.95), P(0.5, 0.95)], fill=(226, 216, 196))
    return img


def s7(t, dur, ev):
    a = canvas(CREAM)
    a = a * (0.55 + 0.45 * np.clip(1 - (XX / W + YY / H) / 1.6, 0, 1))[..., None]
    a = light(a, 0.0, 0.0, 0.9, AMBER, 0.25)
    img = to_img(a)
    d = ImageDraw.Draw(img, "RGBA")
    for k in range(9):
        y = 0.14 * H + k * 0.085 * H
        d.line([(0.06 * W, y), (0.94 * W, y)], fill=(150, 160, 175), width=2)
    write(d, P(0.08, 0.56 - 0.065), "He says goodnight from the other room now.", 88, frac=(t - ev[1]) / 2.4)
    write(d, P(0.9, 0.9), "9", 60)
    return camera(img, 1 + 0.15 * ease(t / dur), 0.45, 0.55)


def s8(t, dur, ev):
    a = canvas(INK)
    a = light(a, 0.5, 0.0, 0.6, AMBER, 0.5)
    img = to_img(vignette(a))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([P(0.0, 0.70), P(1.0, 0.74)], fill="#2A2420")
    base = (0.40 * W, 0.695 * H)
    d.rectangle([P(0.40, 0.68), P(0.62, 0.695)], fill=CREAM)
    closed = ev[0] + 0.3 <= t < ev[1]
    opening = t >= ev[1]
    if closed:
        ang = 0
    elif opening:
        ang = min(1, (t - ev[1]) / 0.6) * 160
    else:
        ang = 160 - min(1, max(0, (t - ev[0]) / 0.25)) * 160
    rad = math.radians(ang)
    L = 0.22 * W
    tip = (base[0] + math.cos(rad) * L, base[1] - 0.012 * H - math.sin(rad) * L)
    d.line([(base[0], base[1] - 0.012 * H), tip], fill=GREEN, width=16)
    if opening:
        d.rounded_rectangle([P(0.70 - 0.05 * min(1, (t - ev[1])), 0.62), P(1.0, 0.66)], radius=14, fill=CREAM)
    return img


def s9(t, dur, ev):
    seg = dur / 3
    i = min(2, int(t / seg))
    clocks = [(23, 40), (0, 50), (2, 10)]
    img = table_front(t, dur, lamp=[0.55, 0.45, 0.35][i], clock=clocks[i], pages=4 + 6 * i)
    lt = t - i * seg
    if i < 2 and lt > seg - 0.3:
        nxt = table_front(t, dur, lamp=[0.55, 0.45, 0.35][i + 1], clock=clocks[i + 1], pages=10 + 6 * i)
        img = Image.blend(img, nxt, (lt - (seg - 0.3)) / 0.3)
    return img


def s10(t, dur, ev):
    a = canvas(SHADOW)
    r = 0.20 - 0.08 * ease(t / dur)
    a = light(a, 0.5, 0.48, r, AMBER, 0.45)
    img = to_img(vignette(a, 0.7))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([P(0.40, 0.56), P(0.60, 0.575)], fill="#2A2420")
    man(d, 0.5, 0.565, 0.12 - 0.03 * ease(t / dur), "sit_front", lit=0.5)
    d.rectangle([P(0.40, 0.555), P(0.60, 0.57)], fill="#2A2420")
    return camera(img, 1.3 - 0.3 * ease(t / dur), 0.5, 0.5)


def s11(t, dur, ev):
    a = canvas(CREAM)
    a = light(a, 0.1, 0.0, 1.0, AMBER, 0.2)
    img = to_img(a * 0.95)
    d = ImageDraw.Draw(img, "RGBA")
    for k in range(9):
        y = 0.14 * H + k * 0.085 * H
        d.line([(0.06 * W, y), (0.94 * W, y)], fill=(150, 160, 175), width=2)
    lines = ["He used to ask me things.", "I laughed at dinner, and he didn't look up.", "I don't think he'd notice if I left."]
    for i, ln in enumerate(lines):
        if t < ev[i]:
            continue
        al = 90 if (i < 2 and t >= ev[i + 1]) else 255
        size = 84 if i < 2 else 76
        write(d, P(0.08, 0.30 + i * 0.17 - 0.065), ln, size, frac=(t - ev[i]) / (len(ln) * 0.045), alpha=al)
    return img


def s12(t, dur, ev):
    a = canvas(INK)
    a = linear_light(a, 1.0, 0.6, AMBER, 0.3)
    img = to_img(vignette(a))
    d = ImageDraw.Draw(img, "RGBA")
    for k in range(5):
        y = (0.84 + k * 0.035) * H
        d.line([(0, y), (W, y)], fill="#1A2238", width=3)
    d.rectangle([P(0.20, 0.20), P(0.32, 0.84)], fill="#2A3552", outline=SHADOW, width=6)
    d.ellipse([P(0.305, 0.52), P(0.315, 0.535)], fill=AMBER)
    drift = 0.004 * math.sin(t * 0.9)
    man(d, 0.55 + drift, 0.84, 0.48, "profile", lit=0.35, facing=-1)
    return img


def s13(t, dur, ev):
    a = canvas(INK)
    img = to_img(vignette(a))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([P(0.45, 0.15), P(0.90, 0.70)], fill=SHADOW, outline="#2A3552", width=10)
    d.line([P(0.675, 0.15), P(0.675, 0.70)], fill="#2A3552", width=6)
    refl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(refl)
    man(rd, 0.62, 0.70, 0.40, "stand", lit=0.9)
    refl.putalpha(refl.getchannel("A").point(lambda v: int(v * 0.28)))
    img.paste(refl, (0, 0), refl)
    for i, start in enumerate((0.25, 0.55)):
        p = (t / dur - start) / 0.25
        if 0 < p < 1:
            al = int(200 * math.sin(p * math.pi))
            bx, by = (0.70 + i * 0.08) * W, (0.25 + i * 0.05) * H
            d.arc([bx, by, bx + 0.12 * W, by + 0.09 * H], 200, 200 + 300 * p, fill=rgb(CREAM) + (al,), width=4)
    man(d, 0.25, 0.98, 0.70, "back")
    return camera(img, 1 + 0.08 * ease(t / dur), 0.6, 0.5)


def s14(t, dur, ev):
    return table_front(t, dur, lamp=0.42, r=0.18, clock=(1, 15), pages=26, turn_at=dur * 0.45)


def s15(t, dur, ev):
    a = canvas(CREAM)
    rng = np.random.default_rng(3)
    a -= rng.normal(0, 4, (H, W, 1)) + 6
    img = to_img(a)
    d = ImageDraw.Draw(img, "RGBA")
    pts = [P(0.05 + 0.9 * j / 80, 0.55 - 0.18 * math.sin(j / 80 * math.pi * 1.2)) for j in range(81)]
    d.line(pts, fill=RED, width=46, joint="curve")
    g = (t - 0.8) / 0.6
    if 0 < g < 1:
        x, y = P(0.40 + 0.2 * g, 0.36)
        al = int(140 * math.sin(g * math.pi))
        d.ellipse([x - 40, y - 12, x + 40, y + 12], fill=(255, 255, 255, al))
    if t >= ev[1]:
        write(d, P(0.70, 0.08), "Tues 21st", 96, frac=(t - ev[1]) / 0.8)
    return camera(img, 1.03, 0.5, 0.5, dx=0.015 - 0.03 * ease(t / dur))


def s16(t, dur, ev):
    a = canvas(INK)
    a = light(a, 0.5, 0.2, 0.6, AMBER, 0.35)
    img = to_img(vignette(a, 0.8))
    d = ImageDraw.Draw(img, "RGBA")
    hw, hh = 0.30 * W, 0.86 * H
    cx, top = W / 2, 0.16 * H
    d.ellipse([cx - hw / 2, top, cx + hw / 2, top + hh], fill=CREAM)
    boost = 1.2 if t >= ev[1] else 1.0
    for sx in (-0.11, 0.11):
        ex, ey, r = cx + sx * W, top + hh * 0.40, 0.06 * W
        d.ellipse([ex - r, ey - r, ex + r, ey + r], fill=tuple(min(255, int(c * 0.55 * boost)) for c in rgb(AMBER)), outline=SHADOW, width=10)
        d.rectangle([ex - r * 0.55, ey - r * 0.5, ex + r * 0.55, ey + r * 0.55], fill=tuple(min(255, int(c * boost)) for c in (220, 210, 190)))
        for k in range(3):
            d.line([ex - r * 0.4, ey - r * 0.3 + k * r * 0.3, ex + r * 0.4, ey - r * 0.3 + k * r * 0.3], fill=RED, width=5)
    d.line([cx - 0.05 * W, top + hh * 0.40, cx + 0.05 * W, top + hh * 0.40], fill=SHADOW, width=10)
    z = 1.0 + (0.02 * ease((t - ev[1]) / 1.0) if t >= ev[1] else 0)
    return camera(img, z, 0.5, 0.45)


def letter(t, ev, lines, fade_before=None):
    a = canvas(CREAM)
    a = light(a, 0.5, 0.0, 1.0, AMBER, 0.18)
    img = to_img(a)
    d = ImageDraw.Draw(img, "RGBA")
    for k in range(9):
        y = 0.14 * H + k * 0.085 * H
        d.line([(0.06 * W, y), (0.94 * W, y)], fill=(150, 160, 175), width=2)
    for i, (start, txt, y, size, underline) in enumerate(lines):
        if t < start:
            continue
        al = 70 if fade_before is not None and t >= fade_before and i < len(lines) - 1 else 255
        frac = (t - start) / max(0.6, len(txt) * 0.05)
        write(d, P(0.08, y), txt, size, frac=frac, alpha=al, bold=size > 90)
        if underline and frac >= 1:
            wdt = hand(size, size > 90).getlength(txt)
            for k in range(2):
                d.line([(0.08 * W, (y + 0.10 + k * 0.022) * H), (0.08 * W + wdt, (y + 0.105 + k * 0.022) * H)], fill=rgb(RED) + (al,), width=6)
    return img


def s17(t, dur, ev):
    lines = [(ev[0], "You've been reading since Tuesday.", 0.18, 96, False),
             (ev[0] + 2.2, "I know. I'm the one who left it out.", 0.35, 96, False),
             (ev[1], "Keep going.", 0.55, 120, True)]
    return camera(letter(t, ev, lines), 1 + 0.05 * ease(t / dur), 0.45, 0.45)


def s18(t, dur, ev):
    if t > dur - 1.4:
        return Image.new("RGB", (W, H), rgb(SHADOW))
    lines = [(-99, "You've been reading since Tuesday.", 0.18, 96, False),
             (-99, "I know. I'm the one who left it out.", 0.35, 96, False),
             (-99, "Keep going.", 0.55, 120, True),
             (ev[0], "There's something I can't say out loud.", 0.74, 96, False)]
    return camera(letter(t, ev, lines, fade_before=ev[0] - 0.2), 1.05, 0.45, 0.45)


SHOTS = {i: f for i, f in enumerate([s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14, s15, s16, s17, s18], 1)}


def render_range(args):
    work, plan, lo, hi = args
    for n in range(lo, hi):
        t = n / FPS
        cur = plan[-1]
        for item in plan:
            if item[1] <= t < item[1] + item[2]:
                cur = item
                break
        shot, start, dur, ev = cur
        img = SHOTS[shot](t - start, dur, [e - start for e in ev])
        finish(img, n).save(os.path.join(work, f"f{n:05d}.jpg"), quality=92)


def main():
    out = sys.argv[1]
    work = out + "_work"
    os.makedirs(work, exist_ok=True)
    timeline, total = make_audio(work)
    # shot plan: each shot starts at its first segment (first shot at 0), ends where the next begins
    starts = {}
    for shot, t, dur, _ in timeline:
        starts.setdefault(shot, t)
    ids = sorted(starts)
    plan = []
    for j, s in enumerate(ids):
        st = 0.0 if j == 0 else starts[s] - 0.25
        en = total if j == len(ids) - 1 else starts[ids[j + 1]] - 0.25
        ev = [t for sh, t, _, _ in timeline if sh == s]
        plan.append((s, st, en - st, ev))
    nframes = int(total * FPS)
    chunks = [(work, plan, i, min(nframes, i + 120)) for i in range(0, nframes, 120)]
    with Pool(max(1, os.cpu_count() or 2)) as p:
        p.map(render_range, chunks)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(work, "f%05d.jpg"),
                    "-i", os.path.join(work, "voice.wav"),
                    "-f", "lavfi", "-t", f"{total:.2f}", "-i", "anoisesrc=color=pink:amplitude=0.012,lowpass=f=900,highpass=f=120",
                    "-filter_complex", "[1:a]aresample=48000[v];[2:a]aresample=48000[r];[v][r]amix=inputs=2:duration=first:normalize=0[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", out], check=True)
    with open(out + ".timeline.txt", "w") as f:
        for shot, st, dur, ev in plan:
            f.write(f"shot {shot:2d}  {st:6.2f}s  {dur:5.2f}s\n")
    subprocess.run(["rm", "-rf", work])
    print(out, f"{total:.1f}s")


if __name__ == "__main__":
    main()
