#!/usr/bin/env python3
"""Programmatic insert: a 1950s CRT oscilloscope whose trace starts pulsing like a heartbeat.
  python3 prog_scope.py OUT.mp4 [seconds]   -> 1920x1080, 30 fps
"""
import subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, FPS = 1920, 1080, 30
dur = float(sys.argv[2]) if len(sys.argv) > 2 else 4.5
N = int(dur * FPS)
yy, xx = np.mgrid[0:H, 0:W]
r = np.sqrt(((xx - W / 2) / (W * 0.55)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
vign = np.clip(1.15 - r ** 2.2, 0, 1)[..., None]
scan = (0.9 + 0.1 * (np.sin(yy * np.pi / 2.0) > 0))[..., None]

def beat(t):  # pacemaker-like spike train: flat before switch-on, then periodic pulses
    if t < 0: return 0.0
    ph = t % 0.9
    return 1.0 * np.exp(-((ph - 0.05) / 0.012) ** 2) - 0.35 * np.exp(-((ph - 0.09) / 0.02) ** 2)

p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                      "-i", "-", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", sys.argv[1]], stdin=subprocess.PIPE)
on = 0.9  # switch-on time
for f in range(N):
    t = f / FPS
    img = Image.new("RGB", (W, H), (6, 18, 10))
    d = ImageDraw.Draw(img)
    for gx in range(160, W - 159, 160):
        d.line([(gx, 120), (gx, H - 120)], fill=(20, 60, 35), width=2)
    for gy in range(120, H - 119, 140):
        d.line([(160, gy), (W - 160, gy)], fill=(20, 60, 35), width=2)
    WIN = 2.7  # seconds of signal visible across the screen
    sweep = (t / WIN) % 1.0  # beam sweeps left to right
    pts = []
    for x in range(160, W - 160, 3):
        u = (x - 160) / (W - 320)
        tt = t - (sweep - u) * WIN if u <= sweep else t - (sweep - u + 1) * WIN
        y = H / 2 - 330 * beat(tt - on) + 1.2 * np.sin(x * 0.11 + t * 9) * (t > on)
        pts.append((x, y))
    d.line(pts, fill=(140, 255, 160), width=7)
    glow = img.filter(ImageFilter.GaussianBlur(14))
    a = np.asarray(img, np.float32) * 0.7 + np.asarray(glow, np.float32) * 1.4
    a = a * vign * scan
    if t < on:  # dark before switch-on, quick warm-up flash
        a *= 0.15
    elif t < on + 0.25:
        a *= 0.15 + 0.85 * (t - on) / 0.25
    p.stdin.write(np.clip(a, 0, 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); print(sys.argv[1])
