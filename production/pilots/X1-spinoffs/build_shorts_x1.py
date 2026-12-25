#!/usr/bin/env python3
"""Build the three X1 spin-off Shorts' combined narration tracks, merged alignments and EDLs for short_assemble.py.

  python3 production/pilots/P3-pompeii/build_shorts_x1.py

Cuts are anchored to the first word of a phrase in the merged alignment, so visuals change on the line they illustrate.
"""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
AUD = os.path.join(HERE, "audio")
SR = 44100


def load(name):
    out = f"/tmp/_sh_{name}.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(AUD, name), "-ac", "1", "-ar", str(SR), out], check=True)
    a, _ = sf.read(out, dtype="float32")
    return a


def mix(parts, tag):
    """parts: [(audio_name, start_s)] -> writes audio/<tag>_mix.wav + merged alignment; returns (length_s, words)."""
    end = max(t + len(load(n)) / SR for n, t in parts)
    track = np.zeros(int((end + 0.1) * SR), np.float32)
    al = {"characters": [], "character_start_times_seconds": [], "character_end_times_seconds": []}
    words = []
    for n, t in sorted(parts, key=lambda x: x[1]):
        a = load(n)
        s0 = int(t * SR)
        track[s0:s0 + len(a)] += a
        j = json.load(open(os.path.join(AUD, n.replace(".mp3", "_alignment.json"))))
        if al["characters"]:
            al["characters"].append(" ")
            al["character_start_times_seconds"].append(t)
            al["character_end_times_seconds"].append(t)
        al["characters"] += j["characters"]
        al["character_start_times_seconds"] += [x + t for x in j["character_start_times_seconds"]]
        al["character_end_times_seconds"] += [x + t for x in j["character_end_times_seconds"]]
    sf.write(os.path.join(AUD, f"{tag}_mix.wav"), track, SR)
    json.dump(al, open(os.path.join(AUD, f"{tag}_mix_alignment.json"), "w"))
    # word list for anchoring
    cur, s0 = "", None
    for c, s, e in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if c.isspace():
            if cur:
                words.append((cur.lower().strip(".,!?:;\"'"), s0))
            cur, s0 = "", None
        else:
            s0 = s if s0 is None else s0
            cur += c
    if cur:
        words.append((cur.lower().strip(".,!?:;\"'"), s0))
    return end, words


def at(words, phrase, after=0.0):
    ph = [t.strip(".,!?:;\"'") for t in phrase.lower().split()]
    for i in range(len(words) - len(ph) + 1):
        if words[i][1] >= after and all(words[i + k][0] == ph[k] for k in range(len(ph))):
            return words[i][1]
    raise SystemExit(f"phrase not found: {phrase}")


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)


def shots_from_cuts(cuts, total):
    """cuts: [(t_start, shot_dict)] -> shot list with durations; slow clips that are shorter than their slot."""
    out = []
    for i, (t, sh) in enumerate(cuts):
        t1 = cuts[i + 1][0] if i + 1 < len(cuts) else total
        d = round(t1 - t, 3)
        sh = dict(sh, dur=d)
        avail = dur(os.path.join(HERE, sh["clip"])) - sh.get("in", 0)
        if d > avail:
            k = min(1.4, d / avail)
            sh["vf"] = f"setpts={k:.3f}*PTS"
            hold = d - 1.4 * avail
            if hold > 0.05 and (t < 10.0 or hold > 5.0):
                raise SystemExit(f"motion rule: {sh['clip']} at {t:.1f}s would hold a still frame {hold:.1f}s; add a cut")
        out.append(sh)
    return out




P2 = "../P2-titanic/"
P3 = "../P3-pompeii/"


def sx1():
    end, w = mix([("SX1_01.mp3", 0.3)], "SX1")
    total = round(end + 1.0, 2)
    cuts = [(0.0, dict(clip="clips/HX1a.mp4", x0=0.5)),
            (at(w, "then, in 1980") if any(x[0] == "1980" for x in w) else at(w, "then, in"), dict(clip="clips/HX1b.mp4", x0=0.6)),
            (at(w, "inside stone"), dict(clip="clips/HX1a.mp4", x0=0.35, **{"in": 2.0})),
            (at(w, "hundreds of them"), dict(clip="clips/HX1b.mp4", x0=0.45, **{"in": 2.5})),
            (at(w, "families who"), dict(clip=P3 + "clips/N7.mp4", x0=0.42)),
            (at(w, "while pompeii"), dict(clip=P3 + "clips/K3.mp4", x0=0.5)),
            (at(w, "herculaneum, closer") if any(x[0] == "closer" for x in w) else at(w, "closer to"), dict(clip="clips/HX1c.mp4", x0=0.5)),
            (at(w, "was hit"), dict(clip=P3 + "clips/M1.mp4", x0=0.5)),  # HX1c drifts into lava after ~2 s
            (at(w, "the remains"), dict(clip="clips/HX1b.mp4", x0=0.5, **{"in": 1.0})),
            (at(w, "would you"), dict(clip="clips/HX1a.mp4", x0=0.6, **{"in": 1.0}))]
    return "SX1", total, cuts, [dict(file=P3 + "audio/sfx_surge_roar.mp3", t=at(w, "closer to"), gain=0.4)]


