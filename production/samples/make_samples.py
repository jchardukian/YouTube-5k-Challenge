#!/usr/bin/env python3
"""Two short format samples made with free, offline tools only.

Not for publication. They show the format, pacing and the quality ceiling of a
$0 pipeline: code-drawn visuals (Pillow), offline synthetic voice (flite, a
robotic placeholder voice), assembly with ffmpeg. No external assets, so there
is nothing to license.

  python3 production/samples/make_samples.py OUTDIR

Needs: python3 + Pillow, ffmpeg, flite (apt-get install flite).
"""
import math
import os
import subprocess
import sys
import wave

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1280, 720, 24
FONT_DIR = "/usr/share/fonts"


def font(size, bold=True):
    names = ["Inter-Bold.ttf", "Inter-SemiBold.ttf", "DejaVuSans-Bold.ttf"] if bold else ["Inter-Regular.ttf", "DejaVuSans.ttf"]
    for root, _, files in os.walk(FONT_DIR):
        for n in names:
            if n in files:
                return ImageFont.truetype(os.path.join(root, n), size)
    return ImageFont.load_default()


def tts(text, path, voice="slt"):
    subprocess.run(["flite", "-voice", voice, "-t", text, "-o", path], check=True)
    with wave.open(path) as w:
        return w.getnframes() / w.getframerate()


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def caption(d, text, y=H - 90):
    f = font(30, bold=False)
    words, lines, cur = text.split(), [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if d.textlength(trial, font=f) > W - 200:
            lines.append(cur)
            cur = wd
        else:
            cur = trial
    lines.append(cur)
    for i, ln in enumerate(lines[-2:]):
        tw = d.textlength(ln, font=f)
        x, yy = (W - tw) / 2, y + i * 38 - (len(lines[-2:]) - 1) * 38
        d.rounded_rectangle([x - 14, yy - 6, x + tw + 14, yy + 38], 8, fill=(0, 0, 0, 170))
        d.text((x, yy), ln, font=f, fill=(255, 255, 255))


def render(scenes, outdir, name):
    """scenes: list of (narration, draw_fn(draw, t_seconds, dur)). Writes name.mp4."""
    work = os.path.join(outdir, name + "_work")
    os.makedirs(work, exist_ok=True)
    audio_parts, frame = [], 0
    for i, (text, fn) in enumerate(scenes):
        wav = os.path.join(work, f"a{i:02d}.wav")
        dur = tts(text, wav) + 0.6
        audio_parts.append((wav, dur))
        for k in range(int(dur * FPS)):
            img = Image.new("RGB", (W, H))
            d = ImageDraw.Draw(img, "RGBA")
            fn(d, k / FPS, dur)
            caption(d, text)
            img.save(os.path.join(work, f"f{frame:05d}.png"))
            frame += 1
    # pad each clip with silence to its scene length, then concatenate
    lst = os.path.join(work, "audio.txt")
    with open(lst, "w") as f:
        for j, (wav, dur) in enumerate(audio_parts):
            padded = os.path.join(work, f"p{j:02d}.wav")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-af", f"apad=whole_dur={dur}", "-ar", "48000", "-ac", "2", padded], check=True)
            f.write(f"file '{padded}'\n")
    out = os.path.join(outdir, name + ".mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(work, "f%05d.png"),
                    "-f", "concat", "-safe", "0", "-i", lst, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "26",
                    "-preset", "veryfast", "-c:a", "aac", "-b:a", "128k", "-shortest", out], check=True)
    subprocess.run(["rm", "-rf", work])
    return out


# ---------------------------------------------------------------- Sample A
# F1 "How X actually worked" documentary. Facts are a DRAFT from memory and are
# not source-checked; a real episode needs a citation for every line.
NAVY, SEA, ROCK, PAPER, ACCENT = (18, 28, 44), (34, 64, 96), (120, 110, 96), (236, 228, 210), (220, 120, 40)


