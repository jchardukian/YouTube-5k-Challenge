#!/usr/bin/env python3
"""X7 keyframe grids from the shot lists in scripts.md: 2x2 grids at 2K ($0.12 each), one unique frame per shot.
Step 1 = shots 0-3 (style anchors only); step 2 = the rest, referencing step-1 frames so characters stay the same.
Grids with spare panels get alternative frame-0 hooks.  Run from the repo root:  python3 production/pilots/X7-final/make_jobs_x7.py 1|2"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REL = "production/pilots/X7-final/"
STYLE_REF = ["production/pilots/X2-outliers/v2/kf/D3.png", "production/pilots/X3-outliers/kf/W3.png"]
CANNAE_REF = ["production/battles/ai_test/cannae_aerial_img_1.png", "production/battles/ai_test/cannae_ground_img_1.png"]
STYLE = ("Photorealistic cinematic CGI, like a high-end historical documentary reconstruction (Unreal Engine 5 look): realistic people and "
         "proportions, gritty detailed textures, film grain, dramatic natural lighting, shallow depth of field. Serious tone, not cartoonish. "
         "Match the rendering style of the style references only, not their characters or places.")
STYLE_N4 = ("Epic photorealistic 3D battle render like the style references (a high-end battle simulator cinematic): thousands of detailed individual soldiers, "
            "cinematic sunlight, long shadows, dust clouds. Serious tone.")
NOTXT = ("No text, no captions, no numbers, no readable signs, no labels, no logos, no watermarks, no emblems or symbols on flags, banners or shields. "
         "Nothing gory or graphic; no wounds, no blood, no dead bodies.")
SETTING = {
    "Q1": "July 1983, Canada: a white twin-engine widebody airliner (Boeing 767-like) with a plain white and grey livery, no logos, no airline name, no lettering; "
          "1980s flight crew in white shirts with epaulettes; green Ontario and Manitoba forest and lakes; a disused air force base in flat farmland where a car race is being held.",
    "Q2": "Pisa, Italy: the white marble Leaning Tower of Pisa (8 levels of arched colonnades, round bell chamber) in its grassy square; medieval building site scenes (1170s-1370s) "
          "and modern engineering scenes (1990-2001) with engineers in hard hats, a concrete ring, lead ingots and drilling rigs. Underground cutaways show grey clay layers.",
    "Q3": "1952-2024, Dallas, Texas: a respectful true story of a polio survivor (a generic American boy, later a man, not a likeness of any real person); "
          "1950s hospital polio wards with large steel iron lungs (cylindrical respirators with a bellows at one end and the patient's head outside on a pillow); "
          "1960s-1980s home, campus and courtroom scenes. Warm, dignified, hopeful tone; no suffering or distress shown.",
}
OVERRIDE = {"Q1": {3: "Close-up of a hand with a pencil over a paper fuel slip and a desk calculator, the paper and figures blurred out of focus, shallow depth of field"}}
REDO = {"Q1": [3]}
REUSE = {}
HOOK_ALT = {
    "Q1": "Alternative frame 0: inside a 1980s cockpit, every screen dark, two pilots gripping the controls, a silent airliner gliding",
    "Q2": "Alternative frame 0: the Leaning Tower of Pisa seen from below, leaning steeply over the camera against racing storm clouds",
    "Q3": "Alternative frame 0: close on a small boy's face resting outside a large steel iron lung, the machine's bellows moving behind, soft hospital light",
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
        keep = "" if step == 1 else "Keep every character, aircraft, object and place exactly as in the first three references. "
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
