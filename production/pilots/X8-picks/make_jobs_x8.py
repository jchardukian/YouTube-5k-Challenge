#!/usr/bin/env python3
"""X8 keyframe grids from the shot lists in scripts.md: 2x2 grids at 2K ($0.12 each), one unique frame per shot.
Step 1 = shots 0-3 (style anchors only); step 2 = the rest, referencing step-1 frames so characters stay the same.
Grids with spare panels get alternative frame-0 hooks.  Run from the repo root:  python3 production/pilots/X8-picks/make_jobs_x7.py 1|2"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REL = "production/pilots/X8-picks/"
STYLE_REF = ["production/pilots/X7-final/kf/Q1_5.png", "production/pilots/X7-final/kf/Q2_0.png"]
CANNAE_REF = ["production/battles/ai_test/cannae_aerial_img_1.png", "production/battles/ai_test/cannae_ground_img_1.png"]
STYLE = ("Photorealistic cinematic CGI, like a high-end historical documentary reconstruction (Unreal Engine 5 look): realistic people and "
         "proportions, gritty detailed textures, film grain, dramatic natural lighting, shallow depth of field. Serious tone, not cartoonish. "
         "Match the rendering style of the style references only, not their characters or places.")
STYLE_N4 = ("Epic photorealistic 3D battle render like the style references (a high-end battle simulator cinematic): thousands of detailed individual soldiers, "
            "cinematic sunlight, long shadows, dust clouds. Serious tone.")
NOTXT = ("No text, no captions, no numbers, no readable signs, no labels, no logos, no watermarks, no emblems or symbols on flags, banners or shields. "
         "Nothing gory or graphic; no wounds, no blood, no dead bodies.")
SETTING = {
    "Q4": "Northern Nigeria, 1990s and today: sun-baked villages of mud-brick houses, dusty markets, farmers and families in everyday West African clothing; "
          "plain unglazed terracotta clay pots; bright harsh sunlight. Respectful, warm, documentary tone.",
    "Q5": "Socotra island (Yemen) in the Arabian Sea: rugged limestone plateaus and turquoise coast; umbrella-shaped dragon's blood trees (Dracaena cinnabari) with dense flat "
          "canopies and grey trunks, swollen bottle trees, desert roses; historical trade and workshop scenes for the red resin.",
    "Q6": "Antarctica, McMurdo Dry Valleys: the white face of Taylor Glacier ending in a bare brown valley, the famous rust-red 'Blood Falls' stain pouring down the ice; "
          "1911 polar explorers in fur parkas; modern scientists in red parkas; scientific cutaways under the glacier; Jupiter's icy moon Europa.",
}
OVERRIDE = {}
REDO = {}
REUSE = {}
HOOK_ALT = {
    "Q4": "Alternative frame 0: close-up of terracotta clay beaded with water, a cool mist rising off it in blazing sun, a desert village behind",
    "Q5": "Alternative frame 0: a giant umbrella-shaped tree on a cliff edge above the sea, red resin dripping from a cut in its trunk",
    "Q6": "Alternative frame 0: aerial over a white glacier, a vivid blood-red stream spilling down its face onto the brown valley floor",
}


def shots():
    s = open(os.path.join(HERE, "scripts.md")).read()
    out = {}
    for m in re.finditer(r"## (Q\d) .*?\nShots:\s*(.*?)\n", s, re.S):
        t = m.group(1)
        items = {}
        for part in m.group(2).split(" · "):
            mm = re.match(r"\s*(\d+)\s+(.*)", part.strip())
            items[int(mm.group(1))] = re.sub(r"\s*\((frame 0|ending)\)", "", mm.group(2)).strip()
        items.update(OVERRIDE.get(t, {}))
        for k in REUSE.get(t, {}):
            items.pop(k)
        out[t] = items
    return out


def main(step):
    jobs, plan = [], {}
    for t, items in shots().items():
        keys = sorted(items)
        k2 = keys[4:] + REDO.get(t, [])
        groups = [keys[:4]] if step == 1 else [k2[i:i + 4] for i in range(0, len(k2), 4)]
        base = STYLE_REF + []
        refs = base if step == 1 else [REL + f"kf/{t}_{k}.png" for k in keys[:3]] + base[:1]
        keep = "" if step == 1 else "Keep every character, object and place exactly as in the first three references. "
        for gi, g in enumerate(groups):
            panels = [(k, items[k]) for k in g]
            while len(panels) < 4:
                panels.append((f"h{len(panels)}", HOOK_ALT[t]))
            txt = " ".join(f"Panel {i + 1} ({['top-left', 'top-right', 'bottom-left', 'bottom-right'][i]}): {x}." for i, (_, x) in enumerate(panels))
            name = f"g{t}_{step}{chr(97 + gi)}"
            plan[name] = [k for k, _ in panels]
            jobs.append(dict(name=name, model="fal-ai/nano-banana-2/edit", est_cost=0.12, images=refs,
                             params=dict(prompt=("A 2x2 storyboard grid of four separate vertical 9:16 film frames from the same film, separated by thin pure-black gutters, "
                                                 f"each frame a complete full-bleed cinematic shot. Setting: {SETTING[t]} {keep}{txt} "
                                                 f"Main subject of each frame centred. {STYLE} {NOTXT}"),
                                         num_images=1, aspect_ratio="9:16", resolution="2K", output_format="png")))
    os.makedirs(os.path.join(HERE, "grids"), exist_ok=True)
    json.dump({"jobs": jobs}, open(os.path.join(HERE, f"grids/jobs{step}.json"), "w"), indent=1)
    json.dump(plan, open(os.path.join(HERE, f"grids/plan{step}.json"), "w"), indent=1)
    print(len(jobs), "grids $%.2f" % sum(j["est_cost"] for j in jobs), plan)


if __name__ == "__main__":
    main(int(sys.argv[1]))
