#!/bin/bash
cd "$(dirname "$0")"
for f in $(tr ',' ' ' < prev_frames.txt); do python3 scene.py shots_prev.json prev1 --samples 12 --scale 0.5 --frames $f-$f >> log_prev.txt 2>&1; done
echo DONE > prev_done.txt
