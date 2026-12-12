#!/usr/bin/env python3
"""X2 v2 Shorts (realistic look, fast cuts): narration sped up 1.08x (pitch kept), ~16 cuts from 8 vertical clips,
whoosh on every cut, word captions, foley + score. Writes edl_sd1.json / edl_sh1.json for short_assemble.py.

  python3 production/pilots/X2-outliers/v2/build_x2.py [sd1|sh1]
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
AUD = os.path.join(HERE, "audio")
SPEED = 1.08


def prep(name):
    """atempo copy of the narration + alignment scaled to match."""
    src, out = os.path.join(AUD, name + ".mp3"), os.path.join(HERE, "audio", name + "_fast.wav")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-filter:a", f"atempo={SPEED}", "-ac", "1", "-ar", "44100", out], check=True)
    al = json.load(open(os.path.join(AUD, name + "_alignment.json")))
    for k in ("character_start_times_seconds", "character_end_times_seconds"):
        al[k] = [t / SPEED for t in al[k]]
    json.dump(al, open(out.replace(".wav", "_alignment.json"), "w"))
    words, cur, s0 = [], "", None
    for c, s in zip(al["characters"], al["character_start_times_seconds"]):
        if c.isspace():
            if cur:
                words.append((cur.lower().strip(".,!?:;\"'"), s0))
            cur, s0 = "", None
        else:
            s0 = s if s0 is None else s0
            cur += c
    if cur:
        words.append((cur.lower().strip(".,!?:;\"'"), s0))
    end = max(al["character_end_times_seconds"])
    return os.path.relpath(out, HERE), words, end


def at(words, phrase, after=0.0, off=0.3):
    ph = [t.strip(".,!?:;\"'") for t in phrase.lower().split()]
    for i in range(len(words) - len(ph) + 1):
        if words[i][1] + off >= after and all(words[i + k][0] == ph[k] for k in range(len(ph))):
            return round(words[i][1] + off, 3)
    raise SystemExit(f"phrase not found: {phrase}")


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)


def shots(cuts, total):
    out = []
    for i, c in enumerate(cuts):
        t, clip, tin = c[:3]
        t1 = cuts[i + 1][0] if i + 1 < len(cuts) else total
        d = round(t1 - t, 3)
        sh = {"clip": f"clips/{clip}.mp4", "in": tin, "dur": d}
        avail = dur(os.path.join(HERE, sh["clip"])) - tin - 0.05
        if len(c) > 3 and c[3]:  # usable source seconds (clip drifts off-model after that)
            avail = min(avail, c[3])
        zoom = c[4] if len(c) > 4 else 1.0
        if d > avail:
            k = min(1.4, d / avail)
            sh["vf"] = f"setpts={k:.3f}*PTS"
            hold = d - 1.4 * avail
            if hold > 0.05:
                raise SystemExit(f"motion rule: {clip}@{tin} at {t:.1f}s is {hold:.1f}s short; add a cut")
        if zoom != 1.0:
            z = f"crop=iw/{zoom}:ih/{zoom},scale=720:1280"
            sh["vf"] = f"{sh['vf']},{z}" if sh.get("vf") else z
        out.append(sh)
    return out


def mk(name, spec, foley, seed):
    a, w, end = prep(name)
    cuts = [(0.0,) + tuple(spec[0][1:])] + [(at(w, ph.split("@")[0], after=float(ph.split("@")[1]) if "@" in ph else 0.0),) + tuple(rest) for ph, *rest in spec[1:]]
    return name[:3], a, end, cuts, foley, seed


SPECS = {
 "SW1": ([(None, "W1", 0.0), ("iran", "W4", 0.0), ("polish soldiers", "W4", 2.0),
          ("buy a bear", "W2", 0.0), ("they name", "W2", 2.3), ("he grows", "W3", 0.0, 1.6), ("riding in", "W4", 3.0, None, 1.25),
          ("drinking beer", "W5", 0.0), ("in 1944", "W6", 0.0), ("and animals", "W6", 2.8), ("so the army", "W5", 2.4),
          ("with a name", "W8", 0.0), ("at monte cassino@20", "W7", 0.0), ("soldiers said", "W1", 0.8, None, 1.25),
          ("after that", "W8", 2.3), ("would you", "W7", 2.4)],
         "1940s army camp and battlefield: distant artillery, truck engines, soldiers' voices, a bear's grunts, wind", 93),
 "SY1": ([(None, "Y3", 0.0), ("three days later", "Y6", 0.0), ("hiroshima", "Y2", 0.0), ("engineer tsutomu", "Y2", 2.4),
          ("about three kilometers", "Y3", 2.6), ("it badly", "Y4", 0.0), ("he makes it", "Y4", 3.1), ("on august 9th", "Y5", 0.0),
          ("telling his boss", "Y5", 2.5), ("then the room", "Y1", 0.0), ("a second bomb", "Y6", 2.4), ("yamaguchi survived", "Y1", 2.6),
          ("he lived", "Y7", 0.0), ("speaking out", "Y7", 2.4), ("would you", "Y4", 1.0, None, 1.3)],
         "1945 Japan: city street ambience, tram bell, distant deep rumble, office room tone, train rattling", 94),
 "SB1": ([(None, "B1", 0.0), ("her heart stopped", "B7", 0.0, None, 1.3), ("norway", "B2", 0.0), ("anna", "B2", 2.3),
          ("she falls", "B3", 0.0, 2.4), ("her friends grab", "B4", 0.0), ("but the current", "B4", 2.2),
          ("she finds", "B1", 0.0, None, 1.25), ("then she stops", "B4", 3.4, None, 1.2), ("after eighty", "B5", 0.0), ("rescuers cut", "B6", 0.0),
          ("no pulse", "B6", 2.0), ("at the hospital", "B7", 1.0), ("hours after", "B7", 3.0, None, 1.25), ("her heart starts", "B8", 0.0),
          ("would you", "B2", 2.8, None, 1.2)],
         "frozen mountain stream: rushing water under ice, wind, cracking ice, helicopter rotor, hospital machine beeps", 95),
 "SL1": ([(None, "L1", 0.0), ("lake peigneur", "L2", 0.0), ("a texaco", "L2", 1.5), ("a working salt", "L3", 0.0),
          ("water pours", "L3", 2.2), ("the hole widens", "L1", 2.0, None, 1.25), ("it swallows", "L5", 0.0), ("eleven barges", "L5", 2.2),
          ("and acres", "L4", 0.0, 2.4), ("underground", "L3", 0.0, None, 1.25), ("fifty-five miners", "L6", 0.0), ("and every one", "L6", 2.4),
          ("the canal", "L7", 0.0), ("creating a", "L7", 2.3), ("within two days", "L8", 0.0), ("would you", "L8", 2.5)],
         "a lake disaster: roaring whirlpool, rushing water, groaning metal, a waterfall, shouting workers", 96),
 "SK1": ([(None, "K1", 0.0), ("and her mission", "K6", 0.0), ("moscow", "K2", 0.0), ("laika is", "K2", 2.4), ("because strays", "K3", 0.0),
          ("scientists train", "K4", 0.0), ("on november", "K5", 0.0), ("sputnik 2", "K5", 2.0), ("for decades", "K7", 0.0),
          ("in 1998", "K8", 0.0), ("in 2002", "K6", 2.4), ("she most", "K1", 2.4), ("would you", "K3", 2.6, None, 1.25)],
         "1957 Moscow and space: snow and wind, lab room tone, rocket roar, quiet electronic hum", 97),
}


def main():
    only = sys.argv[1:]
    for tag0, (spec, foley0, seed0) in SPECS.items():
        if only and tag0 not in only:
            continue
        name = "SL1_02" if tag0 == "SL1" and os.path.exists(os.path.join(AUD, "SL1_02.mp3")) else tag0 + "_01"
        tag, audio, end, cuts, foley, seed = mk(name, spec, foley0, seed0)
        tag = tag0
        total = round(end + 0.3 + 1.0, 2)
        edl = dict(narration=dict(audio=audio, alignment=audio.replace(".wav", "_alignment.json"), start=0.3),
                   shots=shots(cuts, total), hits=[{"t": max(0.0, t - 0.12), "kind": "whoosh", "gain": 0.6} for t, *_ in cuts[1:]],
                   foley_prompt=foley, music_seed=seed)
        json.dump(edl, open(os.path.join(HERE, f"edl_{tag.lower()}.json"), "w"), indent=1)
        print(tag, f"{total:.1f}s", len(edl["shots"]), "cuts", [(s["clip"][6:-4], s["dur"], s.get("vf", "")) for s in edl["shots"]])


if __name__ == "__main__":
    main()