def sx2():
    end, w = mix([("SX2_01.mp3", 0.3)], "SX2")
    total = round(end + 1.0, 2)
    cuts = [(0.0, dict(clip="clips/HX2a.mp4", x0=0.5)),
            (at(w, "in 2013") if any(x[0] == "2013" for x in w) else at(w, "it sold"), dict(clip="clips/HX2a.mp4", x0=0.68, static=True, **{"in": 1.5})),
            (at(w, "it belonged"), dict(clip="clips/HX2b.mp4", x0=0.4)),
            (at(w, "as the titanic"), dict(clip="clips/HX2b.mp4", x0=0.68, **{"in": 1.0})),  # P2 E2 has baked-in letterbox bars
            (at(w, "to keep passengers"), dict(clip=P2 + "clips/B5.mp4", x0=0.45)),
            (at(w, "none of the eight"), dict(clip=P2 + "clips/E5.mp4", x0=0.5)),
            (at(w, "when hartley's") if any(x[0] == "hartley's" for x in w) else at(w, "when"), dict(clip=P2 + "clips/D4.mp4", x0=0.45)),
            (at(w, "this violin is said", after=10), dict(clip="clips/HX2a.mp4", x0=0.5, **{"in": 2.0})),
            (at(w, "experts still"), dict(clip=P2 + "clips/C6.mp4", x0=0.5)),
            (at(w, "would you have"), dict(clip="clips/HX2b.mp4", x0=0.55, **{"in": 2.5}))]
    return "SX2", total, cuts, [dict(file="audio/sfx_violin_far.mp3", t=0.0, gain=0.35)]


def sx3():
    end, w = mix([("SX3_01.mp3", 0.3)], "SX3")
    total = round(end + 1.0, 2)
    cuts = [(0.0, dict(clip=P2 + "clips/M7.mp4")),
            (at(w, "and yet"), dict(clip=P2 + "clips/M1.mp4", **{"in": 1.0})),
            (at(w, "five miles"), dict(clip="clips/HX3a.mp4", x0=0.5)),
            (at(w, "they're the deepest"), dict(clip="clips/HX3a.mp4", x0=0.6, **{"in": 2.0})),
            (at(w, "below that"), dict(clip=P2 + "clips/M7.mp4", **{"in": 2.0})),
            (at(w, "but not for"), dict(clip="clips/HX3b.mp4", x0=0.5)),
            (at(w, "and in the mud"), dict(clip=P2 + "clips/M7.mp4", **{"in": 1.0})),  # HX3c rejected in QC (turned into shells)
            (at(w, "life in"), dict(clip="clips/HX3b.mp4", x0=0.35, **{"in": 2.5})),
            (at(w, "which one"), dict(clip="clips/HX3a.mp4", x0=0.45, **{"in": 1.0}))]
    return "SX3", total, cuts, [dict(file="audio/sfx_deep_sea.mp3", t=0.0, gain=0.5)]


def main():
    prompts = {"SX1": "a Roman beach at night during an eruption: waves lapping, distant rumble, wind, murmuring people, ash falling",
               "SX2": "night on the deck of a 1912 ocean liner: wind, creaking, footsteps on deck, distant voices, waves",
               "SX3": "deep ocean trench: low muffled rumble, faint clicks, bubbles, near silence"}
    only = sys.argv[1:]
    for fn in (sx1, sx2, sx3):
        if only and fn.__name__ not in only:
            continue
        tag, total, cuts, audio = fn()
        edl = dict(narration=dict(audio=f"audio/{tag}_mix.wav", alignment=f"audio/{tag}_mix_alignment.json", start=0.0),
                   shots=shots_from_cuts(cuts, total), audio=audio, foley_prompt=prompts[tag], music_seed={"SX1": 81, "SX2": 82, "SX3": 83}[tag])
        json.dump(edl, open(os.path.join(HERE, f"edl_{tag.lower()}.json"), "w"), indent=1)
        print(tag, f"{total:.1f}s", [(s["clip"].split("/")[-1], s["dur"], s.get("vf", "")) for s in edl["shots"]])


if __name__ == "__main__":
    main()
