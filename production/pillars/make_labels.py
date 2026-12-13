#!/usr/bin/env python3
"""Label textures for the 3D pillar comparison: one front panel per entity (name, big value, place/year, flag),
and a framed photo card for the top of each pillar.   python3 make_labels.py CONFIG.json"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
F = "/usr/share/fonts/opentype/inter/Inter-{}.otf"
GOLD, INK, WHITE = (255, 196, 64), (14, 16, 32), (245, 246, 250)


def font(w, s):
    return ImageFont.truetype(F.format(w), s)


def fit(d, text, w, size, maxw):
    while size > 20 and d.textlength(text, font=font(w, size)) > maxw:
        size -= 2
    return font(w, size)


def panel(e, out, W=640, H=520):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, W - 1, H - 1), 34, fill=(14, 16, 32, 238), outline=GOLD + (255,), width=8)
    f = fit(d, e["label"], "Bold", 62, W - 70)
    d.text((W / 2, 78), e["label"], font=f, fill=WHITE, anchor="mm")
    d.line((60, 128, W - 60, 128), fill=GOLD + (160,), width=3)
    f = fit(d, e["value_text"], "Black", 176, W - 60)
    d.text((W / 2, 250), e["value_text"], font=f, fill=GOLD, anchor="mm")
    sub = e.get("sub", "")
    fl = e.get("flag")
    fs = font("Medium", 46)
    tw = d.textlength(sub, font=fs)
    fw = 0
    if fl:
        flag = Image.open(fl).convert("RGBA")
        flag = flag.resize((int(64 * flag.width / flag.height), 64), Image.LANCZOS)
        fw = flag.width + 18
    x0 = (W - tw - fw) / 2
    if fl:
        im.alpha_composite(flag, (int(x0), 400))
        d.rectangle((int(x0), 400, int(x0) + flag.width - 1, 463), outline=(255, 255, 255, 120), width=2)
    d.text((x0 + fw, 432), sub, font=fs, fill=(200, 204, 220), anchor="lm")
    im.save(out)


def card(photo, out, W=600, H=840):
    """Framed photo card (cover-fit with blurred fill) that stands on top of the pillar."""
    src = Image.open(photo).convert("RGB")
    bg = src.resize((W, H)).filter(ImageFilter.GaussianBlur(30))
    s = min(W / src.width, H / src.height)
    fg = src.resize((max(1, int(src.width * s)), max(1, int(src.height * s))), Image.LANCZOS)
    bg.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2))
    im = Image.new("RGB", (W + 40, H + 40), GOLD)
    im.paste(bg, (20, 20))
    im.save(out, quality=92)


if __name__ == "__main__":
    cfg = json.load(open(sys.argv[1]))
    base = os.path.dirname(os.path.abspath(sys.argv[1]))
    os.makedirs(os.path.join(base, "tex"), exist_ok=True)
    for i, e in enumerate(cfg["entities"]):
        P = lambda p: p if os.path.isabs(p) else os.path.normpath(os.path.join(base, p))
        if e.get("flag"):
            e["flag"] = P(e["flag"])
        panel(e, os.path.join(base, "tex", f"panel_{i}.png"))
        if e.get("photo"):
            card(P(e["photo"]), os.path.join(base, "tex", f"card_{i}.jpg"))
    g = cfg.get("ghost")
    if g:
        if g.get("flag"):
            g["flag"] = os.path.normpath(os.path.join(base, g["flag"]))
        panel(g, os.path.join(base, "tex", "panel_ghost.png"))
    print(len(cfg["entities"]), "labels")
