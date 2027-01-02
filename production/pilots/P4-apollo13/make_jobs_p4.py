#!/usr/bin/env python3
"""Build keyframe (kf/jobs_p4.json) and clip (clips/jobs_p4.json) job lists for fal_gen.py from storyboard_p4.py.

  python3 production/pilots/P4-apollo13/make_jobs_p4.py
"""
import importlib.util
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("sb", os.path.join(HERE, "storyboard_p4.py"))
SB = importlib.util.module_from_spec(spec)
spec.loader.exec_module(SB)
REL = "production/pilots/P4-apollo13/"
STYLE = ("Stylised 3D animated-film still in exactly the art style of the references (sculpted characters, soft rounded forms, "
         "matte clay-like skin, painterly textures, cinematic lighting with soft global illumination, gentle depth of field). "
         "Keep each character's face, hair and clothing exactly as in the character references. Period-accurate 1970 NASA Apollo era, no modern objects, no readable text, no logos or flags, "
         "no modern objects. Main action and faces inside the central third of the frame. No text, no labels, no logos, no borders.")
GRADE = {"P4_01_cold": "Harsh contrast, black space, amber alarm light.", "P4_02_quiet": "Warm, relaxed, ordinary light.",
         "P4_03_bang_a": "Calm cabin light suddenly disturbed.", "P4_04_bang_b": "Tense, cool light, harsh sun in space.",
         "P4_05_lifeboat": "Dim, cold blue light, condensation, everything powered down.", "P4_06_air": "Dim, stuffy, tired light.",
         "P4_07_home": "Stark sunlight on grey moon and black space.", "P4_08_reentry": "Tension giving way to bright Pacific daylight.",
         "P4_09_close": "Soft warm dusk light."}
NEG = "blur, distortion, extra fingers, morphing face, text, watermark, flicker, extra people, modern objects"
kf, clips = [], []
for seg, _, items in SB.SEGMENTS:
    for s in items:
        if s["kind"] not in ("gen", "veo"):
            continue
        refs = s["refs"] or [REL + "refs/env_stack_1.png"]
        kf.append(dict(name=f"kf_{s['id']}", model="fal-ai/nano-banana-2/edit", est_cost=0.08, images=refs,
                       params=dict(prompt=f"{s['prompt']} {GRADE[seg]} {STYLE}", num_images=1, aspect_ratio="16:9", output_format="png")))
        mp = f"{s['motion'][0].upper()}{s['motion'][1:]}. Stylised 3D animated film, keep the exact character designs, materials and lighting, smooth natural character animation."
        if s["kind"] == "veo":
            clips.append(dict(name=s["id"], model="fal-ai/veo3.1/fast/image-to-video", est_cost=0.40, image=REL + f"kf/kf_{s['id']}_1.png",
                              fit=[1920, 1080], params=dict(prompt=mp, duration="4s", resolution="1080p", aspect_ratio="16:9",
                                                            generate_audio=False, negative_prompt=NEG)))
        else:
            clips.append(dict(name=s["id"], model="fal-ai/kling-video/v2.5-turbo/standard/image-to-video", est_cost=0.21,
                              image=REL + f"kf/kf_{s['id']}_1.png", fit=[1920, 1080],
                              params=dict(prompt=mp, duration="5", negative_prompt=NEG, cfg_scale=0.5)))
json.dump({"jobs": kf}, open(os.path.join(HERE, "kf/jobs_p4.json"), "w"), indent=1)
json.dump({"jobs": clips}, open(os.path.join(HERE, "clips/jobs_p4.json"), "w"), indent=1)
print(len(kf), "keyframes $%.2f" % sum(j["est_cost"] for j in kf), "|", len(clips), "clips $%.2f" % sum(j["est_cost"] for j in clips))
