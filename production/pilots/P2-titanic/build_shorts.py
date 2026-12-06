#!/usr/bin/env python3
"""Build the three P2 Shorts' combined narration tracks, merged alignments and EDLs for short_assemble.py.

  python3 production/pilots/P2-titanic/build_shorts.py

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
    ph = phrase.lower().split()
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
        out.append(sh)
    return out


def sa():
    look = dur(os.path.join(AUD, "sA_lookout.mp3"))
    t1 = 1.0 + look + 0.4
    a1 = dur(os.path.join(AUD, "SA_01.mp3"))
    t_off = t1 + a1 + 0.3
    off = dur(os.path.join(AUD, "sA_officer.mp3"))
    t2 = t_off + off + 0.5
    end, w = mix([("sA_lookout.mp3", 1.0), ("SA_01.mp3", t1), ("sA_officer.mp3", t_off), ("SA_02.mp3", t2)], "SA")
    total = round(end + 1.2, 2)
    cuts = [
        (0.0, dict(clip="clips/HA.mp4")),
        (at(w, "this ship saw"), dict(clip="clips/C1.mp4", x0=0.62, static=True)),
        (at(w, "it was a flat-calm"), dict(clip="clips/I1.mp4", x0=0.5)),
        (at(w, "so the lookouts"), dict(clip="clips/I2.mp4", x0=0.5, static=True)),
        (at(w, "she was moving"), dict(clip="clips/I4.mp4", x0=0.55)),
        (t_off - 0.1, dict(clip="clips/I5.mp4", x0=0.6)),
        (at(w, "but a ship"), dict(clip="prog/turning-v1-vertical.mp4", **{"in": 4.0})),
        (at(w, "seconds later"), dict(clip="clips/C3.mp4", x0=0.6)),
        (at(w, "the british inquiry"), dict(clip="clips/I4.mp4", x0=0.5, **{"in": 2.0})),
        (at(w, "but it was a combination"), dict(clip="clips/C6.mp4", x0=0.5, static=True)),
        (at(w, "and a ship that"), dict(clip="prog/turning-v1-vertical-nocap.mp4", **{"in": 9.0})),
        (at(w, "two hours"), dict(clip="clips/E3.mp4", x0=0.45, **{"in": 1.5})),
        (at(w, "the titanic was gone") - 0.2, dict(clip="clips/E5.mp4", x0=0.5, static=True)),
    ]
    audio = [dict(file="audio/sfx_bell.mp3", t=0.0, gain=0.9),
             dict(file="audio/sfx_telegraph.mp3", t=t_off + off, gain=0.6),
             dict(file="audio/sfx_cries.mp3", t=at(w, "the titanic was gone") - 0.5, gain=0.4)]
    return "SA", total, cuts, audio


def sb():
    t1 = 1.8
    end, w = mix([("SB_01.mp3", t1)], "SB")
    total = round(end + 1.0, 2)
    cuts = [
        (0.0, dict(clip="clips/HB.mp4")),
        (at(w, "the iceberg opened six") - 0.1, dict(clip="prog/flooding-v3-vertical.mp4", **{"in": 2.6})),
        (at(w, "an ice-cube tray that"), dict(clip="clips/F1.mp4", x0=0.6)),
        (at(w, "nothing could stop it"), dict(clip="clips/E1.mp4", x0=0.5)),
        (at(w, "two hours"), dict(clip="clips/E5.mp4", x0=0.5, static=True)),
    ]
    audio = [dict(file="audio/sfx_groan_rush.mp3", t=0.0, gain=0.8)]
    return "SB", total, cuts, audio


def sm():
    t1 = 0.25
    end, w = mix([("SM_01.mp3", t1)], "SM")
    total = round(end + 1.2, 2)
    cuts = [
        (0.0, dict(clip="clips/M1.mp4")),
        (at(w, "the water presses"), dict(clip="prog/mariana-pressure-v1-vertical-nocap.mp4", **{"in": 0.0})),
        (at(w, "inside a sealed"), dict(clip="clips/M2.mp4")),
        (at(w, "two men did"), dict(clip="clips/M3.mp4")),
        (at(w, "in 1960") if any(x[0] == "1960" for x in w) else at(w, "in nineteen"), dict(clip="clips/M4.mp4", **{"in": 2.5})),
        (at(w, "and spent"), dict(clip="clips/M5.mp4")),
        (at(w, "it's freezing"), dict(clip="clips/M7.mp4")),
        (at(w, "tiny shrimp-like"), dict(clip="clips/M6.mp4")),
    ]
    audio = [dict(file="audio/sfx_deep_ambience.mp3", t=0.0, gain=0.5)]
    return "SM", total, cuts, audio


def sl():
    end, w = mix([("SL_01.mp3", 0.15)], "SL")
    total = round(end + 1.0, 2)
    cuts = [
        (0.0, dict(clip="clips/B4.mp4", x0=0.42)),
        (at(w, "it left with"), dict(clip="clips/B6.mp4", x0=0.25, static=True)),
        (at(w, "it's a quarter"), dict(clip="clips/C6.mp4", x0=0.5, static=True)),
        (at(w, "the lights are on"), dict(clip="clips/B2.mp4", x0=0.5)),
        (at(w, "so most passengers"), dict(clip="clips/B5.mp4", x0=0.45)),
        (at(w, "some officers"), dict(clip="clips/B3.mp4", x0=0.4)),
        (at(w, "so the early"), dict(clip="clips/B4.mp4", x0=0.6, **{"in": 2.0})),
        (at(w, "lifeboat one"), dict(clip="clips/B6.mp4", x0=0.3, static=True, **{"in": 2.5})),
        (at(w, "by the end"), dict(clip="clips/D1.mp4", x0=0.5)),
        (at(w, "would you have"), dict(clip="clips/E4.mp4", x0=0.45)),
    ]
    audio = [dict(file="audio/sfx_boatdeck_steam.mp3", t=0.0, gain=0.3)]
    return "SL", total, cuts, audio


def sr():
    end, w = mix([("SR_01.mp3", 0.15)], "SR")
    total = round(end + 1.0, 2)
    cuts = [
        (0.0, dict(clip="clips/B1.mp4", x0=0.6)),
        (at(w, "she was fifty-eight") if any(x[0] == "fifty-eight" for x in w) else at(w, "she was"), dict(clip="clips/C6.mp4", x0=0.5, static=True, **{"in": 1.0})),
        (at(w, "her captain"), dict(clip="clips/D7.mp4", x0=0.6, static=True)),
        (at(w, "to squeeze"), dict(clip="clips/R1.mp4", x0=0.42)),
        (at(w, "and posted"), dict(clip="clips/R2.mp4", x0=0.5)),
        (at(w, "then he drove"), dict(clip="clips/R2.mp4", x0=0.3, static=True, **{"in": 2.5})),
        (at(w, "she arrived"), dict(clip="clips/D1.mp4", x0=0.5)),
        (at(w, "the titanic had"), dict(clip="clips/D4.mp4", x0=0.45)),
        (at(w, "by half past"), dict(clip="clips/D3.mp4", x0=0.45)),
        (at(w, "would you have"), dict(clip="clips/D5.mp4", x0=0.5)),
    ]
    audio = [dict(file="audio/sfx_telegraph.mp3", t=0.0, gain=0.5)]
    return "SR", total, cuts, audio


def main():
    prompts = {"SA": "night at sea aboard a 1912 ocean liner: cold wind, creaking, a ship's bow cutting water, ice grinding on steel",
               "SB": "inside a ship's boiler room flooding: rushing seawater, groaning steel, hissing furnaces, splashing",
               "SM": "deep ocean: muffled underwater rumble, bubbles, creaking steel sphere, near silence",
               "SL": "night on the deck of a 1912 ocean liner: roaring steam vents, cold wind, creaking davit ropes, murmuring crowd, a wooden lifeboat lowered",
               "SR": "a 1912 steamship at sea at night and dawn: engine thrum, wireless telegraph clicks, wind, calm water lapping, oars"}
    only = sys.argv[1:]
    for fn in (sa, sb, sm, sl, sr):
        if only and fn.__name__ not in only:
            continue
        tag, total, cuts, audio = fn()
        edl = dict(narration=dict(audio=f"audio/{tag}_mix.wav", alignment=f"audio/{tag}_mix_alignment.json", start=0.0),
                   shots=shots_from_cuts(cuts, total), audio=audio, foley_prompt=prompts[tag], music_seed={"SA": 52, "SB": 53, "SM": 54, "SL": 55, "SR": 56}[tag])
        json.dump(edl, open(os.path.join(HERE, f"edl_{tag.lower()}.json"), "w"), indent=1)
        print(tag, f"{total:.1f}s", [(s["clip"].split("/")[-1], s["dur"]) for s in edl["shots"]])


if __name__ == "__main__":
    main()
