#!/usr/bin/env python3
"""Final audio mastering: hit a loudness target with true-peak headroom, verified after AAC encoding.

  from mastering import master
  master("mix.mp4", "final.mp4", target_lufs=-14.0, max_tp=-1.0)

Measures integrated loudness, applies exact gain plus a true-peak limiter, re-measures the *encoded* file,
and backs the gain off if the encoded true peak still exceeds max_tp (AAC can overshoot by ~0.5 dB).
Returns (integrated LUFS, true peak dBTP) of the delivered file.
"""
import subprocess


def measure(path):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    summary = err.split("Summary:")[-1]
    I = float(summary.split("I:")[1].split("LUFS")[0])
    tp = float(summary.split("Peak:")[1].split("dBFS")[0])
    return I, tp


GLUE = "acompressor=threshold=0.125:ratio=2.5:attack=8:release=120:makeup=1"


def master(src, out, target_lufs=-14.0, max_tp=-1.0, attempts=6):
    # bus compression first (tames transient SFX so the limiter isn't eating loudness), then measure
    glued = out + ".glue.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-c:v", "copy", "-af", GLUE,
                    "-c:a", "pcm_s16le", glued.replace(".mp4", ".mov")], check=True)
    src = glued.replace(".mp4", ".mov")
    I, _ = measure(src)
    gain = target_lufs - I
    for _ in range(attempts):
        limit = 10 ** ((max_tp - 1.4 - 0.4 * _) / 20)  # limiter ceiling below the true-peak target
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-c:v", "copy", "-af",
                        f"volume={gain:.2f}dB,alimiter=limit={limit:.4f}:level=false:attack=3:release=60",
                        "-c:a", "aac", "-b:a", "192k", out], check=True)
        I2, tp2 = measure(out)
        if tp2 <= max_tp and I2 >= target_lufs - 0.7:
            break
        if tp2 > max_tp:
            gain -= (tp2 - max_tp) + 0.4
        else:
            gain += target_lufs - I2
    import os
    os.remove(src)
    return I2, tp2


if __name__ == "__main__":
    import sys
    print(master(sys.argv[1], sys.argv[2]))
