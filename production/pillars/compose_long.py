#!/usr/bin/env python3
"""Assemble a narrated long-form pillar video (landscape) from a sparse render.

  python3 compose_long.py CONFIG.json FRAMES_DIR TIMELINE.json OUT.mp4 [--credits credits.json]

Picture: "move" segments use every rendered frame; "hold" segments were rendered every Nth frame and are
motion-interpolated back to full rate (ffmpeg minterpolate). Overlays: opening title card, a framed photo of each
building sliding in mid-hold (4.5 s, with credit), and an animated SUBSCRIBE button over the outro.
Sound: narration segments at their start times, music bed ducked under the voice, whooshes on moves, a low hit on
the final reveal, a rumble as the ghost pillar rises. Loudness -14 LUFS. Also writes OUT.srt for YouTube captions."""
import json
import os
import shutil
import subprocess
import sys

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(HERE, "..", "engine")
sys.path.insert(0, ENGINE)
from captions_ass import to_srt  # noqa: E402

F = "/usr/share/fonts/opentype/inter/Inter-{}.otf"
GOLD, NAVY = (255, 196, 64), (10, 14, 34)
SR = 48000
cfg_path, frames, tl_path, out = sys.argv[1:5]
opt = {sys.argv[i][2:]: sys.argv[i + 1] for i in range(5, len(sys.argv) - 1, 2)}
cfg = json.load(open(cfg_path))
base = os.path.dirname(os.path.abspath(cfg_path))
tl = json.load(open(tl_path))
FPS, SP, END = tl["fps"], tl["sparse"], tl["end_frame"]
W_, H_ = 1920, 1080
work = os.path.join(os.path.dirname(os.path.abspath(out)), "_work_long")
os.makedirs(work, exist_ok=True)
credits = json.load(open(opt["credits"])) if "credits" in opt else {}


def run(cmd):
    subprocess.run(cmd, check=True)


def font(w, s):
    return ImageFont.truetype(F.format(w), s)


# ---------------- picture: segments ----------------
parts = []
for si, (kind, a, b) in enumerate(tl["segments"]):
    seg = f"{work}/seg{si:03d}.mp4"
    parts.append(seg)
    if os.path.exists(seg):
        continue
    n = b - a + 1
    if kind == "move":
        run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-start_number", str(a), "-i", f"{frames}/f_%04d.png",
             "-frames:v", str(n), "-vf", f"scale={W_}:{H_}:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-crf", "12",
             "-preset", "medium", seg])
    else:
        d = f"{work}/sp{si:03d}"
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        grid = list(range(a, b + 1, SP))
        if grid[-1] != b:
            grid.append(b)            # last gap may be < SP frames: treated as a full step (under 0.2 s, invisible)
        for j, fr in enumerate(grid):
            os.symlink(os.path.abspath(f"{frames}/f_{fr:04d}.png"), f"{d}/g_{j:04d}.png")
        run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS / SP), "-i", f"{d}/g_%04d.png",
             "-vf", f"scale={W_}:{H_}:flags=lanczos,minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,"
                    f"format=yuv420p", "-frames:v", str(n), "-c:v", "libx264", "-crf", "12", "-preset", "medium", seg])
        got = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries",
                                  "stream=nb_read_frames", "-of", "csv=p=0", seg], capture_output=True, text=True).stdout)
        if got < n:                    # pad with the last frame if interpolation came up short
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", seg, "-vf", f"tpad=stop_mode=clone:stop={n - got}",
                 "-c:v", "libx264", "-crf", "12", f"{seg}.pad.mp4"])
            os.replace(f"{seg}.pad.mp4", seg)
with open(f"{work}/list.txt", "w") as fh:
    fh.writelines(f"file '{p}'\n" for p in parts)
run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{work}/list.txt", "-c", "copy", f"{work}/picture_raw.mp4"])
dur = END / FPS

