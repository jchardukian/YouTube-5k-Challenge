#!/usr/bin/env python3
"""X8 builder: one unique clip per shot, each cut placed on the narration phrase it illustrates (anchors below).
Narration sped 1.08x. Shots longer than their clip are slowed (max 1.4x). Writes edl_<tag>.json.
  python3 production/pilots/X8-picks/build_x7.py [Q1 Q2 Q3]"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
AUD = os.path.join(HERE, "audio")
SPEED = 1.08
OFF = 0.0    # narration and captions start on frame 0 (hook line over the hook shot)
TAIL = 0.9   # picture keeps moving after the last word (no frozen ending)

# (shot, first words of the phrase it starts on), in screen order
ANCHORS = {
    "Q4": [(0, "this fridge needs"), (1, "and it can"), (2, "it's just two"), (3, "put a small"), (4, "fill the gap"), (5, "and pour in"),
           (6, "the water soaks"), (7, "it's the same"), (8, "in the nineteen"), (9, "saw farmers losing"), (10, "he had thousands"),
           (11, "for villages in"), (12, "tomatoes that spoiled"), (13, "families could sell"), (14, "and more girls"), (15, "follow son of")],
    "Q5": [(0, "this tree bleeds"), (1, "socotra, in the"), (2, "it split from"), (3, "and life there"), (4, "more than a"), (5, "the strangest is"),
           (6, "its branches spread"), (7, "catching mist from"), (8, "and shading the"), (9, "cut the bark,"), (10, "and a deep"),
           (11, "for centuries it"), (12, "dye, varnish"), (13, "and medicine."), (14, "in many places"), (15, "follow son of")],
    "Q6": [(0, "this glacier in"), (1, "taylor glacier, in"), (2, "in nineteen eleven,"), (3, "and for decades"), (4, "they were wrong."),
           (5, "far beneath the"), (6, "underground, with no"), (7, "but when it"), (8, "the iron reacts"), (9, "like a rusting"),
           (12, "and inside that"), (11, "microbes are alive,"), (10, "that's why scientists"), (14, "if life can"), (15, "follow son of")],
}
CAPS = {
    "Q4": [["nineteen nineties", "1990s"]],
    "Q5": [],
    "Q6": [["nineteen eleven", "1911"], ["a million years", "1,000,000 YEARS"]],
}
FOLEY = {"Q4": "hot dry West African village: wind, distant market chatter, water pouring and splashing on sand, clay pots clinking, roosters",
         "Q5": "remote windswept island plateau: strong wind, rustling stiff leaves, distant sea surf, birdsong, knife scraping bark",
         "Q6": "Antarctic glacier: howling cold wind, cracking ice, trickling meltwater, boots crunching snow, a quiet lab hum"}
SEED = {"Q4": 181, "Q5": 182, "Q6": 183}
NORM = lambda w: w.lower().strip(".,?!:;\"'")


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


def find(words, phrase, after):
    toks = [NORM(t) for t in phrase.split()]
    for i in range(after, len(words)):
        if [NORM(w) for w, _ in words[i:i + len(toks)]] == toks:
            return i
    raise SystemExit(f"anchor not found after word {after}: {phrase!r}")


def build(tag):
    audio, words, end = prep(tag + "_01")
    total = round(end + OFF + TAIL, 2)
    starts, wi = [], 0
    for j, (k, ph) in enumerate(ANCHORS[tag]):
        wi = find(words, ph, wi)
        starts.append(0.0 if j == 0 else round(words[wi][1] + OFF - 0.08, 3))
    shots, problems = [], []
    for j, (k, _) in enumerate(ANCHORS[tag]):
        d = round((starts[j + 1] if j + 1 < len(starts) else total) - starts[j], 3)
        clip = f"clips/{tag}_{k}.mp4"
        L = (dur(os.path.join(HERE, clip)) if os.path.exists(os.path.join(HERE, clip)) else 5.04) - 0.05
        sh = {"clip": clip, "in": 0.0, "dur": d}
        if d > L:
            r = d / L
            if r > 1.55:
                problems.append(f"shot {k} {d:.1f}s > 1.4x clip")
            sh["vf"] = f"setpts={min(r, 1.6):.3f}*PTS"
        shots.append(sh)
    edl = dict(narration=dict(audio=audio, alignment=audio.replace(".wav", "_alignment.json"), start=OFF),
               shots=shots, hits=[{"t": max(0.0, starts[1] - 0.12), "kind": "whoosh", "gain": 0.4}],
               caption_replace=CAPS[tag], foley_prompt=FOLEY[tag], music_seed=SEED[tag])
    json.dump(edl, open(os.path.join(HERE, f"edl_{tag.lower()}.json"), "w"), indent=1)
    ds = [s["dur"] for s in shots]
    print(tag, f"{total:.1f}s", len(shots), "shots; min %.1f max %.1f" % (min(ds), max(ds)), problems or "")


if __name__ == "__main__":
    for t in (sys.argv[1:] or ["Q4", "Q5", "Q6"]):
        build(t)
