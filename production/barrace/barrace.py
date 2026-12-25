#!/usr/bin/env python3
"""Bar chart race renderer (Pillow frames -> ffmpeg). Cumulative totals, smooth interpolation, event callouts.

  python3 barrace.py CONFIG.json OUT.mp4

CONFIG: {"csv": ..., "value_col": ..., "rename": {...}, "drop": [...], "start": 1957, "end": 2025,
         "size": [1080, 1920], "fps": 30, "sec_per_year": 0.6, "top": 10, "title": "...", "subtitle": "...",
         "source": "...", "events": [{"year": 1957, "text": "...", "hold": 1.2}], "hook": "...", "outro": "...",
         "colors": {"United States": "#3b82f6", ...}}
"""
import csv
import json
import os
import subprocess
import sys
import tempfile
from collections import defaultdict

from PIL import Image, ImageDraw, ImageFont

FONT = subprocess.run(["fc-match", "-f", "%{file}", "Inter:style=Black"], capture_output=True, text=True).stdout or None
FONTB = subprocess.run(["fc-match", "-f", "%{file}", "Inter:style=Bold"], capture_output=True, text=True).stdout or FONT
PALETTE = ["#ef4444", "#3b82f6", "#f59e0b", "#10b981", "#8b5cf6", "#ec4899", "#14b8a6", "#f97316", "#84cc16", "#6366f1",
           "#e11d48", "#0ea5e9", "#a855f7", "#22c55e", "#eab308"]


def font(sz, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, sz)


def ease(t):
    return t * t * (3 - 2 * t)


