#!/usr/bin/env python3
"""Assemble a finished vertical Short from an edit decision list (EDL).

  python3 short_assemble.py EDL.json OUT.mp4 [--no-foley] [--force-foley=K]

EDL.json:
{
  "narration": {"audio": "v1.mp3", "alignment": "v1_alignment.json", "start": 0.15},
  "shots": [
    {"clip": "M0.mp4", "in": 0.0, "dur": 2.6},                         # already 9:16
    {"clip": "M1.mp4", "in": 0.3, "dur": 3.0, "x0": 0.62},             # 16:9 master: tracked crop starting at x0
    {"clip": "M9.mp4", "in": 0.0, "dur": 4.0, "x0": 0.3, "pan": 0.75}, # scripted pan
    {"clip": "M8.mp4", "in": 0.5, "dur": 2.0, "x0": 0.5, "static": true}
  ],
  "hits": [{"t": 9.4, "kind": "pop"}],              # optional designed accents
  "foley_prompt": "...", "music_seed": 21
}
Pipeline: per-shot trim + reframe/upscale -> concat -> word captions (libass) -> MMAudio foley over the
finished picture (one call, ~$0.001/s) -> mix narration + foley + music (voice ducks music) -> loudnorm -14 LUFS.
"""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000


def run(cmd):
    subprocess.run(cmd, check=True)


def probe(path, entries):
    return subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", f"stream={entries}",
                           "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip().split(",")


def words_from_alignment(al, offset):
    ch, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    words, cur, s0 = [], "", None
    for c, s, e in zip(ch, st, en):
        if c.isspace():
            if cur:
                words.append({"w": cur, "s": s0 + offset, "e": last + offset})
            cur, s0 = "", None
            continue
        if s0 is None:
            s0 = s
        cur += c
        last = e
    if cur:
        words.append({"w": cur, "s": s0 + offset, "e": last + offset})
    return words


def replace_caption_phrases(words, rules):
    """EDL "caption_replace": [["eight meters", "8 M"], ...] shows spoken numbers as digits in the captions.
    Each phrase is matched case- and punctuation-insensitively and merged into one caption word."""
    norm = lambda w: w.lower().strip(".,?!:;\"'")
    for phrase, repl in rules:
        toks = phrase.lower().split()
        out, i = [], 0
        while i < len(words):
            if [norm(w["w"]) for w in words[i:i + len(toks)]] == toks:
                last = words[i + len(toks) - 1]
                tail = last["w"][len(last["w"].rstrip(".,?!:;")):]
                out.append({"w": repl + tail, "s": words[i]["s"], "e": last["e"]})
                i += len(toks)
            else:
                out.append(words[i])
                i += 1
        words = out
    return words


