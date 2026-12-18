#!/usr/bin/env python3
"""Cinematic documentary renderer: archival stills -> 1080p video with narration.

  python3 production/engine/doc_render.py OPENING_DIR OUT.mp4 [--voice am_michael] [--speed 0.95]

OPENING_DIR holds narration.txt, shots.csv (shot,start_s,dur_s,image_file,move,focus_x,focus_y,caption_text)
and assets/. Narration uses Kokoro-82M (Apache-2.0) via kokoro-onnx; model files are read from
$KOKORO_DIR (model.onnx + voices.npz), which are not stored in git.

Look: slow push/pan on each still, monochrome grade with warm shadows, film grain, vignette,
2.39:1 letterbox, 0.6 s crossfades, a quiet low drone under the voice (generated, no licence needed).
"""
import argparse
import csv
import os
import random
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H, FPS = 1920, 1080, 30
XFADE = 0.6


def font(size, weight="SemiBold"):
    for root, _, files in os.walk("/usr/share/fonts"):
        n = f"Inter-{weight}.ttf"
        if n in files:
            return ImageFont.truetype(os.path.join(root, n), size)
    return ImageFont.load_default()


def narrate(text, out_wav, voice, speed):
    from kokoro_onnx import Kokoro
    import soundfile as sf
    kd = os.environ.get("KOKORO_DIR", "/tmp/claude-0/kokoro")
    k = Kokoro(os.path.join(kd, "model.onnx"), os.path.join(kd, "voices.npz"))
    lang = "en-gb" if voice.startswith("b") else "en-us"
    parts, sr = [], 24000
    for para in [p.strip() for p in text.split("\n") if p.strip()]:
        s, sr = k.create(para, voice=voice, speed=speed, lang=lang)
        parts += [s, np.zeros(int(sr * 0.45), dtype=np.float32)]
    audio = np.concatenate([np.zeros(int(sr * 0.6), dtype=np.float32)] + parts)
    sf.write(out_wav, audio, sr)
    return len(audio) / sr


def img_path(d, f):
    return os.path.join(d, f) if f.startswith("assets/") else os.path.join(d, "assets", f)


def grade(img):
    g = ImageOps.grayscale(img)
    g = ImageOps.autocontrast(g, cutoff=1)
    # warm-shadow duotone
    lut_r = [int(20 + 0.92 * i) for i in range(256)]
    lut_g = [int(16 + 0.88 * i) for i in range(256)]
    lut_b = [int(12 + 0.80 * i) for i in range(256)]
    return Image.merge("RGB", (g.point(lut_r), g.point(lut_g), g.point(lut_b)))


def prep(path):
    im = Image.open(path).convert("RGB")
    im = grade(im)
    # cover a canvas 1.25x the frame so we can move inside it
    cw, ch = int(W * 1.25), int(H * 1.25)
    s = max(cw / im.width, ch / im.height)
    im = im.resize((int(im.width * s) + 2, int(im.height * s) + 2), Image.LANCZOS)
    return im


def vignette():
    y, x = np.ogrid[:H, :W]
    d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
    v = np.clip(1.0 - 0.55 * np.clip(d - 0.35, 0, None) ** 1.6, 0.25, 1.0)
    return v[..., None]


def frame_at(src, t, dur, move, fx, fy):
    p = t / max(dur, 1e-6)
    p = p * p * (3 - 2 * p) * 0.85 + p * 0.15  # eased, never fully still
    zoom0, zoom1 = {"zoom_in": (1.0, 1.18), "zoom_out": (1.18, 1.0)}.get(move, (1.08, 1.08))
    z = zoom0 + (zoom1 - zoom0) * p
    vw, vh = W * 1.25 / z, H * 1.25 / z
    vw, vh = min(vw, src.width), min(vh, src.height)
    cx = fx * src.width
    cy = fy * src.height
    if move == "pan_left":
        cx += (0.5 - p) * (src.width - vw) * 0.6
    elif move == "pan_right":
        cx += (p - 0.5) * (src.width - vw) * 0.6
    cx = min(max(cx, vw / 2), src.width - vw / 2)
    cy = min(max(cy, vh / 2), src.height - vh / 2)
    box = (cx - vw / 2, cy - vh / 2, cx + vw / 2, cy + vh / 2)
    return src.resize((W, H), Image.BICUBIC, box=box)