def main(cfg_path, out):
    cfg = json.load(open(cfg_path))
    base = os.path.dirname(os.path.abspath(cfg_path))
    W, H = cfg.get("size", [1080, 1920])
    fps, spy, top = cfg.get("fps", 30), cfg.get("sec_per_year", 0.6), cfg.get("top", 10)
    rename, drop = cfg.get("rename", {}), set(cfg.get("drop", []))
    annual = defaultdict(lambda: defaultdict(float))
    for r in csv.DictReader(open(os.path.join(base, cfg["csv"]))):
        e = rename.get(r["entity"], r["entity"])
        if e in drop or not r[cfg["value_col"]]:
            continue
        annual[e][int(r["year"])] += float(r[cfg["value_col"]])
    y0, y1 = cfg["start"], cfg["end"]
    cum = {}
    for e, d in annual.items():
        s, arr = 0.0, []
        for y in range(y0, y1 + 1):
            s += d.get(y, 0.0)
            arr.append(s)
        cum[e] = arr
    colors, ci = dict(cfg.get("colors", {})), 0
    for e in sorted(cum, key=lambda k: -cum[k][-1]):
        if e not in colors:
            colors[e] = PALETTE[ci % len(PALETTE)]
            ci += 1
    events = {ev["year"]: ev for ev in cfg.get("events", [])}
    vertical = H > W
    left, right = (70, W - 70)
    chart_top, chart_bot = (int(H * 0.25), int(H * 0.86)) if vertical else (int(H * 0.27), int(H * 0.92))
    label_w = int(W * (0.30 if vertical else 0.22))
    bar_h = (chart_bot - chart_top) / top
    W_ = tempfile.mkdtemp(prefix="barrace_")
    frames = []
    # build a timeline of (fractional year index, hold-frames)
    timeline = []
    hook_frames = int(cfg.get("hook_sec", 0.3) * fps)
    timeline += [(0.0, "hook")] * hook_frames
    n_years = y1 - y0
    per = int(spy * fps)
    for i in range(n_years):
        y = y0 + i + 1
        for k in range(per):
            timeline.append((i + (k + 1) / per, None))
        if y in events:
            timeline += [(float(i + 1), "event")] * int(events[y].get("hold", 1.2) * fps)
    timeline += [(float(n_years), "outro")] * int(cfg.get("outro_sec", 4.0) * fps)
    prev_rank = {}
    fT, fS, fY, fL, fV, fE, fSrc = font(64 if vertical else 56), font(34, True), font(170 if vertical else 120), font(40 if vertical else 30, True), font(38 if vertical else 28, True), font(46), font(24, True)
    smooth_pos = {}
    for n, (t, mode) in enumerate(timeline):
        i0 = int(t)
        i1 = min(i0 + 1, n_years)
        a = ease(t - i0)
        vals = {e: c[i0] + (c[i1] - c[i0]) * a for e, c in cum.items()}
        ranked = sorted((e for e in vals if vals[e] > 0), key=lambda e: -vals[e])[:top]
        vmax = max([vals[e] for e in ranked] + [1])
        img = Image.new("RGB", (W, H), "#0b1020")
        d = ImageDraw.Draw(img)
        d.text((W // 2, int(H * (0.06 if vertical else 0.05))), cfg["title"], font=fT, fill="white", anchor="mm")
        d.text((W // 2, int(H * (0.105 if vertical else 0.11))), cfg.get("subtitle", ""), font=fS, fill="#9ca3af", anchor="mm")
        year = y0 + min(int(round(t)), n_years) if mode else y0 + int(t)
        d.text((right, chart_bot - 20) if vertical else (right, chart_bot - 10), str(year), font=fY, fill="#334155", anchor="rb")
        for e in ranked:
            r = ranked.index(e)
            target = r
            cur = smooth_pos.get(e, target)
            cur += (target - cur) * 0.25
            smooth_pos[e] = cur
            ytop = chart_top + cur * bar_h + bar_h * 0.12
            ybot = ytop + bar_h * 0.76
            bw = int((right - left - label_w - 140) * vals[e] / vmax)
            x0 = left + label_w
            d.rounded_rectangle([x0, ytop, x0 + max(bw, 6), ybot], radius=10, fill=colors[e])
            d.text((x0 - 16, (ytop + ybot) / 2), e, font=fL, fill="white", anchor="rm")
            d.text((x0 + max(bw, 6) + 14, (ytop + ybot) / 2), f"{int(round(vals[e])):,}", font=fV, fill="#e5e7eb", anchor="lm")
        msg = None
        if mode == "hook" or (mode is None and t < cfg.get("hook_text_years", 4)):
            msg = cfg.get("hook")
        elif mode == "outro":
            msg = cfg.get("outro")
        else:
            # show the most recent event for ~2 s after it happens
            for ey, ev in events.items():
                if 0 <= (y0 + t) - ey < 2.5:
                    msg = f"{ey}: {ev['text']}"
        if msg:
            box_y = int(H * (0.17 if vertical else 0.16))
            lines, line = [], ""
            for wd in msg.split():
                tst = (line + " " + wd).strip()
                if d.textlength(tst, font=fE) > W - 160:
                    lines.append(line)
                    line = wd
                else:
                    line = tst
            lines.append(line)
            hgt = 58 * len(lines) + 30
            d.rounded_rectangle([60, box_y - 15, W - 60, box_y - 15 + hgt], radius=18, fill="#f59e0b")
            for k, ln in enumerate(lines):
                d.text((W // 2, box_y + 14 + k * 58), ln, font=fE, fill="#111827", anchor="mm")
        d.text((W // 2, H - (90 if vertical else 40)), cfg.get("source", ""), font=fSrc, fill="#6b7280", anchor="mm")
        p = f"{W_}/f{n:05d}.png"
        img.save(p)
    total = len(timeline) / fps
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", f"{W_}/f%05d.png", "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-crf", "18", f"{W_}/silent.mp4"], check=True)
    here = os.path.dirname(os.path.abspath(__file__))
    subprocess.run([sys.executable, os.path.join(here, "..", "engine", "score.py"), f"{W_}/score.wav", str(int(total) + 2), "--seed",
                    str(cfg.get("music_seed", 7))], check=True, capture_output=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{W_}/silent.mp4", "-i", f"{W_}/score.wav", "-filter_complex",
                    "[1:a]loudnorm=I=-16:TP=-1.5[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-t", f"{total:.2f}", out], check=True)
    subprocess.run(["rm", "-rf", W_])
    print(out, f"{total:.1f}s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
