#!/usr/bin/env python3
"""Run fal image-edit jobs (the key is attached by the environment's network secret; it is never read here).

  python3 production/engine/fal_edit.py JOBS.json OUTDIR

JOBS.json: {"model": "fal-ai/nano-banana-2/edit", "jobs": [{"name": "...", "prompt": "...", "refs": ["path.png", ...],
"n": 1}]}. Results are saved as OUTDIR/<name>_<i>.png. Every call is logged to OUTDIR/calls.log (name, images).
"""
import base64
import io
import json
import os
import sys
import urllib.request

from PIL import Image


def uri(path):
    im = Image.open(path).convert("RGB")
    b = io.BytesIO()
    im.save(b, "JPEG", quality=92)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def main():
    spec = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    model = spec.get("model", "fal-ai/nano-banana-2/edit")
    for job in spec["jobs"]:
        body = {"prompt": job["prompt"], "num_images": job.get("n", 1), "output_format": "png"}
        if job.get("refs"):
            body["image_urls"] = [uri(p) for p in job["refs"]]
        body.update(job.get("params", {}))
        jm = job.get("model", model)
        req = urllib.request.Request("https://fal.run/" + jm, data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=600) as r:
            res = json.load(r)
        for i, im in enumerate(res.get("images", [])):
            p = os.path.join(out, f"{job['name']}_{i + 1}.png")
            urllib.request.urlretrieve(im["url"], p)
            print(p)
        with open(os.path.join(out, "calls.log"), "a") as f:
            f.write(f"{jm}\t{job['name']}\t{len(res.get('images', []))}\n")


if __name__ == "__main__":
    main()
