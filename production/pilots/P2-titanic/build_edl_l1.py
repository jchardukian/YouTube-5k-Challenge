#!/usr/bin/env python3
"""Build edl_l1.json (for production/engine/long_assemble.py) from storyboard_l1.py and the recorded audio.

  python3 production/pilots/P2-titanic/build_edl_l1.py

Paths in the EDL are relative to this folder. Shot times follow the narration: each segment's length is split across its
shots by weight; a 5 s clip that must fill a longer slot is slowed (up to 1.4x) before any frame hold.
"""
import importlib.util
import json
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
spec = importlib.util.spec_from_file_location("sb", os.path.join(HERE, "storyboard_l1.py"))
SB = importlib.util.module_from_spec(spec)
spec.loader.exec_module(SB)
GAP = 0.35


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)


def rel(p):  # repo-relative -> relative to this folder
    return os.path.relpath(os.path.join(ROOT, p), HERE)


TEXT = {  # on-screen titles (line1, line2), times relative to the segment start
    "pre": [dict(t=0.2, dur=2.6, line1="April 14, 1912", line2="11:40 p.m. · North Atlantic")],
    "L1_01_cold": [dict(t=3.6, dur=4.0, line1="Dramatised: you are a fictional passenger.", line2="The events are real.")],
    "L1_03_iceberg_a": [dict(t=0.6, dur=2.8, line1="Frederick Fleet", line2="Lookout")],
    "officer": [dict(t=0.0, dur=2.2, line1="First Officer William Murdoch", line2="The bridge")],
    "L1_06_boats": [dict(t=0.4, dur=2.6, line1="12:15 a.m.", line2="First distress calls"),
                    dict(t=16.5, dur=2.6, line1="12:45 a.m.", line2="First lifeboat lowered")],
    "L1_07_final": [dict(t=11.5, dur=2.6, line1="2:20 a.m.", line2="The Titanic sinks")],
    "L1_08_dawn": [dict(t=4.0, dur=2.6, line1="About 4:00 a.m.", line2="RMS Carpathia arrives")],
}


def main():
    aud = os.path.join(HERE, "audio")
    segments, audio, t = [], [], 0.0
    for seg, _, items in SB.SEGMENTS:
        if seg == "pre":
            look = dur(os.path.join(aud, "sA_lookout.mp3"))
            length = 1.0 + look + 0.5
            audio += [dict(file="audio/sfx_bell.mp3", t=t, gain=0.9),
                      dict(file="audio/sA_lookout.mp3", t=t + 1.0, track="voice", alignment="audio/sA_lookout_alignment.json")]
            s = dict(narration=None, len=round(length, 3))
        elif seg == "officer":
            off = dur(os.path.join(aud, "sA_officer.mp3"))
            length = 0.1 + off + 0.6
            audio += [dict(file="audio/sA_officer.mp3", t=t + 0.1, track="voice", alignment="audio/sA_officer_alignment.json"),
                      dict(file="audio/sfx_telegraph.mp3", t=t + 0.1 + off, gain=0.6)]
            s = dict(narration=None, len=round(length, 3))
        else:
            a = dur(os.path.join(aud, seg + ".mp3"))
            length = a + GAP
            s = dict(narration=f"audio/{seg}.mp3", alignment=f"audio/{seg}_alignment.json", lead=0.0, tail=GAP)
            if seg == "L1_05_flooding":
                audio.append(dict(file="audio/sfx_groan_rush.mp3", t=t + 0.2, gain=0.5))
            if seg == "L1_06_boats":
                audio.append(dict(file="audio/sfx_boatdeck_steam.mp3", t=t + 4.0, gain=0.35))
            if seg == "L1_07_final":
                audio.append(dict(file="audio/sfx_ship_break.mp3", t=t + 9.0, gain=0.5))
                audio.append(dict(file="audio/sfx_cries.mp3", t=t + a - 3.0, gain=0.4))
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
            print(f"  {x['id']:3s} {d:5.2f}s  clip {avail:4.1f}s  {'slow x%.2f' % min(1.4, d / avail) if d > avail else ''}{'  HOLD %.1fs' % (d - 1.4 * avail) if d > 1.4 * avail else ''}")
            shots.append(sh)
        if seg in TEXT:
            s["text"] = TEXT[seg]
        s["shots"] = shots
        segments.append(s)
        t += length
    # closing question on screen over the last shot
    segments[-1].setdefault("text", []).append(dict(t=length - 5.5, dur=5.0, line1="Would you have made it to a lifeboat?",
                                                    line2="Tell us in the comments"))
    edl = dict(segments=segments, audio=audio, music_seed=51,
               foley_prompt="night aboard a 1912 ocean liner and on the open sea: cold wind, creaking wood and steel, water lapping and rushing, footsteps on deck, distant crowd murmuring, natural movement sounds")
    json.dump(edl, open(os.path.join(HERE, "edl_l1.json"), "w"), indent=1)
    print(f"edl_l1.json: {len(segments)} segments, {sum(len(s['shots']) for s in segments)} shots, ~{t:.1f}s")


if __name__ == "__main__":
    main()
