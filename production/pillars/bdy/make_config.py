#!/usr/bin/env python3
"""BDY1 config: vertical 9:16, pillar k is presented while narration segment S(k+2) plays (S01 is the cold-open hook).
Holds and finale timings come from the narration lengths (defaults when audio is missing, for previews).
No photo cards (record-holder photos are not licensed); the label panel carries each value."""
import json, os, subprocess
H = os.path.dirname(os.path.abspath(__file__))
GAP, MOVE, T0, INTRO, TILT, WIDE, TAIL = 0.5, 1.8, 0.3, 1.0, 0.0, 2.8, 2.0
ents = [("You", 1.70, "~5 ft 7 in", "1.7 m · for scale"),
        ("Longest legs", 1.35, "4 ft 5 in", "135 cm · one leg · 2020"),
        ("Longest beard", 5.33, "17 ft 6 in", "5.33 m · measured 1927"),
        ("Longest hair", 5.63, "18 ft 6 in", "5.63 m · measured 2004"),
        ("Longest nails", 13.07, "42 ft 10 in", "13.07 m · all ten · 2022")]
n = len(ents)
def dur(k):
    p = f"{H}/audio/S{k:02d}.mp3"
    if not os.path.exists(p):
        return 4.5
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)
D = [dur(k) for k in range(2, n + 3)]          # S02..S07 on the main timeline
T = [T0]
for d in D[:-1]:
    T.append(T[-1] + d + GAP)
E = []
for k, (lab, v, vt, sub) in enumerate(ents):
    e = dict(label=lab, value=v, value_text=vt, sub=sub)
    if k < n - 1:
        e["hold"] = round((T[1] - INTRO) if k == 0 else (T[k + 1] - T[k] - MOVE), 3)
    E.append(e)
look = T[n] - (T[n - 1] + MOVE + TILT)
outro = D[n] + TAIL
total = T[n - 1] + MOVE + TILT + look + WIDE + outro
co0 = T[n - 1] + MOVE + 0.2                  # cold open: the nails label, just after the camera arrives
cfg = dict(title=["LONGEST BODY PARTS EVER", "To scale"], unit_per_value=1.25, fps=30, aspect="9:16",
           move=MOVE, intro_sec=INTRO, sparse=6, entities=E,
           final=dict(mode="present", tilt=TILT, look=round(look, 3), wide=WIDE, outro=round(outro, 3)),
           narration=[dict(file=f"audio/S{k + 2:02d}.mp3", start=round(T[k], 3)) for k in range(n + 1)],
           hook=dict(file="audio/S01.mp3"), cold_open=[round(co0, 2), round(co0 + 3.4, 2)], music_seed=73)
json.dump(cfg, open(f"{H}/bdy_config.json", "w"), indent=1, ensure_ascii=False)
print("total", round(total, 1), "s; holds", [e.get("hold") for e in E], "cold_open", cfg["cold_open"])
