#!/usr/bin/env python3
"""X8 Seedance jobs: one 5 s clip per keyframe (one unique shot each).  Run from the repo root."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from make_jobs_x8 import shots, REL
FIX = {"Q6": {6: "Deep underground cutaway beneath a glacier, a dark pocket of crystal-clear colourless brine trapped in the ice"}}
MOVE = ["slow push in", "slow drift left", "slow rise up", "slow push in", "slow drift right", "handheld documentary push in"]
SPECIAL = {("Q4", 0): "Water pours from the jug into the sand between the two clay pots, a cool mist drifting up off the clay in the blazing sun",
           ("Q4", 4): "Sand pours steadily from the hands into the gap between the pots",
           ("Q4", 5): "Water is poured onto the sand, which darkens as it soaks in",
           ("Q4", 6): "Faint vapour rises slowly off the beaded clay wall in the sunlight",
           ("Q4", 7): "The boy steps out of the pool and shivers in the breeze, hugging himself",
           ("Q4", 10): "The potter's wheel spins as hands shape the clay pot",
           ("Q4", 12): "The damp cloth is lifted away, revealing the fresh tomatoes and peppers",
           ("Q4", 15): "Mist curls slowly off the two clay pots as the sun sets",
           ("Q5", 0): "Dark red resin trickles slowly down the grey trunk as the camera rises up toward the dense umbrella canopy",
           ("Q5", 2): "The island slowly drifts away from the coastline as the sea between them widens",
           ("Q5", 7): "Low clouds drift over the plateau and mist beads on the leaves",
           ("Q5", 9): "The knife scores the bark and red resin beads out and runs down",
           ("Q5", 10): "Red resin drops slowly swell and harden",
           ("Q6", 0): "The deep red stream pours down the white glacier face onto the frozen ground, camera pushing in",
           ("Q6", 7): "Clear liquid trickles out of the crack at the glacier base into daylight",
           ("Q6", 8): "The trickle spreads over the ice, turning from clear to orange to deep red",
           ("Q6", 9): "Rust slowly spreads across the iron nail",
           ("Q6", 11): "The tiny rod-shaped microbes drift and glow faintly",
           ("Q6", 15): "Camera slowly pulls away from the glacier face and the red falls at golden hour"}
jobs = []
for t, items in shots().items():
    items.update(FIX.get(t, {}))
    for i, k in enumerate(sorted(items)):
        act = SPECIAL.get((t, k), items[k])
        jobs.append(dict(name=f"{t}_{k}", model="fal-ai/bytedance/seedance/v1/pro/fast/image-to-video", est_cost=0.1,
                         image=REL + f"kf/{t}_{k}.png",
                         params=dict(prompt=f"{act}. Camera: {MOVE[i % len(MOVE)]}, clear continuous motion from the first frame. Photorealistic cinematic documentary reconstruction, "
                                            "keep the exact look, characters and colours, no text, no logos.", resolution="720p", duration="5")))
os.makedirs(os.path.join(HERE, "clips"), exist_ok=True)
json.dump({"jobs": jobs}, open(os.path.join(HERE, "clips/jobs.json"), "w"), indent=1)
print(len(jobs), "clips $%.2f" % sum(j["est_cost"] for j in jobs))
