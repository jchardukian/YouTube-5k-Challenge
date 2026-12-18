#!/usr/bin/env python3
"""Build the four P4 Apollo 13 Shorts' combined narration tracks, merged alignments and EDLs for short_assemble.py.

  python3 production/pilots/P3-pompeii/build_shorts_p4.py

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




X = "../X1-spinoffs/clips/"


def sa1():
    end, w = mix([("SA1_01.mp3", 0.3)], "SA1")
    total = round(end + 1.0, 2)
    cuts = [(0.0, dict(clip=X + "HA1.mp4", x0=0.45)),
            (at(w, "april 1970"), dict(clip="clips/Q1.mp4", x0=0.5)),
            (at(w, "an oxygen tank"), dict(clip="clips/O1.mp4", x0=0.4, vf="setpts=1.34*PTS")),  # blast moment only (first 1.6 s stretched)
            (at(w, "astronaut jack swigert"), dict(clip="clips/B1.mp4", x0=0.6)),
            (at(w, "okay houston"), dict(clip=X + "HA1.mp4", x0=0.6, **{"in": 1.0})),
            (at(w, "jim lovell"), dict(clip="clips/O2.mp4", x0=0.5)),
            (at(w, "had, not have") if any(x[0] == "had" for x in w) else at(w, "the present"), dict(clip=X + "HA1.mp4", x0=0.45, **{"in": 2.0})),
            (at(w, "the present tense"), dict(clip="clips/Q3.mp4", x0=0.6)),
            (at(w, "what really happened"), dict(clip="clips/B4.mp4", x0=0.45)),
            (at(w, "three men"), dict(clip="clips/A4.mp4", x0=0.5)),
            (at(w, "did you know"), dict(clip="clips/R7.mp4", x0=0.5))]
    return "SA1", total, cuts, [dict(file="audio/sfx_bang_alarm.mp3", t=at(w, "an oxygen tank"), gain=0.6)]


def sa2():
    end, w = mix([("SA2_01.mp3", 0.3)], "SA2")
    total = round(end + 1.0, 2)
    cuts = [(0.0, dict(clip="clips/A1.mp4", x0=0.55)),
            (at(w, "on apollo 13"), dict(clip="clips/A2.mp4", x0=0.5)),
            (at(w, "carbon dioxide was"), dict(clip="clips/L4.mp4", x0=0.5)),
            (at(w, "so engineers"), dict(clip="clips/A2.mp4", x0=0.35, **{"in": 2.0})),
            (at(w, "plastic bags"), dict(clip=X + "HA2.mp4", x0=0.5)),
            (at(w, "they built a"), dict(clip="clips/A3.mp4", x0=0.4)),
            (at(w, "the astronauts built"), dict(clip="clips/A4.mp4", x0=0.5)),
            (at(w, "and the carbon"), dict(clip="clips/A5.mp4", x0=0.45)),
            (at(w, "could you"), dict(clip=X + "HA2.mp4", x0=0.5, **{"in": 2.0}))]
    return "SA2", total, cuts, [dict(file="audio/sfx_cabin_hum.mp3", t=0.0, gain=0.3)]


def sa3():
    end, w = mix([("SA3_01.mp3", 0.3)], "SA3")
    total = round(end + 1.0, 2)
    cuts = [(0.0, dict(clip="clips/L1.mp4", x0=0.55, vf="setpts=1.30*PTS")),  # L1 clean for 1.8 s only
            (at(w, "two men"), dict(clip="clips/H2.mp4", x0=0.45)),
            (at(w, "on apollo 13"), dict(clip="clips/L2.mp4", x0=0.5)),
            (at(w, "after an oxygen"), dict(clip="clips/B4.mp4", x0=0.35)),
            (at(w, "so the crew"), dict(clip="clips/L2.mp4", x0=0.5, **{"in": 2.0})),
            (at(w, "they shut down"), dict(clip="clips/L3.mp4", x0=0.5)),
            (at(w, "the cabin fell"), dict(clip="clips/L4.mp4", x0=0.5)),
            (at(w, "water was rationed"), dict(clip="clips/L5.mp4", x0=0.5)),
            (at(w, "and it held"), dict(clip="clips/R2.mp4", x0=0.6)),
            (at(w, "would you"), dict(clip="clips/R5.mp4", x0=0.5))]
    return "SA3", total, cuts, [dict(file="audio/sfx_cabin_hum.mp3", t=0.0, gain=0.3)]


def sa4():
    end, w = mix([("SA4_01.mp3", 0.3)], "SA4")
    total = round(end + 1.0, 2)
    cuts = [(0.0, dict(clip="clips/B4.mp4", x0=0.4)),
            (at(w, "in space"), dict(clip="clips/O3.mp4", x0=0.55)),
            (at(w, "turning around would"), dict(clip="clips/B5.mp4", x0=0.5)),
            (at(w, "so they did"), dict(clip="clips/H1.mp4", x0=0.5)),
            (at(w, "they kept going"), dict(clip="prog/freereturn-v1-vertical.mp4", **{"in": 1.5})),
            (at(w, "four days later"), dict(clip="clips/R5.mp4", x0=0.5)),
            (at(w, "would you have"), dict(clip="clips/C1.mp4", x0=0.5))]
    return "SA4", total, cuts, []


def main():
    prompts = {k: "inside a cramped 1970 spacecraft and out in space: fans humming, switches clicking, radio static, creaking, breathing, Mission Control murmur" for k in ("SA1", "SA2", "SA3", "SA4")}
    only = sys.argv[1:]
    for fn in (sa1, sa2, sa3, sa4):
        if only and fn.__name__ not in only:
            continue
        tag, total, cuts, audio = fn()
        edl = dict(narration=dict(audio=f"audio/{tag}_mix.wav", alignment=f"audio/{tag}_mix_alignment.json", start=0.0),
                   shots=shots_from_cuts(cuts, total), audio=audio, foley_prompt=prompts[tag], music_seed={"SA1": 72, "SA2": 73, "SA3": 74, "SA4": 75}[tag])
        json.dump(edl, open(os.path.join(HERE, f"edl_{tag.lower()}.json"), "w"), indent=1)
        print(tag, f"{total:.1f}s", [(s["clip"].split("/")[-1], s["dur"], s.get("vf", "")) for s in edl["shots"]])


if __name__ == "__main__":
    main()
