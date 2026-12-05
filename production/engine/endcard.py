#!/usr/bin/env python3
"""'You pick the next story' end card + slot thumbnails.

  python3 production/engine/endcard.py thumbs                      # text-on thumbnails -> next-story/thumbs/final/
  python3 production/engine/endcard.py card BG.png OUT.mp4 [--dur 8] [--vertical] [--audio LINE.mp3 --at 0.5]

Slot data: production/next-story/slots.json. Titles are drawn in code (never by the image model): Inter Black,
cream line 1 / gold line 2, dark outline, auto-shrunk to fit. The card is a blurred, darkened background frame with
the title, a 2x2 grid of the slot thumbnails with numbered gold badges popping in, and a comment prompt.
"""
import json
import math
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
NS = os.path.join(ROOT, "production/next-story")
BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
XBOLD = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
CREAM, GOLD, INK = (250, 242, 226), (255, 198, 58), (12, 12, 16)
FPS = 30


def slots():
    return json.load(open(os.path.join(NS, "slots.json")))["slots"]


def fit_font(text, path, max_w, size):
    while size > 10:
        f = ImageFont.truetype(path, size)
        if f.getlength(text) <= max_w:
            return f
        size -= 2
    return ImageFont.truetype(path, size)


def thumb(slot, w=1280, h=720):
    """Finished slot thumbnail with its two-line title."""
    im = Image.open(os.path.join(NS, slot["image"])).convert("RGB").resize((w, h), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    box_w = int(w * (0.40 if slot.get("text_side") == "bottom-left" else 0.46))
    size = int(h * 0.17)
    f1 = fit_font(slot["line1"], BLACK, box_w, size)
    f2 = fit_font(slot["line2"], BLACK, box_w, size)
    f = f1 if f1.size < f2.size else f2  # same size for both lines
    stroke = max(3, f.size // 11)
    lines = [(slot["line1"], CREAM), (slot["line2"], GOLD)]
    lh = int(f.size * 1.02)
    side = slot.get("text_side", "right")
    y0 = {"left": int(h * 0.62 - lh), "top-left": int(h * 0.07), "bottom-left": int(h * 0.94 - 2 * lh)}.get(side, int(h * 0.5 - lh))
    for i, (t, col) in enumerate(lines):
        tw = f.getlength(t)
        x = w * 0.955 - tw if side == "right" else w * 0.045
        y = y0 + i * lh
        # soft shadow, then outlined text
        sh = Image.new("L", im.size, 0)
        ImageDraw.Draw(sh).text((x + stroke, y + stroke * 1.5), t, font=f, fill=200, stroke_width=stroke)
        im.paste(Image.new("RGB", im.size, INK), (0, 0), sh.filter(ImageFilter.GaussianBlur(stroke * 1.4)))
        d.text((x, y), t, font=f, fill=col, stroke_width=stroke, stroke_fill=INK)
    return im


def rounded(im, r, border=0, bcol=CREAM):
    w, h = im.size
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=255)
    out = Image.new("RGBA", (w, h))
    out.paste(im.convert("RGB"), (0, 0), m)
    if border:
        ImageDraw.Draw(out).rounded_rectangle([0, 0, w - 1, h - 1], r, outline=bcol + (255,), width=border)
    return out


def ease_back(t):
    t = max(0.0, min(1.0, t))
    c = 1.70158
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2


def text_runs(d, runs, f, cx, y, stroke):
    total = sum(f.getlength(t) for t, _ in runs)
    x = cx - total / 2
    for t, col in runs:
        d.text((x, y), t, font=f, fill=col, stroke_width=stroke, stroke_fill=INK)
        x += f.getlength(t)


def card(bg_path, out, dur=8.0, vertical=False, audio=None, at=0.5):
    W, H = (1080, 1920) if vertical else (1920, 1080)
    bg = Image.open(bg_path).convert("RGB")
    s = max(W / bg.width, H / bg.height)
    bg = bg.resize((math.ceil(bg.width * s), math.ceil(bg.height * s)), Image.LANCZOS)
    bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
    bg_blur = Image.blend(bg.filter(ImageFilter.GaussianBlur(22)), Image.new("RGB", (W, H), (10, 10, 18)), 0.55)

    if vertical:
        cw = int(W * 0.43); gap = int(W * 0.04)
    else:
        cw = int(W * 0.30); gap = int(W * 0.018)
    ch = int(cw * 9 / 16)
    cards = [rounded(thumb(sl).resize((cw, ch), Image.LANCZOS), int(cw * 0.035), border=max(3, cw // 160)) for sl in slots()]
    gx = (W - 2 * cw - gap) // 2
    gy = int(H * (0.36 if vertical else 0.20))
    pos = [(gx + (i % 2) * (cw + gap), gy + (i // 2) * (ch + gap)) for i in range(4)]

    tf = ImageFont.truetype(BLACK, int(W * (0.068 if vertical else 0.040)))
    ff = ImageFont.truetype(XBOLD, int(W * (0.047 if vertical else 0.026)))
    bf = ImageFont.truetype(BLACK, int(cw * 0.085))
    title_y = int(gy - tf.size * (2.9 if vertical else 1.75))
    foot_y = gy + 2 * ch + gap + int(H * (0.03 if vertical else 0.04))

    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
                            + (["-i", audio] if audio else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"])
                            + ["-filter_complex", f"[1:a]adelay={int(at * 1000)}|{int(at * 1000)},apad,atrim=0:{dur},aformat=sample_rates=48000:channel_layouts=stereo[a]",
                               "-map", "0:v", "-map", "[a]", "-t", str(dur), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16",
                               "-preset", "medium", "-c:a", "aac", "-b:a", "192k", out], stdin=subprocess.PIPE)
    n = int(dur * FPS)
    for k in range(n):
        t = k / FPS
        a_bg = min(1, t / 0.5)
        fr = Image.blend(bg, bg_blur, a_bg).convert("RGBA")
        d = ImageDraw.Draw(fr)
        # title
        ta = min(1, max(0, (t - 0.15) / 0.4))
        if ta > 0:
            lay = Image.new("RGBA", (W, H))
            ld = ImageDraw.Draw(lay)
            if vertical:
                text_runs(ld, [("You pick the", CREAM)], tf, W / 2, title_y, 4)
                text_runs(ld, [("next story", GOLD)], tf, W / 2, title_y + tf.size * 1.15, 4)
            else:
                text_runs(ld, [("You pick the ", CREAM), ("next story", GOLD)], tf, W / 2, title_y, 4)
            lay.putalpha(lay.getchannel("A").point(lambda v: int(v * ta)))
            fr.alpha_composite(lay, (0, int((1 - ta) * 14)))
        # cards pop in
        for i, (c, (x, y)) in enumerate(zip(cards, pos)):
            p = (t - 0.45 - i * 0.22) / 0.42
            if p <= 0:
                continue
            sc = ease_back(p)
            breathe = 1 + 0.012 * math.sin((t - 2.2) * 2.4 + i * 1.3) if t > 2.2 else 1
            sc *= breathe
            cw2, ch2 = max(2, int(cw * sc)), max(2, int(ch * sc))
            ci = c.resize((cw2, ch2), Image.BILINEAR)
            if p < 1:
                ci.putalpha(ci.getchannel("A").point(lambda v: int(v * min(1, p * 2))))
            shadow = Image.new("RGBA", (cw2 + 40, ch2 + 40), (0, 0, 0, 0))
            ImageDraw.Draw(shadow).rounded_rectangle([20, 26, cw2 + 20, ch2 + 26], 14, fill=(0, 0, 0, int(140 * min(1, p))))
            fr.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(10)), (x + (cw - cw2) // 2 - 20, y + (ch - ch2) // 2 - 20))
            fr.alpha_composite(ci, (x + (cw - cw2) // 2, y + (ch - ch2) // 2))
            # numbered badge
            bp = ease_back((t - 0.75 - i * 0.22) / 0.3)
            if bp > 0:
                r = int(cw * 0.062 * bp)
                bx, by = x + int(cw * 0.01), y + int(cw * 0.01)
                d = ImageDraw.Draw(fr)
                d.ellipse([bx - r, by - r, bx + r, by + r], fill=GOLD, outline=INK, width=max(2, r // 7))
                if bp > 0.6:
                    num = str(i + 1)
                    d.text((bx - bf.getlength(num) / 2, by - bf.size * 0.62), num, font=bf, fill=INK)
        # footer
        fa = min(1, max(0, (t - 1.9) / 0.4))
        if fa > 0:
            lay = Image.new("RGBA", (W, H))
            ld = ImageDraw.Draw(lay)
            if vertical:
                text_runs(ld, [("Comment ", CREAM), ("1, 2, 3 or 4", GOLD)], ff, W / 2, foot_y, 3)
                text_runs(ld, [("and subscribe so you don't miss it", CREAM)], ImageFont.truetype(XBOLD, int(ff.size * 0.72)), W / 2, foot_y + ff.size * 1.4, 3)
            else:
                text_runs(ld, [("Comment ", CREAM), ("1, 2, 3 or 4", GOLD), (" below", CREAM)], ff, W / 2, foot_y, 3)
                sf_ = ImageFont.truetype(XBOLD, int(ff.size * 0.72))
                text_runs(ld, [("and subscribe so you don't miss it", CREAM)], sf_, W / 2, foot_y + ff.size * 1.45, 3)
            lay.putalpha(lay.getchannel("A").point(lambda v: int(v * fa)))
            fr.alpha_composite(lay)
        fr = fr.convert("RGB")
        if t > dur - 0.4:  # fade out
            fr = Image.blend(fr, Image.new("RGB", (W, H)), (t - (dur - 0.4)) / 0.4)
        proc.stdin.write(fr.tobytes())
    proc.stdin.close()
    if proc.wait():
        raise SystemExit("ffmpeg failed")


def main():
    a = sys.argv[1:]
    if not a:
        raise SystemExit(__doc__)
    if a[0] == "thumbs":
        od = os.path.join(NS, "thumbs/final")
        os.makedirs(od, exist_ok=True)
        for sl in slots():
            p = os.path.join(od, f"{sl['n']}-{sl['key']}.jpg")
            thumb(sl).save(p, quality=92)
            print(p)
    elif a[0] == "card":
        opt = lambda k, dflt=None: a[a.index(k) + 1] if k in a else dflt
        card(a[1], a[2], dur=float(opt("--dur", 8)), vertical="--vertical" in a, audio=opt("--audio"), at=float(opt("--at", 0.5)))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
