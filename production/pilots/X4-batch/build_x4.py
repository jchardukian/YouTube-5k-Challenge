#!/usr/bin/env python3
"""X4: auto-cut builder. Narration sped 1.08x; 16 cuts placed at phrase boundaries nearest to equal time steps;
shot k (1..8) covers two consecutive cuts (first and second half of its 5 s clip). Writes edl_<tag>.json.

  python3 production/pilots/X4-batch/build_x4.py [M1 M2 ...]
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
AUD = os.path.join(HERE, "audio")
SPEED = 1.08
FOLEY = {"M1": "a 1940s farmyard: chickens clucking, wind, footsteps on dirt, a crowd murmuring",
         "M2": "1960s rocket launch and capsule interior: rumble, beeps, wind, ocean waves, helicopter",
         "M3": "a quiet 1970s lab: rats scurrying, cage rattles, water bottle drips, soft room tone",
         "M4": "Siberian forest: wind in pines, a huge distant boom, cracking trees, horses, quiet",
         "M5": "a quiet university building: clock ticking, footsteps in a hallway, soft room tone",
         "M6": "1814 London street: creaking wood, a burst and rushing liquid, shouting, rain",
         "M7": "desert airfield at dusk: bats fluttering, wind, fire crackling, distant engines",
         "M8": "medieval town square: feet on cobbles, fiddles and drums, crowd murmur, wind",
         "M9": "1980s city: crowd cheering, balloons rustling, rain and thunder, waves, a helicopter",
         "M10": "Arctic drilling site: wind, heavy machinery humming, drill grinding, metal clanks"}


def prep(name):
    src, out = os.path.join(AUD, name + ".mp3"), os.path.join(AUD, name + "_fast.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-filter:a", f"atempo={SPEED}", "-ac", "1", "-ar", "44100", out], check=True)
    al = json.load(open(os.path.join(AUD, name + "_alignment.json")))
    for k in ("character_start_times_seconds", "character_end_times_seconds"):
        al[k] = [t / SPEED for t in al[k]]
    json.dump(al, open(out.replace(".wav", "_alignment.json"), "w"))
    words, cur, s0 = [], "", None
    for c, s in zip(al["characters"], al["character_start_times_seconds"]):
        if c.isspace():
            if cur:
                words.append((cur, s0))
            cur, s0 = "", None
        else:
            s0 = s if s0 is None else s0
            cur += c
    if cur:
        words.append((cur, s0))
    return os.path.relpath(out, HERE), words, max(al["character_end_times_seconds"])


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)


def build(tag):
    name = "M4_02" if tag == "M4" and os.path.exists(os.path.join(AUD, "M4_02.mp3")) else tag + "_01"
    audio, words, end = prep(name)
    off = 0.3
    total = round(end + off + 1.0, 2)
    punct = [words[i][1] + off for i in range(1, len(words)) if words[i - 1][0][-1] in ".,?!:;"]
    anyw = [w[1] + off for w in words[1:]]
    cuts = [0.0]
    n = 16
    for j in range(1, n):
        tgt = j * total / n
        cands = [t for t in punct if abs(t - tgt) <= 0.9 and t - cuts[-1] >= 1.3] or [t for t in anyw if t - cuts[-1] >= 1.3]
        c = min(cands, key=lambda t: abs(t - tgt))
        if total - c < 1.3:
            break
        cuts.append(round(c, 3))
    shots = []
    for j, t in enumerate(cuts):
        t1 = cuts[j + 1] if j + 1 < len(cuts) else total
        d = round(t1 - t, 3)
        k = j // 2 + 1
        clip = f"clips/{tag}_{k}.mp4"
        L = dur(os.path.join(HERE, clip)) - 0.05
        if j % 2 == 0:
            tin = 0.0
        else:
            prev = shots[-1]
            used = prev["dur"] / (float(prev["vf"].split("=")[1].split("*")[0]) if prev.get("vf", "").startswith("setpts") else 1.0)
            tin = round(max(0.0, min(used, L - d / 1.4)), 3)
        sh = {"clip": clip, "in": tin, "dur": d}
        avail = L - tin
        if d > avail:
            r = min(1.4, d / avail)
            if d - 1.4 * avail > 0.05:
                raise SystemExit(f"{tag}: cut {j} ({clip}) {d:.1f}s too long for {avail:.1f}s of clip")
            sh["vf"] = f"setpts={r:.3f}*PTS"
        if j % 2 == 1:  # second half of the same clip: punch in so the cut reads as a new angle
            z = "crop=iw/1.3:ih/1.3,scale=iw*1.3:ih*1.3"
            sh["vf"] = f"{sh['vf']},{z}" if sh.get("vf") else z
        shots.append(sh)
    edl = dict(narration=dict(audio=audio, alignment=audio.replace(".wav", "_alignment.json"), start=off),
               shots=shots, hits=[{"t": max(0.0, t - 0.12), "kind": "whoosh", "gain": 0.6} for t in cuts[1:]],
               foley_prompt=FOLEY[tag], music_seed=100 + int(tag[1:]))
    json.dump(edl, open(os.path.join(HERE, f"edl_{tag.lower()}.json"), "w"), indent=1)
    print(tag, f"{total:.1f}s", len(shots), "cuts", [(s["clip"][6:-4], s["in"], s["dur"]) for s in shots][:4], "...")


if __name__ == "__main__":
    for t in (sys.argv[1:] or [f"M{i}" for i in range(1, 11)]):
        build(t)
