"""Exact frictionless-slide kinematics on curves, by energy conservation: v = sqrt(2 g (y0 - y)).
A curve is a dense polyline (x, y); time to reach each vertex = sum ds / v_mid (with the singular start handled analytically)."""
import numpy as np
G = 9.81

def cycloid(R, th_end, n=4000, th0=0.0):
    th = np.linspace(0, th_end, n)
    return R * (th - np.sin(th)), -R * (1 - np.cos(th))

def straight(L, H, n=4000):
    t = np.linspace(0, 1, n)
    return L * t, -H * t

def arc(L, H, n=4000):
    r = (L * L + H * H) / (2 * H)          # circle through (0,0) and (L,-H), horizontal tangent at the end
    cx, cy = L, -H + r
    a0 = np.arctan2(0 - cy, 0 - cx); a1 = -np.pi / 2
    a = np.linspace(a0, a1, n)
    return cx + r * np.cos(a), cy + r * np.sin(a)

def dip(L, H, D=11.0, n=4000):
    """A track that plunges below the finish height and climbs back up to it."""
    x = np.linspace(0, L, n)
    return x, -H * x / L - D * np.sin(np.pi * x / L)

def times(x, y, y0=None):
    """Arrival time at each vertex, released from rest at vertex 0 (or at height y0 >= y[0])."""
    if y0 is None:
        y0 = y[0]
    ds = np.hypot(np.diff(x), np.diff(y))
    h = y0 - y                              # drop below release height
    t = np.zeros(len(x))
    for i in range(1, len(x)):
        ha, hb = max(h[i - 1], 0), max(h[i], 0)
        # on a short straight piece with linearly varying h, dt = ds * 2 / (sqrt(2g)(sqrt(ha)+sqrt(hb)))
        t[i] = t[i - 1] + ds[i - 1] * 2 / (np.sqrt(2 * G) * (np.sqrt(ha) + np.sqrt(hb)) + 1e-12)
    return t

if __name__ == "__main__":
    for R, te in [(10, np.pi), (10, 2.4), (10, 2.0)]:
        cx, cy = cycloid(R, te); L, H = cx[-1], -cy[-1]
        sx, sy = straight(L, H); ax, ay = arc(L, H)
        print(f"R={R} th_end={te:.2f}  L={L:.2f} H={H:.2f} ratio(L/H)={L/H:.2f}  cyc={times(cx,cy)[-1]:.3f} arc={times(ax,ay)[-1]:.3f} line={times(sx,sy)[-1]:.3f}  closed(pi)={np.pi*np.sqrt(R/G):.3f}")
    # tautochrone: release at theta0 on full cycloid, time to the bottom (theta=pi)
    R = 10
    for th0 in [0.0, 1.0, 2.0, 2.8]:
        th = np.linspace(th0, np.pi, 20000)
        x, y = R * (th - np.sin(th)), -R * (1 - np.cos(th))
        print("taut th0", th0, round(times(x, y)[-1], 4), "pi*sqrt(R/g)=", round(np.pi * np.sqrt(R / G), 4))
