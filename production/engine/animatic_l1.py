#!/usr/bin/env python3
"""$0 animatic of the P2 long-form (16:9) from storyboard_l1.py + real narration/shouts/SFX. Placeholder cards for shots
not yet generated (or the keyframe image if one exists), the real programmatic inserts, burned word captions.

  python3 animatic_l1.py OUT.mp4
"""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import captions_ass
from short_assemble import words_from_alignment

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../.."))
P2 = os.path.join(ROOT, "production/pilots/P2-titanic")
AUD = os.path.join(P2, "audio")
W, H, FPS, SR = 1920, 1080, 30, 48000
GAP = 0.35
FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
FBold = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
GOLD, CREAM = (255, 196, 58), (248, 240, 224)

spec = importlib.util.spec_from_file_location("sb", os.path.join(P2, "storyboard_l1.py"))
SB = importlib.util.module_from_spec(spec)
spec.loader.exec_module(SB)


def load(name):
    T = tempfile.mkdtemp()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(AUD, name), "-ac", "1", "-ar", str(SR), f"{T}/a.wav"], check=True)
    a, _ = sf.read(f"{T}/a.wav", dtype="float32")
    return a


def card(desc, dur, path, kf=None):
    f_s, f_t = ImageFont.truetype(FB, 34), ImageFont.truetype(FBold, 50)
    if kf and os.path.exists(kf):
        bg = Image.open(kf).convert("RGB").resize((W, H), Image.LANCZOS)
        placeholder = False
    else:
        bg = Image.open(os.path.join(P2, "plates/flood_bg_a_1.png")).convert("RGB").resize((W, H)).filter(ImageFilter.GaussianBlur(6))
        placeholder = True
    n = max(1, int(round(dur * FPS)))
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "22", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    # wrap description
    words, lines, cur = desc.split(), [], ""
    for w in words:
        if len(cur + " " + w) > 46:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    for k in range(n):
        z = 1.0 + 0.04 * k / max(1, n - 1)
        cw, ch = int(W / z), int(H / z)
        img = bg.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H))
        d = ImageDraw.Draw(img, "RGBA")
        if placeholder:
            img = Image.fromarray((np.asarray(img).astype(np.float32) * 0.6).astype(np.uint8))
            d = ImageDraw.Draw(img, "RGBA")
            x0, y0, x1, y1 = 360, 240, W - 360, 700
            d.rectangle((x0, y0, x1, y1), fill=(8, 12, 24, 170), outline=GOLD, width=3)
            d.text((W // 2, y0 + 45), "SCENE TO BE ANIMATED", font=f_s, fill=GOLD, anchor="mm")
            d.multiline_text((W // 2, (y0 + y1) // 2 + 20), "\n".join(lines), font=f_t, fill=CREAM, anchor="mm", align="center", spacing=12)
        d.text((40, 40), "DRAFT ANIMATIC · NOT FOR UPLOAD", font=f_s, fill=(255, 120, 100), anchor="lm")
        p.stdin.write(img.tobytes())
    p.stdin.close()
    p.wait()


def main():
    out = sys.argv[1]
    T = tempfile.mkdtemp()
    voice = np.zeros(SR * 400, np.float32)
    fx = np.zeros_like(voice)
    words, shots = [], []
    t = 0.0

    def place(track, clip, at, g=1.0):
        a = int(at * SR)
        n = min(len(clip), len(track) - a)
        track[a:a + n] += clip[:n] * g

    for seg, _, items in SB.SEGMENTS:
        start = t
        if seg == "pre":
            place(fx, load("sfx_bell.mp3"), 0.0, 0.9)
            look = load("sA_lookout.mp3")
            place(voice, look, 1.0)
            words += words_from_alignment(json.load(open(os.path.join(AUD, "sA_lookout_alignment.json"))), 1.0)
            t = 1.0 + len(look) / SR + 0.5
        elif seg == "officer":
            off = load("sA_officer.mp3")
            place(voice, off, t + 0.1)
            words += words_from_alignment(json.load(open(os.path.join(AUD, "sA_officer_alignment.json"))), t + 0.1)
            place(fx, load("sfx_telegraph.mp3"), t + len(off) / SR, 0.6)
            t += 0.1 + len(off) / SR + 0.6
        else:
            a = load(seg + ".mp3")
            place(voice, a, t)
            words += words_from_alignment(json.load(open(os.path.join(AUD, seg + "_alignment.json"))), t)
            if seg == "L1_06_boats":
                place(fx, load("sfx_boatdeck_steam.mp3"), t + 4, 0.35)
            if seg == "L1_07_final":
                place(fx, load("sfx_ship_break.mp3"), t + 9, 0.5)
                place(fx, load("sfx_cries.mp3"), t + len(a) / SR - 3, 0.4)
            t += len(a) / SR + GAP
        dur = t - start
        tw = sum(s["w"] for s in items)
        for s in items:
            shots.append((s, dur * s["w"] / tw))
    total = t + 2.0
    shots[-1] = (shots[-1][0], shots[-1][1] + 2.0)

    segs, clipfiles = [], {}
    for i, (s, d) in enumerate(shots):
        f = f"{T}/s{i:02d}.mp4"
        if s["kind"] == "ins":
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(s["inp"]), "-i", os.path.join(ROOT, s["file"]), "-an", "-vf",
                            f"fps={FPS},scale={W}:{H},tpad=stop_mode=clone:stop_duration=10", "-t", f"{d:.3f}", "-c:v", "libx264", "-crf", "22",
                            "-pix_fmt", "yuv420p", f], check=True)
        else:
            sid = s.get("of", s["id"])
            kf = os.path.join(P2, "kf", f"kf_{sid}_1.png")
            card(s["desc"], d, f, kf)
        segs.append(f)
    with open(f"{T}/list.txt", "w") as fl:
        fl.writelines(f"file '{x}'\n" for x in segs)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{T}/list.txt", "-c", "copy", f"{T}/pic.mp4"], check=True)
    sf.write(f"{T}/voice.wav", voice[:int(total * SR)], SR)
    sf.write(f"{T}/fx.wav", fx[:int(total * SR)], SR)
    words.sort(key=lambda w: w["s"])
    open(f"{T}/cap.ass", "w").write(captions_ass.to_ass(words, W, H, size=64))
    subprocess.run([sys.executable, os.path.join(HERE, "score.py"), f"{T}/score.wav", str(int(total) + 2), "--seed", "51"], check=True, capture_output=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{T}/pic.mp4", "-i", f"{T}/voice.wav", "-i", f"{T}/fx.wav", "-i", f"{T}/score.wav",
                    "-filter_complex", "[1:a]asplit=2[v1][v2];[3:a]volume=0.3[m0];[m0][v1]sidechaincompress=threshold=0.03:ratio=6[m];"
                    f"[v2][2:a][m]amix=inputs=3:normalize=0[a];[0:v]ass={T}/cap.ass:fontsdir={os.path.dirname(FB)}[v]",
                    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                    "-t", f"{total:.2f}", f"{T}/mix.mp4"], check=True)
    sys.path.insert(0, HERE)
    from mastering import master
    I, tp = master(f"{T}/mix.mp4", out, target_lufs=-14.0, max_tp=-1.0)
    print(out, f"{total:.1f}s", f"{len(shots)} shots", f"{I:.1f} LUFS")
    subprocess.run(["rm", "-rf", T])


if __name__ == "__main__":
    main()
