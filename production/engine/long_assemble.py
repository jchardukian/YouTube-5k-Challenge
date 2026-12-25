#!/usr/bin/env python3
"""Assemble a 16:9 long-form video from segment EDLs.

  python3 long_assemble.py EDL.json OUT.mp4 [--no-foley]

EDL.json:
{
  "segments": [
    {"narration": "narration/v2_01_cold.mp3", "alignment": "narration/v2_01_cold_alignment.json",
     "lead": 0.3, "tail": 0.6,                       # silence before / after the line inside this segment
     "shots": [{"clip": "clips/M6.mp4", "in": 1.0, "dur": 2.0, "vf": "..."}, ...],   # durations should sum to the segment length
     "text": [{"t": 0.4, "dur": 2.2, "line1": "1945", "line2": "Raytheon, Massachusetts"}]},   # times relative to segment start
    ...
  ],
  "hits": [{"t": 12.0, "kind": "whoosh"}],           # absolute times
  "foley_prompt": "...", "music_seed": 21
}
Output: OUT.mp4 (1920x1080, 30 fps), OUT.srt (subtitles), OUT_words.json.
No running burned-in captions: long-form gets a subtitle track + selective on-screen text.
"""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from short_assemble import words_from_alignment  # noqa: E402
from captions_ass import to_srt, ts  # noqa: E402
from mastering import master  # noqa: E402

SR = 48000
GOLD, WHITE = "&H0040D6FF&", "&H00FFFFFF&"


def run(cmd):
    subprocess.run(cmd, check=True)


def dur_of(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)


def load(p):
    w = tempfile.mktemp(suffix=".wav")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", p, "-ac", "1", "-ar", str(SR), w])
    a, _ = sf.read(w, dtype="float32")
    os.remove(w)
    return a


def text_ass(events, W=1920, H=1080):
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Big,Inter Black,96,{GOLD},{GOLD},&H00000000&,&H80000000&,0,0,0,0,100,100,2,0,1,5,4,1,110,110,140,1
Style: Small,Inter Black,46,{WHITE},{WHITE},&H00000000&,&H80000000&,0,0,0,0,100,100,1,0,1,4,3,1,114,110,90,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    for e in events:
        a, b = e["t"], e["t"] + e.get("dur", 2.4)
        fx = r"{\fad(200,250)\move(70,%d,110,%d)}" % (H - 140, H - 140)
        ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},Big,,0,0,0,,{fx}{e['line1']}")
        if e.get("line2"):
            fx2 = r"{\fad(260,250)\move(74,%d,114,%d)}" % (H - 90, H - 90)
            ev.append(f"Dialogue: 0,{ts(a + 0.12)},{ts(b)},Small,,0,0,0,,{fx2}{e['line2']}")
    return head + "\n".join(ev) + "\n"


