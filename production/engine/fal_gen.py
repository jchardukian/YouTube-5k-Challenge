#!/usr/bin/env python3
"""fal video/image generation with a spend ledger, duplicate-request guard and queue support.

The API key is attached by the environment's network secret; this script never reads or prints it.

  python3 fal_gen.py run JOBS.json OUTDIR [--mode sync|queue] [--force NAME]
  python3 fal_gen.py resume OUTDIR          # queue mode: poll/fetch every submitted-but-unfinished request
  python3 fal_gen.py ledger OUTDIR          # print ledger summary (attempts, outcomes, estimated cost)

JOBS.json: {"jobs": [{"name": "veo_c1", "model": "fal-ai/veo3.1/image-to-video", "est_cost": 0.80,
             "image": "path.png", "image_field": "image_url", "fit": [720, 1280], "params": {...}}]}

Ledger: OUTDIR/ledger.jsonl, one event per line (submitted / completed / failed / timeout_maybe_billed).
Rules enforced:
  * A job whose payload hash already has a 'completed' event is skipped (output reused).
  * A job with a 'submitted' (queue) event is never resubmitted: it is polled by request_id instead.
  * A job with a 'timeout_maybe_billed' event is NOT resubmitted unless --force NAME is given, because the
    original call may have completed and been charged. Check the fal dashboard first.
  * Queue mode needs the network secret for queue.fal.run; sync mode is cut at about 300 s on this network.
"""
import base64
import hashlib
import io
import json
import os
import sys
import time
import urllib.error
import urllib.request

from PIL import Image

SYNC = "https://fal.run/"
QUEUE = "https://queue.fal.run/"


def data_uri(path, fit=None):
    im = Image.open(path).convert("RGB")
    if fit:  # cover-crop to the exact target frame
        w, h = fit
        s = max(w / im.width, h / im.height)
        im = im.resize((round(im.width * s + 0.5), round(im.height * s + 0.5)), Image.LANCZOS)
        x, y = (im.width - w) // 2, (im.height - h) // 2
        im = im.crop((x, y, x + w, y + h))
    b = io.BytesIO()
    im.save(b, "JPEG", quality=93)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def body_for(job):
    body = dict(job.get("params", {}))
    for field, key in ((job.get("image_field", "image_url"), "image"), (job.get("end_field", "end_image_url"), "end_image")):
        if job.get(key):
            body[field] = data_uri(job[key], job.get("fit"))
    for field, path in job.get("files", {}).items():  # raw files (video/audio) sent as data URIs
        mime = {".mp4": "video/mp4", ".wav": "audio/wav", ".mp3": "audio/mpeg"}.get(os.path.splitext(path)[1], "application/octet-stream")
        body[field] = f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()
    if job.get("images"):
        body[job.get("images_field", "image_urls")] = [data_uri(p) for p in job["images"]]
    return body


def phash(model, body):
    return hashlib.sha256((model + json.dumps(body, sort_keys=True)).encode()).hexdigest()[:16]


def log(out, **ev):
    ev["ts"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    with open(os.path.join(out, "ledger.jsonl"), "a") as f:
        f.write(json.dumps(ev) + "\n")


def events(out):
    p = os.path.join(out, "ledger.jsonl")
    return [json.loads(l) for l in open(p)] if os.path.exists(p) else []


def http(url, body=None, timeout=330):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"},
                                 method="POST" if data is not None else "GET")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def save_outputs(out, name, res):
    paths = []
    vids = [res["video"]] if isinstance(res.get("video"), dict) else res.get("videos", [])
    for i, v in enumerate(vids):
        p = os.path.join(out, f"{name}.mp4" if i == 0 else f"{name}_{i + 1}.mp4")
        urllib.request.urlretrieve(v["url"], p)
        paths.append(p)
    for key, ext in (("audio", "wav"), ("audio_file", "wav")):
        if isinstance(res.get(key), dict) and res[key].get("url"):
            ext = os.path.splitext(res[key]["url"])[1] or "." + ext
            p = os.path.join(out, f"{name}{ext}")
            urllib.request.urlretrieve(res[key]["url"], p)
            paths.append(p)
    for i, im in enumerate(res.get("images", [])):
        p = os.path.join(out, f"{name}_{i + 1}.png")
        urllib.request.urlretrieve(im["url"], p)
        paths.append(p)
    return paths


