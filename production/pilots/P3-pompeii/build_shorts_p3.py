#!/usr/bin/env python3
"""Build the three P3 Pompeii Shorts' combined narration tracks, merged alignments and EDLs for short_assemble.py.

  python3 production/pilots/P3-pompeii/build_shorts_p3.py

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
            hold = d - 1.4 * avail
            if hold > 0.05 and (t < 10.0 or hold > 5.0):
                raise SystemExit(f"motion rule: {sh['clip']} at {t:.1f}s would hold a still frame {hold:.1f}s; add a cut")
        out.append(sh)
    return out



def sp1():
    end, w = mix([("SP1_01.mp3", 0.3)], "SP1")
    total = round(end + 1.0, 2)
    cuts = [
        (0.0, dict(clip="clips/O1.mp4", x0=0.5)),
        (at(w, "within the hour"), dict(clip="clips/K3.mp4", x0=0.5)),
        (at(w, "not lava"), dict(clip="prog/pumice-v1-vertical.mp4", **{"in": 1.0})),
        (at(w, "by midnight"), dict(clip="clips/N2.mp4", x0=0.5, vf="setpts=1.30*PTS")),  # stretch only the clean first ~2 s of N2 over the slot
        (at(w, "and people tie"), dict(clip="clips/N3.mp4", x0=0.45)),
        (at(w, "then just after"), dict(clip="clips/M1.mp4", x0=0.5)),
        (at(w, "faster than anyone"), dict(clip="clips/M3.mp4", x0=0.5)),
        (at(w, "most of the people"), dict(clip="clips/N7.mp4", x0=0.42)),
        (at(w, "when would you"), dict(clip="clips/A7.mp4", x0=0.45)),
    ]
    audio = [dict(file="audio/sfx_eruption_boom.mp3", t=0.0, gain=0.8), dict(file="audio/sfx_pumice_rain.mp3", t=at(w, "within the hour"), gain=0.35),
             dict(file="audio/sfx_surge_roar.mp3", t=at(w, "then just after"), gain=0.5)]
    return "SP1", total, cuts, audio


def sp2():
    end, w = mix([("SP2_01.mp3", 0.3)], "SP2")
    total = round(end + 1.0, 2)
    cuts = [
        (0.0, dict(clip="clips/H2a.mp4", x0=0.5)),
        (at(w, "the adult was"), dict(clip="clips/H2a.mp4", x0=0.5, static=True, **{"in": 2.0})),
        (at(w, "these aren't statues"), dict(clip="clips/A4.mp4", x0=0.4)),
        (at(w, "when the ash"), dict(clip="clips/M3.mp4", x0=0.5)),
        (at(w, "over time"), dict(clip="clips/A2.mp4", x0=0.45)),
        (at(w, "in 1863") if any(x[0] == "1863" for x in w) else at(w, "in eighteen"), dict(clip="clips/A3.mp4", x0=0.35)),
        (at(w, "poured plaster"), dict(clip="clips/H2b.mp4", x0=0.42)),
        (at(w, "many casts"), dict(clip="clips/A4.mp4", x0=0.6, **{"in": 2.0})),
        (at(w, "that's how"), dict(clip="clips/H2a.mp4", x0=0.5, **{"in": 0.5})),
        (at(w, "who do you"), dict(clip="clips/A6.mp4", x0=0.5)),
    ]
    return "SP2", total, cuts, []


def sp3():
    end, w = mix([("SP3_01.mp3", 0.3)], "SP3")
    total = round(end + 1.0, 2)
    cuts = [
        (0.0, dict(clip="clips/O3.mp4", x0=0.45)),
        (at(w, "this man sailed"), dict(clip="clips/N4.mp4", x0=0.55)),
        (at(w, "pliny the elder"), dict(clip="clips/N8.mp4", x0=0.45)),
        (at(w, "and he was one"), dict(clip="clips/O3.mp4", x0=0.55, **{"in": 2.0})),
        (at(w, "when he saw"), dict(clip="clips/O1.mp4", x0=0.5, **{"in": 1.0})),
        (at(w, "then a message"), dict(clip="clips/K4.mp4", x0=0.4)),
        (at(w, "and he launched"), dict(clip="clips/N4.mp4", x0=0.4, **{"in": 1.5})),
        (at(w, "ash and stones"), dict(clip="clips/H3a.mp4", x0=0.5)),
        (at(w, "he refused"), dict(clip="clips/H3a.mp4", x0=0.62, static=True, **{"in": 2.0})),
        (at(w, "he reached"), dict(clip="clips/N7.mp4", x0=0.55)),
        (at(w, "his nephew"), dict(clip="clips/N5.mp4", x0=0.55)),
        (at(w, "would you have"), dict(clip="clips/N8.mp4", x0=0.6, **{"in": 0.5})),
    ]
    audio = [dict(file="audio/sfx_eruption_boom.mp3", t=0.0, gain=0.6)]
    return "SP3", total, cuts, audio


def main():
    prompts = {"SP1": "an ancient Roman town during a volcanic eruption: deep rumble, stones pattering on roofs and paving, wind, distant crowd",
               "SP2": "quiet museum hall and an old excavation site: soft room tone, faint footsteps, trowel scraping ash, liquid pouring",
               "SP3": "Roman warships at sea during an eruption: oars splashing, creaking wood, wind, stones splashing into water, distant rumble"}
    only = sys.argv[1:]
    for fn in (sp1, sp2, sp3):
        if only and fn.__name__ not in only:
            continue
        tag, total, cuts, audio = fn()
        edl = dict(narration=dict(audio=f"audio/{tag}_mix.wav", alignment=f"audio/{tag}_mix_alignment.json", start=0.0),
                   shots=shots_from_cuts(cuts, total), audio=audio, foley_prompt=prompts[tag], music_seed={"SP1": 62, "SP2": 63, "SP3": 64}[tag])
        json.dump(edl, open(os.path.join(HERE, f"edl_{tag.lower()}.json"), "w"), indent=1)
        print(tag, f"{total:.1f}s", [(s["clip"].split("/")[-1], s["dur"], s.get("vf", "")) for s in edl["shots"]])


if __name__ == "__main__":
    main()
