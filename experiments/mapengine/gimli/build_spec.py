#!/usr/bin/env python3
"""Build the Gimli Glider map-engine spec from the narration alignment.
usage: build_spec.py ALIGNMENT.json OUT_spec.json OUT_words.json"""
import json, re, sys

al_path, out_spec, out_words = sys.argv[1:4]
al = json.load(open(al_path))
ch, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
words, cur = [], None
for c, s, e in zip(ch, st, en):
    if c.isspace():
        if cur: words.append(cur); cur = None
        continue
    if cur is None: cur = {"w": c, "s": s, "e": e}
    else: cur["w"] += c; cur["e"] = e
if cur: words.append(cur)
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())

def at(phrase, end=False):
    p = [norm(x) for x in phrase.split()]
    for i in range(len(words) - len(p) + 1):
        if all(norm(words[i + k]["w"]) == p[k] for k in range(len(p))):
            return words[i + len(p) - 1]["e"] if end else words[i]["s"]
    raise SystemExit(f"phrase not found: {phrase}")

DUR = round(words[-1]["e"] + 2.6, 2)
T = {k: at(v) for k, v in {
    "date": "July twenty-third", "flight": "Air Canada", "montreal": "Montreal for", "ottawa": "via Ottawa",
    "needs": "The trip needs", "but": "But a unit", "less": "The jet takes", "redlake": "Near Red Lake",
    "one": "one engine stops", "other": "Then the other", "rat": "A small wind", "winnipeg": "Winnipeg is too",
    "quintal": "But First Officer", "gimli": "at Gimli", "pearson": "Captain Bob", "glides": "glides the jet",
    "slips": "then slips", "race": "On the old", "nose": "The nose gear", "noone": "No one is"}.items()}

# geography (approx.; flame-out point labelled only as "near Red Lake")
MTL, OTT, RL, WPG, GIM = (-73.74, 45.47), (-75.67, 45.32), (-93.79, 51.06), (-97.24, 49.91), (-97.048, 50.626)
APP, TD, STOP, SLIP = (-97.0145, 50.590), (-97.042, 50.6195), (-97.049, 50.627), (-96.985, 50.565)
TURN = (-96.35, 50.32)  # schematic: descending toward Winnipeg, then turning north to Gimli
cruise = 12.5  # km (41,000 ft)

