#!/usr/bin/env python3
"""Character-consistency test: SDXL + Lightning + IP-Adapter Plus Face (h94/IP-Adapter, Apache-2.0), CPU.

Uses one approved reference face per character and renders the character in new shots.
  SDXL_DIR=/tmp/claude-0/sdxl python3 production/engine/sdxl_ipadapter_test.py REF_THEO.jpg REF_MARA.jpg OUTDIR
"""
import os
import sys
import time

import torch
from diffusers import EulerDiscreteScheduler, StableDiffusionXLPipeline
from PIL import Image
from transformers import CLIPVisionModelWithProjection

D = os.environ.get("SDXL_DIR", "/tmp/claude-0/sdxl")
STYLE = "gouache painting, brush texture, amber lamp light, cool blue shadows, cinematic film still"
SHOTS = [
    ("theo", "t1_kitchen_wide", "wide shot, one man alone, round glasses, grey cardigan, sitting at small kitchen table at night, green notebook"),
    ("theo", "t2_hallway_profile", "medium shot, man in grey cardigan and round glasses listening at a closed bedroom door in a dark hallway"),
    ("theo", "t3_low_point", "man in grey cardigan and round glasses sitting on kitchen floor against cupboard at night, head in hands"),
    ("mara", "m1_window", "woman, auburn hair, mustard cardigan, writing in a green notebook by a rainy window at night"),
    ("mara", "m2_smile", "close-up, woman, auburn hair, mustard cardigan, tearful smile, warm lamp light"),
]


def main():
    refs = {"theo": Image.open(sys.argv[1]).convert("RGB"), "mara": Image.open(sys.argv[2]).convert("RGB")}
    out = sys.argv[3]
    os.makedirs(out, exist_ok=True)
    torch.set_num_threads(os.cpu_count() or 4)
    t0 = time.time()
    enc = CLIPVisionModelWithProjection.from_pretrained(os.path.join(D, "ipadapter", "models", "image_encoder"), torch_dtype=torch.bfloat16)
    pipe = StableDiffusionXLPipeline.from_pretrained(os.path.join(D, "base"), image_encoder=enc, torch_dtype=torch.bfloat16,
                                                     variant="fp16", use_safetensors=True)
    pipe.load_lora_weights(os.path.join(D, "lightning"), weight_name="sdxl_lightning_4step_lora.safetensors")
    pipe.fuse_lora()
    pipe.load_ip_adapter(os.path.join(D, "ipadapter"), subfolder="sdxl_models", weight_name="ip-adapter-plus-face_sdxl_vit-h.safetensors")
    pipe.set_ip_adapter_scale(0.6)
    pipe.scheduler = EulerDiscreteScheduler.from_config(pipe.scheduler.config, timestep_spacing="trailing")
    print(f"load {time.time() - t0:.0f}s", flush=True)
    for who, name, p in SHOTS:
        t = time.time()
        img = pipe(prompt=f"{p}, {STYLE}", ip_adapter_image=refs[who], num_inference_steps=4, guidance_scale=0,
                   width=1216, height=704, generator=torch.Generator().manual_seed(21)).images[0]
        img.save(os.path.join(out, f"{name}.png"))
        print(f"{name} {time.time() - t:.0f}s", flush=True)


if __name__ == "__main__":
    main()
