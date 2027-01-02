#!/usr/bin/env python3
"""Batch keyframes with SDXL + Lightning, optionally conditioned on a character reference via IP-Adapter Plus Face.

  SDXL_DIR=/tmp/claude-0/sdxl python3 production/engine/sdxl_frames.py JOBS.json OUTDIR

JOBS.json: {"ref": "path/or/null", "ip_scale": 0.45, "width": 1216, "height": 704,
            "jobs": [{"name": "...", "prompt": "...", "seed": 1, "use_ref": true}, ...]}
Prompts must stay under ~70 CLIP tokens (SDXL truncates at 77).
"""
import json
import os
import sys
import time

import torch
from diffusers import EulerDiscreteScheduler, StableDiffusionXLPipeline
from PIL import Image
from transformers import CLIPVisionModelWithProjection

D = os.environ.get("SDXL_DIR", "/tmp/claude-0/sdxl")


def main():
    spec = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    torch.set_num_threads(os.cpu_count() or 4)
    ref = spec.get("ref")
    kw = {}
    if ref:
        kw["image_encoder"] = CLIPVisionModelWithProjection.from_pretrained(
            os.path.join(D, "ipadapter", "models", "image_encoder"), torch_dtype=torch.bfloat16)
    pipe = StableDiffusionXLPipeline.from_pretrained(os.path.join(D, "base"), torch_dtype=torch.bfloat16, variant="fp16",
                                                     use_safetensors=True, **kw)
    pipe.load_lora_weights(os.path.join(D, "lightning"), weight_name="sdxl_lightning_4step_lora.safetensors")
    pipe.fuse_lora()
    if ref:
        pipe.load_ip_adapter(os.path.join(D, "ipadapter"), subfolder="sdxl_models",
                             weight_name="ip-adapter-plus-face_sdxl_vit-h.safetensors")
        ref_img = Image.open(ref).convert("RGB")
    pipe.scheduler = EulerDiscreteScheduler.from_config(pipe.scheduler.config, timestep_spacing="trailing")
    for j in spec["jobs"]:
        t = time.time()
        args = dict(prompt=j["prompt"], num_inference_steps=4, guidance_scale=0,
                    width=j.get("width", spec.get("width", 1216)), height=j.get("height", spec.get("height", 704)),
                    generator=torch.Generator().manual_seed(j.get("seed", 1)))
        if ref:
            pipe.set_ip_adapter_scale(spec.get("ip_scale", 0.45) if j.get("use_ref", True) else 0.0)
            args["ip_adapter_image"] = ref_img
        pipe(**args).images[0].save(os.path.join(out, j["name"] + ".png"))
        print(j["name"], f"{time.time() - t:.0f}s", flush=True)


if __name__ == "__main__":
    main()
