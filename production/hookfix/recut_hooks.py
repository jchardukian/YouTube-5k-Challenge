#!/usr/bin/env python3
"""Hook-gate recuts (owner rule 2026-12-13): rebuild an older Short's EDL so frame 0 shows its most dramatic
existing clip. Narration, SFX and every other shot are unchanged; no new generation.
Writes <edl>_h.json next to the original.   python3 production/hookfix/recut_hooks.py"""
import json, os, subprocess
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pilots")


def L(d, clip):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(d, clip)],
                                capture_output=True, text=True).stdout)


def shot(d, proto, dur, tin=0.0):
    """proto: a shot dict using the wanted clip (keeps its x0/static framing)."""
    s = {k: v for k, v in proto.items() if k in ("clip", "x0", "static", "pan")}
    s["in"], s["dur"] = tin, round(dur, 3)
    avail = L(d, s["clip"]) - tin - 0.05
    if dur > avail:
        r = dur / avail
        if r > 1.45:
            raise SystemExit(f"{s['clip']}: {dur:.2f}s from {tin} needs {r:.2f}x")
        s["vf"] = f"setpts={r:.3f}*PTS"
    return s


def recut(name, edit):
    p = os.path.join(ROOT, name + ".json")
    d = os.path.dirname(p)
    e = json.load(open(p))
    sh = e["shots"]
    e["shots"] = edit(d, sh)
    assert abs(sum(s["dur"] for s in e["shots"]) - sum(s["dur"] for s in sh)) < 0.01, name
    json.dump(e, open(p.replace(".json", "_h.json"), "w"), indent=1)
    print(name, [(os.path.basename(s["clip"]), s.get("in", 0), s["dur"]) for s in e["shots"][:3]])


def sp2(d, s):  # Pompeii casts: plaster pouring into the ash void, then the casts on "these two"
    return [shot(d, s[6], 0.9, 0.5), shot(d, s[0], s[0]["dur"] - 0.9)] + s[1:]


def sa1(d, s):  # Apollo 13 quote: the explosion under "The most famous line in space history?"
    o1 = s[2]
    return [shot(d, o1, 3.0), shot(d, s[0], s[0]["dur"] - 3.0)] + s[1:2] + [shot(d, o1, o1["dur"], 1.9)] + s[3:]


def swap(i, j):
    def f(d, s):
        s = list(s)
        a, b = s[i], s[j]
        s[i], s[j] = shot(d, b, a["dur"]), shot(d, a, b["dur"])
        return s
    return f


def sx2(d, s):  # Violin: the band playing on the sinking deck, then the violin
    return [shot(d, s[2], 1.5, 3.4), shot(d, s[0], s[0]["dur"] - 1.5)] + s[1:]


recut("P3-pompeii/edl_sp2", sp2)
recut("P4-apollo13/edl_sa1", sa1)
recut("P2-titanic/edl_sm", swap(0, 5))        # Mariana: sub landing in a silt cloud
recut("X1-spinoffs/edl_sx3", swap(0, 2))      # Mariana life: the snailfish first
recut("X1-spinoffs/edl_sx2", sx2)
recut("P4-apollo13/edl_sa3", swap(0, 1))      # LM lifeboat: engine firing
recut("P4-apollo13/edl_sa2", swap(0, 7))      # Duct tape: visible breath, "poisoned by their own breath"
