#!/usr/bin/env python3
"""Build edl_p3.json (for production/engine/long_assemble.py) from storyboard_p3.py and the recorded audio.

  python3 production/pilots/P3-pompeii/build_edl_p3.py

Paths in the EDL are relative to this folder. Shot times follow the narration: each segment's length is split across its
shots by weight; a 5 s clip that must fill a longer slot is slowed (up to 1.4x) before any frame hold.
"""
import importlib.util
import json
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
spec = importlib.util.spec_from_file_location("sb", os.path.join(HERE, "storyboard_p3.py"))
SB = importlib.util.module_from_spec(spec)
spec.loader.exec_module(SB)
GAP = 0.35


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)


def rel(p):  # repo-relative -> relative to this folder
    return os.path.relpath(os.path.join(ROOT, p), HERE)


TEXT = {  # on-screen titles (line1, line2), times relative to the segment start
    "P3_01_cold": [dict(t=5.2, dur=3.6, line1="79 AD", line2="Pompeii, Roman Empire")],
    "P3_02_town": [dict(t=0.5, dur=3.5, line1="Dramatised: you are a fictional resident.", line2="The events are real.")],
    "P3_05_night": [dict(t=17.0, dur=2.8, line1="Pliny the Elder", line2="Commander of the Roman fleet")],
    "P3_06_morning": [dict(t=9.0, dur=2.6, line1="Shortly after 7:00 a.m.", line2="Day two")],
    "P3_07_after": [dict(t=13.0, dur=2.6, line1="1863", line2="Giuseppe Fiorelli")],
}
MAX_SLOW, CLIP = 1.4, 5.0
SFX = {"P3_01_cold": [("audio/sfx_eruption_boom.mp3", 0.0, 0.8)], "P3_02_town": [("audio/sfx_roman_street.mp3", 0.0, 0.35)],
       "P3_04_cloud": [("audio/sfx_pumice_rain.mp3", 6.0, 0.4)], "P3_05_night": [("audio/sfx_pumice_rain.mp3", 0.0, 0.3)],
       "P3_06_morning": [("audio/sfx_surge_roar.mp3", 4.0, 0.55)]}


def main():
    aud = os.path.join(HERE, "audio")
    segments, audio, t = [], [], 0.0
    for seg, _, items in SB.SEGMENTS:
        a = dur(os.path.join(aud, seg + ".mp3"))
        lead = 0.6 if seg == "P3_01_cold" else 0.0
        length = lead + a + GAP
        s = dict(narration=f"audio/{seg}.mp3", alignment=f"audio/{seg}_alignment.json", lead=lead, tail=GAP)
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
    segments[-1].setdefault("text", []).append(dict(t=0.2, dur=max(3.0, length - 0.4), line1="Leave, or wait it out?",
                                                    line2="Tell us in the comments"))
    edl = dict(segments=segments, audio=audio, music_seed=61,
               foley_prompt="an ancient Roman town during a volcanic eruption: distant rumbling, wind, stones pattering on roof tiles and paving, footsteps, cloth, sandals on stone, distant crowd murmuring, natural movement sounds")
    json.dump(edl, open(os.path.join(HERE, "edl_p3.json"), "w"), indent=1)
    print(f"edl_p3.json: {len(segments)} segments, {sum(len(s['shots']) for s in segments)} shots, ~{t:.1f}s")


if __name__ == "__main__":
    main()
