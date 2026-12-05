#!/bin/bash
# Waits for fal to be funded, then generates the remaining P1 keyframes and all V2-V4 clips (ledgered).
cd "$(dirname "$0")/../../.."
P=production/pilots/P1-accidental-inventions
until curl -s -X POST https://fal.run/fal-ai/nano-banana-2/edit -H 'Content-Type: application/json' -d '{}' --max-time 20 | grep -q '"missing"\|Field required'; do sleep 60; done
echo "fal unlocked $(date -u)"
python3 production/engine/fal_gen.py run $P/kf2/jobs_pass3.json $P/kf2
python3 - <<'PY'
import json
P='production/pilots/P1-accidental-inventions/'
jobs=json.load(open(P+'clips2/jobs.json'))['jobs']
for w in range(4):
    json.dump({'jobs':jobs[w::4]},open(P+f'clips2/jobs_w{w}.json','w'),indent=1)
PY
for w in 0 1 2 3; do python3 production/engine/fal_gen.py run $P/clips2/jobs_w$w.json $P/clips2 > $P/clips2/run_w$w.log 2>&1 & done
wait
echo "generation done $(date -u)"
cat $P/clips2/run_w*.log
