#!/usr/bin/env python3
"""Big Willy puppet animator: AI-drawn kit (production/pilots/W1-big-willy-test/kit) + local lip-sync, poses, captions.

  KOKORO_DIR=/tmp/claude-0/kokoro python3 production/engine/willy_puppet.py SCRIPT.json OUT.mp4

SCRIPT.json: {"voice": "am_michael", "pitch": 0.92, "speed": 0.97, "set": "throne_0",
  "beats": [{"line": "...", "pose": "base|pose_point|pose_palms|pose_glasses|pose_lean|pose_sip|throne|smirk_tooth",
             "caption": "LAZY.", "pre": 0.2, "post": 0.4, "push": 0.06}]}
Per-video cost: $0 (all local). The kit is a one-time purchase.
"""
import json
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
KIT = os.path.join(ROOT, "pilots", "W1-big-willy-test", "kit")
SETS = os.path.join(ROOT, "pilots", "W1-big-willy-test", "sets")
W, H, FPS = 1920, 1080, 30
FONT = subprocess.run(["fc-match", "-f", "%{file}", "Inter:style=Black"], capture_output=True, text=True).stdout
MOUTHS = ["mouth_mid", "mouth_ah", "mouth_oh", "mouth_ee", "mouth_fv"]
CACHE = {}


def load(name):
    if name not in CACHE:
        CACHE[name] = Image.open(os.path.join(KIT, name + ".png")).convert("RGB")
    return CACHE[name]


def fg_mask(im):
    """the kit is drawn on a flat light-grey studio; key it out by flood-filling the background from the edges."""
    a = np.asarray(im).astype(np.int16)
    bg = np.median(np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]]), axis=0)
    near = np.abs(a - bg).sum(2) < 38
    from scipy import ndimage
    lab, _ = ndimage.label(near)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    sizes = ndimage.sum(near, lab, index=np.arange(lab.max() + 1))
    edge |= {i for i in range(1, len(sizes)) if sizes[i] > 2500}  # enclosed studio gaps (between arm and body)
    mask = (~np.isin(lab, list(edge))).astype(np.uint8) * 255
    return Image.fromarray(mask).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))


