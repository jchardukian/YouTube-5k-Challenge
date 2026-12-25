#!/usr/bin/env python3
"""DRAFT animatic of P2 Short A, "Why the Titanic Couldn't Turn in Time" (vertical, $0, not for upload).

  python3 animatic_shortA.py OUT.mp4

- Scenes that need paid generation are shown as labelled placeholder cards over our night-sea plate.
- Narration is shown as burned-in word captions at an estimated speaking pace (no voice recorded yet).
- Audio: original score plus the inserts' foley under their segments.
"""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import captions_ass

HERE = os.path.dirname(os.path.abspath(__file__))
P2 = os.path.join(HERE, "../pilots/P2-titanic")
W, H, FPS = 1080, 1920, 30
FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
FBold = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
GOLD, CREAM = (255, 196, 58), (248, 240, 224)

# (narration line, visual) ; visual = ("card", text) or ("clip", file, in_s)
LINES = [
    # cold open, frame 1: the warning bell (3 strikes) and the lookout's documented shout, before any narration
    ("ICEBERG, RIGHT AHEAD!",
     ("card", "FRAME 1, CROW'S NEST: the lookout\nhammers the bell three times and\nYELLS into the phone, breath fogging.\nA dark shape fills the sea ahead.")),
    ("This ship saw the iceberg. Why couldn't she miss it?",
     ("card", "CLOSE-UP: the lookout's eyes widen.\nA pale iceberg is reflected in them.")),
    ("It was a flat-calm, moonless night, with no waves breaking at the iceberg's base, so the lookouts spotted it late.",
     ("card", "WIDE: the iceberg looms out of\nflat black water. No surf at its base,\nno moon. Officers rush to the rail.")),
    ("She was moving at about twenty-two knots.",
     ("clip", "prog/turning-v1-vertical.mp4", 0.0)),
    ("The wheel went hard over,",
     ("card", "THE BRIDGE: the officer SHOUTS\nthe order to turn hard. The\nquartermaster spins the wheel;\nthe engine telegraph rings.")),
    ("but a ship nearly nine hundred feet long turns slowly. Seconds later, the ice scraped along her side, below the waterline.",
     ("clip", "prog/turning-v1-vertical.mp4", 4.4)),
    ("The British inquiry blamed excessive speed. But it was a combination: speed, darkness, a calm sea, and a ship that simply couldn't turn fast enough.",
     ("card", "BELOW THE WATERLINE:\nice grinding along the hull plates,\nseams opening, water bursting in.\n\nThen: the 1912 inquiry report,\n\"excessive speed\".")),
    ("Two hours and forty minutes later, the Titanic was gone.",
     ("clip", "prog/flooding-v3-vertical.mp4", 11.0)),
]
SEC_PER_WORD, GAP = 0.36, 0.25


def bg_plate():
    im = Image.open(os.path.join(P2, "plates/flood_bg_a_1.png")).convert("RGB")
    s = H / im.height
    im = im.resize((int(im.width * s), H), Image.LANCZOS)
    x = (im.width - W) // 2
    return im.crop((x, 0, x + W, H)).filter(ImageFilter.GaussianBlur(6))


