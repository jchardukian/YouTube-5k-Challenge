# EXP-003: Code-rendered map animation and 3D explainers (prototypes A and B)

**Status:** both prototypes rendered and self-QC'd. Not published. Awaiting ChatGPT review and owner decision.
**Branch:** `claude/exp-map-3d-engine` (experimental; not merged; production pipelines untouched).
**Date:** 2026-12-13. **Additional spend:** $0.

## Playable outputs
| Prototype | Topic | Length | File |
|---|---|---|---|
| A: cinematic map | Gimli Glider (Air Canada 143, 1983) | 54.5 s, 1080x1920, 30 fps | see "Video links" below |
| B: 3D explainer | Leaning Tower of Pisa: why it hasn't fallen | 53.0 s, 1080x1920, 30 fps | see "Video links" below |

Both have ElevenLabs narration (the usual voice), word-timed burned-in captions, a generated music bed with ducking, ElevenLabs SFX, and are mastered to about -14 LUFS (measured -14.3 and -14.2).

Both topics passed the new proven-demand gate. Gimli has four Shorts at 2–4M views on other channels, one about 95x its channel median. Pisa's "why hasn't it fallen" has four Shorts at 4–20M, two at 160–180x their channel medians. Evidence is in `research/2026-12-13-trend-watch.md`.

## Reference workflows (@hazemtwts, @Tajudeen)
- **Not inspected.** Both download hosts (hazemtwts.pages.dev, theoardley.com) are blocked by this environment's network policy. Nothing was downloaded or executed, and none of their claims (earnings, views, "GPT-6.3") are verified.
- **What they appear to be, from the recordings and public tutorials:**
  - Hazem: likely a prompt or skill pack around a code template, probably Remotion plus MapLibre/Mapbox or Cesium.
  - Tajudeen: an image-model plus paid image-to-video workflow, which is not $0.
- **Licence risk to check before using either:** Mapbox, Google and Esri satellite imagery all carry attribution or commercial-use terms. Remotion needs a paid company licence above 3 people.
- **Our approach:** we built our own engines on open data and MIT-licensed libraries, so none of that applies.

## Architecture (chosen for $0, licensing and render speed)
- **One renderer for both:** Three.js 0.170 (MIT) in headless Chromium via Playwright, using software WebGL (SwiftShader). There is no GPU here.
  - Each frame is rendered deterministically: the page exposes `renderAt(t)`, and Playwright screenshots frame by frame.
  - HTML/CSS overlays handle typography (labels, stat cards, counters).
  - Code: `experiments/mapengine/engine/` (map) and `experiments/explainer3d/scene/` (Pisa scene).
  - The same `render.js` serves either page.
- **Map imagery:** `experiments/mapengine/s2mosaic.py` builds true-colour mosaics from the public Sentinel-2 L2A cloud-optimised GeoTIFFs on AWS.
  - Licence: Copernicus data is free for commercial use with attribution. On-screen or description credit: "Contains modified Copernicus Sentinel data 2020–2024".
  - Scene choice: per 100 km tile, scenes are ranked by measured haze (dark-channel prior) rather than metadata cloud cover. This was needed because summer 2023 was full of wildfire smoke that the metadata does not flag. Mosaics are a per-pixel median of the clearest 3–4 scenes.
  - `grade.py` evens out tile-to-tile colour and grades for video. Large lakes on the continental layer are stylised flat blue, as in the reference.
  - Four zoom layers: continental (0.008°), regional (0.0015°), the hook area near Red Lake (0.0002°) and Gimli airport (0.0001°, native 10 m).
- **3D assets are all procedural**, so there are no asset licences:
  - a 767-like airliner with no livery or markings;
  - the tower: 8 storeys, 15 + 6×30 + 16 columns, built from published dimensions;
  - soil strata, lead ingots and drills.
- **Physics:** the 60 lead ingots are a real rigid-body simulation (cannon-es, MIT), precomputed deterministically and played back. Other motion (tilt history, droplets, extracted soil, sparks) is procedural animation.
- **Audio and captions:** reuse the production tools `captions_ass.py`, `score.py` and `mastering.py`. `experiments/tools/compose_short.py` is the new glue.
- **Dependencies:** pinned in `experiments/tools/package.json`: three 0.170.0, cannon-es 0.20.0, @fontsource Playfair Display / Inter 5.1.0 (OFL). Playwright is preinstalled.

## Measured cost and compute (4 vCPU cloud container, no GPU)
| | Gimli map (A) | Pisa 3D (B) |
|---|---|---|
| Frames | 1,636 | 1,591 |
| Render time | 517 s (0.32 s/frame) | 2,219 s (1.39 s/frame, shared CPU with imagery downloads) |
| Compose (captions, music, SFX, master) | about 1.5 min | about 1.5 min |
| One-off data prep | Sentinel-2 mosaics: about 40 min of downloads (reusable for any Manitoba/Ontario story) | none |
| Incremental $ | $0 | $0 |
| ElevenLabs | 821 TTS + 385 SFX characters (existing plan) | 840 TTS + 332 SFX characters (existing plan) |

