#!/bin/bash
cd "$(dirname "$0")"
python3 micro.py shots_final.json frames >> log_micro.txt 2>&1
python3 scene.py shots_final.json frames --samples 8 >> log_render.txt 2>&1
echo DONE > render_done.txt
