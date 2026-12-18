#!/usr/bin/env python3
"""Turning insert: why the Titanic couldn't turn in time (top-down), stylised-3D plates + simple ship kinematics.

  python3 prog_turning3d.py OUT.mp4 [--vertical] [--still T]

Kinematics (simplified, stated):
- Speed is about 22 knots (37 ft/s), constant: the engines are not shown reversing, because that is disputed.
- The turn starts shortly after the sighting. The yaw rate builds slowly, because a long ship answers its helm slowly.
- The ship turns about a pivot point roughly one third of its length from the bow. Its track lags its heading, so the bow
  swings to port while the stern swings out to starboard.
- The iceberg's offset is solved numerically so that the bow just clears it and the starboard side scrapes along it, as
  the testimony describes. No seconds counter is shown (the "37 seconds" figure is disputed).
Plates (nano-banana-2/edit): turn_ship_b_1.png (ship, top view), turn_ice_a_1.png, turn_ocean_a_1.png.
"""
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

VERT = "--vertical" in sys.argv
W, H = (1080, 1920) if VERT else (1920, 1080)
FPS, DUR = 30, 14.5
PLATES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../pilots/P2-titanic/plates")
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
GOLD, CREAM, RED, ICE = (255, 196, 58), (248, 240, 224), (255, 110, 90), (190, 225, 255)

L_FT, V = 882.0, 37.0            # ship length (ft); speed (ft/s, about 22 knots)
K = 4.0                          # real seconds per video second
T_SIGHT, T_ORDER = 1.8, 2.3      # video times: sighting, then the turn order
D_SIGHT = 1300.0                 # ft from bow to iceberg at sighting (estimates vary, roughly 400-500 yards)
FWD = 330.0                      # contact is confined to the forward ~third (inquiry: damage over ~300 ft)
PIVOT_FROM_BOW = L_FT / 3
ICE_W = 300.0                    # iceberg width on screen (ft), stylised


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def matte(im, grey=(103, 105, 109), lo=14, gain=9):
    a = np.asarray(im.convert("RGB")).astype(np.int16)
    dist = np.abs(a - np.array(grey)).sum(axis=2)
    al = Image.fromarray(np.clip((dist - lo) * gain, 0, 255).astype(np.uint8))
    al = al.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.0))
    out = im.convert("RGBA")
    out.putalpha(al)
    return out, np.asarray(al) > 128


def load_sprites():
    ship, m = matte(Image.open(os.path.join(PLATES, "turn_ship_b_1.png")))
    ys, xs = np.nonzero(m)
    ship = ship.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    ice, mi = matte(Image.open(os.path.join(PLATES, "turn_ice_a_1.png")), lo=18)
    ys2, xs2 = np.nonzero(mi)
    ice = ice.crop((xs2.min() - 20, ys2.min() - 20, xs2.max() + 21, ys2.max() + 21))
    ocean = Image.open(os.path.join(PLATES, "turn_ocean_a_1.png")).convert("RGB")
    row = Image.new("RGB", (ocean.width * 4, ocean.height))
    for k in range(4):
        row.paste(ocean if k % 2 == 0 else ocean.transpose(Image.FLIP_LEFT_RIGHT), (k * ocean.width, 0))
    tiled = Image.new("RGB", (row.width, ocean.height * 4))
    for k in range(4):
        tiled.paste(row if k % 2 == 0 else row.transpose(Image.FLIP_TOP_BOTTOM), (0, k * ocean.height))
    return ship, ice, tiled


# ---------------------------------------------------------------- kinematics (world: x east, y south, ft)
def yaw_rate(tau):
    """rad/s; builds slowly after the order (real seconds since sighting)."""
    t0 = (T_ORDER - T_SIGHT) * K
    return math.radians(0.75) * ease((tau - t0) / 14.0)


