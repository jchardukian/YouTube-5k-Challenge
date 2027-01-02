#!/usr/bin/env python3
"""X4 grids from the shot lists in scripts.md: 2 grids per Short at 2K ($0.12 each). Step 1 uses style anchors; step 2 also uses
step-1 frames so characters stay the same.  python3 make_jobs_x4.py 1|2"""
import json
import os
import re
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
REL = "production/pilots/X5-body/"
STYLE_REF = ["production/pilots/X2-outliers/v2/kf/D3.png", "production/pilots/X3-outliers/kf/W3.png"]
STYLE = ("Realistic 3D CGI animation, like a high-end video game cinematic (Unreal Engine 5 look): realistic proportions with slight CG "
         "stylisation, detailed textures, dramatic cinematic lighting, shallow depth of field. Match the rendering style of the style references only, not their characters or places.")
NOTXT = "No text, no captions, no readable signs, no labels, no logos, no watermarks. Nothing gory or graphic; no wounds or blood."
SETTING = {
 "B1": "inside the human body, a clinical medical animation in the style of a high-end science documentary: translucent warm pink and orange tissue, glowing cells, soft volumetric light. Cells and organs only; no people, no nudity.",
 "B2": "1978, England: a 1970s fertility laboratory and hospital; medical microscope views of cells in a glass dish. No nudity.",
}
s = open(os.path.join(HERE, "scripts.md")).read()
shots = {}
for m in re.finditer(r"## (B\d+) .*?\*\*Shots:\*\*\n(.*?)\n\n", s, re.S):
    shots[m.group(1)] = [re.sub(r"^\d+\.\s*", "", l).strip() for l in m.group(2).strip().split("\n")][:8]
step = int(sys.argv[1])
jobs = []
for t, sh in shots.items():
    p = sh[:4] if step == 1 else sh[4:8]
    refs = STYLE_REF if step == 1 else [REL + f"kf/{t}_{i}.png" for i in (1, 2, 3)]
    keep = "" if step == 1 else "Keep every character, animal, object and place exactly as in the references. "
    txt = " ".join(f"Panel {i + 1} ({['top-left', 'top-right', 'bottom-left', 'bottom-right'][i]}): {x}" for i, x in enumerate(p))
    jobs.append(dict(name=f"g{t}_{step}", model="fal-ai/nano-banana-2/edit", est_cost=0.12, images=refs,
                     params=dict(prompt=(f"A 2x2 storyboard grid of four separate vertical 9:16 film frames from the same film, separated by thin pure-black gutters, "
                                         f"each frame a complete full-bleed cinematic shot (diagrams become real 3D scenes, no labels). Setting: {SETTING[t]} {keep}{txt} "
                                         f"Main subject of each frame centred. {STYLE} {NOTXT}"),
                                 num_images=1, aspect_ratio="9:16", resolution="2K", output_format="png")))
json.dump({"jobs": jobs}, open(os.path.join(HERE, f"grids/jobs{step}.json"), "w"), indent=1)
print(len(jobs), "grids $%.2f" % sum(j["est_cost"] for j in jobs), {k: len(v) for k, v in shots.items()})