spec = {
    "size": [1080, 1920], "fps": 30, "duration": DUR, "origin": [-85.0, 49.0], "fov": 30,
    "sky": "#a8c0d4", "ground": "#22301f", "grade": [1.12, 1.2, 0.05, 0.0], "fogNear": 2.5, "fogFar": 9,
    "layers": [
        {"img": "/assets/L1.jpg", "bbox": [-99, -72.5, 44, 53], "edge": 0.01},
        {"img": "/assets/L2.jpg", "bbox": [-97.8, -92.8, 49.7, 51.7], "edge": 0.03, "fade": [700, 1100]},
        {"img": "/assets/L4.jpg", "bbox": [-93.9, -92.6, 50.9, 51.35], "edge": 0.05, "fade": [150, 300]},
        {"img": "/assets/L3.jpg", "bbox": [-97.3, -96.8, 50.48, 50.78], "edge": 0.15, "fade": [60, 120]},
    ],
    "clouds_off": [
        {"bbox": [-95.5, -92.5, 50.4, 51.6], "n": 40, "alt": 4.0, "size": 7, "seed": 5, "opacity": 0.8},
        {"bbox": [-97.6, -95.6, 50.0, 51.0], "n": 26, "alt": 2.5, "size": 4, "seed": 9, "opacity": 0.6,
         "vis": [{"t": 0, "v": 1}, {"t": T["race"] - 1, "v": 1}, {"t": T["race"], "v": 0}]},
    ],
}
t_end = DUR
# --- aircraft path: [t, lon, lat, alt_km, ease?]
hook_start = (-93.2, 51.12)
spec["plane"] = {
    "path": [
        [0.0, -93.05, 51.13, cruise], [T["date"], -93.45, 51.10, cruise - 0.4],
        # story rewinds to Montreal for the route section: plane hidden by camera (wide map); position it on the route
        [T["date"] + 0.01, *MTL, 0.0], [T["montreal"] + 0.3, *MTL, 0.0], [T["ottawa"] + 0.6, *OTT, 6.0, "ease"], [T["redlake"], *RL, cruise],
        [T["winnipeg"], -95.0, 50.75, 9.0], [T["quintal"], *TURN, 6.0, "ease"], [T["slips"], *SLIP, 1.5, "ease"],
        [T["race"] + 0.4, *APP, 0.3], [T["nose"] - 0.3, *TD, 0.0], [T["noone"] + 2.0, *STOP, 0.0, "ease"],
    ],
    "engines": [{"t": 0, "v": 0.0}, {"t": T["date"], "v": 0.0}, {"t": T["date"] + 0.01, "v": 1}, {"t": T["one"] + 0.3, "v": 1},
                {"t": T["one"] + 0.6, "v": 0.5}, {"t": T["other"] + 0.2, "v": 0.5}, {"t": T["other"] + 0.6, "v": 0}],
    "rat": [{"t": 0, "v": 1}, {"t": T["date"], "v": 1}, {"t": T["date"] + 0.01, "v": 0}, {"t": T["rat"] + 0.4, "v": 0}, {"t": T["rat"] + 0.5, "v": 1}],
    "bank": [{"t": 0, "v": -6}, {"t": T["slips"], "v": -4}, {"t": T["slips"] + 0.8, "v": -24}, {"t": T["race"] + 0.3, "v": -18}, {"t": T["race"] + 1.2, "v": 0}],
    "screenScale": 0.05, "minScale": 0.0485,
    "pitch": [{"t": 0, "v": 2}, {"t": T["nose"] - 0.4, "v": 3}, {"t": T["nose"] + 0.2, "v": -3.5}, {"t": t_end, "v": -3.5}],
    "sparks": [T["nose"] + 0.1, T["noone"] + 1.8],
    "trail": {"len": 2.5, "op": [{"t": 0, "v": 0}, {"t": T["montreal"] + 0.3, "v": 0}, {"t": T["montreal"] + 1.0, "v": 1}, {"t": T["other"] + 0.4, "v": 1}, {"t": T["other"] + 1.2, "v": 0}]},
}
# --- camera keys
C = []
def cam(t, target, dist, tilt=0, heading=0, follow=False, ease=None):
    k = {"t": round(t, 3), "target": list(target) + [0] if len(target) == 2 else list(target), "dist": dist, "tilt": tilt, "heading": heading}
    if follow: k["follow"] = True
    if ease: k["ease"] = ease
    C.append(k)
