#!/usr/bin/env python3
"""Son of a Story channel banner (2560x1440), $0, from existing P1 keyframes.
Wordmark and tagline sit inside YouTube's all-devices safe area (1546x423 centred: x 507-2053, y 508-931).
  python3 brand/make_banner.py
"""
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont

KF = "production/pilots/P1-accidental-inventions/"
STRIP = ["kf2/kf_P8_1.png", "kf2/kf_P6_1.png", "kf/kf_M6_1.png", "kf2/kf_F7_1.png", "kf2/kf_X10_1.png"]  # varied settings
NAVY, GOLD, CREAM = (14, 20, 38), (255, 196, 58), (248, 240, 224)
W, H = 2560, 1440
SAFE = (507, 508, 2053, 931)
OUT = "brand/son-of-a-story/banner-2560x1440.jpg"


def main():
    bg = Image.new("RGB", (W, H), NAVY)
    cw = W // len(STRIP)
    for i, p in enumerate(STRIP):
        im = Image.open(KF + p).convert("RGB")
        s = max(cw / im.width, H / im.height)
        im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
        x0 = (im.width - cw) // 2
        bg.paste(im.crop((x0, 0, x0 + cw, H)), (i * cw, 0))
    bg = bg.filter(ImageFilter.GaussianBlur(5))
    bg = ImageEnhance.Brightness(bg).enhance(0.55)
    band = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(band).rectangle((0, SAFE[1], W, SAFE[3]), fill=NAVY + (215,))
    bg.paste(band, (0, 0), band)
    d = ImageDraw.Draw(bg)

    parts = [("SON OF A ", CREAM), ("STORY", GOLD)]
    size = 200
    while True:
        f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Black.otf", size)
        tw = sum(d.textlength(t, font=f) for t, _ in parts)
        if tw <= (SAFE[2] - SAFE[0]) - 170:
            break
        size -= 4
    x = (W - tw) / 2
    for t, c in parts:
        d.text((x, 690), t, font=f, fill=c, anchor="ls")
        x += d.textlength(t, font=f)
    # spark motif (as in the avatar), top-right of the wordmark
    sx, sy, r = (W + tw) / 2 + 14, 560, 28
    d.polygon([(sx, sy - r), (sx + r * .22, sy - r * .22), (sx + r, sy), (sx + r * .22, sy + r * .22),
               (sx, sy + r), (sx - r * .22, sy + r * .22), (sx - r, sy), (sx - r * .22, sy - r * .22)], fill=CREAM)
    ft = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 64)
    d.text((W / 2, 825), "Extraordinary stories. Extraordinary worlds.", font=ft, fill=CREAM, anchor="mm")
    bg.save(OUT, quality=92)
    print(OUT, "wordmark size", size, "width", int(tw))


if __name__ == "__main__":
    main()