def mouth_box():
    """where the mouth is: the region where the AH shape differs from the closed base."""
    a = np.asarray(load("base")).astype(float)
    b = np.asarray(load("mouth_ah")).astype(float)
    d = np.abs(a - b).mean(2) > 40
    h, w = d.shape
    d[: h // 4] = False
    d[h * 2 // 3:] = False
    ys, xs = np.nonzero(d)
    cx, cy = int(np.median(xs)), int(np.median(ys))
    return cx - 95, cy - 70, cx + 95, cy + 80


def find_offset(pose, box):
    """the face sits in nearly the same place in every pose; find the exact shift with a small template search."""
    x0, y0, x1, y1 = box
    base = np.asarray(load("base").convert("L")).astype(float)
    tpl = base[y0 - 90:y0, x0:x1]  # the sunglasses band just above the mouth (stable features)
    img = np.asarray(load(pose).convert("L")).astype(float)
    best, bxy = 1e18, (0, 0)
    for dy in range(-40, 41, 2):
        for dx in range(-40, 41, 2):
            y, x = y0 - 90 + dy, x0 + dx
            if y < 0 or x < 0:
                continue
            c = img[y:y + tpl.shape[0], x:x + tpl.shape[1]]
            if c.shape != tpl.shape:
                continue
            e = ((c - tpl) ** 2).mean()
            if e < best:
                best, bxy = e, (dx, dy)
    return bxy, best


def mouth_patch(name, box):
    x0, y0, x1, y1 = box
    patch = load(name).crop(box)
    m = Image.new("L", patch.size, 0)
    ImageDraw.Draw(m).ellipse([8, 8, patch.width - 8, patch.height - 8], fill=255)
    return patch, m.filter(ImageFilter.GaussianBlur(10))


def setup(spec):
    box = mouth_box()
    poses = {b["pose"] for b in spec["beats"]} | {"base"}
    info = {}
    for p in poses:
        if p == "throne":
            continue
        (dx, dy), err = find_offset(p, box) if p != "base" else ((0, 0), 0)
        info[p] = dict(dx=dx, dy=dy, lipsync=err < 900 and p not in ("pose_sip",))
    bgname = spec.get("set", "throne_0")
    bg = Image.open(os.path.join(SETS, bgname + ".png")).convert("RGB").resize((W, H), Image.LANCZOS)
    bg = bg.filter(ImageFilter.GaussianBlur(6))
    bg = Image.blend(bg, Image.new("RGB", (W, H), (10, 8, 6)), 0.35)
    light = Image.new("L", (W, H), 0)  # warm spotlight behind him, computed once
    ImageDraw.Draw(light).ellipse([W // 2 - 700, -300, W // 2 + 700, H + 200], fill=70)
    bg = Image.composite(Image.new("RGB", (W, H), (255, 214, 140)), bg, light.filter(ImageFilter.GaussianBlur(120)))
    return box, info, bg


LETTER = {**{c: "mouth_ah" for c in "AH"}, **{c: "mouth_ee" for c in "EIYCSZJ"}, **{c: "mouth_oh" for c in "OUWQR"},
          **{c: "mouth_fv" for c in "FV"}, **{c: None for c in "MBP"}}


def align_visemes(voice, sr, nframes):
    """per-frame mouth shape from letter timings: a free wav2vec2 model transcribes the (clean) TTS audio with
    per-character timestamps; letters map to mouth shapes; M/B/P close the lips; gaps over 0.12 s close the mouth."""
    from transformers import pipeline
    n16 = int(len(voice) * 16000 / sr)
    a16 = np.interp(np.linspace(0, len(voice) - 1, n16), np.arange(len(voice)), voice).astype(np.float32)
    asr = pipeline("automatic-speech-recognition", model="facebook/wav2vec2-base-960h", device=-1)
    chunks = asr(a16, return_timestamps="char")["chunks"]
    vis = [None] * nframes
    events = [(float(c["timestamp"][0]), c["text"]) for c in chunks if c["text"] != " "]
    for i, (t0, ch) in enumerate(events):
        t1 = events[i + 1][0] if i + 1 < len(events) else t0 + 0.12
        if t1 - t0 > 0.18:  # a pause follows: hold the shape briefly, then close
            t1 = t0 + 0.12
        shape = LETTER.get(ch.upper(), "mouth_mid")
        for f in range(int(t0 * FPS), min(nframes, int(math.ceil(t1 * FPS)))):
            vis[f] = shape
    return vis


def viseme(level, n):
    if level < 0.12:
        return None
    if level < 0.35:
        return "mouth_mid"
    return ["mouth_ah", "mouth_oh", "mouth_ee", "mouth_ah", "mouth_fv", "mouth_mid"][(n // 3) % 6]


def render(args):
    n, plan, env, box, info, bg, work, vis = args
    t = n / FPS
    beat = plan[-1]
    for b in plan:
        if b["t0"] <= t < b["t1"]:
            beat = b
            break
    u, d = t - beat["t0"], beat["t1"] - beat["t0"]
    pose = beat["pose"]
    if pose == "throne":  # wide establishing shot: the full kit image, slow push
        im = load("throne")
        z = 1.0 + beat.get("push", 0.08) * (u / max(d, 0.1))
        s = max(W / im.width, H / im.height) * z
        fr = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        cx, cy = fr.width // 2, int(fr.height * 0.45)
        frame = fr.crop((cx - W // 2, cy - H // 2, cx + W // 2, cy + H // 2))
    else:
        src = load(pose).copy()
        inf = info[pose]
        i = int(t * FPS)
        lvl = float(env[i]) if i < len(env) else 0.0
        vm = (vis[n] if vis is not None else viseme(lvl, n)) if inf["lipsync"] else None
        # calmer mouth (owner, 2026-11-30): the wide shapes only on loud, stressed sounds; otherwise a small opening
        if vm in ("mouth_ah", "mouth_oh") and lvl < 0.65:
            vm = "mouth_mid"
        elif vm == "mouth_ee" and lvl < 0.5:
            vm = "mouth_mid"
        elif vm == "mouth_mid" and lvl < 0.18:
            vm = None
        if pose == "base" and beat.get("smirk_end") and u > d - 0.6:
            src = load("smirk_tooth").copy()
        elif vm:
            patch, m = mouth_patch(vm, box)
            src.paste(patch, (box[0] + inf["dx"], box[1] + inf["dy"]), m)
        mask = CACHE.get(("mask", pose))
        if mask is None:
            mask = CACHE[("mask", pose)] = fg_mask(load(pose))
        # framing: waist-up, his head high in frame; breathing + slow push; a punch-in on caption beats
        breathe = 1.0 + 0.006 * math.sin(t * 2.1)
        push = 1.0 + beat.get("push", 0.04) * min(1.0, u / max(d, 0.1))
        s = 1.08 * breathe * push
        size = (int(src.width * s), int(src.height * s))
        fr, mk = src.resize(size, Image.LANCZOS), mask.resize(size, Image.LANCZOS)
        frame = bg.copy()
        x = W // 2 - size[0] // 2
        y = H - size[1] + int(size[1] * 0.02)
        frame.paste(fr, (x, y), mk)
    cap = beat.get("caption")
    if cap and u > beat["pre"]:
        a = min(1.0, (u - beat["pre"]) / 0.12)
        dr = ImageDraw.Draw(frame)
        size = int(150 * (0.9 + 0.1 * a))
        f = ImageFont.truetype(FONT, size)
        tw = dr.textlength(cap, font=f)
        while tw > W * 0.9:
            size -= 8
            f = ImageFont.truetype(FONT, size)
            tw = dr.textlength(cap, font=f)
        cx, cy = W / 2 - tw / 2, H * 0.80
        dr.text((cx, cy), cap, font=f, fill=(255, 205, 60), stroke_width=12, stroke_fill=(0, 0, 0))
    frame.save(os.path.join(work, f"f{n:05d}.png"))


def main():
    spec = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    from kokoro_onnx import Kokoro
    import soundfile as sf
    kd = os.environ.get("KOKORO_DIR", "/tmp/claude-0/kokoro")
    k = Kokoro(os.path.join(kd, "model.onnx"), os.path.join(kd, "voices.npz"))
    SR = 24000
    audio, plan, t = [], [], 0.0
    for b in spec["beats"]:
        if b.get("line", "").strip():
            s, _ = k.create(b["line"], voice=spec.get("voice", "am_michael"), speed=spec.get("speed", 1.0), lang="en-us")
            s = s.astype(np.float32)
        else:
            s = np.zeros(1, np.float32)
        pre, post = b.get("pre", 0.15), b.get("post", 0.35)
        seg = np.concatenate([np.zeros(int(pre * SR), np.float32), s, np.zeros(int(post * SR), np.float32)])
        plan.append(dict(b, t0=t, t1=t + len(seg) / SR, pre=pre))
        audio.append(seg)
        t += len(seg) / SR
    voice = np.concatenate(audio)
    hop = SR // FPS
    env = np.array([np.sqrt(np.mean(voice[i * hop:(i + 1) * hop] ** 2)) for i in range(len(voice) // hop)])
    env = np.clip(env / (np.percentile(env[env > 0], 90) + 1e-9), 0, 1)
    env = np.convolve(env, [0.25, 0.5, 0.25], mode="same")
    box, info, bg = setup(spec)
    vis = align_visemes(voice, SR, int(t * FPS))
    print("mouth box", box, {p: (v["dx"], v["dy"], v["lipsync"]) for p, v in info.items()})
    work = out + "_work"
    os.makedirs(work, exist_ok=True)
    raw = os.path.join(work, "voice.wav")
    sf.write(raw, voice, SR)
    with Pool(os.cpu_count() or 4) as pool:
        pool.map(render, [(n, plan, env, box, info, bg, work, vis) for n in range(int(t * FPS))], chunksize=6)
    pitch = spec.get("pitch", 1.0)
    af = f"asetrate={int(SR * pitch)},aresample={SR},atempo={1 / pitch:.4f}," if pitch != 1.0 else ""
    af += "highpass=f=70,acompressor=threshold=-18dB:ratio=3:attack=5:release=80,loudnorm=I=-14:TP=-1.5"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(work, "f%05d.png"),
                    "-i", raw, "-af", af, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "aac",
                    "-b:a", "192k", "-shortest", out], check=True)
    print(out, f"{t:.1f}s")


if __name__ == "__main__":
    main()
