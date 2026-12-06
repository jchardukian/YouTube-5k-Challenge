#!/usr/bin/env python3
"""Build keyframe (kf/jobs_p3.json) and clip (clips/jobs_p3.json) job lists for fal_gen.py from storyboard_p3.py.

  python3 production/pilots/P3-pompeii/make_jobs_p3.py
"""
import importlib.util
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("sb", os.path.join(HERE, "storyboard_p3.py"))
SB = importlib.util.module_from_spec(spec)
spec.loader.exec_module(SB)
REL = "production/pilots/P3-pompeii/"
STYLE = ("Stylised 3D animated-film still in exactly the art style of the references (sculpted characters, soft rounded forms, "
         "matte clay-like skin, painterly textures, cinematic lighting with soft global illumination, gentle depth of field). "
         "Keep each character's face, hair and clothing exactly as in the character references. Period-accurate Roman 79 AD, "
         "no modern objects. Main action and faces inside the central third of the frame. No text, no labels, no logos, no borders.")
GRADE = {"P3_01_cold": "Warm afternoon sunlight turning ominous.", "P3_02_town": "Warm, bright, cheerful morning light.",
         "P3_03_quake": "Warm, calm daylight.", "P3_04_cloud": "Light dimming to a brown-grey dusk under the ash cloud.",
         "P3_05_night": "Dark night, torchlight and a distant red glow, falling grey pumice.",
         "P3_06_morning": "Murky grey-brown dawn light, ash-filled air.", "P3_07_after": "Soft natural daylight.",
         "P3_08_close": "Grey-orange dusk light."}
NEG = "blur, distortion, extra fingers, morphing face, text, watermark, flicker, extra people, modern objects"
kf, clips = [], []
for seg, _, items in SB.SEGMENTS:
    for s in items:
        if s["kind"] not in ("gen", "veo"):
            continue
        refs = s["refs"] or [REL + "refs/env_street_1.png"]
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
json.dump({"jobs": kf}, open(os.path.join(HERE, "kf/jobs_p3.json"), "w"), indent=1)
json.dump({"jobs": clips}, open(os.path.join(HERE, "clips/jobs_p3.json"), "w"), indent=1)
print(len(kf), "keyframes $%.2f" % sum(j["est_cost"] for j in kf), "|", len(clips), "clips $%.2f" % sum(j["est_cost"] for j in clips))
