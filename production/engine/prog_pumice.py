#!/usr/bin/env python3
"""Pumice-fall insert for P3: a Roman street cross-section (house front with doorway and a standing figure for scale)
while pale pumice piles up hour by hour, with a clock and depth readout.

  python3 prog_pumice.py OUT.mp4 [--vertical]

Depths follow the sources used in the script: pumice fell for about 18 hours. About 1.5 m (5 ft) had accumulated by
around 1 a.m. (Michigan Tech, Vesuvio AD 79), and rooms filled up to 1-3 m. The curve here is linear, roughly 13 cm/hour,
to about 2.4 m by 7 a.m. The labels round it and say "about".
"""
import random
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
FX = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
GOLD, CREAM, INK = (255, 198, 58), (250, 242, 226), (12, 12, 16)
FPS, DUR = 30, 9.0
HOURS = 18.0          # 1 p.m. -> 7 a.m.
RATE = 0.133          # m per hour


def main():
    vertical = "--vertical" in sys.argv
    out = [a for a in sys.argv[1:] if not a.startswith("--")][0]
    W, H = (1080, 1920) if vertical else (1920, 1080)
    ground = int(H * (0.88 if not vertical else 0.72))
    ppm = H * (0.165 if not vertical else 0.12)  # pixels per metre
    random.seed(4)
    stones = [(random.uniform(0, W), random.uniform(-H, H), random.uniform(3, 9), random.uniform(0.6, 1.4)) for _ in range(500)]
    bed_specks = [(random.uniform(0, W), random.uniform(0, 1), random.uniform(2, 6)) for _ in range(2600)]
    f_big, f_mid, f_small = ImageFont.truetype(FB, int(W * (0.085 if vertical else 0.05))), ImageFont.truetype(FX, int(W * (0.045 if vertical else 0.026))), ImageFont.truetype(FX, int(W * (0.035 if vertical else 0.019)))
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for k in range(n):
        t = k / FPS
        prog = min(1.0, max(0.0, (t - 0.6) / (DUR - 1.6)))
        hours = prog * HOURS
        depth = hours * RATE
        dark = min(1.0, prog * 2.2)
        sky = tuple(int(a + (b - a) * dark) for a, b in zip((214, 170, 120), (52, 44, 44)))
        im = Image.new("RGB", (W, H), sky)
        d = ImageDraw.Draw(im)
        # distant mountain with column
        mx = int(W * 0.78)
        d.polygon([(mx - W * 0.3, ground - H * 0.15), (mx - W * 0.04, ground - H * 0.42), (mx + W * 0.05, ground - H * 0.42), (mx + W * 0.35, ground - H * 0.15)], fill=tuple(int(c * 0.55) for c in sky))
        d.rectangle([mx - W * 0.03, 0, mx + W * 0.03, ground - H * 0.42], fill=tuple(min(255, int(c * 0.8 + 30)) for c in sky))
        d.ellipse([mx - W * 0.22, -H * 0.12, mx + W * 0.22, H * 0.16], fill=tuple(min(255, int(c * 0.8 + 30)) for c in sky))
        # house front
        hx0, hx1 = int(W * 0.12), int(W * (0.62 if not vertical else 0.88))
        top = ground - int(3.6 * ppm)
        d.rectangle([hx0, top, hx1, ground], fill=(178, 82, 62))
        d.rectangle([hx0, top, hx1, top + 14], fill=(140, 60, 48))
        d.polygon([(hx0 - 30, top), (hx1 + 30, top), (hx1 - 10, top - int(0.6 * ppm)), (hx0 + 10, top - int(0.6 * ppm))], fill=(150, 64, 44))
        door_x0 = hx0 + int((hx1 - hx0) * 0.38)
        door_w = int(1.2 * ppm)
        d.rectangle([door_x0, ground - int(2.4 * ppm), door_x0 + door_w, ground], fill=(46, 30, 24))
        # figure for scale (1.7 m)
        fx = hx0 + int((hx1 - hx0) * 0.16)
        fh = int(1.7 * ppm)
        # scale marker: dashed outline of a 1.7 m person (an outline, not a figure)
        OL = (250, 242, 226)
        d.ellipse([fx - fh * 0.07, ground - fh, fx + fh * 0.07, ground - fh + fh * 0.14], outline=OL, width=4)
        d.rounded_rectangle([fx - fh * 0.11, ground - fh * 0.86, fx + fh * 0.11, ground - fh * 0.38], 10, outline=OL, width=4)
        d.line([fx - fh * 0.05, ground - fh * 0.38, fx - fh * 0.05, ground], fill=OL, width=4)
        d.line([fx + fh * 0.05, ground - fh * 0.38, fx + fh * 0.05, ground], fill=OL, width=4)
        person_outline = (fx, fh)
        # ground
        d.rectangle([0, ground, W, H], fill=(70, 62, 56))
        # pumice bed
        bed_top = ground - int(depth * ppm)
        if depth > 0.01:
            d.rectangle([0, bed_top, W, ground], fill=(206, 198, 182))
            for x, fy, r in bed_specks:
                y = bed_top + fy * (ground - bed_top)
                if bed_top < y < ground:
                    d.ellipse([x - r, y - r, x + r, y + r], fill=(170, 162, 148))
        # redraw the outline on top of the pumice so the scale stays visible
        fx, fh = person_outline
        d.ellipse([fx - fh * 0.07, ground - fh, fx + fh * 0.07, ground - fh + fh * 0.14], outline=OL, width=4)
        d.rounded_rectangle([fx - fh * 0.11, ground - fh * 0.86, fx + fh * 0.11, ground - fh * 0.38], 10, outline=OL, width=4)
        d.text((fx + fh * 0.16, ground - fh * 0.62), "1.7 m person", font=f_small, fill=CREAM, anchor="lm", stroke_width=3, stroke_fill=INK)
        # falling stones
        if t > 0.4:
            for x, y0, r, sp in stones:
                y = (y0 + t * H * 0.55 * sp) % (H * 1.1) - H * 0.05
                if y < bed_top:
                    d.ellipse([x - r, y - r, x + r, y + r], fill=(222, 214, 200))
        # depth ruler
        rx = int(W * (0.70 if not vertical else 0.06))
        for m in range(0, 4):
            y = ground - int(m * ppm)
            d.line([rx, y, rx + 40, y], fill=CREAM, width=4)
            d.text((rx + 52, y), f"{m} m", font=f_small, fill=CREAM, anchor="lm", stroke_width=3, stroke_fill=INK)
        d.line([rx, ground, rx, ground - int(3 * ppm)], fill=CREAM, width=4)
        d.line([rx - 20, bed_top, rx + 40, bed_top], fill=GOLD, width=6)
        # clock + readout
        hr = (13 + hours) % 24
        h12 = int(hr) % 12 or 12
        ampm = "p.m." if 12 <= hr < 24 else "a.m."
        cx = W * 0.5 if vertical else W * 0.06
        anc = "ma" if vertical else "la"
        d.text((cx, H * 0.06), f"{h12}:{int((hr % 1) * 60):02d} {ampm}", font=f_big, fill=CREAM, anchor=anc, stroke_width=5, stroke_fill=INK)
        ft = depth * 3.28
        d.text((cx, H * 0.06 + f_big.size * 1.25), f"Pumice: about {depth:.1f} m ({ft:.0f} ft)", font=f_mid, fill=GOLD, anchor=anc, stroke_width=4, stroke_fill=INK)
        d.text((cx, H * 0.06 + f_big.size * 1.25 + f_mid.size * 1.4), f"{hours:.0f} hour{'' if round(hours) == 1 else 's'} of falling stone", font=f_small, fill=CREAM, anchor=anc, stroke_width=3, stroke_fill=INK)
        p.stdin.write(im.tobytes())
    p.stdin.close()
    p.wait()
    print(out)


if __name__ == "__main__":
    main()
