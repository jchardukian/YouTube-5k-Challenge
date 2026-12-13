#!/usr/bin/env python3
"""Pisa 3D explainer spec from narration alignment. usage: build_spec.py ALIGN.json spec.json words.json"""
import json, re, sys
al_path, out_spec, out_words = sys.argv[1:4]
al = json.load(open(al_path))
words, cur = [], None
for c, s, e in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
    if c.isspace():
        if cur: words.append(cur); cur = None
        continue
    if cur is None: cur = {"w": c, "s": s, "e": e}
    else: cur["w"] += c; cur["e"] = e
if cur: words.append(cur)
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
def at(phrase):
    p = [norm(x) for x in phrase.split()]
    for i in range(len(words) - len(p) + 1):
        if all(norm(words[i + k]["w"]) == p[k] for k in range(len(p))): return words[i]["s"]
    raise SystemExit("not found: " + phrase)
T = {k: at(v) for k, v in {
    "work": "Work began", "within": "Within about", "ground": "the soft ground", "war": "Then war", "pause": "That pause",
    "clay": "the clay beneath", "bell": "When the bell", "kept": "and it kept", "1990": "By nineteen ninety", "closed": "the tower was closed",
    "danger": "The danger was", "past": "past a critical", "lead": "So engineers placed", "drew": "then slowly drew", "top": "The top moved",
    "reopen": "In December"}.items()}
DUR = round(words[-1]["e"] + 2.4, 2)
cam = []
def C(t, pos, look, fov=30, section=False, cut=False):
    k = {"t": round(t, 3), "pos": pos, "look": look, "fov": fov}
    if section: k["section"] = True
    if cut: k["cut"] = True
    cam.append(k)
