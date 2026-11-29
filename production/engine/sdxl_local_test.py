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
STYLE = "gouache painting, brush texture, amber lamp light, cool blue shadows, cinematic film still"
NEG = "photo, 3d render, cgi, anime, chibi, text, watermark, logo, deformed hands, extra fingers, blurry face, flat vector"
PROMPTS = {
    "k1_kitchen_wide": "wide shot, one man alone, forties, round glasses, grey cardigan, sitting at small kitchen table at night, green notebook under hanging lamp",
    "k2_theo_closeup": "close-up, tired man, forties, round glasses, dark hair greying at temples, grey cardigan, guilty eyes, holding open notebook",
    "k3_mara_doorway": "woman, late thirties, shoulder-length auburn hair, mustard cardigan, standing in dark hallway doorway, half in shadow, calm knowing look",
    "k4_otto_stairs": "old man, seventies, white beard, brown wool coat, sitting alone on apartment stairwell steps at night, holding a letter, sad",
    "k5_couple_table": "man with round glasses, grey cardigan, and auburn-haired woman, mustard cardigan, sitting across kitchen table, holding hands, tearful smile",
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