def a_title(d, t, dur):
    d.rectangle([0, 0, W, H], fill=SEA)
    z = 1 + 0.6 * ease(t / dur)
    cx, cy = W / 2, H / 2 - 40
    for r, c in [(170, (60, 92, 120)), (110, (78, 110, 138))]:
        d.ellipse([cx - r * z * 1.6, cy - r * z, cx + r * z * 1.6, cy + r * z], outline=c, width=2)
    d.polygon([(cx - 60 * z, cy + 10 * z), (cx - 20 * z, cy - 25 * z), (cx + 55 * z, cy - 15 * z), (cx + 70 * z, cy + 20 * z), (cx - 10 * z, cy + 30 * z)], fill=ROCK)
    d.rectangle([cx - 25 * z, cy - 18 * z, cx + 35 * z, cy + 2 * z], fill=PAPER)
    a = int(255 * ease((t - 0.5) / 1.0))
    f = font(64)
    s = "HOW ALCATRAZ ACTUALLY WORKED"
    d.text(((W - d.textlength(s, font=f)) / 2, 70), s, font=f, fill=(255, 255, 255, a))


def a_timeline(d, t, dur):
    d.rectangle([0, 0, W, H], fill=NAVY)
    x0, x1, y = 160, W - 160, 330
    p = ease(t / (dur * 0.7))
    d.line([x0, y, x0 + (x1 - x0) * p, y], fill=PAPER, width=6)
    f, fs = font(54), font(28, bold=False)
    d.text((x0 - 60, y + 30), "1934", font=f, fill=PAPER)
    if p > 0.98:
        d.text((x1 - 60, y + 30), "1963", font=f, fill=PAPER)
        d.text((W / 2 - 150, y - 90), "29 years as a federal prison", font=fs, fill=ACCENT)
    for i in range(30):
        xx = x0 + (x1 - x0) * i / 29
        if (i / 29) <= p:
            d.line([xx, y - 12, xx, y + 12], fill=PAPER, width=2)


def a_water(d, t, dur):
    d.rectangle([0, 0, W, H], fill=SEA)
    d.polygon([(380, 420), (520, 300), (760, 310), (900, 430)], fill=ROCK)
    d.rectangle([560, 250, 760, 320], fill=PAPER)
    bx = 1180 - 520 * ease(t / dur)
    d.polygon([(bx, 470), (bx + 160, 470), (bx + 130, 510), (bx + 20, 510)], fill=(40, 40, 40))
    d.rectangle([bx + 40, 440, bx + 120, 470], fill=(90, 140, 190))
    f = font(30)
    d.text((bx + 20, 400), "WATER BARGE", font=f, fill=PAPER)
    d.text((80, 80), "No fresh water on the island", font=font(44), fill=PAPER)


def a_escapes(d, t, dur):
    d.rectangle([0, 0, W, H], fill=NAVY)
    d.text((80, 70), "Escape attempts", font=font(48), fill=PAPER)
    n = int(36 * ease(t / (dur * 0.8)))
    for i in range(36):
        r, c = divmod(i, 12)
        x, y = 140 + c * 85, 200 + r * 120
        col = ACCENT if i < n else (60, 70, 90)
        d.ellipse([x, y, x + 34, y + 34], fill=col)
        d.rounded_rectangle([x - 6, y + 38, x + 40, y + 90], 10, fill=col)
    d.text((80, 580), f"{n} men  ·  14 attempts", font=font(36), fill=ACCENT)


def a_next(d, t, dur):
    d.rectangle([0, 0, W, H], fill=(10, 14, 22))
    d.text((80, 230), "NEXT IN THE SERIES", font=font(30), fill=ACCENT)
    d.text((80, 290), "How 3,000 Sailors Actually Lived", font=font(56), fill=PAPER)
    d.text((80, 360), "Inside a WWII Aircraft Carrier", font=font(56), fill=PAPER)


SAMPLE_A = [
    ("In nineteen thirty four, the United States opened a federal prison on a rock in San Francisco Bay. But how did Alcatraz actually work, day to day?", a_title),
    ("It ran for twenty nine years, until nineteen sixty three.", a_timeline),
    ("The island had no fresh water of its own. Every drop arrived by boat.", a_water),
    ("In those years, thirty six men tried to escape, in fourteen separate attempts.", a_escapes),
    ("Next in the series: how three thousand sailors actually lived inside a World War Two aircraft carrier.", a_next),
]

# ---------------------------------------------------------------- Sample B
# Original 2-5 minute animated psychological story (Day One Films direction).
# Fiction; no factual claims.
BG, SKIN, SHIRT, GREY = (244, 236, 226), (238, 200, 170), (70, 110, 170), (150, 150, 160)


