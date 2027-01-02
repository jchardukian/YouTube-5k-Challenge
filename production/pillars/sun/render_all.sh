#!/bin/bash
cd "$(dirname "$0")"
python3 scene.py shots_final.json frames --samples 16 >> log_render.txt 2>&1
echo DONE > render_done.txt
