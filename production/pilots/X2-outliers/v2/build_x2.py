#!/usr/bin/env python3
"""X2 v2 Shorts (realistic look, fast cuts): narration sped up 1.08x (pitch kept), ~16 cuts from 8 vertical clips,
whoosh on every cut, word captions, foley + score. Writes edl_sd1.json / edl_sh1.json for short_assemble.py.

  python3 production/pilots/X2-outliers/v2/build_x2.py [sd1|sh1]
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
AUD = os.path.join(HERE, "..", "audio")
SPEED = 1.08


def prep(name):
    """atempo copy of the narration + alignment scaled to match."""
    src, out = os.path.join(AUD, name + ".mp3"), os.path.join(HERE, "audio", name + "_fast.wav")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-filter:a", f"atempo={SPEED}", "-ac", "1", "-ar", "44100", out], check=True)
    al = json.load(open(os.path.join(AUD, name + "_alignment.json")))
    for k in ("character_start_times_seconds", "character_end_times_seconds"):
        al[k] = [t / SPEED for t in al[k]]
    json.dump(al, open(out.replace(".wav", "_alignment.json"), "w"))
    words, cur, s0 = [], "", None
    for c, s in zip(al["characters"], al["character_start_times_seconds"]):
        if c.isspace():
            if cur:
                words.append((cur.lower().strip(".,!?:;\"'"), s0))
            cur, s0 = "", None
        else:
            s0 = s if s0 is None else s0
            cur += c
    if cur:
        words.append((cur.lower().strip(".,!?:;\"'"), s0))
    end = max(al["character_end_times_seconds"])
    return os.path.relpath(out, HERE), words, end


def at(words, phrase, after=0.0, off=0.3):
    ph = [t.strip(".,!?:;\"'") for t in phrase.lower().split()]
    for i in range(len(words) - len(ph) + 1):
        if words[i][1] + off >= after and all(words[i + k][0] == ph[k] for k in range(len(ph))):
            return round(words[i][1] + off, 3)
    raise SystemExit(f"phrase not found: {phrase}")


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)


def shots(cuts, total):
    out = []
    for i, c in enumerate(cuts):
        t, clip, tin = c[:3]
        t1 = cuts[i + 1][0] if i + 1 < len(cuts) else total
        d = round(t1 - t, 3)
        sh = {"clip": f"clips/{clip}.mp4", "in": tin, "dur": d}
        avail = dur(os.path.join(HERE, sh["clip"])) - tin - 0.05
        if len(c) > 3:  # usable source seconds (clip drifts off-model after that)
            avail = min(avail, c[3])
        if d > avail:
            k = min(1.4, d / avail)
            sh["vf"] = f"setpts={k:.3f}*PTS"
            hold = d - 1.4 * avail
            if hold > 0.05:
                raise SystemExit(f"motion rule: {clip}@{tin} at {t:.1f}s is {hold:.1f}s short; add a cut")
        out.append(sh)
    return out


def sd1():
    a, w, end = prep("SD1_01")
    A = lambda p, **k: at(w, p, **k)
    cuts = [(0.0, "kl_D1", 0.0), (A("and the room"), "kl_D1", 2.3), (A("the ball underneath"), "D4", 0.0),
            (A("it has already"), "D8", 0.0), (A("los alamos"), "D2", 0.0), (A("physicist louis"), "D3", 0.0),
            (A("a risky test"), "D3", 2.4), (A("he lowers"), "D4", 2.2), (A("and the only"), "D1b", 0.0), (A("then it slips"), "kl_D1", 2.0),
            (A("slotin knocks"), "D5", 0.0, 2.3), (A("stopping the reaction"), "D6", 0.0), (A("the seven others"), "D6", 2.0),
            (A("slotin died"), "D7", 0.0), (A("nine months earlier"), "D8", 1.8), (A("after that"), "kl_D1", 0.4),
            (A("would you have"), "D3", 1.0)]
    return "SD1", a, end, cuts, "1940s laboratory: metal clinks, electrical hum, Geiger counter clicks, footsteps on wooden floor", 91


def sh1():
    a, w, end = prep("SH1_01")
    A = lambda p, **k: at(w, p, **k)
    cuts = [(0.0, "kl_H1", 0.0), (A("for his owner"), "kl_H1", 2.4), (A("one day"), "H3", 0.0), (A("tokyo"), "H2b", 0.0),
            (A("met professor"), "H2", 0.0), (A("at shibuya"), "H2", 2.3), (A("then, in may"), "H3", 2.3), (A("the next evening"), "H4", 0.0),
            (A("and the next"), "H4", 2.5), (A("for almost"), "H5", 0.0), (A("watching every"), "H5", 2.4),
            (A("at first"), "H6", 0.0), (A("then a newspaper"), "H7", 0.0), (A("and he became"), "H7", 2.5),
            (A("in 1934"), "H8f", 0.0), (A("and he was there"), "H8f", 2.5), (A("he died"), "H5", 1.2),
            (A("would you have"), "kl_H1", 1.0)]
    return "SH1", a, end, cuts, "1930s Japanese train station: steam train, footsteps, murmuring crowd, a dog's paws on stone", 92


def main():
    only = sys.argv[1:]
    for fn in (sd1, sh1):
        if only and fn.__name__ not in only:
            continue
        tag, audio, end, cuts, foley, seed = fn()
        total = round(end + 0.3 + 1.0, 2)
        edl = dict(narration=dict(audio=audio, alignment=audio.replace(".wav", "_alignment.json"), start=0.3),
                   shots=shots(cuts, total), hits=[{"t": max(0.0, t - 0.12), "kind": "whoosh", "gain": 0.6} for t, *_ in cuts[1:]],
                   foley_prompt=foley, music_seed=seed)
        json.dump(edl, open(os.path.join(HERE, f"edl_{tag.lower()}.json"), "w"), indent=1)
        print(tag, f"{total:.1f}s", len(edl["shots"]), "cuts", [(s["clip"][6:-4], s["dur"], s.get("vf", "")) for s in edl["shots"]])


if __name__ == "__main__":
    main()
