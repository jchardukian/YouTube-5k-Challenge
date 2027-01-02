#!/usr/bin/env python3
"""X7 Seedance jobs: one 5 s clip per keyframe (one unique shot each).  Run from the repo root."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from make_jobs_x7 import shots, REL
FIX = {"Q3": {5: "A horizontal steel iron lung, the boy's head outside on a pillow, the bellows at the far end pumping slowly",
              6: "A kind woman therapist sitting beside the iron lung, smiling and talking to the boy",
              9: "A teenage boy sitting still in a wheelchair reading a book on a stand, a parent turning the page",
              11: "A young graduate in cap and gown sitting still in a wheelchair, smiling, family clapping around him"},
       "Q1": {3: "A hand with a pencil over a blurred paper fuel slip and a desk calculator"}}
MOVE = ["slow push in", "slow drift left", "slow rise up", "slow push in", "slow drift right", "handheld documentary push in"]
SPECIAL = {("Q1", 0): "The airliner skids along the runway on its nose, sparks spraying, smoke trailing, camera tracking alongside",
           ("Q1", 7): "The big engine fan slows down and stops turning",
           ("Q1", 8): "The instrument screens flicker and go dark, the pilots react",
           ("Q1", 9): "A small two-bladed propeller swings down out of the belly and starts spinning in the airstream",
           ("Q1", 13): "The airliner comes in sideways in a steep slip, one wing low, then straightens",
           ("Q1", 14): "Spectators turn and run clear across the runway",
           ("Q2", 0): "The leaning tower seems to tip further toward the camera as storm clouds race past, camera slowly tilting",
           ("Q2", 3): "The grey clay slowly compresses and sinks under one side of the foundation",
           ("Q2", 5): "Water droplets slowly seep upward out of the clay layers",
           ("Q2", 10): "The tower and its foundation slowly rotate into the soft ground",
           ("Q2", 11): "The crane slowly lowers the stack of lead ingots onto the concrete ring",
           ("Q2", 12): "The drill rotates slowly, soil coming out of the borehole",
           ("Q2", 13): "Soil is drawn out from under the north side and the tower slowly eases back upright a little",
           ("Q3", 0): "The bellows of the iron lungs pump slowly in rhythm, the boy blinks, camera slowly pushes in",
           ("Q3", 5): "The bellows at the end of the iron lung pump in and out slowly",
           ("Q3", 13): "The man types slowly by tapping the keyboard with the stick held in his mouth"}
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
