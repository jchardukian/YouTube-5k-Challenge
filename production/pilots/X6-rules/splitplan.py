#!/usr/bin/env python3
"""Split grids per grids/planN.json into kf/{T}_{shot}.png.  python3 splitplan.py 1|2"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../X5-body"))
from split import main as split
H = os.path.dirname(os.path.abspath(__file__))
plan = json.load(open(f"{H}/grids/plan{sys.argv[1]}.json"))
for g, keys in plan.items():
    src = f"{H}/grids/{g}_1.png"
    if not os.path.exists(src):
        print("missing", src); continue
    split(src, f"{H}/kf/_tmp", 0)
    t = g[1:3]
    for i, k in enumerate(keys):
        os.replace(f"{H}/kf/_tmp{i}.png", f"{H}/kf/{t}_{k}.png")
