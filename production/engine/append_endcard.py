#!/usr/bin/env python3
"""Append the 'You pick the next story' end card to a finished master.

  python3 production/engine/append_endcard.py MASTER.mp4 OUT.mp4 --voice EC.mp3 [--score-seed 51] [--dur 8] [--vertical]

Background = the master's last frame (blurred by endcard.py). Audio = the narrator line over the episode's own score,
continued from where the episode ends (same seed, so the music carries on), ducked under the voice, loudness-matched
to -14 LUFS. Video and audio are re-encoded once to the master's format.
"""
import argparse
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def run(cmd):
    subprocess.run(cmd, check=True)


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("master"); ap.add_argument("out")
    ap.add_argument("--voice", required=True); ap.add_argument("--score-seed", type=int, default=51)
    ap.add_argument("--dur", type=float, default=8.0); ap.add_argument("--at", type=float, default=0.7)
    ap.add_argument("--vertical", action="store_true")
    a = ap.parse_args()
    D = dur(a.master)
    with tempfile.TemporaryDirectory() as W:
        run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.1", "-i", a.master, "-frames:v", "1", f"{W}/bg.png"])
        run([sys.executable, os.path.join(HERE, "endcard.py"), "card", f"{W}/bg.png", f"{W}/card.mp4", "--dur", str(a.dur)]
            + (["--vertical"] if a.vertical else []))
        run([sys.executable, os.path.join(HERE, "score.py"), f"{W}/score.wav", str(int(D + a.dur) + 3), "--seed", str(a.score_seed)])
        # card audio: score continued from the episode's end, ducked under the voice
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{D:.3f}", "-t", str(a.dur), "-i", f"{W}/score.wav", "-i", a.voice, "-filter_complex",
             f"[1:a]aresample=48000,adelay={int(a.at * 1000)}:all=1,apad,atrim=0:{a.dur},asplit=2[v1][v2];"
             f"[0:a]aresample=48000,volume=0.30,afade=t=out:st={a.dur - 1.2}:d=1.2[m];"
             "[m][v1]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md];"
             "[v2][md]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]",
             "-map", "[a]", "-ac", "2", f"{W}/card.wav"])
        run(["ffmpeg", "-v", "error", "-y", "-i", a.master, "-i", f"{W}/card.mp4", "-i", f"{W}/card.wav", "-filter_complex",
             "[0:v]fps=30,format=yuv420p,setsar=1[v0];[1:v]fps=30,format=yuv420p,setsar=1[v1];"
             "[0:a]aresample=48000,aformat=channel_layouts=stereo[a0];[2:a]aformat=sample_rates=48000:channel_layouts=stereo[a1];"
             "[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]",
             "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", a.out])
    print(a.out, f"{dur(a.out):.2f}s")


if __name__ == "__main__":
    main()
