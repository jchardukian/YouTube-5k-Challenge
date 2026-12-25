#!/usr/bin/env python3
"""Add a sound bed to a silent insert (<= 30 s): MMAudio foley from the picture + our original score, mastered.

  python3 sound_preview.py IN.mp4 OUT.mp4 "foley prompt" [--seed N] [--music 0.30]

Narration is NOT included: inserts get the narrator in the final edit; this gives a reviewable, finished-sounding cut.
Foley is ledgered in production/pilots/P2-titanic/plates/ledger.jsonl via fal_gen.py (~$0.001/s + overhead).
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
LEDGER_DIR = os.path.join(HERE, "../pilots/P2-titanic/plates")


def run(cmd):
    subprocess.run(cmd, check=True)


def main():
    src, out, prompt = sys.argv[1], sys.argv[2], sys.argv[3]
    seed = sys.argv[sys.argv.index("--seed") + 1] if "--seed" in sys.argv else "21"
    mvol = sys.argv[sys.argv.index("--music") + 1] if "--music" in sys.argv else "0.30"
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
                               capture_output=True, text=True).stdout)
    W = tempfile.mkdtemp()
    small = f"{W}/small.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-vf", "scale=360:-2", "-c:v", "libx264", "-crf", "28", small])
    name = "foley_" + os.path.splitext(os.path.basename(out))[0]
    jobs = {"jobs": [{"name": name, "model": "fal-ai/mmaudio-v2", "est_cost": round(0.001 * dur + 0.005, 3),
                      "files": {"video_url": small},
                      "params": {"prompt": prompt, "negative_prompt": "music, speech, voices, singing",
                                 "duration": round(dur, 2), "num_steps": 25}}]}
    json.dump(jobs, open(f"{W}/fj.json", "w"))
    run([sys.executable, os.path.join(HERE, "fal_gen.py"), "run", f"{W}/fj.json", LEDGER_DIR])
    fv = os.path.join(LEDGER_DIR, name + ".mp4")
    if not os.path.exists(fv):
        raise SystemExit("foley failed; see ledger")
    run([sys.executable, os.path.join(HERE, "score.py"), f"{W}/score.wav", str(int(dur) + 2), "--seed", seed])
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-i", fv, "-i", f"{W}/score.wav", "-filter_complex",
         f"[1:a]loudnorm=I=-20:TP=-3[fo];[2:a]volume={mvol},afade=t=in:d=0.6,afade=t=out:st={dur - 1.2:.2f}:d=1.2[m];"
         "[fo][m]amix=inputs=2:normalize=0[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac",
         "-b:a", "192k", "-t", f"{dur:.2f}", f"{W}/mix.mp4"])
    sys.path.insert(0, HERE)
    from mastering import master
    I, tp = master(f"{W}/mix.mp4", out, target_lufs=-14.0, max_tp=-1.0)
    print(f"{out}: {I:.1f} LUFS, {tp:.1f} dBTP")
    run(["rm", "-rf", W])


if __name__ == "__main__":
    main()
