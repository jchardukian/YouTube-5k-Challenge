#!/usr/bin/env python3
"""X6 Seedance jobs: one 5 s clip per keyframe (one unique shot each).  Run from the repo root."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from make_jobs_x6 import shots, REL
FIX = {"N1": {10: "Looking up at a gigantic parachute canopy against the white sky, a huge bomb hanging beneath it, swaying as it descends",
              12: "Very high aerial of a white Arctic island, the tiny silver bomber racing away leaving a contrail",
              17: "The bomber violently shaken by a shock wave hitting it from behind, tilting and dropping sharply",
              19: "A white-grey mushroom cloud rising and spreading high above the clouds into the stratosphere"}}
MOVE = ["slow push in", "slow drift left", "slow rise up", "slow push in", "slow drift right", "handheld documentary push in"]
SPECIAL = {("N1", 0): "The fireball erupts and billows upward violently, shock wave rippling across the sea, camera shakes",
           ("N1", 13): "Blinding white flash floods the cockpit and slowly fades",
           ("N1", 16): "The shock wave ring races outward across the ice very fast",
           ("N1", 21): "The glowing pressure ring expands around the planet",
           ("N2", 0): "Pale mist slowly creeps across the calm lake surface toward the camera",
           ("N2", 7): "A huge column of water and foam erupts upward from the lake",
           ("N2", 11): "The heavy white mist flows down the valley like a slow river",
           ("N2", 13): "The lantern flame flickers, shrinks and goes out",
           ("N3", 0): "She touches the glowing brush tip to her lips, shaping the point, the green paint glowing",
           ("N3", 18): "Calendar pages tear off and fly away one after another",
           ("N4", 0): "Camera slowly descends over the encircled army as the ring of soldiers tightens inward, dust rising",
           ("N4", 9): "Cavalry thunders forward at full gallop, dust exploding behind them",
           ("N4", 14): "The bent line slowly closes inward around the Roman army, aerial drift",
           ("N4", 15): "The veterans wheel and march inward from both sides"}
jobs = []
for t, items in shots().items():
    items.update(FIX.get(t, {}))
    for i, k in enumerate(sorted(items)):
        act = SPECIAL.get((t, k), items[k])
        style = "Epic photorealistic 3D battle render" if t == "N4" else "Photorealistic cinematic documentary reconstruction"
        jobs.append(dict(name=f"{t}_{k}", model="fal-ai/bytedance/seedance/v1/pro/fast/image-to-video", est_cost=0.1,
                         image=REL + f"kf/{t}_{k}.png",
                         params=dict(prompt=f"{act}. Camera: {MOVE[i % len(MOVE)]}, clear continuous motion from the first frame. {style}, keep the exact look, characters and colours, "
                                            "no text, no symbols on shields or banners, no blood.", resolution="720p", duration="5")))
json.dump({"jobs": jobs}, open(os.path.join(HERE, "clips/jobs.json"), "w"), indent=1)
print(len(jobs), "clips $%.2f" % sum(j["est_cost"] for j in jobs))
