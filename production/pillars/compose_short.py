#!/usr/bin/env python3
"""Finish a vertical (9:16) pillar render as a narrated Short.
  python3 compose_short.py CONFIG.json FRAMES_DIR TIMELINE.json OUT.mp4 [--credits credits.json] [--reuse-picture 1]

Picture: same segment logic as compose_long.py (full-rate moves, sparse holds motion-interpolated), 1080x1920.
Cold open (cfg["cold_open"] = [t0, t1] of the finished picture): shown first, with the hook narration (cfg["hook"])
starting at 0.3 s, so the outcome line and the most dramatic shot arrive together (hook gate). If the hook line is
longer than the clip, the clip is played slower to cover it.
Captions: word-timed, burned in (engine/captions_ass.py, short format). A small photo credit sits at the top while
each pillar is presented. Sound: narration, ducked score, one quiet whoosh on the cold open, one low hit on the final
reveal (no whoosh per move). Two-pass loudnorm to -14 LUFS."""
import json
import os
import shutil
import subprocess
import sys

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(HERE, "..", "engine")
F = "/usr/share/fonts/opentype/inter/Inter-{}.otf"
SR = 48000
cfg_path, frames, tl_path, out = sys.argv[1:5]
opt = {sys.argv[i][2:]: sys.argv[i + 1] for i in range(5, len(sys.argv) - 1, 2)}
cfg = json.load(open(cfg_path))
base = os.path.dirname(os.path.abspath(cfg_path))
tl = json.load(open(tl_path))
FPS, SP, END = tl["fps"], tl["sparse"], tl["end_frame"]
W_, H_ = 1080, 1920
work = os.path.join(os.path.dirname(os.path.abspath(out)), "_work_short")
os.makedirs(work, exist_ok=True)
credits = json.load(open(opt["credits"])) if "credits" in opt else {}


def run(cmd):
    subprocess.run(cmd, check=True)


def dur_of(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)


# ---------------- picture: segments ----------------
parts = []
for si, (kind, a, b) in enumerate(tl["segments"]):
    seg = f"{work}/seg{si:03d}.mp4"
    parts.append(seg)
    if os.path.exists(seg):
        continue
    n = b - a + 1
    if kind == "move":
        run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-framerate", str(FPS), "-start_number", str(a), "-i",
             f"{frames}/f_%04d.png", "-frames:v", str(n), "-vf", f"scale={W_}:{H_}:flags=lanczos,format=yuv420p",
             "-c:v", "libx264", "-crf", "12", "-preset", "medium", seg])
    else:
        d = f"{work}/sp{si:03d}"
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        grid = list(range(a, b + 1, SP))
        if grid[-1] != b:
            grid.append(b)
        for j, fr in enumerate(grid):
            os.symlink(os.path.abspath(f"{frames}/f_{fr:04d}.png"), f"{d}/g_{j:04d}.png")
        run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-framerate", str(FPS / SP), "-i", f"{d}/g_%04d.png",
             "-vf", f"scale={W_}:{H_}:flags=lanczos,minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,"
                    f"format=yuv420p", "-frames:v", str(n), "-c:v", "libx264", "-crf", "12", "-preset", "medium", seg])
        got = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries",
                                  "stream=nb_read_frames", "-of", "csv=p=0", seg], capture_output=True, text=True).stdout)
        if got < n:
            run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", seg, "-vf", f"tpad=stop_mode=clone:stop={n - got}",
                 "-c:v", "libx264", "-crf", "12", f"{seg}.pad.mp4"])
            os.replace(f"{seg}.pad.mp4", seg)
with open(f"{work}/list.txt", "w") as fh:
    fh.writelines(f"file '{p}'\n" for p in parts)
run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{work}/list.txt", "-c", "copy",
     f"{work}/picture_raw.mp4"])
dur = END / FPS

# ---------------- credits overlay (top, small) while each pillar is presented ----------------
holds = [s for s in tl["segments"] if s[0] == "hold"]
ov = []
for k, e in enumerate(cfg["entities"]):
    cr = credits.get(os.path.splitext(os.path.basename(e.get("photo", "")))[0], "")
    if not cr or k >= len(holds):
        continue
    a, b = holds[k][1] / FPS, holds[k][2] / FPS
    if k == len(cfg["entities"]) - 1:
        b = dur
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(F.format("Medium"), 26)
    txt = f"Photo: {cr}"
    tw = d.textlength(txt, font=f)
    d.rounded_rectangle(((W_ - tw) / 2 - 16, 70, (W_ + tw) / 2 + 16, 116), 12, fill=(10, 14, 34, 150))
    d.text((W_ / 2, 93), txt, font=f, fill=(235, 238, 245, 235), anchor="mm")
    p = f"{work}/credit{k:02d}.png"
    im.save(p)
    ov.append((p, a, b))
inputs, fc = ["-i", f"{work}/picture_raw.mp4"], "[0:v]null[v0];"
for j, (p, a, b) in enumerate(ov):
    inputs += ["-loop", "1", "-t", f"{dur:.3f}", "-i", p]
    fc += f"[{j + 1}:v]format=rgba[o{j}];[v{j}][o{j}]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})'[v{j + 1}];"
fc += f"[v{len(ov)}]format=yuv420p[vout]"
pic = f"{work}/picture.mp4"
if not (opt.get("reuse-picture") == "1" and os.path.exists(pic)):
    run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error"] + inputs + ["-filter_complex", fc, "-map", "[vout]",
         "-t", f"{dur:.3f}", "-c:v", "libx264", "-crf", "14", "-preset", "slow", pic])


