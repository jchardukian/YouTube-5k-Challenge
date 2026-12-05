#!/usr/bin/env python3
"""Short A animatic with REAL audio: narrator, character shouts and sound effects (ElevenLabs), placeholders for unmade scenes.

  python3 animatic_shortA_audio.py OUT.mp4

Audio plan:
- 0.0 s: warning bell. ~1.0 s: the lookout yells "Iceberg! Right ahead!". ~2.6 s: the narrator.
- Before "The wheel went hard over": the narration pauses for the officer's shout and the engine telegraph.
- Final line: distant cries carry across the water (heard after the sinking, as survivors described; never shown).
"""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf

import animatic_shortA as A
import captions_ass
from short_assemble import words_from_alignment

HERE = os.path.dirname(os.path.abspath(__file__))
AUD = os.path.join(A.P2, "audio")
SR = 48000


def load(name):
    T = tempfile.mkdtemp()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(AUD, name), "-ac", "1", "-ar", str(SR),
                    f"{T}/a.wav"], check=True)
    a, _ = sf.read(f"{T}/a.wav", dtype="float32")
    return a


def place(track, clip, t, gain=1.0):
    a = int(t * SR)
    n = min(len(clip), len(track) - a)
    if n > 0:
        track[a:a + n] += clip[:n] * gain


def main():
    out = sys.argv[1]
    T = tempfile.mkdtemp()
    narr = load("sA_narr.mp3")
    al = json.load(open(os.path.join(AUD, "sA_narr_alignment.json")))
    nw = words_from_alignment(al, 0.0)
    look = load("sA_lookout.mp3")
    lw = words_from_alignment(json.load(open(os.path.join(AUD, "sA_lookout_alignment.json"))), 1.0)
    off = load("sA_officer.mp3")
    ow_al = json.load(open(os.path.join(AUD, "sA_officer_alignment.json")))
    bell, tele, cries = load("sfx_bell.mp3"), load("sfx_telegraph.mp3"), load("sfx_cries.mp3")

    # split the narration before "The wheel" to insert the officer's shout
    lines = [l for l, _ in A.LINES[1:]]
    starts_idx, k = [], 0
    for l in lines:
        starts_idx.append(k)
        k += len(l.split())
    i_wheel = starts_idx[3]
    cut = nw[i_wheel]["s"] - 0.05
    pause = 0.25 + len(off) / SR + 0.35
    N0 = 2.6
    words = list(lw)
    for i, w in enumerate(nw):
        sh = N0 + (pause if i >= i_wheel else 0.0)
        words.append({"w": w["w"], "s": w["s"] + sh, "e": w["e"] + sh})
    t_off = N0 + cut + 0.25
    words += words_from_alignment(ow_al, t_off)
    words.sort(key=lambda w: w["s"])
    end_narr = nw[-1]["e"] + N0 + pause
    total = end_narr + 3.2

    voice = np.zeros(int((total + 1) * SR), np.float32)
    place(voice, look, 1.0, 1.0)
    c = int(cut * SR)
    place(voice, narr[:c], N0)
    place(voice, narr[c:], N0 + cut + pause)
    place(voice, off, t_off, 1.0)
    fx = np.zeros_like(voice)
    place(fx, bell, 0.0, 0.9)
    place(fx, tele, t_off + len(off) / SR - 0.2, 0.6)
    t_last = N0 + pause + nw[starts_idx[-1]]["s"]
    place(fx, cries, t_last - 0.3, 0.45)
    sf.write(f"{T}/voice.wav", voice, SR)
    sf.write(f"{T}/fx.wav", fx, SR)

    # visual segment boundaries follow the line starts (line 0 = the shout, from 0 s)
    bounds = [0.0]
    for j, si in enumerate(starts_idx):
        s = nw[si]["s"] + N0 + (pause if si >= i_wheel else 0.0)
        if j == 3:
            s = t_off - 0.1          # the bridge card starts with the officer's shout
        bounds.append(s - 0.1)
    bounds.append(total)
    bounds[1] = max(bounds[1], 2.5)
    bg = A.bg_plate()
    segs, foley = [], []
    for i, (_, vis) in enumerate(A.LINES):
        dur = bounds[i + 1] - bounds[i]
        seg = f"{T}/s{i}.mp4"
        if vis[0] == "card":
            A.card_frames(vis[1], dur, seg, bg)
        else:
            src = os.path.join(A.P2, vis[1])
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{vis[2]:.2f}", "-i", src, "-an", "-vf",
                            f"fps={A.FPS},tpad=stop_mode=clone:stop_duration=8", "-t", f"{dur:.3f}", "-c:v", "libx264",
                            "-crf", "20", "-pix_fmt", "yuv420p", seg], check=True)
            fz = os.path.join(A.P2, "plates", "foley_" + os.path.basename(vis[1]).replace(".mp4", "-sound.mp4"))
            foley.append((fz, vis[2], dur, bounds[i]))
        segs.append(seg)
    with open(f"{T}/list.txt", "w") as f:
        for s in segs:
            f.write(f"file '{s}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{T}/list.txt",
                    "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", f"{T}/pic.mp4"], check=True)
    open(f"{T}/cap.ass", "w").write(captions_ass.to_ass(words, A.W, A.H))
    subprocess.run([sys.executable, os.path.join(HERE, "score.py"), f"{T}/score.wav", str(int(total) + 2), "--seed", "42"],
                   check=True, capture_output=True)
    inputs = ["-i", f"{T}/pic.mp4", "-i", f"{T}/voice.wav", "-i", f"{T}/fx.wav", "-i", f"{T}/score.wav"]
    filt = ["[1:a]asplit=2[v1][v2]", "[3:a]volume=0.32,afade=t=in:st=2.0:d=1.5[m0]",
            "[m0][v1]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[m]", "[2:a]volume=1.0[x]"]
    labels = ["[v2]", "[x]", "[m]"]
    for k, (fz, ss, dd, at) in enumerate(foley):
        inputs += ["-ss", f"{ss:.2f}", "-t", f"{dd:.2f}", "-i", fz]
        filt.append(f"[{k + 4}:a]loudnorm=I=-26:TP=-6,adelay={int(at * 1000)}|{int(at * 1000)}[f{k}]")
        labels.append(f"[f{k}]")
    filt.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0[a]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex",
                    ";".join(filt) + f";[0:v]ass={T}/cap.ass:fontsdir={os.path.dirname(A.FB)}[v]", "-map", "[v]",
                    "-map", "[a]", "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                    "-t", f"{total:.2f}", f"{T}/mix.mp4"], check=True)
    sys.path.insert(0, HERE)
    from mastering import master
    I, tp = master(f"{T}/mix.mp4", out, target_lufs=-14.0, max_tp=-1.0)
    print(out, f"{total:.1f}s", f"{I:.1f} LUFS {tp:.1f} dBTP")
    subprocess.run(["rm", "-rf", T])


if __name__ == "__main__":
    main()
