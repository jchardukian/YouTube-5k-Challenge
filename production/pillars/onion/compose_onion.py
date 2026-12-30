#!/usr/bin/env python3
"""Compose MANCH1: overlaid frames + narration + captions + quiet score + soft rain bed + 2 quiet whooshes.

  python3 compose_jelly.py SHOTS_FINAL.json OVERLAID_FRAMES_DIR OUT.mp4

SHOTS_FINAL.json shots carry "narr": [[clip, offset_in_shot_seconds], ...]. Two-pass loudnorm to -14 LUFS."""
import json
import os
import shutil
import subprocess
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(HERE, "..", "..", "engine")
shots_path, fdir, out = sys.argv[1:4]
cfg = json.load(open(shots_path))
FPS = cfg["fps"]
SR = 48000
work = os.path.join(os.path.dirname(os.path.abspath(out)), "_work")
shutil.rmtree(work, ignore_errors=True)
os.makedirs(work)


def run(c):
    subprocess.run(c, check=True)


starts, acc = [], 0
for s in cfg["shots"]:
    starts.append(acc / FPS)
    acc += int(round(s["dur"] * FPS))
NF = acc
dur = NF / FPS

# picture
run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(fdir, "f_%04d.png"),
     "-frames:v", str(NF), "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p", f"{work}/pic.mp4"])

# narration + words
N = int((dur + 0.2) * SR)
voice = np.zeros(N, np.float32)
words = []
for s, t0 in zip(cfg["shots"], starts):
    for clip, off in s.get("narr", []):
        p = os.path.join(HERE, "audio", clip + ".mp3")
        run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", p, "-ac", "1", "-ar", str(SR), f"{work}/n.wav"])
        v, _ = sf.read(f"{work}/n.wav", dtype="float32")
        a = int((t0 + off) * SR)
        voice[a:a + len(v)] += v[:max(0, N - a)]
        al = json.load(open(p.replace(".mp3", "_alignment.json")))
        cur, s0, last = "", None, 0
        for c, cs, ce in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
            if c.isspace():
                if cur:
                    words.append({"w": cur, "s": s0 + t0 + off, "e": last + t0 + off})
                cur, s0 = "", None
                continue
            s0 = cs if s0 is None else s0
            cur += c
            last = ce
        if cur:
            words.append({"w": cur, "s": s0 + t0 + off, "e": last + t0 + off})

# score
run([sys.executable, os.path.join(ENGINE, "score.py"), f"{work}/score.wav", str(int(dur) + 4), "--seed", "61"])
mus, msr = sf.read(f"{work}/score.wav", dtype="float32")
if mus.ndim > 1:
    mus = mus.mean(axis=1)
if msr != SR:
    idx = np.arange(0, len(mus), msr / SR)
    mus = np.interp(idx, np.arange(len(mus)), mus).astype(np.float32)
mus = np.pad(mus, (0, max(0, N - len(mus))))[:N]

# soft rain bed on the rainy shots (filtered noise + sparse droplet ticks), and two quiet whooshes
rng = np.random.default_rng(7)
fx = np.zeros(N, np.float32)
wn = rng.standard_normal(N).astype(np.float32)
hiss = (wn - np.convolve(wn, np.ones(6) / 6, mode="same")).astype(np.float32)
hiss = np.convolve(hiss, np.ones(3) / 3, mode="same").astype(np.float32)
ticks = np.zeros(N, np.float32)
for p in rng.integers(0, N - 400, int(dur * 35)):
    ticks[p:p + 300] += (rng.uniform(0.2, 1.0) * np.exp(-np.arange(300) / 40.0) * rng.standard_normal(300)).astype(np.float32)
rainbed = hiss * 0.5 + ticks * 0.35
for s, t0 in zip(cfg["shots"], starts):
    if s["kind"] not in ("wood", "photo"):
        a, b = int(t0 * SR), min(N, int((t0 + s["dur"]) * SR))
        env = np.ones(b - a, np.float32)
        ramp_ = min(int(0.3 * SR), (b - a) // 2)
        env[:ramp_] = np.linspace(0.3, 1, ramp_)
        env[-ramp_:] = np.linspace(1, 0.3, ramp_)
        fx[a:b] += rainbed[a:b] * env * 0.5
t = np.linspace(0, 0.7, int(0.7 * SR))
wh = (np.convolve(rng.standard_normal(len(t)), np.ones(40) / 40, mode="same") * np.sin(np.pi * t / 0.7) ** 2).astype(np.float32)
for name in cfg.get("whoosh_at", []):
    i = [s["name"] for s in cfg["shots"]].index(name)
    a = int(max(0, starts[i] - 0.25) * SR)
    fx[a:a + len(wh)] += wh[:max(0, N - a)] * 0.25

env = np.convolve(np.abs(voice), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
duck = 1.0 - 0.6 * np.clip(env / (env.max() * 0.25 + 1e-6), 0, 1)
mix = voice + mus * 0.40 * duck + fx * 0.35
sf.write(f"{work}/mix.wav", mix, SR)

json.dump(words, open(f"{work}/words.json", "w"))
run([sys.executable, os.path.join(ENGINE, "captions_ass.py"), f"{work}/words.json", f"{work}/cap.ass", "--format", "short",
     "--width", "1080", "--height", "1920"])
m = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", f"{work}/mix.wav", "-af",
                    "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
LN = ("loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}"
      ":measured_thresh={input_thresh}:offset={target_offset}:linear=true").format(**j)
run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", f"{work}/pic.mp4", "-i", f"{work}/mix.wav", "-filter_complex",
     f"[0:v]ass={work}/cap.ass:fontsdir=/usr/share/fonts/opentype/inter[v];[1:a]{LN}[a]", "-map", "[v]", "-map", "[a]",
     "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.3f}",
     "-movflags", "+faststart", out])
print(out, round(dur, 2), "s")
