#!/usr/bin/env python3
"""Build sky_config.json: pillar holds and finale timings from the narration segment lengths.
Narration S01..S13 plays back to back (GAP apart). The camera glides to pillar k during the first MOVE seconds of S(k+1)."""
import json, os, subprocess
H = os.path.dirname(os.path.abspath(__file__))
GAP, MOVE, T0, INTRO, TILT, WIDE, TAIL = 0.55, 1.6, 0.3, 1.2, 2.4, 3.2, 3.5
B = "../../barrace/"
ents = [("Philadelphia City Hall", 167, "Philadelphia · 1894", "United_States", "cityhall"),
        ("Singer Building", 187, "New York · 1908", "United_States", "singer"),
        ("Metropolitan Life Tower", 213, "New York · 1909", "United_States", "metlife"),
        ("Woolworth Building", 241, "New York · 1913", "United_States", "woolworth"),
        ("40 Wall Street", 283, "New York · 1930", "United_States", "wall40"),
        ("Chrysler Building", 319, "New York · 1930", "United_States", "chrysler"),
        ("Empire State Building", 381, "New York · 1931", "United_States", "esb"),
        ("World Trade Center", 417, "New York · 1972", "United_States", "wtc"),
        ("Sears Tower", 442, "Chicago · 1974", "United_States", "sears"),
        ("Petronas Towers", 452, "Kuala Lumpur · 1998", "Malaysia", "petronas"),
        ("Taipei 101", 508, "Taipei · 2004", "Taiwan", "taipei101"),
        ("Burj Khalifa", 828, "Dubai · 2010", "United_Arab_Emirates", "burj_a")]
dur = [float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                             f"{H}/audio/S{k:02d}.mp3"], capture_output=True, text=True).stdout) for k in range(1, 14)]
T = [T0]
for d in dur[:-1]:
    T.append(T[-1] + d + GAP)
E = []
for k, (lab, v, sub, flag, ph) in enumerate(ents):
    e = dict(label=lab, value=v, value_text=f"{v} m", sub=sub, flag=f"{B}flags/{flag}.png", photo=f"{B}photos_b/{ph}.jpg")
    if k < len(ents) - 1:
        e["hold"] = round((T[1] - INTRO) if k == 0 else (T[k + 1] - T[k] - MOVE), 3)
    E.append(e)
look = T[12] - (T[11] + MOVE + TILT)
outro = dur[12] + TAIL
cfg = dict(title=["EVERY WORLD'S TALLEST BUILDING", "1894 to today, to scale"], unit_per_value=0.01, fps=30, aspect="16:9",
           move=MOVE, intro_sec=INTRO, sparse=6, entities=E,
           ghost=dict(label="Jeddah Tower", value=1000, value_text="1,000 m+", sub="Under construction", flag=f"{B}flags/Saudi_Arabia.png"),
           final=dict(tilt=TILT, look=round(look, 3), wide=WIDE, outro=round(outro, 3)),
           narration=[dict(file=f"audio/S{k + 1:02d}.mp3", start=round(T[k], 3)) for k in range(13)],
           music_seed=41)
json.dump(cfg, open(f"{H}/sky_config.json", "w"), indent=1, ensure_ascii=False)
print("total", round(T[11] + MOVE + TILT + look + WIDE + outro, 1), "s; holds", [e.get("hold") for e in E])
