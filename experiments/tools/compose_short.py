#!/usr/bin/env python3
"""Compose a vertical Short from rendered frames + narration + word captions + music + SFX cues.
usage: compose_short.py FRAMES_DIR NARRATION.mp3 WORDS.json CUES.json OUT.mp4 [--fps 30] [--music-seed 3] [--duration S]
CUES.json: [{"file": "...mp3", "t": 3.2, "gain": -6, "fade": 0.3, "len": 4.0}, ...]"""
import argparse, json, os, subprocess, sys, tempfile
ENG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'production', 'engine')
ap = argparse.ArgumentParser()
ap.add_argument("frames"); ap.add_argument("narr"); ap.add_argument("words"); ap.add_argument("cues"); ap.add_argument("out")
ap.add_argument("--fps", type=int, default=30); ap.add_argument("--music-seed", type=int, default=3); ap.add_argument("--duration", type=float)
ap.add_argument("--music-gain", type=float, default=-17); ap.add_argument("--narr-delay", type=float, default=0.0)
a = ap.parse_args()
tmp = tempfile.mkdtemp(prefix="cmp_")
run = lambda c: subprocess.run(c, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
frames = sorted(f for f in os.listdir(a.frames) if f.endswith(".png"))
dur = a.duration or len(frames) / a.fps
# 1) picture
first = int(frames[0][2:7])
run(["ffmpeg", "-y", "-framerate", str(a.fps), "-start_number", str(first), "-i", os.path.join(a.frames, "f_%05d.png"),
     "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-t", f"{dur:.3f}", f"{tmp}/pic.mp4"])
# 2) captions (word-timed, short style)
ass = f"{tmp}/cap.ass"
words = json.load(open(a.words))
if a.narr_delay:
    for w in words: w["s"] += a.narr_delay; w["e"] += a.narr_delay
    json.dump(words, open(f"{tmp}/w.json", "w")); a.words = f"{tmp}/w.json"
run(["python3", f"{ENG}/captions_ass.py", a.words, ass, "--format", "short"])
# 3) music bed
run(["python3", f"{ENG}/score.py", f"{tmp}/music.wav", f"{dur + 1:.2f}", "--seed", str(a.music_seed)])
# 4) audio mix
cues = json.load(open(a.cues))
inputs = ["-i", a.narr, "-i", f"{tmp}/music.wav"] + sum([["-i", c["file"]] for c in cues], [])
fc = [f"[0:a]adelay={int(a.narr_delay*1000)}|{int(a.narr_delay*1000)},apad,atrim=0:{dur:.3f},aformat=channel_layouts=stereo[nar]",
      f"[1:a]atrim=0:{dur:.3f},volume={a.music_gain}dB,afade=t=out:st={dur-1.5:.2f}:d=1.5,aformat=channel_layouts=stereo[mus]",
      "[nar]asplit=2[nar1][sc]", "[mus][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[duck]"]
mix = ["[nar1]", "[duck]"]
for i, c in enumerate(cues):
    L = c.get("len", 99); f = c.get("fade", 0.25)
    fc.append(f"[{i+2}:a]atrim=0:{L},afade=t=in:d=0.03,afade=t=out:st={max(0.05, L - f):.2f}:d={f},volume={c.get('gain', -6)}dB,"
              f"adelay={int(c['t']*1000)}|{int(c['t']*1000)},aformat=channel_layouts=stereo[s{i}]")
    mix.append(f"[s{i}]")
fc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=longest,atrim=0:{dur:.3f}[mixed]")
run(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", "[mixed]", "-ar", "48000", f"{tmp}/mix.wav"])
sys.path.insert(0, ENG)
from mastering import master
print("master", master(f"{tmp}/mix.wav", f"{tmp}/master.m4a"))
# 5) mux + burn captions
run(["ffmpeg", "-y", "-i", f"{tmp}/pic.mp4", "-i", f"{tmp}/master.m4a", "-vf", f"ass={ass}:fontsdir=/usr/share/fonts/opentype/inter",
     "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-maxrate", "12M", "-bufsize", "24M", "-pix_fmt", "yuv420p",
     "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{dur:.3f}", a.out])
print("wrote", a.out, f"{dur:.2f}s")