cam(0.0, hook_start, 0.16, 72, 245, follow=True)                       # HOOK: chase cam on the gliding jet
cam(T["date"] - 0.15, hook_start, 0.5, 64, 205, follow=True)
cam(T["date"], (-85.0, 48.8), 2300, 0, 0)                               # cut: continental map
cam(T["flight"], (-74.7, 45.45), 640, 12, 0)
cam(T["montreal"], (-74.7, 45.42), 600, 16, 0)
cam(T["ottawa"] + 0.8, (-76.2, 45.8), 760, 20, 0)
cam(T["needs"], (-85.5, 49.2), 1700, 25, 0)
cam(T["redlake"] - 0.2, (-89.5, 50.3), 1500, 25, -10)
cam(T["redlake"] + 1.0, RL, 260, 35, -20)
cam(T["one"], RL, 40, 62, 230, follow=True)
cam(T["other"] + 0.8, RL, 12, 66, 200, follow=True)
cam(T["rat"] - 0.1, RL, 0.07, 128, 70, follow=True)                    # under-belly view of the RAT
cam(T["rat"] + 2.8, RL, 0.08, 120, 40, follow=True)
cam(T["winnipeg"], (-95.6, 50.4), 420, 30, -15)
cam(T["quintal"] + 0.8, (-96.2, 50.45), 330, 34, -25)
cam(T["gimli"] + 0.5, GIM, 110, 40, -30)
cam(T["pearson"], GIM, 90, 46, -40)
cam(T["glides"], (-96.6, 50.45), 30, 60, 220, follow=True)
cam(T["slips"], GIM, 6, 66, 200, follow=True)
cam(T["race"], GIM, 5, 40, 150)
cam(T["nose"] - 0.3, GIM, 3.2, 38, 140, follow=True)
cam(T["noone"], GIM, 3.0, 34, 120, follow=True)
cam(t_end, GIM, 4.2, 30, 100, follow=True)
spec["camera"] = C
# --- routes
spec["routes"] = [
    {"points": [[*MTL, 0], [*OTT, 0]], "color": "#ffffff", "width": 0.004, "draw": [T["montreal"], T["ottawa"] + 0.6], "dash": 40, "flow": 1, "arc": 0.08, "show": [T["montreal"] - 0.2, T["glides"]]},
    {"points": [[*OTT, 0], [*RL, 0]], "color": "#ffffff", "width": 0.004, "draw": [T["ottawa"] + 0.5, T["redlake"] + 0.4], "dash": 120, "flow": 1, "arc": 0.06, "show": [T["ottawa"], T["glides"]]},
    {"points": [[*RL, 0], [-99.5, 52.3, 0]], "color": "#cfd8e3", "width": 0.003, "draw": [T["ottawa"] + 1.0, T["needs"] + 1.0], "dash": 60, "show": [T["ottawa"] + 0.8, T["redlake"] + 1.0]},
    {"points": [[*RL, 12.5], [-95.0, 50.75, 9.0], [*TURN, 6.0], [*SLIP, 1.5], [*APP, 0.3], [*TD, 0]], "color": "#ff3b30", "width": 0.006, "draw": [T["winnipeg"], T["pearson"] + 1.0], "dash": 0, "show": [T["winnipeg"] - 0.3, T["race"]]},
    {"points": [[-95.0, 50.75, 0], [*WPG, 0]], "color": "#ffb3ad", "width": 0.004, "draw": [T["winnipeg"] + 0.1, T["winnipeg"] + 0.9], "dash": 30, "show": [T["winnipeg"], T["quintal"] + 0.6]},
]
# --- markers and labels
spec["markers"] = [
    {"lon": MTL[0], "lat": MTL[1], "label": "Montreal", "t0": T["montreal"] - 0.3, "t1": T["redlake"]},
    {"lon": OTT[0], "lat": OTT[1], "label": "Ottawa", "t0": T["ottawa"] - 0.2, "t1": T["redlake"]},
    {"lon": RL[0], "lat": RL[1], "label": "Red Lake", "t0": T["redlake"] - 0.2, "t1": T["one"] + 0.4, "style": "red"},
    {"lon": WPG[0], "lat": WPG[1], "label": "Winnipeg ✕", "t0": T["winnipeg"] - 0.2, "t1": T["quintal"] + 0.8, "style": "red"},
    {"lon": GIM[0], "lat": GIM[1], "label": "Gimli", "t0": T["quintal"] + 0.6, "t1": T["glides"] + 0.2, "style": "gold"},
]
spec["labels"] = [
    {"lon": -73.2, "lat": 47.6, "text": "QUÉBEC", "t0": T["date"] + 0.2, "t1": T["needs"]},
    {"lon": -86.5, "lat": 50.6, "text": "ONTARIO", "t0": T["date"] + 0.2, "t1": T["redlake"] + 0.6},
    {"lon": -97.9, "lat": 51.4, "text": "MANITOBA", "t0": T["winnipeg"], "t1": T["pearson"], "style": "small"},
    {"lon": -96.72, "lat": 50.72, "text": "Lake Winnipeg", "t0": T["quintal"], "t1": T["glides"], "style": "small"},
    {"lon": -98.3, "lat": 52.5, "text": "→ Edmonton", "t0": T["ottawa"] + 1.4, "t1": T["redlake"], "style": "small"},
]
# --- badges and counters
spec["badges"] = [
    {"t0": T["date"], "t1": T["flight"] + 0.2, "x": 540, "y": 330, "html": "<div class='date'>23 July 1983</div>"},
    {"t0": T["flight"], "t1": T["needs"], "x": 540, "y": 330, "html": "<div class='card'><b>Flight 143</b><span>Boeing 767 · 69 aboard</span></div>"},
    {"t0": T["needs"], "t1": T["redlake"] - 0.2, "x": 540, "y": 330, "html": "<div class='card'><b>22,300 kg</b><span>fuel needed</span></div>"},
    {"t0": T["but"] + 0.2, "t1": T["redlake"] - 0.2, "x": 540, "y": 560, "html": "<div class='card red'><b>lb ≠ kg</b><span>unit conversion error</span></div>"},
    {"t0": T["less"], "t1": T["redlake"] - 0.2, "x": 540, "y": 790, "html": "<div class='card red'><b>&lt; ½</b><span>of the fuel needed</span></div>"},
    {"t0": T["one"] + 0.2, "t1": T["rat"] - 0.2, "x": 540, "y": 330, "html": "<div class='card red'><b>ENGINE 1 · OFF</b><span>left engine</span></div>"},
    {"t0": T["other"] + 0.2, "t1": T["rat"] - 0.2, "x": 540, "y": 540, "html": "<div class='card red'><b>ENGINE 2 · OFF</b><span>right engine</span></div>"},
    {"t0": T["rat"] + 0.5, "t1": T["winnipeg"] - 0.1, "x": 540, "y": 330, "html": "<div class='card'><b>Ram air turbine</b><span>emergency hydraulic power</span></div>"},
    {"t0": T["quintal"] + 0.2, "t1": T["gimli"] + 1.6, "x": 540, "y": 330, "html": "<div class='card'><b>RCAF Station Gimli</b><span>closed 1971</span></div>"},
    {"t0": T["glides"] + 0.3, "t1": T["slips"] + 0.4, "x": 540, "y": 330, "html": "<div class='card'><b>~17 min</b><span>without engine power</span></div>"},
    {"t0": T["slips"] + 0.3, "t1": T["race"], "x": 540, "y": 330, "html": "<div class='card'><b>Forward slip</b><span>a glider pilot's trick</span></div>"},
    {"t0": T["race"] + 0.1, "t1": T["nose"], "x": 540, "y": 330, "html": "<div class='card red'><b>Race day</b><span>on the old runway</span></div>"},
    {"t0": T["noone"] + 0.1, "t1": t_end, "x": 540, "y": 330, "html": "<div class='card'><b>69 of 69</b><span>survived</span></div>"},
]
spec["counters"] = [
    {"t0": -1, "t1": T["date"] - 0.05, "x": 540, "y": 330, "keys": [{"t": 0, "v": 41000}, {"t": T["date"], "v": 40200}], "max": 41000,
     "tpl": "<div class='card red'><b>{v} ft</b><span>Fuel: 0</span>{bar}</div>"},
    {"t0": T["glides"] + 0.3, "t1": T["nose"], "x": 540, "y": 560, "keys": [{"t": T["glides"], "v": 22000}, {"t": T["slips"], "v": 5200}, {"t": T["race"] + 0.6, "v": 800}, {"t": T["nose"], "v": 0}], "max": 41000,
     "tpl": "<div class='card'><b>{v} ft</b><span>altitude</span>{bar}</div>"},
]
spec["flash"] = [T["one"] + 0.25, T["other"] + 0.25, T["nose"] + 0.15]
json.dump(spec, open(out_spec, "w"), indent=1)

# captions: digits for spoken numbers
REPL = [("forty-one thousand feet,", "41,000 feet,"), ("sixty-nine", "69"), ("twenty-third, nineteen eighty-three.", "23rd, 1983."),
        ("one forty-three", "143"), ("twenty-two thousand three hundred", "22,300"), ("seventeen", "17")]
out = []
i = 0
while i < len(words):
    hit = False
    for a, b in REPL:
        n = len(a.split())
        if " ".join(w["w"] for w in words[i:i + n]).lower() == a.lower():
            parts = b.split(); seg = words[i:i + n]
            for k, p in enumerate(parts):
                s0 = seg[0]["s"] + (seg[-1]["e"] - seg[0]["s"]) * k / len(parts); e0 = seg[0]["s"] + (seg[-1]["e"] - seg[0]["s"]) * (k + 1) / len(parts)
                out.append({"w": p, "s": round(s0, 3), "e": round(e0, 3)})
            i += n; hit = True; break
    if not hit: out.append({"w": words[i]["w"], "s": words[i]["s"], "e": words[i]["e"]}); i += 1
json.dump(out, open(out_words, "w"))
print("duration", DUR, {k: round(v, 2) for k, v in T.items()})
