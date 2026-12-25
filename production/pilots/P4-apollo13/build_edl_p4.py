#!/usr/bin/env python3
"""Build edl_p4.json (for production/engine/long_assemble.py) from storyboard_p4.py and the recorded audio.

  python3 production/pilots/P4-apollo13/build_edl_p4.py

Paths in the EDL are relative to this folder. Shot times follow the narration: each segment's length is split across its
shots by weight; a 5 s clip that must fill a longer slot is slowed (up to 1.4x) before any frame hold.
"""
import importlib.util
import json
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
spec = importlib.util.spec_from_file_location("sb", os.path.join(HERE, "storyboard_p4.py"))
SB = importlib.util.module_from_spec(spec)
spec.loader.exec_module(SB)
GAP = 0.35


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)


def rel(p):  # repo-relative -> relative to this folder
    return os.path.relpath(os.path.join(ROOT, p), HERE)


TEXT = {
    "P4_01_cold": [dict(t=6.0, dur=3.4, line1="April 13, 1970", line2="About 200,000 miles from Earth")],
    "P4_02_quiet": [dict(t=0.5, dur=3.5, line1="Dramatised: you are a fictional observer.", line2="The events are real.")],
    "P4_05_lifeboat": [dict(t=1.0, dur=2.8, line1="Aquarius", line2="The lunar module")],
    "P4_08_reentry": [dict(t=24.0, dur=2.8, line1="April 17, 1970", line2="Splashdown, South Pacific")],
}
MAX_SLOW, CLIP = 1.4, 5.0
SFX = {"P4_01_cold": [("audio/sfx_bang_alarm.mp3", 0.0, 0.8)], "P4_05_lifeboat": [("audio/sfx_cabin_hum.mp3", 0.0, 0.3)],
       "P4_06_air": [("audio/sfx_cabin_hum.mp3", 0.0, 0.3)], "P4_08_reentry": [("audio/sfx_radio_static.mp3", 12.0, 0.5), ("audio/sfx_splashdown.mp3", 18.0, 0.5)]}


def main():
    aud = os.path.join(HERE, "audio")
    segments, audio, t = [], [], 0.0
    for seg, _, items in SB.SEGMENTS:
        a = dur(os.path.join(aud, seg + ".mp3"))
        lead = 0.4 if seg == "P4_01_cold" else 0.0
        length = lead + a + GAP
        s = dict(narration=f"audio/{seg}.mp3", alignment=f"audio/{seg}_alignment.json", lead=lead, tail=GAP)
        if seg == "P4_03_bang_a":  # Swigert's line after the narration, plus the bang
            sw = dur(os.path.join(aud, "P4_swigert.mp3"))
            audio.append(dict(file="audio/sfx_bang_alarm.mp3", t=t + a - 0.6, gain=0.7))
            audio.append(dict(file="audio/P4_swigert.mp3", t=t + a + GAP + 0.2, track="voice", alignment="audio/P4_swigert_alignment.json"))
            length += 0.2 + sw + 0.5
            s["tail"] = GAP + 0.2 + sw + 0.5
        for f, dt, g in SFX.get(seg, []):
            audio.append(dict(file=f, t=t + dt, gain=g))
        # motion rule: cap every generated shot at MAX_SLOW x its clip so no freeze-frame hold is needed
        for x in items:
            if x["kind"] in ("gen", "veo", "reuse") and not x.get("maxd"):
                x["maxd"] = MAX_SLOW * ((4.0 if x["kind"] == "veo" else CLIP) - x.get("inp", 0.0))
        # split the segment by weight, honouring per-shot caps (maxd); surplus goes to the uncapped shots
        durs = {id(x): None for x in items}
        free = list(items)
        remaining = length
        while True:
            tw = sum(x["w"] for x in free)
            over = [x for x in free if x.get("maxd") and remaining * x["w"] / tw > x["maxd"]]
            if not over:
                break
            for x in over:
                durs[id(x)] = x["maxd"]
                remaining -= x["maxd"]
                free.remove(x)
        for x in free:
            durs[id(x)] = remaining * x["w"] / tw
        shots = []
        for x in items:
            d = round(durs[id(x)], 3)
            if x["kind"] == "ins":
                shots.append(dict(clip=rel(x["file"]), dur=d, **{"in": x["inp"]}))
                continue
            cid = x.get("of", x["id"])
            clip = f"clips/{cid}.mp4"
            inp = x.get("inp", 0.0)
            avail = dur(os.path.join(HERE, clip)) - inp
            sh = dict(clip=clip, dur=d, **{"in": inp})
            if d > avail:
                k = min(1.4, d / avail)
                sh["vf"] = f"setpts={k:.3f}*PTS"
            hold = d - MAX_SLOW * avail
            t_abs = t + sum(sh_["dur"] for sh_ in shots)
            if hold > 0.05 and (t_abs < 10.0 or hold > 5.0):
                raise SystemExit(f"motion rule: {x['id']} would hold a still frame {hold:.1f}s at {t_abs:.1f}s")
            print(f"  {x['id']:3s} {d:5.2f}s  clip {avail:4.1f}s  {'slow x%.2f' % min(1.4, d / avail) if d > avail else ''}{'  HOLD %.1fs' % (d - 1.4 * avail) if d > 1.4 * avail else ''}")
            shots.append(sh)
        if seg in TEXT:
            s["text"] = TEXT[seg]
        s["shots"] = shots
        segments.append(s)
        t += length
    # closing question on screen over the last shot
    segments[-1].setdefault("text", []).append(dict(t=0.2, dur=max(3.0, length - 0.4), line1="Would you trust a duct-tape air filter?",
                                                    line2="Tell us in the comments"))
    edl = dict(segments=segments, audio=audio, music_seed=71,
               foley_prompt="a cramped 1970 spacecraft and Mission Control: fans humming, switches clicking, radio static, creaking metal, breathing, murmuring controllers, natural movement sounds")
    json.dump(edl, open(os.path.join(HERE, "edl_p4.json"), "w"), indent=1)
    print(f"edl_p4.json: {len(segments)} segments, {sum(len(s['shots']) for s in segments)} shots, ~{t:.1f}s")


if __name__ == "__main__":
    main()
