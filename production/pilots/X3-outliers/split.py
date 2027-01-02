#!/usr/bin/env python3
"""Split a 2x2 storyboard grid into 4 vertical frames by finding the dark gutters, then cover-crop each to 1080x1920.
  python3 split.py grids/gD1_1.png kf/D  ->  kf/D1.png .. kf/D4.png (numbered by grid index offset via --start)"""
import sys
import numpy as np
from PIL import Image


def gutter(prof, n):
    c = n // 2
    w = n // 12
    seg = prof[c - w:c + w]
    dark = np.where(seg < seg.min() + 12)[0] + c - w
    return dark.min(), dark.max()


def main(src, prefix, start):
    im = Image.open(src).convert("RGB")
    a = np.asarray(im).astype(np.float32).mean(axis=2)
    x0, x1 = gutter(a.mean(axis=0), a.shape[1])
    y0, y1 = gutter(a.mean(axis=1), a.shape[0])
    boxes = [(0, 0, x0, y0), (x1 + 1, 0, im.width, y0), (0, y1 + 1, x0, im.height), (x1 + 1, y1 + 1, im.width, im.height)]
    for i, (l, t, r, b) in enumerate(boxes):
        p = im.crop((l + 8, t + 8, r - 8, b - 8))  # trim any gutter residue
        s = max(1080 / p.width, 1920 / p.height)
        p = p.resize((round(p.width * s + 0.5), round(p.height * s + 0.5)), Image.LANCZOS)
        L, T = (p.width - 1080) // 2, (p.height - 1920) // 2
        p.crop((L, T, L + 1080, T + 1920)).save(f"{prefix}{start + i}.png")
        print(f"{prefix}{start + i}.png", (l, t, r, b))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1)
