#!/usr/bin/env python3
"""Free local image-generation test for the A1 "Lamplight Gouache" keyframes (CPU only).

Models (commercial use permitted under CreativeML Open RAIL++-M, subject to its use restrictions):
  - stabilityai/stable-diffusion-xl-base-1.0 (fp16 weights, run in bfloat16 on CPU)
  - ByteDance/SDXL-Lightning 4-step LoRA
Weights live in $SDXL_DIR (base/, lightning/), outside git.

  SDXL_DIR=/tmp/claude-0/sdxl python3 production/engine/sdxl_local_test.py OUTDIR [WIDTH HEIGHT]
"""
import os
import sys
import time

import torch
from diffusers import EulerDiscreteScheduler, StableDiffusionXLPipeline

D = os.environ.get("SDXL_DIR", "/tmp/claude-0/sdxl")
STYLE = ("cinematic gouache painting, visible brush texture, expressive adult characters with clear readable faces, "
         "detailed painted domestic interior, warm amber lamp light against cool blue shadows, soft rim light, "
         "film still composition, rich muted palette")
NEG = "photo, 3d render, cgi, anime, chibi, text, watermark, logo, deformed hands, extra fingers, blurry face, flat vector"
PROMPTS = {
    "k1_kitchen_wide": "a tall thin man in his forties with round glasses and a grey cardigan sits alone at a small kitchen table at night, "
                       "a green cloth notebook in front of him under a hanging lamp, window with city lights behind, wide shot",
    "k2_theo_closeup": "close-up portrait of a tired man in his forties with round glasses, short dark hair greying at the temples, "
                       "guilt in his eyes, lamp light reflecting in his lenses, holding an open notebook",
    "k3_mara_doorway": "a woman in her late thirties with shoulder-length auburn hair and a mustard knitted cardigan stands in a dark hallway doorway, "
                       "half in shadow, calm knowing expression, watching",
}


def main():
    out = sys.argv[1]
    w, h = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (1216, 704)
    os.makedirs(out, exist_ok=True)
    torch.set_num_threads(os.cpu_count() or 4)
    t0 = time.time()
    pipe = StableDiffusionXLPipeline.from_pretrained(os.path.join(D, "base"), torch_dtype=torch.bfloat16, variant="fp16",
                                                     use_safetensors=True)
    pipe.load_lora_weights(os.path.join(D, "lightning"), weight_name="sdxl_lightning_4step_lora.safetensors")
    pipe.fuse_lora()
    pipe.scheduler = EulerDiscreteScheduler.from_config(pipe.scheduler.config, timestep_spacing="trailing")
    print(f"load {time.time() - t0:.0f}s", flush=True)
    for name, p in PROMPTS.items():
        t = time.time()
        img = pipe(prompt=f"{p}, {STYLE}", negative_prompt=NEG, num_inference_steps=4, guidance_scale=0,
                   width=w, height=h, generator=torch.Generator().manual_seed(11)).images[0]
        img.save(os.path.join(out, f"{name}.png"))
        print(f"{name} {time.time() - t:.0f}s", flush=True)


if __name__ == "__main__":
    main()