# ---------------- narration and words ----------------
def load_seg(path, start, N, voice, words):
    run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", path, "-ac", "1", "-ar", str(SR), f"{work}/n.wav"])
    v, _ = sf.read(f"{work}/n.wav", dtype="float32")
    a = int(start * SR)
    voice[a:a + len(v)] += v[:max(0, N - a)]
    al = json.load(open(path.replace(".mp3", "_alignment.json")))
    cur, s0, last = "", None, 0
    for c, s, e in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if c.isspace():
            if cur:
                words.append({"w": cur, "s": s0 + start, "e": last + start})
            cur, s0 = "", None
            continue
        s0 = s if s0 is None else s0
        cur += c
        last = e
    if cur:
        words.append({"w": cur, "s": s0 + start, "e": last + start})
    return len(v) / SR


N = int((dur + 0.1) * SR)
voice = np.zeros(N, np.float32)
words = []
for seg in cfg["narration"]:
    load_seg(os.path.join(base, seg["file"]), seg["start"], N, voice, words)

run([sys.executable, os.path.join(ENGINE, "score.py"), f"{work}/score.wav", str(int(dur) + 12), "--seed",
     str(cfg.get("music_seed", 41))])
mus, sr0 = sf.read(f"{work}/score.wav", dtype="float32")
if mus.ndim > 1:
    mus = mus.mean(axis=1)
if sr0 != SR:
    mus = np.interp(np.arange(int(len(mus) * SR / sr0)) * sr0 / SR, np.arange(len(mus)), mus).astype(np.float32)

rng = np.random.default_rng(5)
t = np.arange(int(0.8 * SR)) / SR
whoosh = np.convolve(rng.standard_normal(len(t)) * np.sin(np.pi * t / 0.8) ** 2, np.ones(40) / 40, mode="same").astype(np.float32) * 0.5
tl_ = np.arange(int(2.2 * SR)) / SR
hit = (0.9 * np.sin(2 * np.pi * (52 - 14 * tl_) * tl_) * np.exp(-tl_ * 1.8)).astype(np.float32)
fx = np.zeros(N, np.float32)
moves = [s for s in tl["segments"] if s[0] == "move"]
i = int(((moves[-2][2]) / FPS - 0.2) * SR)       # low hit as the tilt reaches the last pillar's top
fx[i:i + len(hit)] += hit[:max(0, N - i)] * 0.7

# ---------------- cold open with the spoken hook ----------------
co, hk = cfg.get("cold_open"), cfg.get("hook")
if co:
    c0, c1 = co
    hook_p = os.path.join(base, hk["file"]) if hk else None
    hook_len = dur_of(hook_p) if hook_p else 0.0
    clip = c1 - c0
    total_co = max(clip, hook_len + 0.55)
    slow = total_co / clip
    run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-ss", str(c0), "-i", pic, "-t", f"{clip:.3f}",
         "-vf", f"setpts={slow:.4f}*PTS,fade=out:st={total_co - 0.12:.3f}:d=0.12:color=white", "-r", str(FPS),
         "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p", f"{work}/cold.mp4"])
    with open(f"{work}/colist.txt", "w") as fh:
        fh.write(f"file '{work}/cold.mp4'\nfile '{pic}'\n")
    run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{work}/colist.txt",
         "-c", "copy", f"{work}/picture_co.mp4"])
    pic = f"{work}/picture_co.mp4"
    shift = dur_of(f"{work}/cold.mp4")
    nco = int(shift * SR)
    cv = np.zeros(nco, np.float32)
    hw = []
    if hook_p:
        load_seg(hook_p, 0.3, nco, cv, hw)
    cfx = np.zeros(nco, np.float32)
    cfx[:len(whoosh)] += whoosh[:nco] * 0.35
    for w_ in words:
        w_["s"] += shift
        w_["e"] += shift
    words = hw + words
    voice = np.concatenate([cv, voice])
    fx = np.concatenate([cfx, fx])
    N = len(voice)
mus = np.pad(mus, (0, max(0, N - len(mus))))[:N]
env = np.convolve(np.abs(voice), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
duck = 1.0 - 0.62 * np.clip(env / (env.max() * 0.25 + 1e-6), 0, 1)
mix = voice + mus * 0.42 * duck + fx * 0.8
sf.write(f"{work}/mix.wav", mix, SR)

# ---------------- captions + mux ----------------
json.dump(words, open(f"{work}/words.json", "w"))
run([sys.executable, os.path.join(ENGINE, "captions_ass.py"), f"{work}/words.json", f"{work}/cap.ass", "--format", "short",
     "--width", str(W_), "--height", str(H_)])
_m = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", f"{work}/mix.wav", "-af",
                     "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
_j = json.loads(_m[_m.rindex("{"):_m.rindex("}") + 1])
LN = ("loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}"
      ":measured_thresh={input_thresh}:offset={target_offset}:linear=true").format(**_j)
fontsdir = os.path.dirname(F)
run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", pic, "-i", f"{work}/mix.wav", "-filter_complex",
     f"[0:v]ass={work}/cap.ass:fontsdir={fontsdir}[v];[1:a]{LN}[a]", "-map", "[v]", "-map", "[a]",
     "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-c:a", "aac", "-b:a", "192k", "-shortest",
     "-movflags", "+faststart", out])
json.dump(words, open(os.path.splitext(out)[0] + "_words.json", "w"))
print(out, f"{dur_of(out):.1f}s")