def simulate(offset):
    """Return per-frame (tau, center, heading, bow) with the iceberg at (D ahead of bow at sighting, offset south)."""
    dt = 1.0 / FPS * K
    tau = -T_SIGHT * K
    psi = 0.0                                     # heading; +ve = toward port (north, -y)
    phi = 0.0                                     # direction of travel of the pivot point
    pivot = np.array([0.0, 0.0])
    frames = []
    for _ in range(int(DUR * FPS)):
        # the swing levels off at about two points (~22 degrees), the change of heading reported at the inquiries
        r = yaw_rate(tau) * (1 - ease((math.degrees(psi) - 15.0) / 5.0))
        psi += r * dt
        # the track lags the heading while the ship is swinging; the drift decays once the swing stops
        phi_target = psi - 0.45 * psi * (r / math.radians(0.75))
        phi += (phi_target - phi) * min(1.0, dt / 1.0)
        pivot = pivot + V * dt * np.array([math.cos(phi), -math.sin(phi)])
        hd = np.array([math.cos(psi), -math.sin(psi)])
        center = pivot - (L_FT / 2 - PIVOT_FROM_BOW) * hd
        frames.append((tau, center.copy(), psi))
        tau += dt
    # the bow position at sighting defines where the iceberg sits
    i_s = int(T_SIGHT * FPS)
    c, p = frames[i_s][1], frames[i_s][2]
    bow0 = c + L_FT / 2 * np.array([math.cos(p), -math.sin(p)])
    ice = bow0 + np.array([D_SIGHT, offset])
    return frames, ice


def to_ship(pt, center, psi):
    """World point -> ship frame (u forward from center, w toward starboard)."""
    d = pt - center
    hd = np.array([math.cos(psi), -math.sin(psi)])
    st = np.array([math.sin(psi), math.cos(psi)])   # starboard = right of heading
    return float(d @ hd), float(d @ st)


def solve_offset(half_beam, r_ice, target_pen=7.0):
    lo, hi = -600.0, 400.0
    for _ in range(40):
        mid = (lo + hi) / 2
        frames, ice = simulate(mid)
        pen = 0.0
        for _, c, p in frames:
            u, w = to_ship(ice, c, p)
            if L_FT / 2 - FWD < u < L_FT / 2:
                pen = max(pen, r_ice - (w - half_beam))
        if pen > target_pen:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


