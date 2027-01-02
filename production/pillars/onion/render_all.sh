#!/bin/bash
cd "$(dirname "$0")"
for s in hook ending calm lab; do python3 scene.py r_$s.json fr_$s --samples 9 > log_$s.txt 2>&1; done
echo ALLDONE > render_done.txt
