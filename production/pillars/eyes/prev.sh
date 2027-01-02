#!/bin/bash
cd "$(dirname "$0")"
for f in $(tr ',' ' ' < prev_frames.txt); do python3 scene.py shots_prev.json prev1 --samples 12 --scale 0.5 --frames $f-$f >> log_prev.txt 2>&1; done
python3 micro.py shots_prev.json prev1 --frames 228-228 >> log_prev.txt 2>&1
python3 micro.py shots_prev.json prev1 --frames 300-300 >> log_prev.txt 2>&1
echo DONE > prev_done.txt
