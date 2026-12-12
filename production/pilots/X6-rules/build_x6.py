#!/usr/bin/env python3
"""X6 builder: one unique clip per shot, each cut placed on the narration phrase it illustrates (anchors below).
Narration sped 1.08x. Shots longer than their clip are slowed (max 1.4x). Writes edl_<tag>.json.
  python3 production/pilots/X6-rules/build_x6.py [N1 N2 N3 N4]"""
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
    "N1": [(0, "this is the most"), (1, "the tsar bomba"), (2, "a soviet bomber"), (3, "eight meters long"), (4, "it's so big"),
           (5, "the crew are"), (6, "the bomb was designed"), (7, "scientists swapped"), (8, "over the arctic"), (9, "it drops under"),
           (10, "about the size"), (11, "the bomber is"), (13, "when it goes"), (16, "then the shock"),
           (14, "the flash is"), (15, "the fireball is"), (17, "the shock wave hits"), (18, "and drops it"), (12, "but the crew"), (19, "the mushroom cloud"),
           (20, "windows shatter"), (21, "and the pressure"), (22, "fifty megatons"), (23, "and it was only")],
    "N2": [(0, "this lake killed"), ("h2", "not with water"), (1, "cameroon, august"), (2, "lake nyos looks"), (3, "but deep down"), (4, "like a shaken"),
           (5, "then something disturbs"), (6, "the lake erupts"), (7, "a column of"), (8, "a wave at"), (9, "up to three"),
           (10, "but the real"), (14, "so the cloud"), (11, "it rolls downhill"), (12, "villages more than"),
           (13, "people lose consciousness"), (15, "three and a"), (16, "one survivor said"), (17, "the next morning"),
           (19, "today, pipes pull"), (20, "so it can't"), (21, "follow son of")],
    "N3": [(0, "these women were"), (1, "new jersey, 1917"), (2, "young women paint"), (3, "using paint made"), (4, "the brushes keep"),
           (5, "lip, dip, paint"), (6, "they earn about"), (7, "and they're told"), (8, "meanwhile, the company's"), (9, "tongs and masks"),
           (10, "then the women"), (11, "teeth loosen"), (12, "jaws begin to"), (14, "by 1927"), (13, "more than fifty"),
           (15, "the company blames"), (16, "and a safety"), (17, "one painter, grace"), (18, "spends two years"), (19, "in 1928"),
           (20, "they become known"), (21, "and they win"), (22, "because of them"), (23, "follow son of")],
    "N4": [(0, "this is one"), (1, "and it happened"), (2, "rome marches out"), (3, "hannibal has about"), (4, "rome's plan is"),
           (5, "stack the legions"), (6, "hannibal sees it"), (7, "he bends his"), (8, "and puts his"), (9, "first, his cavalry"),
           (10, "the roman horsemen"), (11, "then the legions"), (12, "hannibal's centre gives"), (13, "the romans pour"), (14, "they think they're"),
           (15, "then the africans"), (16, "and hannibal's cavalry"), (17, "eighty-six thousand men"), (18, "packed tighter and"),
           (19, "by the end"), (20, "one of rome's"), ("h3", "it's still studied"), (21, "but rome refuses"), (22, "hannibal never marches"),
           (23, "and fourteen years"), (24, "he won the")],
}
CAPS = {
    "N1": [["october 30th 1961", "OCT 30, 1961"], ["eight meters", "8 METERS"], ["twenty-seven tonnes", "27 TONNES"], ["fifty-fifty", "50/50"],
           ["one hundred megatons", "100 MEGATONS"], ["six tennis courts", "6 TENNIS COURTS"], ["thirty-nine kilometers", "39 KM"],
           ["a thousand kilometers", "1,000 KM"], ["eight kilometers", "8 KM"], ["eight hundred meters", "800 METERS"],
           ["sixty-seven kilometers", "67 KM"], ["seven times", "7 TIMES"], ["seven hundred and eighty kilometers", "780 KM"],
           ["three times", "3 TIMES"], ["fifty megatons", "50 MEGATONS"], ["fifteen hundred times", "1,500 TIMES"]],
    "N2": [["one thousand seven hundred and forty-six", "1,746"], ["august 21st 1986", "AUG 21, 1986"], ["a hundred meters", "100 METERS"],
           ["twenty-five meters", "25 METERS"], ["three hundred thousand tons", "300,000 TONS"], ["fifty percent", "50%"],
           ["fifty kilometers an hour", "50 KM/H"], ["fifty meters", "50 METERS"], ["twenty kilometers", "20 KM"],
           ["three and a half thousand", "3,500"]],
    "N3": [["a penny and a half", "1.5 CENTS"], ["fifty", "50"], ["two years", "2 YEARS"], ["four others", "4 OTHERS"],
           ["ten thousand dollars", "$10,000"], ["six hundred", "$600"]],
    "N4": [["eighty-six thousand", "86,000"], ["fifty thousand", "50,000"], ["forty-eight and seventy thousand", "48,000-70,000"],
           ["six and eight thousand", "6,000-8,000"], ["fourteen years", "14 YEARS"], ["two consuls", "2 CONSULS"]],
}
FOLEY = {"N1": "cold Arctic wind, heavy turboprop bomber engines droning, then a deep distant explosion rumble and roaring shock wave",
         "N2": "quiet African highland night, insects and crickets, water lapping, then a deep gurgling eruption and rushing water, eerie silence",
         "N3": "1920s factory workroom: quiet brushes, chairs, ticking clocks, muffled voices, rain on windows, courtroom murmur",
         "N4": "ancient battle: thousands of marching feet, armour clinking, horses galloping, war cries in the distance, wind and dust"}
SEED = {"N1": 161, "N2": 162, "N3": 163, "N4": 164}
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
    for t in (sys.argv[1:] or ["N1", "N2", "N3", "N4"]):
        build(t)
