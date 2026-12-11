#!/usr/bin/env python3
"""Bar chart race v2: starfield background, flags on bars, animated 'current leader' hero with waving flag,
photo milestone cards, glowing year + timeline. Vertical (1080x1920) or landscape (1920x1080).

  python3 barrace2.py CONFIG.json OUT.mp4
"""
import csv
import json
import math
import os
import random
import subprocess
import sys
import tempfile
from collections import defaultdict

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FB = subprocess.run(["fc-match", "-f", "%{file}", "Inter:style=Black"], capture_output=True, text=True).stdout
FS = subprocess.run(["fc-match", "-f", "%{file}", "Inter:style=Bold"], capture_output=True, text=True).stdout or FB
_fc = {}


def font(sz, black=True):
    k = (sz, black)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FB if black else FS, sz)
    return _fc[k]


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rounded(img, r):
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, img.size[0] - 1, img.size[1] - 1], radius=r, fill=255)
    out = img.convert("RGBA")
    out.putalpha(m)
    return out


def wave(flag, t, amp=10):
    """Waving-flag effect: per-column vertical shift + shading."""
    a = np.asarray(flag.convert("RGBA")).astype(np.float32)
    h, w = a.shape[:2]
    out = np.zeros((h + 2 * amp, w, 4), np.float32)
    for x in range(w):
        ph = x / w * 2 * math.pi * 1.2 - t * 4
        dy = int(amp * math.sin(ph) * (x / w) ** 0.7)
        shade = 1.0 + 0.18 * math.cos(ph) * (x / w) ** 0.7
        col = a[:, x, :].copy()
        col[:, :3] = np.clip(col[:, :3] * shade, 0, 255)
        out[amp + dy:amp + dy + h, x, :] = col
    return Image.fromarray(out.astype(np.uint8), "RGBA")


def starfield(W, H, seed=3):
    rng = random.Random(seed)
    bg = Image.new("RGB", (W, H))
    g = np.zeros((H, W, 3), np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    g[:] = np.array([8, 12, 28], np.float32)
    for (cx, cy, r, col) in [(0.2, 0.25, 0.55, (60, 30, 110)), (0.85, 0.7, 0.6, (20, 60, 120)), (0.5, 1.0, 0.5, (90, 30, 60))]:
        d = np.sqrt(((xx - cx * W) / W) ** 2 + ((yy - cy * H) / H) ** 2)
        k = np.clip(1 - d / r, 0, 1) ** 2 * 0.55
        g += k[..., None] * np.array(col, np.float32)
    bg = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8))
    stars = [(rng.random() * W, rng.random() * H, rng.random() ** 3 * 2.2 + 0.4, rng.random() * 6.28) for _ in range(int(W * H / 2600))]
    return bg, stars