def card_frames(text, dur, path, bg):
    f_small = ImageFont.truetype(FB, 34)
    f_text = ImageFont.truetype(FBold, 44)
    n = int(round(dur * FPS))
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", path],
                         stdin=subprocess.PIPE)
    for k in range(n):
        z = 1.0 + 0.05 * k / max(1, n - 1)
        cw, ch = int(W / z), int(H / z)
        img = bg.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H))
        img = Image.fromarray((np.asarray(img).astype(np.float32) * 0.6).astype(np.uint8))
        d = ImageDraw.Draw(img, "RGBA")
        x0, y0, x1, y1 = 90, int(H * 0.26), W - 90, int(H * 0.62)
        d.rectangle((x0, y0, x1, y1), fill=(8, 12, 24, 170))
        for x in range(x0, x1, 28):
            d.line([(x, y0), (min(x + 14, x1), y0)], fill=GOLD, width=3)
            d.line([(x, y1), (min(x + 14, x1), y1)], fill=GOLD, width=3)
        for y in range(y0, y1, 28):
            d.line([(x0, y), (x0, min(y + 14, y1))], fill=GOLD, width=3)
            d.line([(x1, y), (x1, min(y + 14, y1))], fill=GOLD, width=3)
        d.text((W // 2, y0 + 50), "SCENE TO BE ANIMATED", font=f_small, fill=GOLD, anchor="mm")
        d.multiline_text((W // 2, (y0 + y1) // 2 + 20), text, font=f_text, fill=CREAM, anchor="mm", align="center",
                         spacing=14)
        d.text((40, 60), "DRAFT ANIMATIC · NOT FOR UPLOAD", font=f_small, fill=(255, 120, 100), anchor="lm")
        p.stdin.write(img.tobytes())
    p.stdin.close()
    p.wait()


def main():
    out = sys.argv[1]
    T = tempfile.mkdtemp()
    bg = bg_plate()
    words, segs, audio = [], [], []
    t = 1.05                                   # after the three bell strikes
    for i, (line, vis) in enumerate(LINES):
        ws = line.split()
        start = t
        for w in ws:
            dur = (0.28 if i == 0 else SEC_PER_WORD) + (0.12 if w[-1] in ",:" else 0) + (0.2 if w[-1] in ".?!" else 0)
            words.append({"w": w, "s": round(t, 3), "e": round(t + dur - 0.05, 3)})
            t += dur
        t += GAP
        seg_dur = t - (start if i else 0.0)
        seg = f"{T}/s{i}.mp4"
        if vis[0] == "card":
            card_frames(vis[1], seg_dur, seg, bg)
        else:
            src = os.path.join(P2, vis[1])
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{vis[2]:.2f}", "-t", f"{seg_dur:.3f}", "-i", src,
                            "-an", "-vf", f"fps={FPS},tpad=stop_mode=clone:stop_duration=5", "-t", f"{seg_dur:.3f}",
                            "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", seg], check=True)
            foley = os.path.join(P2, "plates", "foley_" + os.path.basename(vis[1]).replace(".mp4", "-sound.mp4"))
            audio.append((foley, vis[2], seg_dur, start if i else 0.0))
        segs.append(seg)
    total = t + 0.6
    with open(f"{T}/list.txt", "w") as f:
        for s in segs:
            f.write(f"file '{s}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{T}/list.txt",
                    "-vf", "tpad=stop_mode=clone:stop_duration=1", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p",
                    f"{T}/pic.mp4"], check=True)
    open(f"{T}/cap.ass", "w").write(captions_ass.to_ass(words, W, H))
    subprocess.run([sys.executable, os.path.join(HERE, "score.py"), f"{T}/score.wav", str(int(total) + 2), "--seed", "42"],
                   check=True, capture_output=True)
    bell = np.zeros(int(48000 * 3.5))
    tt = np.arange(int(48000 * 2.5)) / 48000
    strike = sum(a * np.sin(2 * np.pi * f * tt) * np.exp(-tt * d) for f, a, d in
                 [(880, 0.5, 2.5), (2132, 0.3, 4), (2740, 0.2, 5), (4180, 0.12, 7), (1320, 0.25, 3)])
    for st in (0.05, 0.38, 0.71):
        a = int(st * 48000)
        bell[a:a + len(strike)] += strike[:len(bell) - a]
    import soundfile as sf
    sf.write(f"{T}/bell.wav", (bell / np.abs(bell).max() * 0.7).astype(np.float32), 48000)
    inputs, filt, labels = (["-i", f"{T}/pic.mp4", "-i", f"{T}/score.wav", "-i", f"{T}/bell.wav"],
                            ["[1:a]volume=0.45,afade=t=in:st=1.0:d=1.5[m]", "[2:a]volume=0.9[b]"], ["[m]", "[b]"])
    for k, (fz, ss, dd, at) in enumerate(audio):
        inputs += ["-ss", f"{ss:.2f}", "-t", f"{dd:.2f}", "-i", fz]
        filt.append(f"[{k + 3}:a]loudnorm=I=-22:TP=-4,adelay={int(at * 1000)}|{int(at * 1000)}[f{k}]")
        labels.append(f"[f{k}]")
    filt.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0[a]")
    fontsdir = os.path.dirname(FB)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex",
                    ";".join(filt) + f";[0:v]ass={T}/cap.ass:fontsdir={fontsdir}[v]", "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                    "-t", f"{total:.2f}", f"{T}/mix.mp4"], check=True)
    sys.path.insert(0, HERE)
    from mastering import master
    I, tp = master(f"{T}/mix.mp4", out, target_lufs=-14.0, max_tp=-1.0)
    print(out, f"{total:.1f}s", f"{I:.1f} LUFS")
    json.dump(words, open(os.path.splitext(out)[0] + "_words.json", "w"))
    subprocess.run(["rm", "-rf", T])


if __name__ == "__main__":
    main()
