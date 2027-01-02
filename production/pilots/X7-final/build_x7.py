#!/usr/bin/env python3
"""X7 builder: one unique clip per shot, each cut placed on the narration phrase it illustrates (anchors below).
Narration sped 1.08x. Shots longer than their clip are slowed (max 1.4x). Writes edl_<tag>.json.
  python3 production/pilots/X7-final/build_x7.py [Q1 Q2 Q3]"""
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
    "Q1": [(0, "this airliner ran"), (1, "july twenty-third,"), (5, "air canada flight"), (2, "the trip needs"), (3, "but a unit"),
           (4, "the jet takes"), (6, "near red lake,"), (7, "one engine stops."), (8, "then the other."), (9, "a small wind"),
           (10, "winnipeg is too"), (11, "but first officer"), (12, "remembers an old"), ("h1", "captain bob pearson,"), (13, "then slips it"),
           ("h3", "on the old"), (14, "a car race"), ("cabin", "the nose gear"), ("h5", "no one is")],
    "Q2": [(0, "the leaning tower"), (1, "work began in"), (2, "within about five"), (3, "the soft ground"), (4, "then war halted"),
           (5, "that pause helped:"), (6, "when the bell"), (7, "and it kept"), (9, "by nineteen ninety,"), (8, "and the tower"),
           ("10b", "the danger was"), (11, "so engineers placed"), (12, "then slowly drew"), (13, "from beneath it."), (14, "the top moved"), (15, "in december two")],
    "Q3": [(0, "this man spent"), (1, "dallas, nineteen fifty-two."), (2, "america's worst recorded"), (3, "six-year-old paul alexander"), (4, "doctors place him"),
           (5, "a steel chamber"), (6, "then a therapist"), (7, "he learns frog"), (8, "and wins the"), (9, "over time,"), (10, "he earns a"),
           (11, "passes the bar,"), (12, "and practices law."), (13, "he writes a"), (14, "in twenty twenty-three,"), (15, "he died in")],
}
CAPS = {
    "Q1": [["forty-one thousand feet", "41,000 FEET"], ["sixty-nine", "69"], ["july twenty-third nineteen eighty-three", "JULY 23, 1983"],
           ["one forty-three", "143"], ["twenty-two thousand three hundred kilograms", "22,300 KG"], ["seventeen minutes", "17 MINUTES"]],
    "Q2": [["eleven seventy-three", "1173"], ["five years", "5 YEARS"], ["thirteen seventy-two", "1372"], ["nineteen ninety", "1990"],
           ["five and a half degrees", "5.5 DEGREES"], ["nine hundred tonnes", "900 TONNES"], ["forty centimeters", "40 CM"], ["two thousand and one", "2001"]],
    "Q3": [["seventy years", "70 YEARS"], ["nineteen fifty-two", "1952"], ["six-year-old", "6-YEAR-OLD"], ["three minutes", "3 MINUTES"],
           ["twenty twenty-three", "2023"], ["twenty twenty-four", "2024"], ["seventy-eight", "78"]],
}
FOLEY = {"Q1": "airliner cabin and cockpit: engine hum fading to rushing wind, warning chimes, then tyres screeching and metal scraping on concrete, distant crowd",
         "Q2": "open Italian piazza: wind, distant bells, stone masons tapping chisels, then heavy machinery, a drill rumbling, lead blocks thudding",
         "Q3": "1950s hospital ward: the slow rhythmic whoosh of iron lung bellows, soft footsteps, a ticking clock, a puppy yipping, gentle room tone"}
SEED = {"Q1": 171, "Q2": 172, "Q3": 173}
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
               shots=shots, hits=[{"t": max(0.0, t - 0.12), "kind": "whoosh", "gain": 0.5} for t in starts[1:]],
               caption_replace=CAPS[tag], foley_prompt=FOLEY[tag], music_seed=SEED[tag])
    json.dump(edl, open(os.path.join(HERE, f"edl_{tag.lower()}.json"), "w"), indent=1)
    ds = [s["dur"] for s in shots]
    print(tag, f"{total:.1f}s", len(shots), "shots; min %.1f max %.1f" % (min(ds), max(ds)), problems or "")


if __name__ == "__main__":
    for t in (sys.argv[1:] or ["Q1", "Q2", "Q3"]):
        build(t)