def main():
    edl_path, out = sys.argv[1], sys.argv[2]
    edl = json.load(open(edl_path))
    base = os.path.dirname(os.path.abspath(edl_path))
    P = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
    W = tempfile.mkdtemp(prefix="short_")
    parts = []
    for i, sh in enumerate(edl["shots"]):
        src = P(sh["clip"])
        cut = f"{W}/cut{i}.mp4"
        vf = ["-vf", sh["vf"]] if sh.get("vf") else []  # per-shot grade, e.g. colour-cast fix
        run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(sh.get("in", 0)), "-t", str(sh["dur"]), "-i", src,
             "-an"] + vf + ["-c:v", "libx264", "-crf", "14", cut])
        w, h = map(int, probe(cut, "width,height"))
        part = f"{W}/part{i}.mp4"
        if w > h:  # 16:9 master -> vertical
            args = [sys.executable, os.path.join(HERE, "reframe.py"), cut, part, "--x0", str(sh.get("x0", 0.5))]
            if sh.get("static"):
                args.append("--static")
            if "pan" in sh:
                args += ["--pan", str(sh["pan"])]
            subprocess.run(args, check=True, capture_output=True)
        else:
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", cut, "-vf",
                 "scale=1080:1920:flags=lanczos,unsharp=5:5:0.6:5:5:0.0", "-c:v", "libx264", "-crf", "14", part])
        parts.append(part)
    n = len(parts)
    chain = "".join(f"[{i}:v]fps=30,setsar=1,format=yuv420p[v{i}];" for i in range(n))
    chain += "".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[v]"
    run(["ffmpeg", "-y", "-loglevel", "error"] + sum([["-i", p] for p in parts], []) +
        ["-filter_complex", chain, "-map", "[v]", "-c:v", "libx264", "-crf", "14", f"{W}/picture.mp4"])
    total = sum(s["dur"] for s in edl["shots"])

    # narration + captions
    nar = edl["narration"]
    off = nar.get("start", 0.0)
    words = words_from_alignment(json.load(open(P(nar["alignment"]))), off)
    words = replace_caption_phrases(words, edl.get("caption_replace", []))
    json.dump(words, open(f"{W}/words.json", "w"))
    subprocess.run([sys.executable, os.path.join(HERE, "captions_ass.py"), f"{W}/words.json", f"{W}/cap.ass"],
                   check=True, capture_output=True)
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", P(nar["audio"]), "-ac", "1", "-ar", str(SR), f"{W}/vo_raw.wav"])
    vo, _ = sf.read(f"{W}/vo_raw.wav", dtype="float32")
    voice = np.zeros(int((total + 0.5) * SR), np.float32)
    s0 = int(off * SR)
    voice[s0:s0 + len(vo)] = vo[:len(voice) - s0]
    sf.write(f"{W}/voice.wav", voice, SR)

    # designed accents
    fx = np.zeros_like(voice)
    t = np.arange(int(0.5 * SR)) / SR
    rng = np.random.default_rng(3)
    kinds = {
        "pop": (0.5 * rng.standard_normal(len(t)) * np.exp(-t * 60)).astype(np.float32),
        "whoosh": (0.25 * rng.standard_normal(len(t)) * np.sin(np.pi * t / 0.5) ** 2).astype(np.float32),
        "sting": (0.22 * (np.sin(2 * np.pi * 660 * t) + np.sin(2 * np.pi * 990 * t)) * np.exp(-t * 5)).astype(np.float32),
        "boom": (0.6 * np.sin(2 * np.pi * (70 - 40 * t) * t) * np.exp(-t * 7)).astype(np.float32),
    }
    for ev in edl.get("audio", []):  # designed SFX files at absolute times
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", P(ev["file"]), "-ac", "1", "-ar", str(SR), f"{W}/ev.wav"])
        c, _ = sf.read(f"{W}/ev.wav", dtype="float32")
        a = int(ev["t"] * SR)
        fx[a:a + len(c)] += c[:max(0, len(fx) - a)] * ev.get("gain", 1.0)
    # Owner 2026-12-16: a whoosh on every cut is annoying. Keep at most 2 per Short (the first cut after the hook
    # and the cut nearest the payoff at ~2/3), quieter; every other whoosh is dropped. Other accents are untouched.
    hits = edl.get("hits", [])
    wh = [h for h in hits if h["kind"] == "whoosh"]
    if len(wh) > 2:
        keep = {id(wh[0]), id(min(wh[1:], key=lambda h: abs(h["t"] - 0.66 * total)))}
        wh = [h for h in wh if id(h) in keep]
    hits = [h for h in hits if h["kind"] != "whoosh"] + [dict(h, gain=min(h.get("gain", 1.0), 0.4)) for h in wh]
    for hit in hits:
        c = kinds[hit["kind"]] * hit.get("gain", 1.0)
        a = int(hit["t"] * SR)
        fx[a:a + len(c)] += c[:max(0, len(fx) - a)]
    sf.write(f"{W}/fx.wav", fx, SR)

    # foley from the finished picture (MMAudio v2 on fal; logged in the EDL folder's ledger)
    foley = f"{W}/foley.wav"
    if "--no-foley" not in sys.argv and edl.get("foley_prompt"):
        # MMAudio takes <= 30 s per request: split at cut boundaries into chunks of <= 28 s
        bounds, acc = [0.0], 0.0
        for sh in edl["shots"]:
            acc += sh["dur"]
            if acc - bounds[-1] > 28:
                bounds.append(acc - sh["dur"])
        bounds.append(total)
        fdir = os.path.join(base, "foley")
        os.makedirs(fdir, exist_ok=True)
        tag = os.path.splitext(os.path.basename(out))[0]
        pieces = []
        for k in range(len(bounds) - 1):
            a, b = bounds[k], bounds[k + 1]
            small = f"{W}/small{k}.mp4"
            run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", f"{W}/picture.mp4",
                 "-vf", "scale=360:-2", "-c:v", "libx264", "-crf", "28", small])
            name = f"foley_{tag}_{k}"
            jobs = {"jobs": [{"name": name, "model": "fal-ai/mmaudio-v2", "est_cost": round(0.001 * (b - a) + 0.005, 3),
                              "files": {"video_url": small},
                              "params": {"prompt": edl["foley_prompt"], "negative_prompt": "music, speech, voices, singing",
                                         "duration": round(b - a, 2), "num_steps": 25}}]}
            json.dump(jobs, open(f"{W}/fj{k}.json", "w"))
            force = ["--force", name] if f"--force-foley={k}" in sys.argv else []  # re-run a chunk whose call dropped (may be billed)
            fv = os.path.join(fdir, name + ".mp4")
            if not os.path.exists(fv) or force:  # a chunk already made for this Short is reused: rebuilds cost $0
                subprocess.run([sys.executable, os.path.join(HERE, "fal_gen.py"), "run", f"{W}/fj{k}.json", fdir] + force,
                               check=True)
            if not os.path.exists(fv):
                raise SystemExit(f"foley chunk {k} failed; see {fdir}/ledger.jsonl")
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", fv, "-vn", "-ac", "1", "-ar", str(SR), f"{W}/f{k}.wav"])
            seg, _ = sf.read(f"{W}/f{k}.wav", dtype="float32")
            pieces.append(seg[:int((b - a) * SR)])
        fa = np.zeros_like(voice)
        pos = 0
        for seg in pieces:  # 30 ms crossfade-free butt joins at picture cuts
            fa[pos:pos + len(seg)] = seg[:len(fa) - pos]
            pos += len(seg)
        sf.write(foley, fa, SR)
    else:
        sf.write(foley, np.zeros_like(voice), SR)

    subprocess.run([sys.executable, os.path.join(HERE, "score.py"), f"{W}/score.wav", str(int(total) + 2), "--seed",
                    str(edl.get("music_seed", 21))], check=True, capture_output=True)
    fontsdir = os.path.dirname(subprocess.run(["fc-match", "-f", "%{file}", "Inter:style=Black"], capture_output=True,
                                              text=True).stdout)
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{W}/picture.mp4", "-i", f"{W}/voice.wav", "-i", f"{W}/fx.wav",
         "-i", foley, "-i", f"{W}/score.wav", "-filter_complex",
         f"[0:v]ass={W}/cap.ass:fontsdir={fontsdir}[v];"
         "[1:a]asplit=2[v1][v2];[4:a]volume=0.35[m];[m][v1]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[md];"
         "[3:a]loudnorm=I=-30:TP=-6,volume=1.0[fo];"
         "[v2][2:a][fo][md]amix=inputs=4:normalize=0,loudnorm=I=-14:TP=-1.5[a]",
         "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.2f}", f"{W}/mix.mp4"])
    sys.path.insert(0, HERE)
    from mastering import master
    I, tp = master(f"{W}/mix.mp4", out, target_lufs=-14.0, max_tp=-1.0)
    print(f"master: {I:.1f} LUFS, {tp:.1f} dBTP")
    json.dump(words, open(os.path.splitext(out)[0] + "_words.json", "w"))
    subprocess.run(["cp", f"{W}/cap.ass", os.path.splitext(out)[0] + ".ass"])
    subprocess.run(["rm", "-rf", W])
    print(out, f"{total:.1f}s")


if __name__ == "__main__":
    main()
