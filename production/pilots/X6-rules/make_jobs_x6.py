#!/usr/bin/env python3
"""X6 keyframe grids from the shot lists in scripts.md: 2x2 grids at 2K ($0.12 each), one unique frame per shot.
Step 1 = shots 0-3 (style anchors only); step 2 = the rest, referencing step-1 frames so characters stay the same.
Grids with spare panels get alternative frame-0 hooks.  Run from the repo root:  python3 production/pilots/X6-rules/make_jobs_x6.py 1|2"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REL = "production/pilots/X6-rules/"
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
    "N1": "October 1961, Soviet Arctic: a Tu-95 strategic bomber (silver-white anti-flash paint) carrying a huge bomb; Soviet airmen in 1960s flight gear; "
          "the snowy island of Novaya Zemlya over a grey Arctic sea. Soviet aircraft markings are plain red stars only.",
    "N2": "August 1986, Cameroon: Lake Nyos, a deep crater lake in green volcanic highlands, small villages of mud-brick and tin-roof huts, cattle herders. "
          "Calm, eerie, at night or dawn. Respectful depiction of Cameroonian villagers.",
    "N3": "1917-1928, Orange, New Jersey: a radium watch-dial factory studio; young American women in 1910s-1920s blouses painting watch dials with "
          "glowing green-white radium paint; company chemists; 1920s law offices and a courthouse. Muted period colours, glowing paint the only bright colour.",
    "N4": "216 BC, Cannae, southern Italy: a vast dusty plain. Romans: red tunics, bronze helmets, large plain red rectangular shields with no symbols. "
          "Carthaginian army: tan and dark armour, mixed oval shields, African veterans with long spears, cavalry. Hannibal: dark-bearded general in bronze cuirass on horseback. "
          "Epic battle with thousands of individually visible soldiers, like the style references.",
}
# Shots that would need text or would be unclear as a picture: visual-only rewrites (numbers are overlaid in the edit).
OVERRIDE = {
    "N1": {3: "Close-up of the enormous bomb under the bomber, ground crew standing next to it look tiny for scale",
           6: "Soviet scientists in a 1950s office gathered over a large technical drawing of a bomb, one pointing at it",
           7: "Workers in a factory lowering heavy grey lead blocks into the open casing of a huge bomb",
           10: "Looking up from below at a gigantic parachute canopy against the white sky, a huge bomb hanging beneath",
           12: "Very high aerial: the bomber is a tiny speck racing away over the white Arctic island",
           14: "Silhouettes of distant observers on a snowy ridge shielding their eyes from a brilliant flash on the horizon",
           19: "A colossal mushroom cloud towering far above the clouds; a mountain range looks tiny below it",
           21: "Earth seen from space, a faint glowing pressure ring spreading across the planet from the Arctic",
           22: "A colossal mushroom cloud beside a much smaller distant mushroom cloud for scale, grey sky"},
    "N2": {1: "High aerial of green Cameroon highlands with a deep round crater lake among the hills",
           3: "Underwater cross-section of a deep dark lake: countless tiny gas bubbles trapped in the deep cold water",
           9: "A faint white haze rising from the lake surface at night, almost invisible",
           10: "A heavy pale mist sinking and spreading low across the ground like poured liquid, close to the grass",
           15: "Dawn: silhouettes of cattle lying still far away in a misty field, distant and respectful",
           18: "Morning: aid workers in 1980s clothes walking into a silent, empty village"},
    "N3": {3: "Macro of a watch dial, the numerals glowing green in the dark",
           5: "Close-up of a young woman shaping a fine brush between her lips, then dipping it in a tiny pot of glowing paint",
           6: "A few coins dropped into a worker's open palm at a pay window",
           7: "A smiling 1910s supervisor in a suit reassuring the young painters at their tables",
           12: "Clinical X-ray of a human jaw with patchy damage, on a doctor's light box",
           14: "The factory exterior at night in heavy rain, lights on in the windows",
           16: "Official report pages on a desk, lines crossed out with ink, unreadable",
           17: "A young woman in a 1920s coat standing at a law office door being turned away",
           18: "Wall calendar pages flying off one after another in a dim office",
           20: "A 1920s newspaper printing press rolling fast, pages flying, no readable text",
           21: "A settlement document and fountain pen on a courtroom table, five women's hands nearby"},
    "N4": {1: "Dawn over a vast dusty plain, two enormous armies far apart on either side",
           3: "Wide: two vast armies facing each other across the plain, the Roman one much larger",
           19: "Sunset over the silent dusty field, dropped plain red shields and spears lying in the dust, no people",
           20: "Aerial at dusk over the empty battlefield, long shadows, dust settling",
           21: "Roman senators in white togas standing defiantly in a stone senate hall",
           23: "Zama, 202 BC: war elephants charging toward Roman lines on a dry plain",
           24: "Hannibal alone on horseback at dusk, silhouetted, looking down"},
}
REUSE = {"N4": {11: "production/battles/ai_test/cannae_ground_vid.mp4", 17: "production/battles/ai_test/cannae_aerial_vid.mp4"}}
HOOK_ALT = {
    "N1": "Alternative frame 0: a blinding white-orange fireball erupting from the Arctic sea, seen from low over the ice",
    "N2": "Alternative frame 0: a calm crater lake at dusk, a low pale mist creeping from it down into a sleeping village",
    "N3": "Alternative frame 0: a young woman's face in the dark, her lips faintly glowing green from radium paint, eyes looking at the camera",
    "N4": "Alternative frame 0: aerial view of a huge red Roman army completely surrounded on all sides by the Carthaginian army",
}


def shots():
    s = open(os.path.join(HERE, "scripts.md")).read()
    out = {}
    for m in re.finditer(r"## (N\d) .*?\nShots: (.*?)\n", s, re.S):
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
        groups = [keys[:4]] if step == 1 else [keys[i:i + 4] for i in range(4, len(keys), 4)]
        base = STYLE_REF + (CANNAE_REF if t == "N4" else [])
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
                                                 f"Main subject of each frame centred. {STYLE_N4 if t == 'N4' else STYLE} {NOTXT}"),
                                         num_images=1, aspect_ratio="9:16", resolution="2K", output_format="png")))
    os.makedirs(os.path.join(HERE, "grids"), exist_ok=True)
    json.dump({"jobs": jobs}, open(os.path.join(HERE, f"grids/jobs{step}.json"), "w"), indent=1)
    json.dump(plan, open(os.path.join(HERE, f"grids/plan{step}.json"), "w"), indent=1)
    print(len(jobs), "grids $%.2f" % sum(j["est_cost"] for j in jobs), plan)


if __name__ == "__main__":
    main(int(sys.argv[1]))
