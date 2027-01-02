#!/usr/bin/env python3
"""Finish a pillar render: title band + hook line overlays, music bed, a whoosh as each pillar arrives and a low hit
on the final reveal, loudness-normalised.   python3 compose.py CONFIG.json FRAMES_DIR OUT.mp4"""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(HERE, "..", "engine")
F = "/usr/share/fonts/opentype/inter/Inter-{}.otf"
SR = 48000
cfg_path, frames, out = sys.argv[1:4]
cfg = json.load(open(cfg_path))
work = os.path.join(os.path.dirname(os.path.abspath(out)), "_work")
os.makedirs(work, exist_ok=True)


def font(w, s):
    return ImageFont.truetype(F.format(w), s)


# title band (always on, like a data channel's header)
band = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
d = ImageDraw.Draw(band)
for y in range(330):
    d.line((0, y, 1080, y), fill=(6, 8, 20, int(215 * (1 - y / 330) ** 1.3)))
t1, t2 = cfg["title"]
d.text((540, 118), t1, font=font("Black", 92), fill=(255, 196, 64), anchor="mm", stroke_width=3, stroke_fill=(10, 10, 20))
d.text((540, 205), t2, font=font("Bold", 46), fill=(245, 246, 250), anchor="mm", stroke_width=2, stroke_fill=(10, 10, 20))
band.save(f"{work}/band.png")
# hook line (first seconds)
hook = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
d = ImageDraw.Draw(hook)
f = font("Black", 70)
tw = d.textlength(cfg["hook"], font=f)
d.rounded_rectangle((540 - tw / 2 - 40, 1500, 540 + tw / 2 + 40, 1610), 26, fill=(226, 40, 40, 235))
d.text((540, 1555), cfg["hook"], font=f, fill=(255, 255, 255), anchor="mm")
hook.save(f"{work}/hook.png")

n = len([x for x in os.listdir(frames) if x.endswith(".png")])
fps = cfg.get("fps", 30)
dur = n / fps
hook_end = cfg.get("hook_sec", 2.6)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", f"{frames}/f_%04d.png",
                "-i", f"{work}/band.png", "-loop", "1", "-i", f"{work}/hook.png", "-filter_complex",
                "[0:v]scale=1080:1920:flags=lanczos,format=rgba[b];[2:v]format=rgba,fade=out:st=%.2f:d=0.3:alpha=1[h];"
                "[b][1:v]overlay[t];[t][h]overlay=shortest=1,format=yuv420p[v]" % (hook_end - 0.3),
                "-map", "[v]", "-t", f"{dur:.3f}", "-c:v", "libx264", "-crf", "17", "-preset", "slow", f"{work}/picture.mp4"], check=True)

# sound: music bed + whoosh per pillar + low hit on the reveal
subprocess.run([sys.executable, os.path.join(ENGINE, "score.py"), f"{work}/score.wav", str(int(dur) + 2), "--seed",
                str(cfg.get("music_seed", 31))], check=True, capture_output=True)
mus, sr0 = sf.read(f"{work}/score.wav", dtype="float32")
if mus.ndim > 1:
    mus = mus.mean(axis=1)
if sr0 != SR:
    mus = np.interp(np.arange(int(len(mus) * SR / sr0)) * sr0 / SR, np.arange(len(mus)), mus).astype(np.float32)
N = int(dur * SR)
mix = np.zeros(N, np.float32)
mix[:min(N, len(mus))] += 0.55 * mus[:N]
rng = np.random.default_rng(7)
t = np.arange(int(0.6 * SR)) / SR
whoosh = (rng.standard_normal(len(t)) * np.sin(np.pi * t / 0.6) ** 2 * 0.22).astype(np.float32)
k = np.ones(30) / 30
whoosh = np.convolve(whoosh, k, mode="same")
spp = cfg["seconds_per_pillar"]
for i in range(1, len(cfg["entities"])):
    a = int((i * spp - 0.35) * SR)
    mix[a:a + len(whoosh)] += whoosh[:max(0, N - a)]
tl = np.arange(int(1.6 * SR)) / SR
hit = (0.9 * np.sin(2 * np.pi * (55 - 15 * tl) * tl) * np.exp(-tl * 2.2)).astype(np.float32)
reveal = (len(cfg["entities"]) - 1) * spp + cfg.get("crane_sec", 1.8) - 0.15
a = int(reveal * SR)
mix[a:a + len(hit)] += hit[:max(0, N - a)]
sf.write(f"{work}/mix.wav", mix, SR)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{work}/picture.mp4", "-i", f"{work}/mix.wav",
                "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                "-movflags", "+faststart", out], check=True)
print(out, f"{dur:.1f}s")
