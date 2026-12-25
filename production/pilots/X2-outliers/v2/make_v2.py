#!/usr/bin/env python3
"""X2 v2: realistic 3D look, 2x2 4K vertical keyframe grids (4 frames per $0.16 call), 8 clips per Short.

  python3 production/pilots/X2-outliers/v2/make_v2.py
"""
import json
import os
HERE = os.path.dirname(os.path.abspath(__file__))
REL = "production/pilots/X2-outliers/"
STYLE = ("Realistic 3D CGI animation, like a high-end video game cinematic (Unreal Engine 5 look): realistic proportions and skin with slight CG "
         "stylisation, detailed textures, dramatic cinematic lighting, shallow depth of field.")
NOTXT = "No text, no captions, no labels, no logos, no watermarks."
REFS = [("ref_slotin", ["refs/ref_slotin_1.png"], "Character reference sheet of the same man as in the reference (1946 physicist, mid-thirties, short dark wavy hair, light short-sleeved shirt, dark trousers), front / three-quarter / side, full body, plain grey background, re-rendered in a realistic style."),
        ("ref_observers", ["refs/ref_observers_1.png"], "Character reference sheet of the same seven 1946 scientists as in the reference, standing in a row, full body, plain grey background, re-rendered in a realistic style."),
        ("ref_hachiko", ["refs/ref_hachiko_1.png"], "Character reference sheet of the same cream-white Akita dog as in the reference, front / sitting / side, plain grey background, re-rendered as a realistic Akita."),
        ("ref_ueno", ["refs/ref_ueno_1.png"], "Character reference sheet of the same 1925 Japanese professor as in the reference (early fifties, round glasses, greying hair, dark three-piece suit, bowler hat, briefcase), front / three-quarter / side, full body, plain grey background, re-rendered in a realistic style.")]
refs = [dict(name=n, model="fal-ai/nano-banana-2/edit", est_cost=0.08, images=[REL + i for i in im],
             params=dict(prompt=f"{p} {STYLE} {NOTXT}", num_images=1, aspect_ratio="16:9", output_format="png")) for n, im, p in REFS]
V = REL + "v2/refs/"
SL, OB, HA, UE = V + "ref_slotin_1.png", V + "ref_observers_1.png", V + "ref_hachiko_1.png", V + "ref_ueno_1.png"
LAB, ST = REL + "refs/env_lab_1.png", REL + "refs/env_shibuya_1.png"
GRIDS = {
 "gD1": ([SL, OB, LAB], "1946, a wooden laboratory at a remote New Mexico research site.", [
   "extreme close-up: a man's hand holds a flat-head screwdriver wedged under the rim of a silver half-dome metal shell resting over a silver metal sphere that sits in a lower metal cup on a lab table; tense cool light",
   "aerial view of a cluster of plain 1940s wooden laboratory buildings on a dry mesa, pine trees, an army jeep driving on a dirt road, morning",
   "medium shot: the physicist (as in the reference) at a metal lab table with a small silver sphere in a metal cup, explaining, seven colleagues (as in the reference) crowding around watching",
   "close-up: the physicist's left hand lowers a silver half-dome shell over a silver sphere resting in a lower metal cup on the table, his right hand holds a screwdriver blade in the narrow gap between them"]),
 "gD2": ([SL, OB, LAB], "1945-1946, New Mexico.", [
   "medium shot: a bright blue flash lights the lab; the physicist (as in the reference) knocks the silver half-dome shell off the table with his hand, colleagues recoiling behind him",
   "medium shot: shaken 1946 scientists (as in the reference) hurrying out of a wooden laboratory door into bright desert sunlight",
   "quiet medium shot of a 1946 hospital room in soft daylight: the physicist (as in the reference) resting in a white hospital bed, a nurse adjusting his blanket, flowers on the bedside table, no visible injuries",
   "night, 1945: a different young man in his twenties with short dark hair, alone at a lab table under a desk lamp, stacking grey bricks around a small silver sphere, one brick slipping from his hand"]),
 "gH1": ([HA, UE, ST], "1925, a small 1920s Tokyo railway station entrance with a tiled roof and gas lamps.", [
   "medium shot at dusk: the cream-white Akita (as in the reference) sits alone by the station entrance, ears up, watching commuters in 1920s clothes stream out past him, a steam train behind",
   "medium shot, warm evening light: the professor (as in the reference) steps out of the station and the young Akita bounds up to greet him, tail wagging, the professor smiling and bending to pat him",
   "medium shot of a 1925 university office on a rainy day: a grieving colleague in a dark suit gently closes a leather briefcase on an empty desk beside a bowler hat and folded round glasses",
   "medium shot in evening light: the Akita sits at the station entrance watching passengers step off a train and walk past him, none of them stopping"]),
 "gH2": ([HA, ST], "1926-1934, the same small Tokyo station.", [
   "wide shot at night in winter: snow falling at the station entrance, the Akita, older with a greying muzzle, sits alone under a gas lamp watching the station door, a train passing behind",
   "medium shot: a 1920s station worker in a dark uniform and cap waves a broom to shoo the Akita away from the entrance, the dog stepping back but staying near",
   "medium shot: commuters in 1930s clothes gather around the older Akita, a woman kneels to pet him, a man holds a folded newspaper",
   "medium shot, spring 1934: a bronze statue of a sitting Akita on a stone pedestal outside the station, a small crowd applauding, and the real older Akita sitting beside the pedestal looking up"]),
}
grids = []
for g, (im, setting, panels) in GRIDS.items():
    txt = " ".join(f"Panel {i + 1} ({['top-left', 'top-right', 'bottom-left', 'bottom-right'][i]}): {p}." for i, p in enumerate(panels))
    grids.append(dict(name=g, model="fal-ai/nano-banana-2/edit", est_cost=0.16, images=im,
                      params=dict(prompt=(f"A 2x2 storyboard grid of four separate vertical 9:16 film frames from the same film, separated by thin pure-black gutters, "
                                          f"each frame a complete full-bleed cinematic shot. Setting: {setting} Keep every character exactly as in the references. {txt} "
                                          f"Main subject of each frame centred. {STYLE} {NOTXT}"),
                                  num_images=1, aspect_ratio="9:16", resolution="4K", output_format="png")))
json.dump({"jobs": refs}, open(os.path.join(HERE, "refs/jobs.json"), "w"), indent=1)
json.dump({"jobs": grids}, open(os.path.join(HERE, "grids/jobs.json"), "w"), indent=1)
print("refs $%.2f grids $%.2f" % (sum(j["est_cost"] for j in refs), sum(j["est_cost"] for j in grids)))