def person(d, x, y, s=1.0, shirt=SHIRT, mouth="flat", bob=0.0):
    y += bob
    d.ellipse([x - 40 * s, y - 170 * s, x + 40 * s, y - 90 * s], fill=SKIN)
    d.rounded_rectangle([x - 55 * s, y - 85 * s, x + 55 * s, y + 40 * s], int(30 * s), fill=shirt)
    d.ellipse([x - 18 * s, y - 140 * s, x - 10 * s, y - 132 * s], fill=(30, 30, 30))
    d.ellipse([x + 10 * s, y - 140 * s, x + 18 * s, y - 132 * s], fill=(30, 30, 30))
    if mouth == "smile":
        d.arc([x - 16 * s, y - 128 * s, x + 16 * s, y - 108 * s], 20, 160, fill=(30, 30, 30), width=3)
    elif mouth == "tight":
        d.line([x - 14 * s, y - 115 * s, x + 14 * s, y - 115 * s], fill=(30, 30, 30), width=3)
    else:
        d.line([x - 10 * s, y - 114 * s, x + 10 * s, y - 114 * s], fill=(30, 30, 30), width=3)


def bubble(d, x, y, text, a=255, col=(255, 255, 255)):
    f = font(26, bold=False)
    tw = d.textlength(text, font=f)
    d.rounded_rectangle([x, y, x + tw + 30, y + 46], 18, fill=col + (a,), outline=(40, 40, 40, a), width=2)
    d.text((x + 15, y + 9), text, font=f, fill=(30, 30, 30, a))


def b_intro(d, t, dur):
    d.rectangle([0, 0, W, H], fill=BG)
    person(d, W / 2, 470, 1.3, mouth="smile", bob=4 * math.sin(t * 3))
    d.text((80, 60), "Nadia", font=font(48), fill=(60, 60, 60))


def b_requests(d, t, dur):
    d.rectangle([0, 0, W, H], fill=BG)
    asks = ["Can you cover my shift?", "Quick favour?", "Can you stay late?", "Help me move Saturday?", "Just this once?", "You don't mind, right?"]
    n = min(len(asks), int(t / (dur / len(asks))) + 1)
    for i in range(n):
        bubble(d, 120 + (i % 2) * 560, 70 + i * 62, asks[i])
    person(d, W / 2, 610, 1.0, mouth="smile" if n < 4 else "tight")
    if n >= 3:
        d.text((W / 2 + 70, 470), "Yes!", font=font(36), fill=(60, 140, 80))


def b_shrink(d, t, dur):
    p = ease(t / dur)
    g = int(236 - 70 * p)
    d.rectangle([0, 0, W, H], fill=(g, g - 4, g - 10))
    person(d, W / 2, 500, 1.2 - 0.45 * p, shirt=tuple(int(c * (1 - p) + 150 * p) for c in SHIRT), mouth="tight")
    for i in range(int(14 * p)):
        d.rectangle([140 + (i % 7) * 150, 90 + (i // 7) * 60, 260 + (i % 7) * 150, 135 + (i // 7) * 60], fill=(200, 90, 80))


def b_no(d, t, dur):
    p = ease(t / (dur * 0.6))
    d.rectangle([0, 0, W, H], fill=(int(166 + 78 * p), int(162 + 74 * p), int(156 + 70 * p)))
    person(d, W / 2 + 160, 520, 1.15, shirt=(170, 120, 90))
    person(d, W / 2 - 160, 520, 0.75 + 0.45 * p, mouth="flat")
    bubble(d, W / 2 + 40, 160, "Can you take this one too?")
    if t > 1.2:
        bubble(d, W / 2 - 330, 230, "No. I can't this time.", col=(255, 238, 200))


def b_end(d, t, dur):
    d.rectangle([0, 0, W, H], fill=(30, 34, 44))
    s1, s2 = "When did you last say yes", "when you meant no?"
    f = font(56)
    d.text(((W - d.textlength(s1, font=f)) / 2, 250), s1, font=f, fill=(250, 240, 225))
    d.text(((W - d.textlength(s2, font=f)) / 2, 325), s2, font=f, fill=(250, 240, 225))


SAMPLE_B = [
    ("Nadia was the easiest person in the office to ask for anything.", b_intro),
    ("Cover a shift. Stay late. Help someone move. She always said yes, before they even finished asking.", b_requests),
    ("Every yes felt kind. But each one took a little of her evenings, and a little of her.", b_shrink),
    ("Then one day, she heard herself say a word she had not used in years. And nothing bad happened.", b_no),
    ("When did you last say yes, when you meant no?", b_end),
]

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    print(render(SAMPLE_A, out, "sample-a-history-how-it-worked"))
    print(render(SAMPLE_B, out, "sample-b-animated-psych-story"))
