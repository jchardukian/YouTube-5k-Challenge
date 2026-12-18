#!/usr/bin/env python3
"""Free-return insert for P4 Apollo 13: Earth, the Moon and the figure-8 path. The craft travels out, the blast is
marked, it swings around the far side of the Moon and returns to Earth.

  python3 prog_freereturn.py OUT.mp4 [--vertical]

Schematic, not to scale (labelled). The path is a figure-8 drawn with a smooth parametric curve.
"""
import math
import random
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
FX = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
GOLD, CREAM, INK, RED = (255, 198, 58), (250, 242, 226), (12, 12, 16), (255, 90, 70)
FPS, DUR = 30, 10.0


def main():
    vertical = "--vertical" in sys.argv
    out = [a for a in sys.argv[1:] if not a.startswith("--")][0]
    W, H = (1080, 1920) if vertical else (1920, 1080)
    random.seed(7)
    stars = [(random.uniform(0, W), random.uniform(0, H), random.uniform(0.6, 2.2)) for _ in range(500)]
    if vertical:
        E, M, rE, rM = (W * 0.5, H * 0.78), (W * 0.5, H * 0.26), W * 0.13, W * 0.07
    else:
        E, M, rE, rM = (W * 0.18, H * 0.55), (W * 0.80, H * 0.5), H * 0.15, H * 0.08
    ex, ey = M[0] - E[0], M[1] - E[1]
    L = math.hypot(ex, ey)
    ux, uy = ex / L, ey / L
    px, py = -uy, ux

    def path(s):
        """s in [0,1]: figure-8 from Earth (s=0) around the far side of the Moon and back (s=1)."""
        if s < 0.42:   # outbound, upper lobe
            a = s / 0.42
            along = (rE * 1.1) + a * (L - rE * 1.1 - rM * 1.9)
            off = math.sin(a * math.pi) * L * 0.13
        elif s < 0.62:  # loop around the far side
            a = (s - 0.42) / 0.20
            ang = math.pi * (0.85 - 1.7 * a)
            along = L + math.cos(ang) * rM * 1.9
            off = math.sin(ang) * rM * 1.9
        else:           # return, lower lobe (crossing makes the 8)
            a = (s - 0.62) / 0.38
            along = (L - rM * 1.9) - a * (L - rE * 1.1 - rM * 1.9)
            off = -math.sin(a * math.pi) * L * 0.13
        return E[0] + ux * along + px * off, E[1] + uy * along + py * off

    pts = [path(i / 600) for i in range(601)]
    f_big = ImageFont.truetype(FB, int(W * (0.07 if vertical else 0.034)))
    f_mid = ImageFont.truetype(FX, int(W * (0.042 if vertical else 0.021)))
    f_sm = ImageFont.truetype(FX, int(W * (0.032 if vertical else 0.016)))
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                             "-i", "-", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    blast_s = 0.36
    for k in range(int(DUR * FPS)):
        t = k / FPS
        s = min(1.0, max(0.0, (t - 0.4) / (DUR - 1.4)))
        im = Image.new("RGB", (W, H), (6, 8, 16))
        d = ImageDraw.Draw(im)
        for x, y, r in stars:
            d.ellipse([x - r, y - r, x + r, y + r], fill=(200, 205, 220))
        # Earth and Moon
        glow = Image.new("RGB", (W, H))
        ImageDraw.Draw(glow).ellipse([E[0] - rE * 1.25, E[1] - rE * 1.25, E[0] + rE * 1.25, E[1] + rE * 1.25], fill=(30, 80, 160))
        im = Image.composite(glow, im, glow.convert("L").point(lambda v: 90 if v else 0)).filter(ImageFilter.GaussianBlur(0))
        d = ImageDraw.Draw(im)
        d.ellipse([E[0] - rE, E[1] - rE, E[0] + rE, E[1] + rE], fill=(40, 110, 200))
        d.ellipse([E[0] - rE * 0.5, E[1] - rE * 0.6, E[0] + rE * 0.1, E[1] - rE * 0.1], fill=(70, 150, 90))
        d.ellipse([E[0] + rE * 0.1, E[1] + rE * 0.1, E[0] + rE * 0.6, E[1] + rE * 0.55], fill=(80, 160, 95))
        d.ellipse([M[0] - rM, M[1] - rM, M[0] + rM, M[1] + rM], fill=(185, 185, 180))
        for cx, cy, cr in ((-0.3, -0.2, 0.22), (0.25, 0.3, 0.18), (0.1, -0.4, 0.12)):
            d.ellipse([M[0] + cx * rM - cr * rM, M[1] + cy * rM - cr * rM, M[0] + cx * rM + cr * rM, M[1] + cy * rM + cr * rM], fill=(150, 150, 145))
        # path: full path faint, travelled part bright
        d.line(pts, fill=(70, 80, 110), width=3)
        n = int(s * 600)
        if n > 1:
            d.line(pts[:n + 1], fill=GOLD, width=6)
        # blast marker
        bx, by = path(blast_s)
        if s >= blast_s:
            pulse = 1 + 0.25 * math.sin(t * 8)
            rr = 18 * pulse
            d.ellipse([bx - rr, by - rr, bx + rr, by + rr], outline=RED, width=5)
            d.text((bx, by - 34), "Explosion", font=f_sm, fill=RED, anchor="md", stroke_width=3, stroke_fill=INK)
        # craft
        cx, cy = path(s)
        d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=CREAM, outline=INK, width=2)
        # labels
        d.text((E[0], E[1] + rE + 14), "Earth", font=f_mid, fill=CREAM, anchor="ma", stroke_width=3, stroke_fill=INK)
        d.text((M[0], M[1] + rM + 14 if not vertical else M[1] - rM - 14), "Moon", font=f_mid, fill=CREAM,
               anchor="ma" if not vertical else "md", stroke_width=3, stroke_fill=INK)
        title = "The only way home:\naround the Moon" if vertical else "The only way home: around the Moon"
        d.multiline_text((W / 2, H * 0.05), title, font=f_big, fill=CREAM, anchor="ma", align="center", stroke_width=4, stroke_fill=INK)
        if 0.42 <= s < 0.66:
            d.text((W / 2, H * 0.05 + f_big.size * (2.6 if vertical else 1.4)), "Moon's gravity slings them back", font=f_mid, fill=GOLD, anchor="ma", stroke_width=3, stroke_fill=INK)
        d.text((W - 20, H - 16), "Schematic, not to scale", font=f_sm, fill=(160, 165, 180), anchor="rd")
        proc.stdin.write(im.tobytes())
    proc.stdin.close()
    proc.wait()
    print(out)


if __name__ == "__main__":
    main()