# ---------------- overlays ----------------
ov = []   # (png, t0, t1, kind)
# opening title card (lower third, first 4.5 s)
im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
t1, t2 = cfg["title"]
f1, f2 = font("Black", 84), font("Bold", 42)
w1 = d.textlength(t1, font=f1)
d.rounded_rectangle((90, 790, 90 + w1 + 80, 990), 26, fill=NAVY + (225,), outline=GOLD + (255,), width=5)
d.text((130, 850), t1, font=f1, fill=GOLD, anchor="lm")
d.text((132, 935), t2, font=f2, fill=(240, 242, 250), anchor="lm")
im.save(f"{work}/title.png")
ov.append((f"{work}/title.png", 0.0, 4.6, "fade"))
# photo insets mid-hold
holds = [s for s in tl["segments"] if s[0] == "hold"]
ents = cfg["entities"]
for k, e in enumerate(ents):
    if k >= len(holds) or not e.get("photo"):
        continue
    a, b = holds[k][1] / FPS, holds[k][2] / FPS
    if b - a < 9:
        continue
    t0 = max(a + 0.45 * (b - a) - 2.25, 10.5)
    src = Image.open(os.path.normpath(os.path.join(base, e["photo"]))).convert("RGB")
    ph = 640
    pw = int(src.width * ph / src.height)
    if pw > 620:
        pw = 620
    s = max(pw / src.width, ph / src.height)
    src = src.resize((int(src.width * s) + 1, int(src.height * s) + 1), Image.LANCZOS)
    src = src.crop(((src.width - pw) // 2, (src.height - ph) // 2, (src.width - pw) // 2 + pw, (src.height - ph) // 2 + ph))
    card = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    sh = Image.new("RGBA", (pw + 60, ph + 120), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((10, 10, pw + 50, ph + 110), 18, fill=(0, 0, 0, 140))
    sh = sh.filter(ImageFilter.GaussianBlur(12))
    x0, y0 = W_ - pw - 130, 150
    card.alpha_composite(sh, (x0 - 30, y0 - 20))
    dd = ImageDraw.Draw(card)
    dd.rectangle((x0 - 10, y0 - 10, x0 + pw + 9, y0 + ph + 70), fill=GOLD + (255,))
    card.paste(src, (x0, y0))
    dd.rectangle((x0, y0 + ph, x0 + pw - 1, y0 + ph + 60), fill=NAVY + (255,))
    cr = credits.get(os.path.splitext(os.path.basename(e["photo"]))[0], "")
    # name on top, credit on its own line(s) below so they never collide; long credits wrap to a second line
    lf = font("Bold", 30)
    while dd.textlength(e["label"], font=lf) > pw - 32 and lf.size > 18:
        lf = font("Bold", lf.size - 1)
    lines = []
    if cr:
        parts = [x.strip() for x in cr.split(",")]
        if len(parts) > 2 and parts[0].lower().startswith(e["label"].lower()[:8]):
            parts = parts[1:]                      # drop a leading title that repeats the building name
        parts = [x.replace("(Library of Congress)", "/ LoC") for x in parts]
        cf = font("Medium", 17)
        cur = "Photo:"
        for w_ in ", ".join(parts).split(" "):
            if dd.textlength(cur + " " + w_, font=cf) <= pw - 28:
                cur += " " + w_
            else:
                lines.append(cur)
                cur = w_
        lines.append(cur)
        lines = lines[:3]
    foot = 58 + 24 * len(lines)
    dd.rectangle((x0 - 10, y0 + ph + 50, x0 + pw + 9, y0 + ph + foot + 10), fill=GOLD + (255,))
    dd.rectangle((x0, y0 + ph, x0 + pw - 1, y0 + ph + foot), fill=NAVY + (255,))
    dd.text((x0 + 14, y0 + ph + 28), e["label"], font=lf, fill=(240, 242, 250), anchor="lm")
    for li, ln in enumerate(lines):
        dd.text((x0 + 14, y0 + ph + 64 + 24 * li), ln, font=cf, fill=(180, 186, 208), anchor="lm")
    p = f"{work}/inset{k:02d}.png"
    card.save(p)
    ov.append((p, t0, t0 + 4.5, "slide"))
# optional finale caption (music-only videos): a lower-third line over the final pull-back
fc_ = cfg.get("finale_caption")
if fc_:
    moves_ = [s_ for s_ in tl["segments"] if s_[0] == "move"]
    a_ = moves_[-1][1] / FPS + 0.6
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f1_, f2_ = font("Black", 64), font("Bold", 40)
    w_ = max(d.textlength(fc_[0], font=f1_), d.textlength(fc_[1], font=f2_))
    d.rounded_rectangle((W_ / 2 - w_ / 2 - 50, 820, W_ / 2 + w_ / 2 + 50, 990), 24, fill=NAVY + (230,), outline=GOLD + (255,), width=4)
    d.text((W_ / 2, 870), fc_[0], font=f1_, fill=GOLD, anchor="mm")
    d.text((W_ / 2, 945), fc_[1], font=f2_, fill=(240, 242, 250), anchor="mm")
    im.save(f"{work}/finale.png")
    ov.append((f"{work}/finale.png", a_, dur - 6.4, "fade"))
# subscribe button (PNG sequence, last 6 s)
sub_t0 = dur - 6.2
seq = f"{work}/sub"
shutil.rmtree(seq, ignore_errors=True)
os.makedirs(seq)
nf = int(6.2 * FPS)
for i in range(nf):
    t = i / FPS
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    slide = min(1.0, t / 0.4)
    slide = 1 - (1 - slide) ** 3
    done = t > 1.9
    label = "SUBSCRIBED  ✓" if done else "SUBSCRIBE"
    col = (70, 72, 84) if done else (226, 34, 34)
    pulse = 1.0 + (0.05 * np.sin((t - 0.4) * 9) if 0.4 < t < 1.5 else 0)
    if 1.5 < t < 1.75:
        pulse = 0.93
    fs = font("Black", int(44 * pulse))
    tw = d.textlength(label, font=fs)
    bw, bh = tw + 90, int(92 * pulse)
    cx = int(W_ / 2)
    cy = int(H_ - 150 + (1 - slide) * 260)
    d.rounded_rectangle((cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2), bh // 2, fill=col + (255,))
    d.text((cx, cy), label, font=fs, fill=(255, 255, 255), anchor="mm")
    if 1.45 < t < 2.2:    # tap ripple
        r = (t - 1.45) * 160
        al = int(200 * (1 - (t - 1.45) / 0.75))
        d.ellipse((cx + bw / 2 - 40 - r, cy - r, cx + bw / 2 - 40 + r, cy + r), outline=(255, 255, 255, al), width=6)
    im.save(f"{seq}/s_{i:04d}.png")

inputs = ["-i", f"{work}/picture_raw.mp4"]
fc = "[0:v]null[v0];"
for j, (p, a, b, kind) in enumerate(ov):
    inputs += ["-loop", "1", "-t", f"{dur:.3f}", "-i", p]
    if kind == "fade":
        fc += f"[{j + 1}:v]format=rgba,fade=in:st={a}:d=0.4:alpha=1,fade=out:st={b - 0.5}:d=0.5:alpha=1[o{j}];"
        fc += f"[v{j}][o{j}]overlay=0:0:enable='between(t,{a},{b})'[v{j + 1}];"
    else:
        x = (f"if(lt(t,{a}+0.45),(1-pow(1-(t-{a})/0.45,3))*0+(pow(1-(t-{a})/0.45,3))*900,"
             f"if(gt(t,{b}-0.45),pow((t-({b}-0.45))/0.45,3)*900,0))")
        fc += f"[{j + 1}:v]format=rgba[o{j}];[v{j}][o{j}]overlay=x='{x}':y=0:enable='between(t,{a},{b})'[v{j + 1}];"
k = len(ov)
inputs += ["-framerate", str(FPS), "-i", f"{seq}/s_%04d.png"]
fc += f"[{k + 1}:v]format=rgba,setpts=PTS+{sub_t0:.3f}/TB[sb];[v{k}][sb]overlay=0:0:eof_action=pass,format=yuv420p[vout]"
if not (opt.get("reuse-picture") == "1" and os.path.exists(f"{work}/picture.mp4")):
  run(["ffmpeg", "-y", "-loglevel", "error"] + inputs + ["-filter_complex", fc, "-map", "[vout]", "-t", f"{dur:.3f}",
                                                       "-c:v", "libx264", "-crf", "16", "-preset", "slow", f"{work}/picture.mp4"])

# ---------------- sound ----------------
N = int((dur + 0.1) * SR)
voice = np.zeros(N, np.float32)
words = []
for seg in cfg["narration"]:
    p = os.path.join(base, seg["file"])
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", p, "-ac", "1", "-ar", str(SR), f"{work}/n.wav"])
    v, _ = sf.read(f"{work}/n.wav", dtype="float32")
    a = int(seg["start"] * SR)
    voice[a:a + len(v)] += v[:max(0, N - a)]
    al = json.load(open(p.replace(".mp3", "_alignment.json")))
    cur, s0, last = "", None, 0
    for c, s, e in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if c.isspace():
            if cur:
                words.append({"w": cur, "s": s0 + seg["start"], "e": last + seg["start"]})
            cur, s0 = "", None
            continue
        s0 = s if s0 is None else s0
        cur += c
        last = e
    if cur:
        words.append({"w": cur, "s": s0 + seg["start"], "e": last + seg["start"]})
if words:
    open(os.path.splitext(out)[0] + ".srt", "w").write(to_srt(words))
run([sys.executable, os.path.join(ENGINE, "score.py"), f"{work}/score.wav", str(int(dur) + 2), "--seed", str(cfg.get("music_seed", 41))])
mus, sr0 = sf.read(f"{work}/score.wav", dtype="float32")
if mus.ndim > 1:
    mus = mus.mean(axis=1)
if sr0 != SR:
    mus = np.interp(np.arange(int(len(mus) * SR / sr0)) * sr0 / SR, np.arange(len(mus)), mus).astype(np.float32)
mus = np.pad(mus, (0, max(0, N - len(mus))))[:N]
env = np.convolve(np.abs(voice), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
duck = 1.0 - 0.62 * np.clip(env / (env.max() * 0.25 + 1e-6), 0, 1)
fx = np.zeros(N, np.float32)
rng = np.random.default_rng(5)
t = np.arange(int(0.8 * SR)) / SR
whoosh = np.convolve(rng.standard_normal(len(t)) * np.sin(np.pi * t / 0.8) ** 2, np.ones(40) / 40, mode="same").astype(np.float32) * 0.5
for kind, a, b in tl["segments"]:
    if kind == "move" and a > 1:
        i = int(((a - 1) / FPS - 0.15) * SR)
        fx[i:i + len(whoosh)] += whoosh[:max(0, N - i)]
tl_ = np.arange(int(2.2 * SR)) / SR
hit = (0.9 * np.sin(2 * np.pi * (52 - 14 * tl_) * tl_) * np.exp(-tl_ * 1.8)).astype(np.float32)
moves = [s for s in tl["segments"] if s[0] == "move"]
reveal = (moves[-2][2]) / FPS - 0.2             # end of the tilt up to the last pillar's top
i = int(reveal * SR)
fx[i:i + len(hit)] += hit[:max(0, N - i)]
rum_t = np.arange(int(3.0 * SR)) / SR
rumble = (np.convolve(rng.standard_normal(len(rum_t)), np.ones(400) / 400, mode="same") * np.sin(np.pi * rum_t / 3.0) * 2.2).astype(np.float32)
if cfg.get("ghost"):
    i = int(moves[-1][1] / FPS * SR)
    fx[i:i + len(rumble)] += rumble[:max(0, N - i)]
mix = voice * 1.0 + mus * (0.42 if cfg.get("narration") else 0.75) * duck + fx * 0.8
pic = f"{work}/picture.mp4"
co = cfg.get("cold_open")      # [t0, t1] seconds of the finished picture, shown first (hook gate)
if co:
    c0, c1 = co
    run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(c0), "-i", pic, "-t", f"{c1 - c0:.3f}",
         "-vf", f"fade=out:st={c1 - c0 - 0.12:.3f}:d=0.12:color=white", "-c:v", "libx264", "-crf", "16", "-preset", "slow",
         "-r", str(FPS), "-pix_fmt", "yuv420p", f"{work}/cold.mp4"])
    with open(f"{work}/colist.txt", "w") as fh:
        fh.write(f"file '{work}/cold.mp4'\nfile '{pic}'\n")
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{work}/colist.txt", "-c", "copy",
         f"{work}/picture_co.mp4"])
    pic = f"{work}/picture_co.mp4"
    nco = int((c1 - c0) * SR)
    cold_a = np.zeros(nco, np.float32)
    lead = int(0.25 * SR)                       # the hit lands right away, the tilt carries the rest
    cold_a[lead:lead + len(hit)] += hit[:max(0, nco - lead)] * 0.8
    cold_a[:len(whoosh)] += whoosh[:nco] * 0.6
    cold_a[-int(0.3 * SR):] *= np.linspace(1, 0, int(0.3 * SR))
    mix = np.concatenate([cold_a, mix])
    if words:
        for w_ in words:
            w_["s"] += c1 - c0
            w_["e"] += c1 - c0
        open(os.path.splitext(out)[0] + ".srt", "w").write(to_srt(words))
sf.write(f"{work}/mix.wav", mix, SR)
# two-pass loudnorm: one-pass dynamic mode landed 1.5-2.7 dB under -14 on SKY1/DEEP1
_m = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{work}/mix.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                     "-f", "null", "-"], capture_output=True, text=True).stderr
_j = json.loads(_m[_m.rindex("{"):_m.rindex("}") + 1])
LN = ("loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}"
      ":measured_thresh={input_thresh}:offset={target_offset}:linear=true").format(**_j)
run(["ffmpeg", "-y", "-loglevel", "error", "-i", pic, "-i", f"{work}/mix.wav",
     "-af", LN, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
     "-movflags", "+faststart", out])
print(out, f"{dur:.1f}s")