def main():
    edl_path, out = sys.argv[1], sys.argv[2]
    edl = json.load(open(edl_path))
    base = os.path.dirname(os.path.abspath(edl_path))
    P = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
    W = tempfile.mkdtemp(prefix="long_")
    parts, words, texts, voice_parts = [], [], [], []
    t0 = 0.0
    cut_times = []
    for si, seg in enumerate(edl["segments"]):
        vo = load(P(seg["narration"])) if seg.get("narration") else np.zeros(0, np.float32)
        seg_len = seg["len"] if not seg.get("narration") else seg.get("lead", 0.3) + len(vo) / SR + seg.get("tail", 0.6)
        shots = seg["shots"]
        total_shots = sum(s["dur"] for s in shots)
        if abs(total_shots - seg_len) > 0.05:  # stretch the last shot's duration to fit the narration exactly
            shots[-1] = dict(shots[-1], dur=round(shots[-1]["dur"] + seg_len - total_shots, 3))
        for i, sh in enumerate(shots):
            src = P(sh["clip"])
            part = f"{W}/s{si:02d}_{i:02d}.mp4"
            avail = dur_of(src) - sh.get("in", 0)
            vf = "scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,unsharp=5:5:0.5:5:5:0.0,setsar=1,fps=30"
            if sh.get("vf"):
                vf = sh["vf"] + "," + vf
            if sh["dur"] > avail:  # hold the last frame rather than run out of picture
                vf += f",tpad=stop_mode=clone:stop_duration={sh['dur'] - avail + 0.05:.2f}"
            run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(sh.get("in", 0)), "-i", src, "-t", f"{sh['dur']:.3f}",
                 "-an", "-vf", vf, "-c:v", "libx264", "-crf", "15", "-pix_fmt", "yuv420p", part])
            parts.append(part)
            cut_times.append(t0)
            t0_shot = t0
            t0 += sh["dur"]
        seg_start = t0 - seg_len
        if seg.get("narration"):
            voice_parts.append((seg_start + seg.get("lead", 0.3), vo))
            words += words_from_alignment(json.load(open(P(seg["alignment"]))), seg_start + seg.get("lead", 0.3))
        for e in seg.get("text", []):
            texts.append(dict(e, t=seg_start + e["t"]))
    total = t0
    with open(f"{W}/list.txt", "w") as f:
        f.writelines(f"file '{p}'\n" for p in parts)
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{W}/list.txt", "-c", "copy",
         f"{W}/picture.mp4"])

    voice = np.zeros(int((total + 1) * SR), np.float32)
    for at, vo in voice_parts:
        s0 = int(at * SR)
        voice[s0:s0 + len(vo)] += vo[:len(voice) - s0] * 0.95
    for ev in edl.get("audio", []):
        clip = load(P(ev["file"])) * ev.get("gain", 1.0)
        s0 = int(ev["t"] * SR)
        tgt = voice if ev.get("track", "fx") == "voice" else None
        if tgt is not None:
            tgt[s0:s0 + len(clip)] += clip[:max(0, len(tgt) - s0)]
            if ev.get("alignment"):
                words += words_from_alignment(json.load(open(P(ev["alignment"]))), ev["t"])
    words.sort(key=lambda w: w["s"])
    sf.write(f"{W}/voice.wav", voice, SR)

    fx = np.zeros_like(voice)
    t = np.arange(int(0.6 * SR)) / SR
    rng = np.random.default_rng(5)
    kinds = {
        "whoosh": (0.22 * rng.standard_normal(len(t)) * np.sin(np.pi * t / 0.6) ** 2).astype(np.float32),
        "pop": (0.4 * rng.standard_normal(len(t)) * np.exp(-t * 60)).astype(np.float32),
        "boom": (0.5 * np.sin(2 * np.pi * (70 - 40 * t) * t) * np.exp(-t * 7)).astype(np.float32),
        "sting": (0.2 * (np.sin(2 * np.pi * 660 * t) + np.sin(2 * np.pi * 990 * t)) * np.exp(-t * 5)).astype(np.float32),
        "beep": (0.18 * np.sin(2 * np.pi * 1000 * t) * (t < 0.08)).astype(np.float32),
    }
    for h in edl.get("hits", []):
        c = kinds[h["kind"]] * h.get("gain", 1.0)
        a = int(h["t"] * SR)
        fx[a:a + len(c)] += c[:max(0, len(fx) - a)]
    for ev in edl.get("audio", []):
        if ev.get("track", "fx") == "fx":
            clip = load(P(ev["file"])) * ev.get("gain", 1.0)
            s0 = int(ev["t"] * SR)
            fx[s0:s0 + len(clip)] += clip[:max(0, len(fx) - s0)]
    sf.write(f"{W}/fx.wav", fx, SR)

    foley = np.zeros_like(voice)
    if "--no-foley" not in sys.argv and edl.get("foley_prompt"):
        bounds, prev = [0.0], 0.0
        for c in cut_times[1:] + [total]:
            if c - bounds[-1] > 28:
                bounds.append(prev)
            prev = c
        bounds.append(total)
        fdir = os.path.join(base, "foley")
        os.makedirs(fdir, exist_ok=True)
        tag = os.path.splitext(os.path.basename(out))[0]
        for k in range(len(bounds) - 1):
            a, b = bounds[k], bounds[k + 1]
            small = f"{W}/small{k}.mp4"
            run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", f"{W}/picture.mp4",
                 "-vf", "scale=480:-2", "-c:v", "libx264", "-crf", "28", small])
            name = f"foley_{tag}_{k:02d}"
            jobs = {"jobs": [{"name": name, "model": "fal-ai/mmaudio-v2", "est_cost": round(0.001 * (b - a) + 0.005, 3),
                              "files": {"video_url": small},
                              "params": {"prompt": edl["foley_prompt"], "negative_prompt": "music, speech, voices, singing",
                                         "duration": round(b - a, 2), "num_steps": 25}}]}
            json.dump(jobs, open(f"{W}/fj{k}.json", "w"))
            subprocess.run([sys.executable, os.path.join(HERE, "fal_gen.py"), "run", f"{W}/fj{k}.json", fdir], check=True)
            fv = os.path.join(fdir, name + ".mp4")
            if not os.path.exists(fv):
                raise SystemExit(f"foley chunk {k} failed; see {fdir}/ledger.jsonl")
            seg = load(fv)[:int((b - a) * SR)]
            s0 = int(a * SR)
            foley[s0:s0 + len(seg)] = seg[:len(foley) - s0]
    sf.write(f"{W}/foley.wav", foley, SR)
    subprocess.run([sys.executable, os.path.join(HERE, "score.py"), f"{W}/score.wav", str(int(total) + 2), "--seed",
                    str(edl.get("music_seed", 21))], check=True, capture_output=True)

    open(f"{W}/text.ass", "w").write(text_ass(texts))
    fontsdir = os.path.dirname(subprocess.run(["fc-match", "-f", "%{file}", "Inter:style=Black"], capture_output=True,
                                              text=True).stdout)
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{W}/picture.mp4", "-i", f"{W}/voice.wav", "-i", f"{W}/fx.wav",
         "-i", f"{W}/foley.wav", "-i", f"{W}/score.wav", "-filter_complex",
         f"[0:v]ass={W}/text.ass:fontsdir={fontsdir}[v];"
         "[1:a]asplit=2[v1][v2];[4:a]volume=0.30[m];[m][v1]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md];"
         "[3:a]loudnorm=I=-31:TP=-8[fo];[v2][2:a][fo][md]amix=inputs=4:normalize=0[a]",
         "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
         "-c:a", "pcm_s16le", "-t", f"{total:.2f}", f"{W}/mix.mov"])
    I, tp = master(f"{W}/mix.mov", out, target_lufs=-14.0, max_tp=-1.0)
    stem = os.path.splitext(out)[0]
    open(stem + ".srt", "w").write(to_srt(words))
    json.dump(words, open(stem + "_words.json", "w"))
    subprocess.run(["rm", "-rf", W])
    print(out, f"{total:.1f}s", f"{I:.1f} LUFS", f"{tp:.1f} dBTP")


if __name__ == "__main__":
    main()
