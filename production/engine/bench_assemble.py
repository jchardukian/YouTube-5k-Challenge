#!/usr/bin/env python3
"""Assemble one microwave benchmark version with identical narration, SFX, music and captions.

  KOKORO_DIR=/tmp/claude-0/kokoro python3 bench_assemble.py CUTS.json OUT.mp4 [--label "TEXT"] [--narration DIR]

CUTS.json: {"cuts": [["path/c1.mp4", start, dur], ...]}  (three cuts; beats are timed relative to cut boundaries)
--narration PREFIX: use PREFIXL1.mp3, L2, L3 (e.g. narration/brian_) instead of Kokoro.
--label: small model/cost label burned into the top-left corner (for the side-by-side comparison).
"""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SR = 24000
LINES = ["1945. Percy Spencer is testing a radar magnetron at Raytheon.",
         "Then he feels something warm in his pocket.",
         "His chocolate bar... has melted."]


def load_audio(path):
    w = tempfile.mktemp(suffix=".wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-ac", "1", "-ar", str(SR), w], check=True)
    a, _ = sf.read(w, dtype="float32")
    os.remove(w)
    return a


def main():
    args = sys.argv[1:]
    cuts = json.load(open(args[0]))["cuts"]
    out = args[1]
    label = args[args.index("--label") + 1] if "--label" in args else None
    narr = args[args.index("--narration") + 1] if "--narration" in args else None
    W = tempfile.mkdtemp(prefix="bench_")
    ins = sum([["-ss", str(a), "-t", str(d), "-i", c] for c, a, d in cuts], [])
    chain = "".join(f"[{i}:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30[v{i}];"
                    for i in range(len(cuts)))
    chain += "".join(f"[v{i}]" for i in range(len(cuts))) + f"concat=n={len(cuts)}:v=1:a=0[v]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + ins + ["-filter_complex", chain, "-map", "[v]", "-an",
                    "-c:v", "libx264", "-crf", "16", f"{W}/edit.mp4"], check=True)
    b1, b2 = cuts[0][2], cuts[0][2] + cuts[1][2]
    total = b2 + cuts[2][2]
    starts = [0.3, b1 + 0.4, b2 + 0.4]
    voice = np.zeros(int((total + 3) * SR), np.float32)
    spans = []
    if narr:
        clips = []
        for i in (1, 2, 3):
            clips.append(load_audio(f"{narr}L{i}.mp3") * 0.9)
    else:
        from kokoro_onnx import Kokoro
        kd = os.environ.get("KOKORO_DIR", "/tmp/claude-0/kokoro")
        k = Kokoro(f"{kd}/model.onnx", f"{kd}/voices.npz")
        clips = [k.create(l, voice="am_michael", speed=1.1, lang="en-us")[0].astype(np.float32) for l in LINES]
    prev = 0
    for k_, (at, a, l) in enumerate(zip(starts, clips, LINES)):
        at = max(at, prev + 0.12)  # never overlap lines
        prev = at + len(a) / SR
        s0 = int(at * SR)
        voice[s0:s0 + len(a)] += a[:len(voice) - s0]
        spans.append((at, at + len(a) / SR, l))
    # SFX timed to beats (same recipe as the h2 baseline)
    fx = np.zeros_like(voice)
    t = np.arange(int(0.4 * SR)) / SR
    rng = np.random.default_rng(1)
    click = (0.35 * np.sin(2 * np.pi * 2200 * t) * np.exp(-t * 120)).astype(np.float32)
    hum = (0.10 * np.sin(2 * np.pi * 110 * np.arange(int(b1 * SR)) / SR)).astype(np.float32)
    squish = (0.35 * rng.standard_normal(len(t)) * np.exp(-t * 18) * np.sin(np.pi * np.clip(t / 0.4, 0, 1))).astype(np.float32)
    drip = (0.3 * np.sin(2 * np.pi * (900 - 1600 * t) * t) * np.exp(-t * 25)).astype(np.float32)
    sting = (0.25 * (np.sin(2 * np.pi * 660 * t) + np.sin(2 * np.pi * 990 * t)) * np.exp(-t * 4)).astype(np.float32)

    def add(at, c):
        s0 = int(at * SR)
        fx[s0:s0 + len(c)] += c[:max(0, len(fx) - s0)]
    add(0, hum)
    for x in (0.25, 0.45, 0.7, 0.85):
        add(b1 * x, click)
    add(b1 + cuts[1][2] * 0.5, squish)
    add(b1 + cuts[1][2] * 0.7, drip)
    add(b1 + cuts[1][2] * 0.85, drip)
    add(b2 + 0.4, sting)
    need = prev + 0.5
    if need > total:  # hold the final frame (a still, disclosed in the report) so the last line can finish
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{W}/edit.mp4", "-vf",
                        f"tpad=stop_mode=clone:stop_duration={need - total:.2f}", "-c:v", "libx264", "-crf", "16",
                        f"{W}/edit2.mp4"], check=True)
        os.replace(f"{W}/edit2.mp4", f"{W}/edit.mp4")
        print(f"held last frame {need - total:.2f} s")
        total = need
    voice = voice[:int((total + 0.2) * SR)]
    fx = fx[:len(voice)]
    sf.write(f"{W}/voice.wav", voice, SR)
    sf.write(f"{W}/fx.wav", fx, SR)
    subprocess.run([sys.executable, os.path.join(HERE, "score.py"), f"{W}/score.wav", str(int(total) + 2), "--seed", "21"],
                   check=True, capture_output=True)
    sys.argv = ["x", os.path.join(HERE, "../pilots/H1-microwave/assets")]
    import hist_hybrid as HH
    os.makedirs(f"{W}/fr")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{W}/edit.mp4", f"{W}/fr/f%05d.png"], check=True)
    font = ImageFont.truetype(HH.FONT, 34) if label else None
    for f in sorted(os.listdir(f"{W}/fr")):
        tt = (int(f[1:6]) - 1) / 30
        img = Image.open(f"{W}/fr/{f}").convert("RGB")
        for a, b, l in spans:
            HH.caption(img, l.split(), a, b, tt)
        if label:
            d = ImageDraw.Draw(img, "RGBA")
            bb = d.multiline_textbbox((40, 40), label, font=font, spacing=8)
            d.rounded_rectangle((bb[0] - 18, bb[1] - 14, bb[2] + 18, bb[3] + 14), 14, fill=(0, 0, 0, 170))
            d.multiline_text((40, 40), label, font=font, fill=(255, 214, 64), spacing=8)
        img.save(f"{W}/fr/{f}")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-i", f"{W}/fr/f%05d.png", "-i", f"{W}/voice.wav",
                    "-i", f"{W}/fx.wav", "-i", f"{W}/score.wav", "-filter_complex",
                    "[1:a]asplit=2[v1][v2];[3:a]volume=0.45[m];[m][v1]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[md];"
                    "[v2][2:a][md]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-crf", "23", "-pix_fmt", "yuv420p", "-c:a", "aac",
                    "-b:a", "192k", "-shortest", out], check=True)
    subprocess.run(["rm", "-rf", W])
    print(out)


if __name__ == "__main__":
    main()