def finish(fr, vig, caption, cap_alpha, grain):
    a = np.asarray(fr, dtype=np.float32) * vig
    a += grain  # film grain (6 cycled patterns: compresses far better than fresh noise)
    a = np.clip(a, 0, 255).astype(np.uint8)
    im = Image.fromarray(a)
    d = ImageDraw.Draw(im, "RGBA")
    bar = int((H - W / 2.39) / 2)
    d.rectangle([0, 0, W, bar], fill=(0, 0, 0, 255))
    d.rectangle([0, H - bar, W, H], fill=(0, 0, 0, 255))
    if caption and cap_alpha > 0:
        f = font(38)
        d.text((120, H - bar - 110), caption.upper(), font=f, fill=(236, 226, 206, int(255 * cap_alpha)),
               stroke_width=2, stroke_fill=(0, 0, 0, int(200 * cap_alpha)))
    return im


GRAIN = None


def render_shot(job):
    global GRAIN
    d, shots, durs, i, off, n, work = job
    if GRAIN is None:
        rng = np.random.default_rng(7)
        GRAIN = [rng.normal(0, 6, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1) for _ in range(6)]
    vig = vignette()
    s, dur = shots[i], durs[i]
    src = prep(img_path(d, s["image_file"]))
    nxt = None
    for k in range(n):
        t = k / FPS
        fr = frame_at(src, t + XFADE, dur + 2 * XFADE, s.get("move", "zoom_in"),
                      float(s.get("focus_x") or 0.5), float(s.get("focus_y") or 0.5))
        if i + 1 < len(shots) and t > dur - XFADE:
            if nxt is None:
                nxt = prep(img_path(d, shots[i + 1]["image_file"]))
            s2 = shots[i + 1]
            fr2 = frame_at(nxt, t - (dur - XFADE), durs[i + 1] + 2 * XFADE, s2.get("move", "zoom_in"),
                           float(s2.get("focus_x") or 0.5), float(s2.get("focus_y") or 0.5))
            fr = Image.blend(fr, fr2, (t - (dur - XFADE)) / XFADE)
        cap = (s.get("caption_text") or "").strip()
        ca = min(1.0, t / 0.5, max(0.0, (dur - XFADE - t) / 0.5)) if cap else 0
        if i == 0:
            fr = Image.blend(Image.new("RGB", (W, H)), fr, min(1.0, t / 1.2))
        if i == len(shots) - 1:
            fr = Image.blend(fr, Image.new("RGB", (W, H)), max(0.0, (t - (dur - 1.0)) / 1.0))
        finish(fr, vig, cap, ca, GRAIN[(off + k) % 6]).save(os.path.join(work, f"f{off + k:05d}.jpg"), quality=92)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("out")
    ap.add_argument("--voice", default="am_michael")
    ap.add_argument("--speed", type=float, default=0.95)
    a = ap.parse_args()
    work = a.out + "_work"
    os.makedirs(work, exist_ok=True)
    text = open(os.path.join(a.dir, "narration.txt")).read()
    total = narrate(text, os.path.join(work, "voice.wav"), a.voice, a.speed) + 1.5
    shots = list(csv.DictReader(open(os.path.join(a.dir, "shots.csv"))))
    planned = sum(float(s["dur_s"]) for s in shots)
    scale = total / planned
    durs = [float(x["dur_s"]) * scale for x in shots]
    counts = [int(round(d * FPS)) for d in durs]
    offsets = [sum(counts[:i]) for i in range(len(counts))]
    jobs = [(a.dir, shots, durs, i, offsets[i], counts[i], work) for i in range(len(shots))]
    with Pool(max(1, os.cpu_count() or 2)) as p:
        p.map(render_shot, jobs)
    frame_no = sum(counts)
    vid = frame_no / FPS
    # original code-composed score (production/engine/score.py) ducked under the voice
    score = os.path.join(work, "score.wav")
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "score.py"), score, f"{vid:.2f}"],
                   check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(work, "f%05d.jpg"),
                    "-i", os.path.join(work, "voice.wav"), "-i", score,
                    "-filter_complex", "[1:a]aresample=48000,apad,asplit=2[v][sc];[2:a]aresample=48000,volume=0.55[m];"
                    "[m][sc]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=600[md];"
                    f"[v][md]amix=inputs=2:duration=first:normalize=0,afade=t=out:st={vid - 1.5:.2f}:d=1.5[a]",
                    "-map", "0:v", "-map", "[a]", "-t", f"{vid:.2f}", "-c:v", "libx264", "-preset", "medium", "-crf", "23",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", a.out], check=True)
    subprocess.run(["rm", "-rf", work])
    print(a.out, f"{vid:.1f}s")


if __name__ == "__main__":
    main()
