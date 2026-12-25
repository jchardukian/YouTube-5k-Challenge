# S1 v2 playback QA (2026-11-29 ~18:20 UTC)

ChatGPT [7259972211](https://github.com/jchardukian/YouTube-5k-Challenge/pull/1#issuecomment-7259972211): the owner saw unintended arm flailing in v1. This file records the fix and the QA.

## Root cause (FACT, from the code)
1. Shoulders and lean used an overshoot ("back") easing, so every arm move whipped past its target and snapped back.
2. Some shots looped the arms: peeling notes alternated −100°/−60° every 0.4 s, the laptop shot swung both arms twice, and the alarm shot rotated a full-body pose.
3. Walk and run cycles swung the arms ±25–50° with straight elbows.

## Fix (rig level, `production/engine/rig2d.py`)
- Overshoot only on small head moves; arms and lean use plain ease-in-out.
- Joint limits: shoulders ±170°, elbows ±140°, hips ±45°, knees −10…60°.
- Resting pose by default: arms only move inside a keyframed gesture window tied to the narration beat. No idle arm loops; only breathing remains.
- Walk ±12° and run ±28° arm swing with elbows held bent.
- **Rebuilt shots:** alarm (s09) is now a close-up in bed, one reach-and-slap onto the clock, then the duvet pulled up. The peel (s22) is one sustained reach. The laptop shot (s11) is one shoulder roll.

## QA performed
- **Motion audit:** 6 frames across each of 12 arm-heavy shots, before rendering.
- **Cut check:** frames 0.15 s before and after every one of the 41 cuts ([s1-episode-v2-cuts.jpg](../../renders/s1-episode-v2-cuts.jpg)). No pose pops across cuts within the same set. Each shot starts from its own resting pose.

## Known issues left (for v3)
- The tick-column insert (s32) opens on an almost empty frame for ~0.3 s.
- The sneaker insert and the top-down "31 Mondays" shot are still the weakest images.
- **No feet IK:** foot contact during walks can slide.