def main(cfg_path, out):
    cfg = json.load(open(cfg_path))
    base = os.path.dirname(os.path.abspath(cfg_path))
    W, H = cfg.get("size", [1080, 1920])
    V = H > W
    fps, spy, top = cfg.get("fps", 30), cfg.get("sec_per_year", 0.55), cfg.get("top", 8)
    drop = set(cfg.get("drop", []))
    annual = defaultdict(lambda: defaultdict(float))
    for r in csv.DictReader(open(os.path.join(base, cfg["csv"]))):
        if r["entity"] in drop or not r[cfg["value_col"]]:
            continue
        annual[r["entity"]][int(r["year"])] += float(r[cfg["value_col"]])
    y0, y1 = cfg["start"], cfg["end"]
    n_years = y1 - y0
    cum = {}
    for e, d in annual.items():
        s, arr = 0.0, []
        for y in range(y0, y1 + 1):
            s += d.get(y, 0.0)
            arr.append(s)
        cum[e] = arr
    ent = cfg["entities"]  # name -> {label, flag, color, [label_after, flag_after, switch_year]}

    def label(e, yr):
        m = ent.get(e, {})
        if m.get("switch_year") and yr >= m["switch_year"]:
            return m.get("label_after", m.get("label", e))
        return m.get("label", e)

    flag_cache = {}

    photo_cache = {}

    def hero_photo(path, w, h):
        if (path, w, h) not in photo_cache:
            src = Image.open(os.path.join(base, path)).convert("RGB")
            s1 = max(w / src.width, h / src.height)
            bg = src.resize((int(src.width * s1) + 1, int(src.height * s1) + 1), Image.LANCZOS)
            bg = bg.crop(((bg.width - w) // 2, (bg.height - h) // 2, (bg.width - w) // 2 + w, (bg.height - h) // 2 + h))
            bg = bg.filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * 0.55))
            s2 = min(w / src.width, h / src.height)
            fg = src.resize((max(1, int(src.width * s2)), max(1, int(src.height * s2))), Image.LANCZOS)
            bg.paste(fg, ((w - fg.width) // 2, (h - fg.height) // 2))
            m = Image.new("L", (w, h), 0)
            ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=28, fill=255)
            bg = bg.convert("RGBA"); bg.putalpha(m)
            photo_cache[(path, w, h)] = bg
        return photo_cache[(path, w, h)].copy()

    def flag(e, yr, w, h):
        m = ent.get(e, {})
        f = m.get("flag_after") if m.get("flag_after") and m.get("switch_year") and yr >= m["switch_year"] else m.get("flag")
        k = (f, w, h)
        if k not in flag_cache:
            if f and os.path.exists(os.path.join(base, f)):
                im = Image.open(os.path.join(base, f)).convert("RGB")
                s = max(w / im.width, h / im.height)
                im = im.resize((int(im.width * s + 1), int(im.height * s + 1)), Image.LANCZOS)
                im = im.crop((0, (im.height - h) // 2, w, (im.height - h) // 2 + h))  # left-anchored: keeps cantons/emblems
            else:
                im = Image.new("RGB", (w, h), hexrgb(m.get("color", "#3b82f6")))
                ImageDraw.Draw(im).text((w // 2, h // 2), m.get("badge", label(e, yr)[:3].upper()), font=font(int(h * 0.42)), fill="white", anchor="mm")
            flag_cache[k] = im
        return flag_cache[k]

    events = cfg.get("events", [])
    photos = {}
    for ev in events:
        if ev.get("photo") and os.path.exists(os.path.join(base, ev["photo"])):
            photos[ev["photo"]] = Image.open(os.path.join(base, ev["photo"])).convert("RGB")

    # timeline
    tl, tags = [], []
    co = cfg.get("cold_open")
    if co:  # start on a full, moving board near the climax, then rewind to the start
        N = int(co["sec"] * fps)
        for k in range(N):
            tl.append((co["from"] - y0) + (co["to"] - co["from"]) * k / N)
            tags.append("cold")
        R = int(co.get("rewind_sec", 0.6) * fps)
        for k in range(R):
            tl.append((co["to"] - y0) * (1 - ease((k + 1) / R)))
            tags.append("rewind")
    ev_by_year = {ev["year"]: ev for ev in events}
    sy = cfg.get("start_year", y0)
    hook_n = int(cfg.get("hook_sec", 0) * fps)
    for i in range(sy - y0, n_years + 1):
        if i > sy - y0:
            yy = y0 + i
            spy_y = cfg.get("fast_spy", spy) if yy <= cfg.get("fast_until", 0) else spy
            for a_, b_, v_ in cfg.get("spy_ranges", []):
                if a_ <= yy <= b_:
                    spy_y = v_
            per = int(spy_y * fps)
            for k in range(per):
                tl.append(i - 1 + (k + 1) / per)
                tags.append("hook" if len(tl) <= len(tags) + hook_n and sum(1 for g in tags if g == "hook") < hook_n and not co else None)
        y = y0 + i
        if y in ev_by_year:
            hold = int(ev_by_year[y].get("hold", 0.8) * fps)
            tl += [float(i)] * hold
            tags += [None] * hold
    oc = int(cfg.get("outro_sec", 4) * fps)
    tl += [float(n_years)] * oc
    tags += ["outro"] * oc

    bg, stars = starfield(W, H)
    # layout
    if V:
        hero = tuple(cfg.get("hero_box", (90, 260, W - 90, 800)))  # leader panel box
        bars = (60, 1000, W - 60, 1660)
        year_xy = (W - 70, 1760)
        tline = (90, 1800, W - 90)
        title_y, sub_y = 110, 175
    else:
        hero = (1240, 230, W - 70, 860)
        bars = tuple(cfg.get("bars_box", (70, 230, 1180, 930)))
        year_xy = (W - 80, 1000)
        tline = (70, 1010, 1180)
        title_y, sub_y = 70, 130
    row_h = (bars[3] - bars[1]) / top
    fw, fh = int(row_h * 0.62 * 1.5), int(row_h * 0.62)
    lw_ = cfg.get("label_w", 0)
    smooth = {}
    leader_prev, leader_change_t = None, -99
    work = tempfile.mkdtemp(prefix="br2_")
    vmax_s = None
    for n, t in enumerate(tl):
        sec = n / fps
        i0 = int(t)
        i1 = min(i0 + 1, n_years)
        a = ease(t - i0)
        vals = {e: c[i0] + (c[i1] - c[i0]) * a for e, c in cum.items()}
        yr = y0 + int(round(t)) if t - i0 > 0.5 else y0 + i0
        if cfg.get("year_label") == "ceil":
            yr = y0 + int(np.ceil(t - 1e-6))
        ranked = sorted((e for e in vals if vals[e] > 0), key=lambda e: -vals[e])
        shown = ranked[:top]
        vmax = vals[shown[0]] if shown else 1
        vmax_s = vmax if (vmax_s is None or tags[n] == 'rewind') else max(vmax, vmax_s + (vmax - vmax_s) * 0.15)
        img = bg.copy()
        d = ImageDraw.Draw(img, "RGBA")
        for (sx, sy, sr, ph) in stars:
            al = int(140 + 110 * math.sin(sec * 2 + ph))
            d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 255, 255, al))
        # title
        tf = font(66 if V else 58)
        while d.textlength(cfg["title"], font=tf) > W - 100:
            tf = font(tf.size - 2)
        d.text((W // 2, title_y), cfg["title"], font=tf, fill="white", anchor="mm")
        d.text((W // 2, sub_y), cfg.get("subtitle", ""), font=font(30 if V else 28, False), fill=(170, 180, 205), anchor="mm")
        # hero: current leader
        leader = shown[0] if shown else None
        if leader != leader_prev and tags[n] != "rewind":
            leader_change_t = sec if leader_prev is not None else -99
            leader_prev_old = leader_prev
            leader_prev = leader
        k = ease((sec - leader_change_t) / 0.6)
        hx0, hy0, hx1, hy1 = hero
        panel = Image.new("RGBA", (hx1 - hx0, hy1 - hy0), (0, 0, 0, 0))
        pd = ImageDraw.Draw(panel)
        pd.rounded_rectangle([0, 0, panel.width - 1, panel.height - 1], radius=36, fill=(255, 255, 255, 18), outline=(255, 255, 255, 60), width=2)
        img.paste(panel, (hx0, hy0), panel)
        hp, hsub = (ent.get(leader, {}).get("photo"), ent.get(leader, {}).get("sub", "")) if leader else (None, "")
        if leader and ent[leader].get("eras"):
            era = [e_ for e_ in ent[leader]["eras"] if e_[0] <= yr] or ent[leader]["eras"][:1]
            hsub, hp = era[-1][1], (era[-1][2] or ent[leader].get("hero_icon"))
        if leader and hp and os.path.exists(os.path.join(base, hp)):
            cx = (hx0 + hx1) // 2
            ph = hero_photo(hp, hx1 - hx0 - 16, hy1 - hy0 - 16)
            gr = Image.new("L", (1, ph.height), 0)
            for yy in range(ph.height):
                gr.putpixel((0, yy), int(235 * max(0, (yy - ph.height * 0.55) / (ph.height * 0.45)) ** 1.2))
            shade = Image.new("RGBA", ph.size, (5, 8, 20, 255)); shade.putalpha(gr.resize(ph.size))
            ph = Image.alpha_composite(ph, Image.composite(shade, Image.new("RGBA", ph.size, (0, 0, 0, 0)), ph.getchannel("A")))
            ph.putalpha(Image.eval(ph.getchannel("A"), lambda v: int(v * k)))
            img.paste(ph, (hx0 + 8, hy0 + 8), ph)
            if cfg.get("hero_flag_badge") and ent[leader].get("flag"):
                fbw, fbh = (150, 100) if V else (132, 88)
                fb = rounded(flag(leader, yr, fbw, fbh), 10)
                sh = Image.new("RGBA", (fbw + 24, fbh + 24), (0, 0, 0, 0))
                ImageDraw.Draw(sh).rounded_rectangle([12, 14, fbw + 12, fbh + 14], radius=12, fill=(0, 0, 0, 150))
                sh = sh.filter(ImageFilter.GaussianBlur(6))
                fx_, fy_ = hx0 + 28, hy0 + 40
                img.paste(sh, (fx_ - 12, fy_ - 12), sh)
                fb.putalpha(Image.eval(fb.getchannel("A"), lambda v: int(v * k)))
                img.paste(fb, (fx_, fy_), fb)
                ImageDraw.Draw(img, "RGBA").rounded_rectangle([fx_, fy_, fx_ + fbw, fy_ + fbh], radius=10, outline=(255, 255, 255, int(200 * k)), width=3)
            d = ImageDraw.Draw(img, "RGBA")
            d.rounded_rectangle([cx - 70, hy0 - 26, cx + 70, hy0 + 26], radius=26, fill=(245, 158, 11, 255))
            d.text((cx, hy0), "#1 NOW", font=font(30), fill=(17, 24, 39), anchor="mm")
            nf = font(56 if V else 50)
            while d.textlength(label(leader, yr).upper(), font=nf) > hx1 - hx0 - 40:
                nf = font(nf.size - 2)
            d.text((cx, hy1 - 100), label(leader, yr).upper(), font=nf, fill=(255, 255, 255, int(255 * k)), anchor="mm")
            sub = hsub
            vt = f"{int(round(vals[leader])):,}{cfg.get('unit', '')}" + (f"  ·  {sub}" if sub else "")
            vf = font(44 if V else 40, False)
            while d.textlength(vt, font=vf) > hx1 - hx0 - 40:
                vf = font(vf.size - 2, False)
            d.text((cx, hy1 - 42), vt, font=vf, fill=(245, 158, 11, 255), anchor="mm")
            if 0 < sec - leader_change_t < 0.35 and n > 5:
                d.rounded_rectangle([hx0, hy0, hx1, hy1], radius=36, outline=(255, 255, 255, int(220 * (1 - (sec - leader_change_t) / 0.35))), width=8)
        elif leader:
            pw = int((hx1 - hx0) * 0.62)
            ph_ = int(pw * 2 / 3)
            fl = wave(flag(leader, yr, pw, ph_), sec)
            sc = 0.8 + 0.2 * k
            fl = fl.resize((int(fl.width * sc), int(fl.height * sc)), Image.LANCZOS)
            glow = Image.new("RGBA", (fl.width + 80, fl.height + 80), (0, 0, 0, 0))
            ImageDraw.Draw(glow).rounded_rectangle([40, 40, fl.width + 40, fl.height + 40], radius=20, fill=hexrgb(ent.get(leader, {}).get("color", "#ffffff")) + (150,))
            glow = glow.filter(ImageFilter.GaussianBlur(28))
            cx = (hx0 + hx1) // 2
            fy = hy0 + 60
            img.paste(glow, (cx - glow.width // 2, fy - 40), glow)
            fl.putalpha(Image.eval(fl.getchannel("A"), lambda v: int(v * k)))
            img.paste(fl, (cx - fl.width // 2, fy), fl)
            d = ImageDraw.Draw(img, "RGBA")
            d.rounded_rectangle([cx - 70, hy0 - 26, cx + 70, hy0 + 26], radius=26, fill=(245, 158, 11, 255))
            d.text((cx, hy0), "#1 NOW", font=font(30), fill=(17, 24, 39), anchor="mm")
            lf = font(64 if V else 56)
            while d.textlength(label(leader, yr).upper(), font=lf) > hx1 - hx0 - 40:
                lf = font(lf.size - 2)
            d.text((cx, hy1 - 120), label(leader, yr).upper(), font=lf, fill=(255, 255, 255, int(255 * k)), anchor="mm")
            d.text((cx, hy1 - 50), f"{int(round(vals[leader])):,}{cfg.get('unit', '')}", font=font(52 if V else 46, False), fill=(245, 158, 11, 255), anchor="mm")
            if 0 < sec - leader_change_t < 0.35 and n > 5:
                d.rounded_rectangle([hx0, hy0, hx1, hy1], radius=36, outline=(255, 255, 255, int(220 * (1 - (sec - leader_change_t) / 0.35))), width=8)
        # bars
        bx0, by0, bx1, by1 = bars
        for e in shown:
            r = shown.index(e)
            cur = smooth.get(e, float(r) if n == 0 else float(top))
            cur += (r - cur) * (1.0 if tags[n] == "rewind" else 0.22)
            smooth[e] = cur
        for e in sorted(shown, key=lambda e: -smooth[e]):
            cur = smooth[e]
            yt = by0 + cur * row_h + row_h * 0.12
            yb = yt + row_h * 0.76
            yc = (yt + yb) / 2
            col = hexrgb(ent.get(e, {}).get("color", "#3b82f6"))
            fx = bx0 + 56
            d.text((bx0 + 22, yc), str(shown.index(e) + 1), font=font(34), fill=(150, 160, 190), anchor="mm")
            if cfg.get("no_icons"):
                x0 = fx
            else:
                fimg = rounded(flag(e, yr, fw, fh), 8)
                img.paste(fimg, (int(fx), int(yc - fh / 2)), fimg)
                x0 = fx + fw + 16
            maxw = bx1 - x0 - cfg.get("value_pad", 150)
            bw = max(12, int(maxw * vals[e] / vmax_s))
            grad = Image.new("RGBA", (bw, int(yb - yt)))
            ga = np.zeros((grad.height, bw, 4), np.uint8)
            lo = np.array(col) * 0.65
            for xx in range(bw):
                c = lo + (np.array(col) - lo) * (xx / max(bw - 1, 1))
                ga[:, xx, :3] = c
            ga[:, :, 3] = 255
            ga[: max(2, grad.height // 3), :, :3] = np.clip(ga[: max(2, grad.height // 3), :, :3].astype(int) + 35, 0, 255)
            grad = rounded(Image.fromarray(ga, "RGBA"), max(2, min(int((yb - yt) / 2.6), bw // 2 - 1)))
            img.paste(grad, (int(x0), int(yt)), grad)
            d = ImageDraw.Draw(img, "RGBA")
            name = label(e, yr)
            nf = font(32 if V else 28)
            if d.textlength(name, font=nf) + 30 < bw:
                d.text((x0 + 18, yc), name, font=nf, fill="white", anchor="lm")
                d.text((x0 + bw + 14, yc), f"{int(round(vals[e])):,}{cfg.get('unit', '')}", font=font(32 if V else 28, False), fill=(230, 235, 245), anchor="lm")
            else:
                d.text((x0 + bw + 14, yc), f"{name}  {int(round(vals[e])):,}{cfg.get('unit', '')}", font=font(30 if V else 26, False), fill=(230, 235, 245), anchor="lm")
        if tags[n] == "rewind":
            bx0_, by0_, bx1_, by1_ = bars
            d.rectangle([0, by0_ - 20, W, by1_ + 20], fill=(5, 8, 20, 150))
            cy_ = (by0_ + by1_) // 2
            bt = f"REWIND TO {y0}"
            bw_ = d.textlength(bt, font=font(58)) / 2 + 60
            d.rounded_rectangle([W // 2 - bw_, cy_ - 70, W // 2 + bw_, cy_ + 70], radius=36, fill=(245, 158, 11, 235))
            d.text((W // 2, cy_), bt, font=font(58), fill=(17, 24, 39), anchor="mm")
        # year + timeline
        d.text(year_xy, str(yr), font=font(150 if V else 110), fill=(255, 255, 255, 60), anchor="rm")
        tx0, ty, tx1 = tline
        d.rounded_rectangle([tx0, ty + 60, tx1, ty + 68], radius=4, fill=(255, 255, 255, 40))
        prog = t / n_years
        d.rounded_rectangle([tx0, ty + 60, tx0 + (tx1 - tx0) * prog, ty + 68], radius=4, fill=(245, 158, 11, 255))
        for ev in events:
            ex = tx0 + (tx1 - tx0) * (ev["year"] - y0) / n_years
            d.ellipse([ex - 5, ty + 59, ex + 5, ty + 69], fill=(255, 255, 255, 200 if ev["year"] <= yr else 70))
        d.text((W // 2, H - (40 if V else 28)), cfg.get("source", ""), font=font(22, False), fill=(120, 130, 155), anchor="mm")
        # hook / event / outro card
        msg, photo, ev_flag = None, None, None
        if tags[n] in ("cold", "rewind"):
            msg = cfg.get("cold_text")
        elif tags[n] == "hook" or (not co and not hook_n and t < cfg.get("hook_years", 3)):
            msg = cfg.get("hook")
        elif tags[n] == "outro":
            msg = cfg.get("outro")
        else:
            for ev in events:
                age = (y0 + t) - ev["year"]
                if -0.05 <= age < ev.get("show", 2.6):
                    msg, photo = f"{ev['year']}  ·  {ev['text']}", ev.get("photo")
                    ev_flag = ev.get("entity")
                    slide = ease((age + 0.05) / 0.35) * (1 - ease((age - ev.get('show', 2.6) + 0.35) / 0.35))
        if msg:
            cw = W - 120 if V else 1100
            cx0 = (W - cw) // 2 if V else 70
            cy0 = 238 if V else 940 - 0
            if not V:
                cy0 = 150
            pic = None
            if photo and photo in photos:
                p = photos[photo]
                ph2 = 120 if V else 120
                s = ph2 / p.height
                pic = rounded(p.resize((int(p.width * s), ph2), Image.LANCZOS), 14)
            elif ev_flag:
                pic = rounded(flag(ev_flag, yr, 165 if V else 150, 110 if V else 100), 12)
            nf = font(40 if V else 34)
            text_w = cw - 60 - (pic.width + 24 if pic else 0)
            lines, line = [], ""
            for wd in msg.split():
                tt = (line + " " + wd).strip()
                if d.textlength(tt, font=nf) > text_w:
                    lines.append(line)
                    line = wd
                else:
                    line = tt
            lines.append(line)
            chh = max(len(lines) * 52 + 40, (pic.height + 30) if pic else 0)
            card = Image.new("RGBA", (cw, chh), (0, 0, 0, 0))
            cd = ImageDraw.Draw(card)
            cd.rounded_rectangle([0, 0, cw - 1, chh - 1], radius=24, fill=(245, 158, 11, 240))
            tx = 30
            if pic:
                card.paste(pic, (15, (chh - pic.height) // 2), pic)
                tx = pic.width + 39
            for li, ln in enumerate(lines):
                cd.text((tx, chh / 2 - (len(lines) - 1) * 26 + li * 52), ln, font=nf, fill=(17, 24, 39), anchor="lm")
            yy = cy0 if V else cy0
            if V:
                yy = hero[3] + 18 + max(0, (170 - chh) // 2)
            img.paste(card, (cx0, int(yy)), card)
        if tags[n] == "outro" and cfg.get("follow_button", True):
            oi = n - tags.index("outro")
            ot = oi / fps
            app = ease(min(1.0, ot / 0.35))
            clicked = ot >= 1.3
            pulse = 1.0 + (0.06 * np.sin((ot - 0.35) * 2 * np.pi * 1.6) if 0.35 < ot < 1.3 else 0)
            if 1.3 <= ot < 1.45:
                pulse = 0.92
            bw_, bh_ = (int(500 * pulse), int(110 * pulse)) if V else (int(480 * pulse), int(96 * pulse))
            bcx = (60 + 250) if V else (hero[0] + hero[2]) // 2
            bcy = int((year_xy[1] if V else hero[3] + 62) + (1 - app) * 120)
            btn = Image.new("RGBA", (bw_ + 40, bh_ + 40), (0, 0, 0, 0))
            bd = ImageDraw.Draw(btn)
            bd.rounded_rectangle([20, 26, bw_ + 20, bh_ + 26], radius=bh_ // 2, fill=(0, 0, 0, 110))
            fillc = (55, 60, 75, 255) if clicked else (229, 9, 20, 255)
            bd.rounded_rectangle([20, 20, bw_ + 20, bh_ + 20], radius=bh_ // 2, fill=fillc)
            txt = "FOLLOWING \u2713" if clicked else "FOLLOW FOR MORE"
            bd.text((20 + bw_ // 2, 20 + bh_ // 2), txt, font=font(int(bh_ * 0.42)), fill="white", anchor="mm")
            btn.putalpha(Image.eval(btn.getchannel("A"), lambda v: int(v * app)))
            img.paste(btn, (bcx - btn.width // 2, bcy - btn.height // 2), btn)
            if 1.2 <= ot < 1.7:  # tap ripple
                rr = int(30 + (ot - 1.2) * 260)
                rp = Image.new("RGBA", img.size, (0, 0, 0, 0))
                ImageDraw.Draw(rp).ellipse([bcx + bw_ // 4 - rr, bcy - rr, bcx + bw_ // 4 + rr, bcy + rr], outline=(255, 255, 255, int(230 * (1.7 - ot) / 0.5)), width=6)
                img = Image.alpha_composite(img.convert("RGBA"), rp).convert(img.mode)
        img.save(f"{work}/f{n:05d}.png")
    total = len(tl) / fps
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", f"{work}/f%05d.png", "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-crf", "17", f"{work}/silent.mp4"], check=True)
    subprocess.run([sys.executable, os.path.join(HERE, "..", "engine", "score.py"), f"{work}/score.wav", str(int(total) + 2), "--seed",
                    str(cfg.get("music_seed", 7))], check=True, capture_output=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{work}/silent.mp4", "-i", f"{work}/score.wav", "-filter_complex",
                    "[1:a]loudnorm=I=-16:TP=-1.5[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-t", f"{total:.2f}", out], check=True)
    subprocess.run(["rm", "-rf", work])
    print(out, f"{total:.1f}s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
