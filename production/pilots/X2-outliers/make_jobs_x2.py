#!/usr/bin/env python3
"""X2 (Demon Core SD1, Hachiko SH1): refs, keyframe and clip job lists for fal_gen.py.

  python3 production/pilots/X2-outliers/make_jobs_x2.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REL = "production/pilots/X2-outliers/"
R = REL + "refs/"
ANCHOR = ["production/pilots/P4-apollo13/refs/ref_crew_1.png", "production/pilots/P2-titanic/refs/ref_murdoch_1.png"]
ART = ("Stylised 3D animated-film still in exactly the art style of the references (sculpted characters, soft rounded forms, "
       "matte clay-like skin, painterly textures, cinematic lighting with soft global illumination).")
NOTXT = "No text, no labels, no logos, no borders."
REFS = [
    ("ref_slotin", "Character reference sheet for an original stylised 3D animated film: one 1946 American physicist in his mid-thirties, slim, short dark wavy hair, clean-shaven, serious focused eyes, wearing a light short-sleeved button shirt and dark trousers, shown three times (front, three-quarter, side), full body, plain light-grey background. Original character, not a likeness of a real person."),
    ("ref_observers", "Character reference sheet for an original stylised 3D animated film: seven different 1946 American scientists and technicians standing in a row, full body, plain light-grey background, men in white shirts, some with ties or rolled sleeves, one in a lab coat, varied ages and builds. Original characters, not likenesses of real people."),
    ("env_lab", "Environment reference for an original stylised 3D animated film: a plain 1946 wooden-floored laboratory room at a remote New Mexico research site, a sturdy metal table in the middle with a small stand holding a silver metal sphere the size of a grapefruit, a half-dome metal shell beside it, simple 1940s instruments and a clicking radiation counter on a side bench, window showing a dry mesa. No people."),
    ("ref_hachiko", "Character reference sheet for an original stylised 3D animated film: one adult Japanese Akita dog with a thick cream-white coat, curled tail over the back, small triangular ears, dark gentle eyes, sturdy and loyal, shown three times (front, three-quarter sitting, side standing), plain light-grey background."),
    ("ref_ueno", "Character reference sheet for an original stylised 3D animated film: one 1925 Japanese university professor in his early fifties, kind face, short greying hair, small round glasses, dark three-piece Western suit with a bowler hat in one hand and a leather briefcase, shown three times (front, three-quarter, side), full body, plain light-grey background. Original character, not a likeness of a real person."),
    ("env_shibuya", "Environment reference for an original stylised 3D animated film: the small wooden-and-plaster entrance plaza of a 1920s Tokyo suburban railway station at evening, a low station building with a tiled roof, a few gas street lamps, a steam commuter train at the platform behind, commuters in 1920s Japanese clothing (kimono, suits, hats) in the distance. No readable signs."),
]
refs = [dict(name=n, model="fal-ai/nano-banana-2/edit", est_cost=0.08, images=ANCHOR,
             params=dict(prompt=f"{p} {ART} {NOTXT}", num_images=1, aspect_ratio="16:9", output_format="png")) for n, p in REFS]

SL, OBS, LAB = [R + "ref_slotin_1.png"], [R + "ref_observers_1.png"], [R + "env_lab_1.png"]
HA, UE, ST = [R + "ref_hachiko_1.png"], [R + "ref_ueno_1.png"], [R + "env_shibuya_1.png"]
SHOTS = [
    # SD1 Demon Core (1946 New Mexico; cool, tense light; blue flash only on the slip)
    ("D1", "veo", SL + LAB, "16:9 extreme close-up on a lab table: a man's hand (as in the character reference) holds a flat-head screwdriver wedged under the rim of a half-dome metal shell resting over a silver metal sphere, the shell almost closed around it. Tense, cool light, dark background.",
     "the screwdriver tip slips out, the shell drops onto the sphere and a bright blue flash of light fills the frame for a moment"),
    ("D2", "gen", LAB, "16:9 slow close-up of a single silver metal sphere the size of a grapefruit on a small stand on a lab table, a faint cold glint on its surface, dark room, ominous.",
     "very slow push in on the sphere, dust drifting through a beam of light"),
    ("D3", "gen", LAB, "16:9 wide establishing shot of a cluster of plain 1940s wooden laboratory buildings on a dry New Mexico mesa, pine trees, a dirt road, an army jeep, clear morning sky.",
     "slow aerial drift over the buildings, dust blowing on the road"),
    ("D4", "gen", SL + OBS + LAB, "16:9 medium-wide shot in the 1946 laboratory: the physicist (as in the character reference) stands at the metal table with the sphere, explaining, while seven colleagues (as in the observers reference) stand around the table watching.",
     "the physicist gestures while talking, colleagues lean in to watch"),
    ("D5", "gen", SL + LAB, "16:9 close-up of the physicist's hands (as in the character reference): his left hand lowers a half-dome metal shell over the silver sphere while his right hand holds a screwdriver blade in the narrow gap to keep the two apart. Concentration, cool light.",
     "the shell lowers slowly, the screwdriver holding the gap steady"),
    ("D6", "gen", SL + OBS + LAB, "16:9 medium shot: the physicist (as in the character reference) flinches back from the table, his hand flicking a half-dome metal shell off the sphere so it tumbles to the floor, colleagues behind him recoiling, a fading blue glow lighting their faces.",
     "the shell flips off the table and falls, everyone recoils, the blue glow fades"),
    ("D7", "gen", SL, "16:9 quiet medium shot of a 1946 hospital room in soft daylight: the physicist (as in the character reference) resting in a white hospital bed, eyes closed, calm, a vase of flowers on the bedside table. No visible injuries.",
     "curtain moving gently in the breeze, very slow push in"),
    ("D8", "gen", LAB, "16:9 medium shot at night in the 1945 laboratory: a young man in his twenties with short dark hair, alone at the table, stacking grey bricks around the silver sphere by lamplight; one brick slipping from his hand.",
     "his hand reaches with a brick, the brick slips and falls toward the sphere"),
    ("D9", "gen", LAB, "16:9 the silver metal sphere alone on its stand in a dark empty laboratory, a single shaft of light from a high window, long shadows, ominous and still.",
     "slow push in, dust drifting in the light"),
    # SH1 Hachiko (warm 1920s-30s Tokyo; seasons)
    ("H1", "veo", HA + ST, "16:9 medium shot at a 1920s Tokyo station entrance at dusk: a cream-white Akita dog (as in the reference) sits alone by the entrance, ears up, watching commuters stream out past him, a steam train at the platform behind.",
     "commuters walk past, the dog turns his head searching each face, steam drifting"),
    ("H2", "gen", HA + UE + ST, "16:9 medium shot, warm evening light: the professor (as in the character reference) steps out of the station and the young cream-white Akita (as in the reference) bounds up to greet him, tail wagging; he smiles and bends to pat him.",
     "the dog runs to him, he kneels and pats the dog, both happy"),
    ("H3", "gen", UE, "16:9 quiet shot of a 1925 university office: an empty wooden desk with a bowler hat and a leather briefcase on it, papers, round glasses folded on top, rain on the window, grey light. No people.",
     "rain running down the window, very slow push in on the hat"),
    ("H4", "gen", HA + ST, "16:9 the cream-white Akita (as in the reference) sits at the station entrance in evening light, watching the train doors as passengers step off and walk away, none of them stopping.",
     "passengers step off and walk away, the dog keeps watching, ears lowering slightly"),
    ("H5", "gen", HA + ST, "16:9 wide shot in winter: snow falling at the station entrance at night, the cream-white Akita (as in the reference), older and greyer around the muzzle, sits alone in the snow under a street lamp watching the station door.",
     "snow falling, the dog's breath steaming, a train passing behind"),
    ("H6", "gen", HA + ST, "16:9 medium shot: a 1920s station worker in a dark uniform and cap waves a broom to shoo the cream-white Akita (as in the reference) away from the entrance; the dog steps back but stays nearby. Not violent.",
     "the worker waves the broom, the dog backs away a few steps and sits again"),
    ("H7", "gen", HA + ST, "16:9 medium shot: commuters in 1930s clothes gather around the older cream-white Akita (as in the reference) at the station, a woman kneels to pet him, a man holds a folded newspaper with no readable text.",
     "people smiling and petting the dog, the dog's tail slowly wagging"),
    ("H8", "gen", HA + ST, "16:9 medium shot, spring 1934: a bronze statue of a sitting Akita dog on a stone pedestal outside the station, with a small crowd gathered, and the real older cream-white Akita (as in the reference) sitting beside the pedestal looking up at the crowd. No readable text.",
     "the crowd applauding softly, cherry petals drifting, the dog looking around"),
    ("H9", "gen", HA + ST, "16:9 quiet wide shot at night: the old cream-white Akita (as in the reference) lying peacefully by the station entrance under a street lamp, light snow, a last train lit up behind. Peaceful, no distress.",
     "light snow falling, the train slowly pulling away, the dog resting"),
]
kf = [dict(name=f"kf_{i}", model="fal-ai/nano-banana-2/edit", est_cost=0.08, images=r,
           params=dict(prompt=f"{p} Main subject centred so it survives a vertical 9:16 crop. {ART} {NOTXT}", num_images=1, aspect_ratio="16:9", output_format="png"))
      for i, k, r, p, m in SHOTS]
NEG = "blur, distortion, extra fingers, morphing face, text, watermark, flicker, extra limbs, modern objects"
clips = []
for i, k, r, p, m in SHOTS:
    mp = f"{m[0].upper()}{m[1:]}. Stylised 3D animated film, keep the exact character designs, materials and lighting, smooth natural animation."
    if k == "veo":
        clips.append(dict(name=i, model="fal-ai/veo3.1/fast/image-to-video", est_cost=0.40, image=REL + f"kf/kf_{i}_1.png", fit=[1920, 1080],
                          params=dict(prompt=mp, duration="4s", resolution="1080p", aspect_ratio="16:9", generate_audio=False, negative_prompt=NEG)))
    else:
        clips.append(dict(name=i, model="fal-ai/kling-video/v2.5-turbo/standard/image-to-video", est_cost=0.21, image=REL + f"kf/kf_{i}_1.png",
                          fit=[1920, 1080], params=dict(prompt=mp, duration="5", negative_prompt=NEG, cfg_scale=0.5)))
json.dump({"jobs": refs}, open(os.path.join(HERE, "refs/jobs_refs.json"), "w"), indent=1)
json.dump({"jobs": kf}, open(os.path.join(HERE, "kf/jobs_x2.json"), "w"), indent=1)
json.dump({"jobs": [c for c in clips if c["name"].startswith("D")]}, open(os.path.join(HERE, "clips/jobs_sd1.json"), "w"), indent=1)
json.dump({"jobs": [c for c in clips if c["name"].startswith("H")]}, open(os.path.join(HERE, "clips/jobs_sh1.json"), "w"), indent=1)
for n, L in (("refs", refs), ("kf", kf), ("clips", clips)):
    print(n, len(L), "$%.2f" % sum(j["est_cost"] for j in L))