# ---------------------------------------------------------------- rendering
def main():
    out = sys.argv[1]
    ship, ice, ocean = load_sprites()
    al = np.asarray(ship)[:, :, 3] > 128
    edge = np.array([(np.nonzero(al[:, x])[0].max() if al[:, x].any() else 0) for x in range(ship.width)])
    ft_per_px_ship = L_FT / ship.width
    half_beam = ship.height * ft_per_px_ship / 2
    ice_scale = ICE_W / ice.width
    r_ice = 0.46 * ICE_W
    offset = solve_offset(half_beam * 0.92, r_ice)
    frames, ice_pos = simulate(offset)
    print(f"half-beam {half_beam:.0f} ft, iceberg offset {offset:.0f} ft south of the bow line (negative = north)")
    fonts = (ImageFont.truetype(FONT, 58 if not VERT else 70), ImageFont.truetype(FONT, 30 if not VERT else 38))

    contacts = []          # (u along ship) where the ice touched
    chunks = []            # ice fragments: [x, y, vx, vy, life]
    trail = []
    ocean_ft = 1.6         # ft per ocean-texture pixel
    rng = np.random.default_rng(5)

    def frame_at(k):
        t = k / FPS
        tau, c, psi = frames[k]
        hd = np.array([math.cos(psi), -math.sin(psi)])
        stern = c - L_FT / 2 * hd
        trail.append(stern.copy())
        u, w = to_ship(ice_pos, c, psi)
        pen = r_ice - (w - half_beam * 0.92)
        touching = pen > 0 and L_FT / 2 - FWD < u < L_FT / 2
        if touching:
            contacts.append(u)
            st = np.array([math.sin(psi), math.cos(psi)])
            p = c + u * hd + half_beam * st
            for _ in range(3):
                chunks.append([p[0], p[1], rng.normal(0, 6) - V * 0.15, rng.normal(10, 6), 1.0])
        # camera: wide, ahead of the ship, then push in on the contact
        z = ease((t - 6.0) / 4.0)
        focus = c + (380 - 330 * z) * hd + np.array([0, 60 * z])
        px_ft = (0.62 + 0.38 * z) if not VERT else (0.72 + 0.38 * z)
        ang = 0.0 if not VERT else -math.pi / 2       # vertical: ship travels up the frame
        ca, sa = math.cos(ang), math.sin(ang)

        def scr(p):
            d = (np.asarray(p) - focus) * px_ft
            return (W / 2 + d[0] * ca - d[1] * sa, H * (0.55 if VERT else 0.56) + d[0] * sa + d[1] * ca)

        # ocean (world-fixed texture)
        A = np.array([[px_ft * ocean_ft * ca, -px_ft * ocean_ft * sa], [px_ft * ocean_ft * sa, px_ft * ocean_ft * ca]])
        org = np.array(scr(np.array([-1500.0, -2500.0])))
        inv = np.linalg.inv(A)
        coeff = (inv[0, 0], inv[0, 1], -(inv[0] @ org), inv[1, 0], inv[1, 1], -(inv[1] @ org))
        img = ocean.transform((W, H), Image.AFFINE, coeff, resample=Image.BILINEAR)
        img = Image.fromarray(np.clip(np.asarray(img).astype(np.float32) * 0.92 + 2, 0, 255).astype(np.uint8))

        # wake and bow wave (soft foam)
        fl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        fd = ImageDraw.Draw(fl)
        n = len(trail)
        for i in range(1, n):
            age = (n - i) / FPS
            a0, a1 = scr(trail[i - 1]), scr(trail[i])
            al = int(120 * max(0, 1 - age / 7.0))
            wdt = int((14 + 26 * min(1, age / 3)) * px_ft)
            if al > 0:
                fd.line([a0, a1], fill=(220, 235, 245, al), width=max(2, wdt))
        bow = c + L_FT / 2 * hd
        st = np.array([math.sin(psi), math.cos(psi)])
        for sg in (-1, 1):
            fd.line([scr(bow - 30 * hd), scr(bow - 300 * hd + sg * 150 * st)], fill=(230, 240, 250, 38), width=max(3, int(22 * px_ft)))
        fl = fl.filter(ImageFilter.GaussianBlur(4))
        img.paste(fl, (0, 0), fl)

        # iceberg: dim before the sighting, revealed after
        vis = 0.35 + 0.65 * ease((t - T_SIGHT + 0.6) / 0.8)
        isz = int(ice.width * ice_scale * px_ft), int(ice.height * ice_scale * px_ft)
        ic = ice.resize(isz, Image.LANCZOS).rotate(math.degrees(ang) * 0 + 0, expand=True)
        if VERT:
            ic = ic.rotate(90, expand=True)
        a = np.asarray(ic).astype(np.float32)
        a[:, :, :3] *= vis
        ic = Image.fromarray(a.astype(np.uint8))
        q = scr(ice_pos)
        img.paste(ic, (int(q[0] - ic.width / 2), int(q[1] - ic.height / 2)), ic)

        # ship sprite with scrape marks drawn in ship space
        sp = ship.copy()
        sd = ImageDraw.Draw(sp)
        for b in sorted(set(int(u_ // 14) for u_ in contacts)):
            xpx = int((b * 14 + 7 + L_FT / 2) / ft_per_px_ship)
            if 0 <= xpx < len(edge) and edge[xpx] > 0:
                yb = edge[xpx] - 5
                j = (b * 7919) % 5
                sd.line([(xpx - 6, yb - 1 - j % 2), (xpx + 4 + j, yb + 1)], fill=(60, 18, 14, 255), width=3)
        sw, sh = int(sp.width * ft_per_px_ship * px_ft), int(sp.height * ft_per_px_ship * px_ft)
        sp = sp.resize((sw, sh), Image.LANCZOS)
        rot = math.degrees(psi) + (90 if VERT else 0)
        sp = sp.rotate(rot, resample=Image.BICUBIC, expand=True)
        q = scr(c)
        img.paste(sp, (int(q[0] - sp.width / 2), int(q[1] - sp.height / 2)), sp)

        # deck-light glow over the ship (warm), and ice fragments
        d = ImageDraw.Draw(img, "RGBA")
        for ch in chunks:
            ch[0] += ch[2] / FPS * K
            ch[1] += ch[3] / FPS * K
            ch[4] -= 0.02
            if ch[4] > 0:
                p = scr((ch[0], ch[1]))
                r = 3 + 3 * ch[4]
                d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=ICE + (int(230 * ch[4]),))
        chunks[:] = [ch for ch in chunks if ch[4] > 0]
        if touching:
            p = scr(c + u * hd + half_beam * st)
            for _ in range(6):
                ang2 = rng.uniform(0, 2 * math.pi)
                rr = rng.uniform(8, 30)
                d.line([p, (p[0] + rr * math.cos(ang2), p[1] + rr * math.sin(ang2))], fill=(235, 245, 255, 200), width=2)

        # heading guide: the original course (dashed) vs. where the bow points
        if T_ORDER - 0.2 < t < 11.5:
            al = int(150 * min(1, (t - T_ORDER + 0.2) / 0.5))
            for s0 in range(0, 1700, 90):
                a0 = scr(bow + np.array([s0, 0.0]))
                a1 = scr(bow + np.array([s0 + 50, 0.0]))
                d.line([a0, a1], fill=CREAM + (al // 2,), width=3)
            d.line([scr(bow), scr(bow + 900 * hd)], fill=GOLD + (al,), width=4)

        def caption(text, t0, t1, col):
            if "--no-captions" in sys.argv:
                return
            if t0 <= t <= t1:
                al = min(1, (t - t0) / 0.3, (t1 - t) / 0.3)
                y = int(H * (0.09 if not VERT else 0.12))
                for n_, ln in enumerate(text.split("\n")):
                    d.text((W // 2, y + n_ * fonts[0].size * 1.1), ln, font=fonts[0], fill=col + (int(255 * al),),
                           anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0, int(210 * al)))

        nl = "\n" if VERT else " "
        caption(f"22 KNOTS ON A{nl}MOONLESS NIGHT", 0.1, 1.75, CREAM)
        caption(f"ICEBERG,{nl}RIGHT AHEAD!", 1.8, 3.9, RED)
        caption(f"HARD TURN TO PORT", 4.0, 6.0, GOLD)
        caption(f"NEARLY 900 FEET OF{nl}SHIP TURNS SLOWLY", 6.1, 9.4, GOLD)
        caption(f"THE ICE SCRAPES{nl}THE STARBOARD SIDE", 9.5, 12.4, ICE)
        caption(f"BELOW THE{nl}WATERLINE", 12.5, 14.4, ICE)
        # legend for the guide lines
        if 3.4 < t < 11.5:
            ly = int(H * (0.9 if not VERT else 0.86))
            d.line([(60, ly), (110, ly)], fill=GOLD, width=5)
            d.text((122, ly), "WHERE THE BOW POINTS", font=fonts[1], fill=GOLD, anchor="lm", stroke_width=3, stroke_fill=(0, 0, 0))
            d.line([(60, ly + 48), (80, ly + 48)], fill=CREAM, width=4)
            d.line([(92, ly + 48), (110, ly + 48)], fill=CREAM, width=4)
            d.text((122, ly + 48), "ORIGINAL COURSE", font=fonts[1], fill=CREAM, anchor="lm", stroke_width=3, stroke_fill=(0, 0, 0))
        return img

    if "--still" in sys.argv:
        ts = float(sys.argv[sys.argv.index("--still") + 1])
        img = None
        for k in range(int(ts * FPS) + 1):
            img = frame_at(k)
        img.save(out)
        return
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", out],
                         stdin=subprocess.PIPE)
    for k in range(len(frames)):
        p.stdin.write(frame_at(k).tobytes())
    p.stdin.close()
    p.wait()
    print(out, "contact frames:", len(contacts), "final heading change %.1f deg" % math.degrees(frames[-1][2]))


if __name__ == "__main__":
    main()