def run_job(job, out, mode, force):
    name, model = job["name"], job["model"]
    body = body_for(job)
    h = phash(model, body)
    prior = [e for e in events(out) if e.get("name") == name and e.get("hash") == h]
    if any(e["event"] == "completed" for e in prior):
        print(f"{name}: already completed, skipping")
        return
    if any(e["event"] == "submitted" for e in prior) and not any(e["event"] in ("completed", "failed") for e in prior):
        print(f"{name}: already submitted to the queue; use 'resume' instead of resubmitting")
        return
    if any(e["event"] == "timeout_maybe_billed" for e in prior) and name not in force:
        print(f"{name}: an earlier call timed out and may have been billed; not resubmitting without --force {name}")
        return
    est = job.get("est_cost")
    t0 = time.time()
    if mode == "queue":
        r = http(QUEUE + model, body, timeout=60)
        log(out, event="submitted", name=name, model=model, hash=h, est_cost=est, request_id=r["request_id"],
            status_url=r.get("status_url"), response_url=r.get("response_url"))
        print(f"{name}: queued {r['request_id']}")
        return
    try:
        res = http(SYNC + model, body)
    except urllib.error.HTTPError as e:
        msg = e.read().decode(errors="ignore")[:300]
        billed = e.code in (502, 504)
        log(out, event="timeout_maybe_billed" if billed else "failed", name=name, model=model, hash=h,
            est_cost=est if billed else 0, http=e.code, detail=msg, secs=round(time.time() - t0))
        print(f"{name}: HTTP {e.code} after {round(time.time() - t0)} s {msg[:120]}")
        return
    except Exception as e:  # socket timeout: the job may still finish and bill
        log(out, event="timeout_maybe_billed", name=name, model=model, hash=h, est_cost=est,
            detail=type(e).__name__, secs=round(time.time() - t0))
        print(f"{name}: {type(e).__name__} after {round(time.time() - t0)} s (may be billed)")
        return
    paths = save_outputs(out, name, res)
    log(out, event="completed", name=name, model=model, hash=h, est_cost=est, secs=round(time.time() - t0),
        outputs=paths, seed=res.get("seed"))
    print(f"{name}: ok {round(time.time() - t0)} s -> {paths}")


def resume(out, wait=900):
    evs = events(out)
    done = {e["request_id"] for e in evs if e.get("request_id") and e["event"] in ("completed", "failed")}
    pending = [e for e in evs if e["event"] == "submitted" and e["request_id"] not in done]
    for e in pending:
        t0 = time.time()
        while True:
            st = http(e["status_url"], timeout=60)
            if st.get("status") == "COMPLETED":
                break
            if time.time() - t0 > wait:
                print(f"{e['name']}: still {st.get('status')}, resume later")
                break
            time.sleep(10)
        if st.get("status") != "COMPLETED":
            continue
        try:
            res = http(e["response_url"], timeout=120)
        except urllib.error.HTTPError as err:
            log(out, event="failed", name=e["name"], model=e["model"], hash=e["hash"], request_id=e["request_id"],
                est_cost=0, http=err.code, detail=err.read().decode(errors="ignore")[:300])
            print(f"{e['name']}: failed {err.code}")
            continue
        paths = save_outputs(out, e["name"], res)
        log(out, event="completed", name=e["name"], model=e["model"], hash=e["hash"], request_id=e["request_id"],
            est_cost=e.get("est_cost"), outputs=paths, seed=res.get("seed"))
        print(f"{e['name']}: completed -> {paths}")


def summary(out):
    evs = events(out)
    spent = sum(e.get("est_cost") or 0 for e in evs if e["event"] == "completed")
    maybe = sum(e.get("est_cost") or 0 for e in evs if e["event"] == "timeout_maybe_billed")
    for e in evs:
        print(e["ts"], e["event"], e["name"], e["model"], e.get("est_cost"), e.get("secs", ""))
    print(f"completed est ${spent:.2f}; possibly billed timeouts ${maybe:.2f}")


def main():
    cmd, out = sys.argv[1], sys.argv[3] if sys.argv[1] == "run" else sys.argv[2]
    os.makedirs(out, exist_ok=True)
    if cmd == "run":
        args = sys.argv[4:]
        mode = args[args.index("--mode") + 1] if "--mode" in args else "sync"
        force = {args[i + 1] for i, a in enumerate(args) if a == "--force"}
        only = {args[i + 1] for i, a in enumerate(args) if a == "--only"}
        for job in json.load(open(sys.argv[2]))["jobs"]:
            if not only or job["name"] in only:
                run_job(job, out, mode, force)
    elif cmd == "resume":
        resume(out)
    else:
        summary(out)


if __name__ == "__main__":
    main()