**Per finished minute:**
- About 10 min (map) to about 45 min (3D) of compute on this container, plus a few cents' worth of existing-plan narration.
- No per-clip AI video fees. Our usual Shorts spend about $2–3 on Seedance clips.
- **Human/agent time is the real cost:** each new story needs a spec (camera, beats and cards from the narration timestamps) and QC iterations. Here that took several hours each, as a first build.

## Self-QC (honest, against the references and our current Shorts)
**What works**
- **Pipeline:** the full chain runs unattended from a narration file to a finished, captioned, mastered MP4, with no paid generation. Both renders are deterministic and resumable.
- **Accuracy:** every on-screen number comes from the fact sheets (69 aboard, 22,300 kg, about 17 min, 5.5°, about 900 t, about 40 cm, Dec 2001). Places are real; the Gimli runways are the actual runways in the imagery.
- **Hook gate:**
  - Gimli frame 0 is a chase shot of the jet at 41,000 ft with "Fuel: 0" and the altitude counter already falling.
  - Pisa frame 0 is the tower tilting from 1.6° to 5.0° within 2 s (a time-lapse with a year counter from 1372) and a centre-of-gravity line.
- **Pisa cross-section:** the soil cut-away with water squeezing out of the clay, the physics-stacked counterweights and the tilt gauge make the mechanism genuinely understandable.

**What does not yet meet our bar**
1. **Imagery resolution (A):** 10 m Sentinel-2 can't do the city-level close-ups seen in the reference, which uses commercial imagery. Below about 2–3 km camera height it turns to mush, so the landing is shown from higher up with the jet drawn about 1.5–3x life size. Some tile seams and colour patches remain visible on the regional layer.
2. **3D look vs Zack D. Films (B):** the procedural tower is clean and consistent but reads as a "clean 3D explainer", not the textured, cinematic, character-driven Zack D. look. There are no people.
3. **Weak shots:**
   - (B) the soil-extraction shot: the drills read as red sticks;
   - (A) the race-day beat has a card but no cars or crowd;
   - (A) the RAT close-up is an illustration on a plain sky background.
4. **Pacing:** in both, the camera moves and cuts land on narration phrases, but the cut rate is still lower than the reference Shorts.
5. **Imagery dates:** modern imagery (2020–2024) is used for a 1983 story. Gimli looks broadly similar, but the description should note it.

**Verdict:** both are watchable and accurate. Neither yet matches the visual polish of our current AI-clip Shorts or the references. They are not ready to publish without another pass.
- **(A) the map engine:** closest to the reference style. It is a strong fit for geography and route stories, and for The Bible, Lived's journeys (the imagery and engine work for any region).
- **(B) the 3D engine:** a strong fit for mechanism explainers (cross-sections, forces, timelines). Weaker for human-drama stories.

## Recommendation for review
- **Pilot A as a hybrid:** use the map engine for route and geography beats inside our normal Shorts, alongside the existing AI clips. Map beats cost $0, so per-Short clip spend falls.
- **Make B a cross-section and mechanism tool:** use it for "how/why" beats rather than whole stories.
- **Next improvement steps (all $0):**
  - a higher-resolution imagery source for close-ups, such as USGS NAIP (public domain, US only, 0.6 m) for US stories;
  - Natural Earth borders and province tints;
  - a small library of reusable props (cars, ships, people silhouettes);
  - shot templates so a new map story takes about 1 hour, not several.
- **Before any public upload:** owner approval. Both files are review copies only.

## Video links
(added after upload, below)

- **A: Gimli map prototype:** https://github.com/jchardukian/youtube-5k-challenge/raw/media-exp003/exp003/G1-gimli-map-proto.mp4
- **B: Pisa 3D prototype:** https://github.com/jchardukian/youtube-5k-challenge/raw/media-exp003/exp003/PZ-pisa-3d-proto.mp4

(Orphan branch `media-exp003`; review copies only, not scheduled or uploaded anywhere.)

## How to reproduce
```
cd experiments/tools && npm install           # three, cannon-es, fonts (pinned)
export ENGINE_NODE_MODULES=$PWD/node_modules
# A: imagery (about 40 min the first time), spec, render, compose
python3 ../mapengine/s2mosaic.py tiles/L2.png -97.8 -92.8 49.7 51.7 0.0015   # likewise for L1, L3, L4 (bboxes are in build_spec.py)
python3 ../mapengine/grade.py tiles/L2.png ../mapengine/gimli/L2.jpg 110 0.85
python3 ../mapengine/gimli/build_spec.py ../mapengine/gimli/audio/G1_01_alignment.json spec.json words.json
node ../mapengine/engine/render.js spec.json frames           # assets resolve relative to spec.json
python3 compose_short.py frames ../mapengine/gimli/audio/G1_01.mp3 words.json ../mapengine/gimli/cues.json G1.mp4
# B: same, with: node ../mapengine/engine/render.js spec.json frames --page ../explainer3d/scene
```
