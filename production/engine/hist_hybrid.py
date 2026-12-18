#!/usr/bin/env python3
"""Hybrid 2.5D history Short: AI-drawn editorial illustrations (fal, one-time per story) animated in code.

  KOKORO_DIR=/tmp/claude-0/kokoro python3 production/engine/hist_hybrid.py ASSET_DIR OUT.mp4

ASSET_DIR holds s{i}_1.png (full scene), bg{i}_1.png (scene with the character removed) and fg{i}.png (character cut-out,
RGBA) for i = 1..6. Motion: background and character on separate layers (parallax), camera push and pan, character
breathing and sway, code-drawn particles and light, film grain, highlighted captions, original score and sound effects.
"""
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

W, H, FPS = 1080, 1920, 30
FONT = subprocess.run(["fc-match", "-f", "%{file}", "Inter:style=Black"], capture_output=True, text=True).stdout
GOLD = (255, 205, 60)
ASSETS = sys.argv[1] if len(sys.argv) > 1 else "."

LINES = [
    ("The man who invented the microwave oven was reportedly paid two dollars for it.", 1, {"layers": True}),
    ("It's 1945. Percy Spencer is testing radar equipment at Raytheon.", 2, {"layers": True}),
    ("Standing next to a magnetron, he notices the chocolate bar in his pocket has melted.", 3, {"layers": False}),
    ("So he tries popcorn kernels. They burst all over the lab.", 4, {"layers": True, "pop": True}),
    ("By 1947, Raytheon is selling the first microwave oven. It's nearly six feet tall and weighs about seven hundred "
     "and fifty pounds.", 5, {"layers": True, "tilt": True}),
    ("Spencer reportedly never earned royalties. Just the company's standard two-dollar patent bonus. So next time you "
     "make popcorn, thank Percy.", 6, {"layers": True, "end": True}),
]
CACHE = {}


def ease(p):
    p = max(0.0, min(1.0, p))
    return p * p * (3 - 2 * p)


def crop_border(im):
    """drop the black letterbox frames some generations come with."""
    a = np.asarray(im.convert("L"))
    rows = np.where(a.mean(1) > 30)[0]
    cols = np.where(a.mean(0) > 30)[0]
    return im.crop((cols[0], rows[0], cols[-1] + 1, rows[-1] + 1)) if len(rows) and len(cols) else im


def cover(im, z=1.0):
    s = max(W / im.width, H / im.height) * z
    return im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)


def load(i):
    if i in CACHE:
        return CACHE[i]
    full = crop_border(Image.open(os.path.join(ASSETS, f"s{i}_1.png")).convert("RGB"))
    box = None
    a = np.asarray(Image.open(os.path.join(ASSETS, f"s{i}_1.png")).convert("L"))
    rows, cols = np.where(a.mean(1) > 30)[0], np.where(a.mean(0) > 30)[0]
    box = (cols[0], rows[0], cols[-1] + 1, rows[-1] + 1)
    bg = Image.open(os.path.join(ASSETS, f"bg{i}_1.png")).convert("RGB").resize(Image.open(os.path.join(ASSETS, f"s{i}_1.png")).size).crop(box)
    fg = Image.open(os.path.join(ASSETS, f"fg{i}.png")).convert("RGBA").crop(box)
    base = 1.14
    CACHE[i] = (cover(full, base), cover(bg, base), cover(fg, base))
    return CACHE[i]


def place(canvas, layer, z, dx, dy, rot=0.0):
    if z != 1.0 or rot:
        lw, lh = int(layer.width * z), int(layer.height * z)
        layer = layer.resize((lw, lh), Image.BILINEAR)
        if rot:
            layer = layer.rotate(rot, resample=Image.BILINEAR, expand=False)
    x = int(W / 2 - layer.width / 2 + dx)
    y = int(H / 2 - layer.height / 2 + dy)
    if layer.mode == "RGBA":
        canvas.paste(layer, (x, y), layer)
    else:
        canvas.paste(layer, (x, y))


