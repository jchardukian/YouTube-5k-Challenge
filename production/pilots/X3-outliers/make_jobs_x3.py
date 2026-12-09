#!/usr/bin/env python3
"""X3 grids: two 4K 2x2 vertical storyboard grids per Short. Grid 1 uses X2 v2 frames as style anchors; grid 2 also
uses grid 1's frames so characters stay the same.

  python3 make_jobs_x3.py 1   -> grids/jobs1.json (all first grids)
  python3 make_jobs_x3.py 2   -> grids/jobs2.json (needs kf/<P>1-4.png from grid 1)
"""
import json
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
REL = "production/pilots/X3-outliers/"
STYLE_REF = ["production/pilots/X2-outliers/v2/kf/D3.png", "production/pilots/X2-outliers/v2/kf/H2.png"]
STYLE = ("Realistic 3D CGI animation, like a high-end video game cinematic (Unreal Engine 5 look): realistic proportions and skin with slight CG "
         "stylisation, detailed textures, dramatic cinematic lighting, shallow depth of field. Match the rendering style of the style references only, not their characters or places.")
NOTXT = "No text, no captions, no readable signs, no labels, no logos, no watermarks."
S = {
 "W": ("1942-1944, the Polish II Corps in Iran and Italy; soldiers in 1940s British-pattern khaki uniforms; Wojtek is a large Syrian brown bear (a small cub in Iran).", [
   "a large brown bear walking upright carrying a wooden ammunition crate in his arms past an artillery gun on a rocky Italian mountainside, smoke drifting, soldiers in khaki watching in amazement",
   "a dusty Iranian roadside in 1942: Polish soldiers in khaki crouch to buy a tiny brown bear cub from a local boy, an army truck behind them",
   "an army camp: a half-grown brown bear wrestling playfully with a laughing soldier in a khaki shirt, other soldiers cheering",
   "a brown bear sitting in the open back of a 1940s army truck among soldiers, riding along a desert road, dust trailing"],
  ["the brown bear holding a plain brown glass bottle in his paws and drinking from it, soldiers laughing around a campfire",
   "a 1944 harbour: soldiers lead the big brown bear up a ship's gangway while a British officer checks papers on a clipboard",
   "an artillery gun firing on a rocky slope below the ruins of a hilltop monastery in Italy, 1944, smoke and dust",
   "close-up of a 1940s army truck door with a painted emblem of a bear carrying an artillery shell, soldiers walking past"]),
 "Y": ("1945 Japan; Tsutomu Yamaguchi is a Japanese engineer in his late twenties with short black hair, white short-sleeved shirt and dark trousers.", [
   "an office in a Nagasaki shipyard: the engineer, his left arm, shoulder and the side of his face bandaged, stands talking to his boss at a desk as blinding white light floods through the windows",
   "a Hiroshima street on a sunny August morning in 1945: the engineer walks with a briefcase near a tram, ordinary people around",
   "a field at the edge of a city: the engineer, seen from behind, turns to look at a huge mushroom cloud rising over the distant city",
   "a crowded 1945 train carriage: the engineer, left arm and shoulder wrapped in white bandages, sits exhausted by the window"],
  ["the bandaged engineer explaining with his hands to his older boss in a 1945 office, both serious",
   "wide shot of Nagasaki harbour with shipyard cranes as a second mushroom cloud rises over the hills",
   "the same man aged about ninety, in a dark suit, speaking calmly at a podium to a seated audience in a modern hall",
   "close-up of the same man as a very old man, looking out of a window, thoughtful"]),
 "B": ("1999, northern Norway in winter; Anna is a woman of 29 with blonde hair in a ponytail, red ski jacket.", [
   "under the ice: the woman's face pressed up into a small air pocket beneath thick ice, cold blue light, bubbles, rushing water",
   "three skiers in a snowy Norwegian mountain valley gliding down beside a frozen stream, bright cold sunlight",
   "the woman in the red jacket falling headfirst through the ice of a frozen stream, her friends lunging toward her",
   "two friends kneeling on the ice desperately gripping a pair of skis sticking out of a hole, water churning below"],
  ["a red rescue helicopter landing on snow beside a frozen stream, rescuers running with tools",
   "rescuers lifting the pale, motionless woman on a stretcher out of an ice hole, wrapping her in blankets",
   "a 1999 hospital operating room: doctors around the woman connected by tubes to a heart-lung machine, warm lights",
   "years later: the same woman, now in a white doctor's coat, walking down a bright hospital corridor, smiling"]),
 "L": ("20 November 1980, Lake Peigneur, Louisiana: a shallow freshwater lake with a small wooded island and a Texaco-style oil drilling rig (no logos).", [
   "aerial view of a huge whirlpool in the middle of a lake, sucking down a tilted oil drilling rig and barges",
   "a calm Louisiana lake on a misty morning in 1980, an oil drilling rig on a platform, a wooded island with a house",
   "an underground salt mine tunnel with white salt walls, miners with helmet lamps turning as muddy water bursts in",
   "the drilling crew on the rig platform grabbing railings as the rig starts to tilt, water swirling below"],
  ["several river barges being pulled in a circle toward the centre of a giant whirlpool",
   "miners crowding into a mine-shaft elevator cage and rising toward daylight",
   "a tall muddy waterfall pouring from a canal into a drained lake bed",
   "muddy water where barges suddenly pop back up to the surface, bobbing"]),
 "K": ("1957, Moscow; Laika is a small mixed-breed stray dog, mostly white with brown-black patches over her eyes and ears.", [
   "inside a tiny cramped spacecraft capsule: the small dog in a harness looks out of a small round porthole at the blue Earth",
   "a snowy Moscow street in 1957: a man in a heavy coat gently picks up the small stray dog from beside a wall",
   "a 1950s laboratory: scientists in white coats around the dog on a table, one gently stroking her head",
   "the dog sitting inside a small metal training cage in the lab, looking up"],
  ["night: a 1957 R-7 rocket lifting off from a snowy launch pad on a pillar of fire",
   "the cone-shaped Sputnik 2 spacecraft orbiting above the curve of the Earth",
   "a 1957 Soviet radio studio: an announcer speaking into a large microphone, serious",
   "an older scientist alone in a dim office, holding a black-and-white photo of the dog, regretful"]),
}
step = int(sys.argv[1])
jobs = []
for p, (setting, g1, g2) in S.items():
    panels = g1 if step == 1 else g2
    refs = STYLE_REF if step == 1 else [REL + f"kf/{p}{i}.png" for i in (2, 3, 4)]
    txt = " ".join(f"Panel {i + 1} ({['top-left', 'top-right', 'bottom-left', 'bottom-right'][i]}): {x}." for i, x in enumerate(panels))
    keep = "" if step == 1 else "Keep every character, animal and place exactly as in the references. "
    jobs.append(dict(name=f"g{p}{step}", model="fal-ai/nano-banana-2/edit", est_cost=0.16, images=refs,
                     params=dict(prompt=(f"A 2x2 storyboard grid of four separate vertical 9:16 film frames from the same film, separated by thin pure-black gutters, "
                                         f"each frame a complete full-bleed cinematic shot. Setting: {setting} {keep}{txt} Main subject of each frame centred. {STYLE} {NOTXT}"),
                                 num_images=1, aspect_ratio="9:16", resolution="4K", output_format="png")))
json.dump({"jobs": jobs}, open(os.path.join(HERE, f"grids/jobs{step}.json"), "w"), indent=1)
print(len(jobs), "grids $%.2f" % sum(j["est_cost"] for j in jobs))