# HOOK: low, close, dramatic — tower creeping over toward camera, plumb line nearing the edge
C(0.0, [60, 2, 40], [0, 26, -2], 34); C(2.6, [86, 4, -20], [0, 27, -4], 32); C(T["work"] - 0.05, [70, 2, -30], [0, 29, -4], 32)
# construction (aerial orbit while storeys rise)
C(T["work"], [55, 40, 70], [0, 10, 0], 30, cut=True); C(T["within"] + 0.5, [75, 30, 30], [0, 8, 0], 30)
# soft ground gives way: cross-section
C(T["ground"] - 0.1, [95, -2, 0], [0, -8, 0], 40, True, cut=True); C(T["war"] - 0.05, [88, 0, -6], [0, -6, 0], 40, True)
C(T["war"], [60, 18, 90], [0, 8, 0], 30, cut=True); C(T["pause"] - 0.05, [80, 22, 60], [0, 8, 0], 30)
C(T["pause"], [92, -14, 4], [0, -16, 0], 42, True, cut=True); C(T["bell"] - 0.05, [86, -12, -4], [0, -14, 0], 42, True)
# bell chamber, keeps leaning: swing around
C(T["bell"], [45, 22, -75], [0, 28, 0], 32, cut=True); C(T["1990"] - 0.05, [80, 30, -40], [0, 28, 0], 32)
C(T["1990"], [30, 6, -58], [0, 30, -3], 32, cut=True); C(T["danger"] - 0.05, [42, 10, -66], [0, 28, -3], 32)
# danger: side view with CoG + plumb line
C(T["danger"], [110, 25, -8], [0, 24, -4], 32, cut=True); C(T["lead"] - 0.05, [100, 22, -4], [0, 22, -4], 32)
# lead counterweights (physics)
C(T["lead"], [4, 26, 62], [0, 2, 10], 34, cut=True); C(T["drew"] - 0.05, [16, 20, 56], [0, 2, 10], 34)
# extraction: cross-section looking at the north side
C(T["drew"], [84, 0, 30], [0, -4, 8], 40, True, cut=True); C(T["top"] - 0.05, [78, 2, 26], [0, -3, 6], 40, True)
# result + reopening: hero orbit
C(T["top"], [95, 26, -10], [0, 26, -3], 32, cut=True); C(T["reopen"] - 0.05, [88, 24, -16], [0, 26, -3], 32)
C(T["reopen"], [40, 8, -70], [0, 26, 0], 32, cut=True); C(DUR, [70, 14, -40], [0, 28, 0], 32)
spec = {
    "size": [1080, 1920], "fps": 30, "duration": DUR,
    "beats": {"cog": [T["danger"] + 0.2, T["lead"]], "cog0": [-1, T["work"]], "squeeze": [T["pause"], T["bell"]], "lead": [T["lead"], T["drew"], T["drew"] + 0.01],
              "drill": [T["drew"], T["top"]], "angle": [-1, T["work"]], "strata": [T["ground"], T["bell"]]},
    # degrees; hook shows the 1990-era lean creeping; story then rewinds to construction
    "tilt": [[0, 1.6], [2.6, 5.5], [T["work"] - 0.1, 5.5], [T["work"], 0], [T["ground"], 0], [T["war"], 0.25], [T["bell"], 0.4], [T["kept"] + 0.4, 1.6],
             [T["1990"] + 0.6, 5.5], [T["lead"], 5.5], [T["drew"] + 0.6, 5.5], [T["top"] + 1.0, 5.0], [DUR, 5.0]],
    "build": [[0, 8], [T["work"] - 0.01, 8], [T["work"], 0], [T["within"] + 1.2, 3, "lin"], [T["bell"], 3], [T["bell"] + 2.2, 8, "lin"], [DUR, 8]],
    "year": {"t0": T["work"], "t1": T["1990"] + 0.2, "y": 250, "hook": [-1, 2.9],
             "keys": [[0, 1372], [2.6, 1990], [T["work"] - 0.01, 1990], [T["work"], 1173], [T["within"] + 1.2, 1178, "lin"], [T["war"], 1178], [T["bell"] - 0.3, 1272, "lin"], [T["bell"] + 2.0, 1372, "lin"], [T["1990"], 1990, "lin"]]},
    "angleXY": [820, 250],
    "wobble": {"t0": T["past"], "t1": T["lead"], "a": 0.35},
    "camera": cam,
    "cards": [
        {"t0": T["war"] + 0.1, "t1": T["pause"], "x": 540, "y": 640, "html": "<div class='card'><b>~100 years</b><span>construction halted</span></div>"},
        {"t0": T["clay"], "t1": T["bell"], "x": 540, "y": 430, "html": "<div class='card'><b>Clay consolidates</b><span>water squeezed out, soil stiffens</span></div>"},
        {"t0": T["1990"], "t1": T["danger"], "x": 540, "y": 430, "html": "<div class='card red'><b>5.5°</b><span>lean in 1990</span></div>"},
        {"t0": T["closed"], "t1": T["danger"], "x": 540, "y": 640, "html": "<div class='card red'><b>CLOSED</b><span>7 January 1990</span></div>"},
        {"t0": T["danger"] + 0.1, "t1": T["lead"], "x": 540, "y": 430, "html": "<div class='card'><b>Soft, not weak</b><span>past a critical tilt it keeps rotating</span></div>"},
        {"t0": T["lead"] + 0.2, "t1": T["drew"], "x": 540, "y": 430, "html": "<div class='card'><b>~900 t</b><span>of lead, north side</span></div>"},
        {"t0": T["drew"] + 0.2, "t1": T["top"], "x": 540, "y": 430, "html": "<div class='card'><b>Soil extraction</b><span>drilled out beneath the north side</span></div>"},
        {"t0": T["top"] + 0.2, "t1": T["reopen"], "x": 540, "y": 430, "html": "<div class='card'><b>~40 cm</b><span>top moved back (~0.5°)</span></div>"},
        {"t0": T["reopen"] + 0.1, "t1": DUR, "x": 540, "y": 430, "html": "<div class='card'><b>Reopened</b><span>December 2001</span></div>"},
    ],
    "flash": [T["closed"]],
}
json.dump(spec, open(out_spec, "w"), indent=1)
REPL = [("storeys", "stories"), ("storeys,", "stories,"), ("storeys.", "stories."), ("eleven seventy-three.", "1173."), ("thirteen seventy-two,", "1372,"), ("nineteen ninety,", "1990,"), ("five and a half degrees,", "5.5 degrees,"),
        ("nine hundred", "900"), ("forty", "40"), ("two thousand and one,", "2001,"), ("two thousand and one.", "2001.")]
out, i = [], 0
while i < len(words):
    hit = False
    for a, b in REPL:
        n = len(a.split())
        if " ".join(w["w"] for w in words[i:i + n]).lower() == a.lower():
            seg = words[i:i + n]; parts = b.split()
            for k, p in enumerate(parts):
                out.append({"w": p, "s": round(seg[0]["s"] + (seg[-1]["e"] - seg[0]["s"]) * k / len(parts), 3), "e": round(seg[0]["s"] + (seg[-1]["e"] - seg[0]["s"]) * (k + 1) / len(parts), 3)})
            i += n; hit = True; break
    if not hit: out.append(dict(words[i])); i += 1
json.dump(out, open(out_words, "w"))
print("dur", DUR, {k: round(v, 2) for k, v in T.items()})