GRAIN = (np.random.default_rng(3).standard_normal((H // 2, W // 2)) * 9).astype(np.int16)


def grain_vignette(img, t):
    a = np.asarray(img).astype(np.int16)
    g = np.roll(GRAIN, int(t * 97) % 200, axis=0).repeat(2, 0).repeat(2, 1)[:H, :W]
    a = a + g[..., None]
    a = a * VMAP
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


_yy, _xx = np.mgrid[0:H, 0:W]
VMAP = np.clip(1 - 0.38 * (((_xx - W / 2) / (W / 1.6)) ** 2 + ((_yy - H / 2) / (H / 1.6)) ** 2), 0.55, 1)[..., None]


def popcorn(draw, t, u, seed=4):
    rng = np.random.default_rng(seed)
    for k in range(70):
        t0 = rng.uniform(0, 2.2)
        if u < t0:
            continue
        a = u - t0
        ang = rng.uniform(-math.pi * 0.95, -math.pi * 0.05)
        sp = rng.uniform(500, 1300)
        x = 540 + math.cos(ang) * sp * a
        y = 1050 + math.sin(ang) * sp * a + 900 * a * a
        r = rng.uniform(16, 34) * (1 + 0.6 * min(1, a))
        if y > H + 60:
            continue
        for j in range(4):
            ox, oy = math.cos(j * 1.7 + k) * r * 0.45, math.sin(j * 1.7 + k) * r * 0.45
            draw.ellipse([x + ox - r * 0.6, y + oy - r * 0.6, x + ox + r * 0.6, y + oy + r * 0.6], fill=(250, 244, 222),
                         outline=(60, 45, 30), width=3)


def caption(img, words, t0, t1, t):
    if t < t0 or t > t1 or not words:
        return
    d = ImageDraw.Draw(img)
    n = len(words)
    idx = min(n - 1, int((t - t0) / ((t1 - t0) / n)))
    c0 = (idx // 3) * 3
    chunk = words[c0:c0 + 3]
    size = 96
    f = ImageFont.truetype(FONT, size)
    tw = sum(d.textlength(w.upper() + " ", font=f) for w in chunk)
    while tw > W * 0.88:
        size -= 6
        f = ImageFont.truetype(FONT, size)
        tw = sum(d.textlength(w.upper() + " ", font=f) for w in chunk)
    x, y = W / 2 - tw / 2, 1450
    for j, w in enumerate(chunk):
        col = GOLD if c0 + j == idx else (255, 255, 255)
        d.text((x, y), w.upper(), font=f, fill=col, stroke_width=12, stroke_fill=(20, 16, 12))
        x += d.textlength(w.upper() + " ", font=f)


def stamp(img, text, a, y=520, col=(214, 48, 48), size=150, rot=-8):
    if a <= 0:
        return
    f = ImageFont.truetype(FONT, size)
    tmp = Image.new("RGBA", (W, 400), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    tw = d.textlength(text, font=f)
    d.rounded_rectangle([W / 2 - tw / 2 - 40, 60, W / 2 + tw / 2 + 40, 60 + size + 60], 24, outline=col + (255,), width=16)
    d.text((W / 2 - tw / 2, 80), text, font=f, fill=col + (255,))
    s = 1.5 - 0.5 * ease(min(1, a * 3))
    tmp = tmp.resize((int(W * s), int(400 * s))).rotate(rot, resample=Image.BILINEAR)
    al = tmp.split()[3].point(lambda v: int(v * min(1, a * 3)))
    tmp.putalpha(al)
    img.paste(tmp, (int(W / 2 - tmp.width / 2), int(y - tmp.height / 2)), tmp)


def render(args):
    n, plan, out = args
    t = n / FPS
    b = plan[-1]
    for p in plan:
        if p["t0"] <= t < p["t1"]:
            b = p
            break
    u, d = t - b["t0"], b["t1"] - b["t0"]
    i, opt = b["scene"], b["opt"]
    full, bg, fg = load(i)
    canvas = Image.new("RGB", (W, H), (20, 18, 16))
    k = u / max(d, 0.1)
    if opt.get("tilt"):  # pan up the giant machine
        place(canvas, bg, 1.0 + 0.03 * k, 0, (1 - ease(k)) * -120 + 60)
        place(canvas, fg, 1.0 + 0.03 * k, 0, (1 - ease(k)) * -120 + 60)
    elif opt.get("layers"):
        push = 0.06 * ease(k)
        place(canvas, bg, 1.0 + push * 0.5, -18 * k, 0)
        shake = (math.sin(t * 55) * 10 * max(0, 1 - u / 1.2)) if opt.get("pop") else 0
        breathe = 1 + 0.008 * math.sin(t * 2.2)
        sway = math.sin(t * 1.3) * 0.8
        place(canvas, fg, (1.0 + push) * breathe, 26 * k + shake, -10 * math.sin(t * 2.2), rot=sway)
    else:
        place(canvas, full, 1.0 + 0.10 * ease(k), 0, 40 * k)
    draw = ImageDraw.Draw(canvas)
    if opt.get("pop"):
        popcorn(draw, t, u)
    if i == 1:
        stamp(canvas, "$2", (u - 1.6) / 0.6, y=1180, col=(60, 160, 80), size=220, rot=-10)
    if opt.get("end"):
        stamp(canvas, "THANK PERCY", (u - (d - 2.6)) / 0.6, y=420, col=(255, 205, 60), size=110, rot=-4)
    img = grain_vignette(canvas, t)
    if u < 0.12 and b["idx"] > 0:  # quick flash cut
        img = Image.blend(img, Image.new("RGB", (W, H), (255, 250, 235)), 0.55 * (1 - u / 0.12))
    caption(img, b["line"].split(), b["t0"] + b["pre"], b["t0"] + b["pre"] + b["dur"], t)
    img.save(os.path.join(out, f"f{n:05d}.png"))


SR = 24000


def sfx(kind):
    t = np.arange(int(0.5 * SR)) / SR
    rng = np.random.default_rng(5)
    if kind == "pop":
        return (0.5 * rng.standard_normal(len(t)) * np.exp(-t * 80)).astype(np.float32)
    if kind == "ding":
        return (0.3 * (np.sin(2 * np.pi * 1320 * t) + 0.5 * np.sin(2 * np.pi * 2640 * t)) * np.exp(-t * 6)).astype(np.float32)
    if kind == "whoosh":
        return (0.16 * rng.standard_normal(len(t)) * np.sin(np.pi * np.clip(t / 0.4, 0, 1))).astype(np.float32)
    if kind == "hum":
        return (0.12 * np.sin(2 * np.pi * 60 * t) * np.sin(np.pi * t / 0.5)).astype(np.float32)
    return np.zeros(10, np.float32)


def main():
    out = sys.argv[2]
    from kokoro_onnx import Kokoro
    import soundfile as sf
    kd = os.environ.get("KOKORO_DIR", "/tmp/claude-0/kokoro")
    k = Kokoro(os.path.join(kd, "model.onnx"), os.path.join(kd, "voices.npz"))
    plan, audio, t = [], [], 0.0
    for idx, (line, sc, opt) in enumerate(LINES):
        a, _ = k.create(line, voice="am_michael", speed=1.08, lang="en-us")
        a = a.astype(np.float32)
        pre, post = 0.1, 0.3
        seg = np.concatenate([np.zeros(int(pre * SR), np.float32), a, np.zeros(int(post * SR), np.float32)])
        plan.append(dict(line=line, scene=sc, opt=opt, idx=idx, t0=t, t1=t + len(seg) / SR, pre=pre, dur=len(a) / SR))
        audio.append(seg)
        t += len(seg) / SR
    voice = np.concatenate(audio)
    fx = np.zeros_like(voice)

    def add(at, kind, g=1.0):
        s0 = int(at * SR)
        c = sfx(kind) * g
        fx[s0:s0 + len(c)] += c[:max(0, len(fx) - s0)]
    for p in plan:
        if p["idx"]:
            add(p["t0"], "whoosh")
        if p["scene"] == 1:
            add(p["t0"] + 1.6, "ding")
        if p["scene"] == 2:
            add(p["t0"] + 0.2, "hum")
        if p["opt"].get("pop"):
            rng = np.random.default_rng(9)
            for j in range(24):
                add(p["t0"] + rng.uniform(0.0, 2.6), "pop", 0.6)
    work = out + "_work"
    os.makedirs(work, exist_ok=True)
    sf.write(os.path.join(work, "voice.wav"), voice, SR)
    sf.write(os.path.join(work, "fx.wav"), fx, SR)
    score = os.path.join(work, "score.wav")
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "score.py"), score,
                    str(int(t) + 2), "--seed", "21"], check=True, capture_output=True)
    with Pool(os.cpu_count() or 4) as pool:
        pool.map(render, [(n, plan, work) for n in range(int(t * FPS))], chunksize=6)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(work, "f%05d.png"),
                    "-i", os.path.join(work, "voice.wav"), "-i", os.path.join(work, "fx.wav"), "-i", score,
                    "-filter_complex",
                    "[1:a]asplit=2[v1][v2];[3:a]volume=0.5[m];"
                    "[m][v1]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[md];"
                    "[v2][2:a][md]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "21", "-preset", "medium",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    print(out, f"{t:.1f}s")


if __name__ == "__main__":
    main()
