#!/usr/bin/env python3
"""Subject-tracked 16:9 -> 9:16 reframe (no extra generation cost).

  python3 reframe.py IN_16x9.mp4 OUT_9x16.mp4 [--x0 0.33] [--static | --pan 0.7]

Tracks the horizontal centre of on-screen motion (frame differences), weighted toward a starting
subject position (--x0, fraction of width), smooths it heavily so the virtual camera glides, and
renders a 1080x1920 crop. The crop is upscaled from the source height, so a 720p source loses
sharpness (2.7x); a 1080p source is upscaled 1.8x.
"""
import subprocess
import sys

import numpy as np


def frames(path, w, h):
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "gray",
                          "-vf", f"scale={w}:{h}", "-"], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(w * h)
        if len(b) < w * h:
            break
        yield np.frombuffer(b, np.uint8).reshape(h, w).astype(np.float32)


def main():
    src, out = sys.argv[1], sys.argv[2]
    x0 = float(sys.argv[sys.argv.index("--x0") + 1]) if "--x0" in sys.argv else 0.4
    pan_to = float(sys.argv[sys.argv.index("--pan") + 1]) if "--pan" in sys.argv else None  # scripted pan x0 -> pan_to
    static = "--static" in sys.argv
    W, H = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
                                    "stream=width,height", "-of", "csv=p=0", src], capture_output=True,
                                   text=True).stdout.strip().split(","))
    sw, sh = 320, int(320 * H / W)
    prev, xs = None, []
    cx = x0
    for f in frames(src, sw, sh):
        if prev is not None:
            d = np.abs(f - prev).sum(0)
            if d.sum() > 1e3:
                col = (d * np.arange(sw)).sum() / d.sum() / sw
                cx = 0.85 * cx + 0.15 * (0.6 * col + 0.4 * x0)
        xs.append(cx)
        prev = f
    xs = np.array(xs or [x0])
    if static:
        xs = np.full(len(xs), x0)
    if pan_to is not None:  # eased virtual pan instead of tracking
        u = np.linspace(0, 1, len(xs))
        xs = x0 + (pan_to - x0) * (3 * u ** 2 - 2 * u ** 3)
    k = np.ones(15) / 15  # extra smoothing so the virtual camera glides
    xs = np.convolve(np.pad(xs, 7, mode="edge"), k, mode="valid")
    cw = H * 9 / 16
    left = np.clip(xs * W - cw / 2, 0, W - cw)
    # piecewise crop via sendcmd is fiddly; render per-frame with numpy instead
    p_in = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                            stdout=subprocess.PIPE)
    fps = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=r_frame_rate",
                          "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip()
    icw = int(round(cw)) // 2 * 2
    p_out = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                              f"{icw}x{H}", "-r", fps, "-i", "-", "-vf", "scale=1080:1920:flags=lanczos,unsharp=5:5:0.6:5:5:0.0",
                              "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    i = 0
    while True:
        b = p_in.stdout.read(W * H * 3)
        if len(b) < W * H * 3:
            break
        fr = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        l = int(left[min(i, len(left) - 1)])
        p_out.stdin.write(np.ascontiguousarray(fr[:, l:l + icw]).tobytes())
        i += 1
    p_out.stdin.close()
    p_out.wait()
    print(out, f"crop {icw}x{H} -> 1080x1920 (upscale {1920 / H:.2f}x)")


if __name__ == "__main__":
    main()
