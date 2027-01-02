#!/usr/bin/env python3
"""Depth comparison config ("How deep humans have gone"), music only. Pillars hang from the water surface.
Facts: research report 2026-12-13 (en.wikipedia articles, sections noted in sources.md)."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
U = 0.012
rows = [  # label, metres, value_text, sub, photo key
    ("Arsenalna station, Kyiv", 105.5, "105 m", "Deep metro station", "arsenalna"),
    ("Freedive with fins", 136, "136 m", "Alexey Molchanov · 2023", "molchanov"),
    ("No-limits freedive", 214, "214 m", "Herbert Nitsch · 2007", "nitsch"),
    ("Hranice Abyss", 519.5, "519 m+", "Deepest flooded pit cave", "hranice"),
    ("Emperor penguin", 564, "564 m", "Animal record", "penguin"),
    ("Atmospheric diving suit", 610, "610 m", "US Navy diver · 2006", "ads"),
    ("Bathysphere", 923, "923 m", "Beebe & Barton · 1934", "bathysphere"),
    ("Deepest military sub", 1020, "1,020 m", "K-278 Komsomolets · 1984", "komsomolets"),
    ("Veryovkina Cave", 2209, "2,209 m", "Abkhazia", "veryovkina"),
    ("Sperm whale", 2250, "2,250 m", "Animal record", "spermwhale"),
    ("Cuvier's beaked whale", 2992, "2,992 m", "Animal · 2014", "cuvier"),
    ("Titanic wreck", 3800, "3,800 m", "Found 1985", "titanic"),
    ("Mponeng gold mine", 4000, "4,000 m+", "South Africa", "mponeng"),
    ("USS Johnston wreck", 6469, "6,469 m", "Reached 2021", "johnston"),
    ("USS Samuel B. Roberts", 6865, "6,865 m", "Deepest wreck · 2022", "roberts"),
    ("Deepest fish filmed", 8336, "8,336 m", "A snailfish · 2022", "snailfish"),
    ("Deepsea Challenger", 10908, "10,908 m", "James Cameron · 2012", "challenger"),
    ("Trieste", 10916, "10,916 m", "Piccard & Walsh · 1960", "trieste"),
    ("Limiting Factor", 10925, "10,925 m", "Deepest dive ever · 2019", "limiting"),
    ("Kola Superdeep Borehole", 12262, "12,262 m", "Russia · 1989", "kola"),
]
HOLD, BASE_MOVE = 7.0, 1.4
E, prev = [], 0
for lab, m, vt, sub, ph in rows:
    e = dict(label=lab, value=m, value_text=vt, sub=sub, photo=f"photos/{ph}.jpg", hold=HOLD)
    dz = (m - prev) * U
    e["move"] = round(min(3.2, BASE_MOVE + 0.045 * dz), 2)   # long vertical jumps get a little more time
    prev = m
    E.append(e)
cfg = dict(title=["HOW DEEP HUMANS HAVE GONE", "Every record, to scale"], unit_per_value=U, fps=30, aspect="16:9",
           direction="down", gap=3.0, move=BASE_MOVE, intro_sec=1.2, sparse=6, entities=E,
           final=dict(look=7.0, wide=4.0, outro=9.0), narration=[], music_seed=57, cold_open=[166.75, 168.95],
           finale_caption=["12,262 m: deeper than the ocean", "The deepest point of the ocean is about 10,935 m"])
json.dump(cfg, open(f"{H}/deep_config.json", "w"), indent=1, ensure_ascii=False)
t = 1.2 + sum(e["hold"] for e in E[:-1]) + sum(e["move"] for e in E[1:]) + 2.8 + 6 + 3.2 + 8
print(len(E), "entries, about", round(t), "s")
