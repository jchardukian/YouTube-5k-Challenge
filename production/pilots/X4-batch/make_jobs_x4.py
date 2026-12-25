#!/usr/bin/env python3
"""X4 grids from the shot lists in scripts.md: 2 grids per Short at 2K ($0.12 each). Step 1 uses style anchors; step 2 also uses
step-1 frames so characters stay the same.  python3 make_jobs_x4.py 1|2"""
import json
import os
import re
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
REL = "production/pilots/X4-batch/"
STYLE_REF = ["production/pilots/X2-outliers/v2/kf/D3.png", "production/pilots/X3-outliers/kf/W3.png"]
STYLE = ("Realistic 3D CGI animation, like a high-end video game cinematic (Unreal Engine 5 look): realistic proportions with slight CG "
         "stylisation, detailed textures, dramatic cinematic lighting, shallow depth of field. Match the rendering style of the style references only, not their characters or places.")
NOTXT = "No text, no captions, no readable signs, no labels, no logos, no watermarks. Nothing gory or graphic; no wounds or blood."
SETTING = {
 "M1": "1945, a farm in Fruita, Colorado; Mike is a brown Wyandotte rooster with NO HEAD: his neck ends in a smooth rounded tuft of feathers, like a feather duster, with no head, no beak, no comb and no wound anywhere; he is always shown from the side or behind; farmer Lloyd Olsen in 1940s work clothes. Never draw a head or beak on Mike.",
 "M2": "1961, Cape Canaveral; Ham is a young chimpanzee in a small padded flight couch and harness; NASA technicians in white shirts; a Mercury-Redstone rocket.",
 "M3": "late 1970s, a Canadian university psychology lab; small brown-and-white lab rats; Rat Park is a large plywood enclosure painted with forest scenes, with tins and toys.",
 "M4": "1908 and 1927, the Siberian taiga near the Tunguska River; dense pine forest, log-cabin trading post, people in early 20th-century Russian clothing.",
 "M5": "a University of Queensland physics building; a glass funnel of black pitch under a glass bell jar on a wooden stand, a beaker beneath; 1927 to the 2000s.",
 "M6": "1814 London; the Horse Shoe Brewery with giant wooden vats bound with iron hoops; the poor St Giles neighbourhood of brick tenements.",
 "M7": "1943, a remote U.S. Army airfield in New Mexico desert; Mexican free-tailed bats; wooden barracks, a water tower and a fuel tank.",
 "M8": "July 1518, Strasbourg; a medieval town square with timber-framed houses; townspeople in early 16th-century clothes.",
 "M9": "27 September 1986, downtown Cleveland and Lake Erie; 1980s cars and clothing; colourful helium balloons.",
 "M10": "1970s-1980s, the Kola Peninsula in Arctic Russia; a tall Soviet drilling rig building in snowy tundra; engineers in Soviet work clothes. Deep underground the rock is dark grey granite, hot but solid, never lava or molten rock.",
}
s = open(os.path.join(HERE, "scripts.md")).read()
shots = {}
for m in re.finditer(r"## (M\d+) .*?\*\*Shots:\*\*\n(.*?)\n\n", s, re.S):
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
