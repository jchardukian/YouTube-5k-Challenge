#!/usr/bin/env python3
"""MTN1 config: vertical 9:16, pillar k is presented while narration segment S(k+2) plays (S01 is the cold-open hook).
Holds and finale timings come from the narration lengths (defaults used if audio is missing, for previews)."""
import json, os, subprocess
H = os.path.dirname(os.path.abspath(__file__))
GAP, MOVE, T0, INTRO, TILT, WIDE, TAIL = 0.5, 1.8, 0.3, 1.0, 0.0, 2.8, 2.0
ents = [("Burj Khalifa", 828, "828 m", "Tallest building · Dubai", "burj"),
        ("Kilimanjaro", 5895, "5,895 m", "Above sea level · Africa", "kilimanjaro"),
        ("Mount Everest", 8849, "8,849 m", "Above sea level · Earth", "everest"),
        ("Mauna Kea", 10200, "10,200 m+", "From its ocean-floor base", "maunakea"),
        ("Maxwell Montes", 11000, "~11 km", "Above Venus' average surface", "maxwell"),
        ("Boösaule Montes", 17500, "~17.5 km", "Io (Jupiter's moon) · from its foot", "io"),
        ("Olympus Mons", 21900, "~21.9 km", "Mars · above datum (26 km above plains)", "olympus")]
def dur(k):
    p = f"{H}/audio/S{k:02d}f.mp3"
    if not os.path.exists(p):
        return 4.5
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)
D = [dur(k) for k in range(2, 10)]          # S02..S09 on the main timeline
T = [T0]
for d in D[:-1]:
    T.append(T[-1] + d + GAP)
E = []
for k, (lab, v, vt, sub, ph) in enumerate(ents):
    e = dict(label=lab, value=v, value_text=vt, sub=sub, photo=f"photos/{ph}.jpg")
    if k < len(ents) - 1:
        e["hold"] = round((T[1] - INTRO) if k == 0 else (T[k + 1] - T[k] - MOVE), 3)
    E.append(e)
look = T[7] - (T[6] + MOVE + TILT)
outro = D[7] + TAIL
cfg = dict(title=["TALLEST MOUNTAINS IN THE SOLAR SYSTEM", "To scale"], unit_per_value=0.002, fps=30, aspect="9:16",
           move=MOVE, intro_sec=INTRO, sparse=6, entities=E,
           final=dict(mode="present", tilt=TILT, look=round(look, 3), wide=WIDE, outro=round(outro, 3)),
           narration=[dict(file=f"audio/S{k + 2:02d}f.mp3", start=round(T[k], 3)) for k in range(8)],
           hook=dict(file="audio/S01f.mp3"), cold_open=[37.0, 40.8], music_seed=61)
json.dump(cfg, open(f"{H}/mtn_config.json", "w"), indent=1, ensure_ascii=False)
print("total", round(T[6] + MOVE + TILT + look + WIDE + outro, 1), "s; holds", [e.get("hold") for e in E])
