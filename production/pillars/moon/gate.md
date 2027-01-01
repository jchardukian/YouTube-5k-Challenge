# MOON1 gates: "The Moon Spins. That's Why It Hides Its Back"

## Why not FAT1 (idea #1 of the Dec 31 trend watch)
Freshness re-check on 2026-12-31 (vidIQ YouTube search, Shorts after Dec 17, by views; 5 credits): the fat-loss topic is
hot right now. Oddly Explained 565K (Dec 24), a Malayalam copy 112K (Dec 29, ~2,250 views/hour), a Japanese copy 85K
(Dec 30, ~2,850 views/hour, will pass 100K within hours), plus about 15 smaller copies in two weeks, several climbing.
That is three copies at or near 100K and rising, so it fails the "more than ~3 copies over ~100K" rule in spirit.
Switched to idea #2 (Moon spin), as instructed.

## Pre-spend gate (exact topic, 1M+ Shorts)
- Mark Rober, "Why the Moon Never Changes", youtube.com/shorts/KLJxCWeYGoE: 8.8M (2026-08-14).
- Cleo Abram, "Why Do We Only See One Side of the Moon?", youtube.com/shorts/zisylit21dw: 3.3M (2025-05-30).
- **Pass.**

## Freshness (re-checked 2026-12-31, vidIQ YouTube search, Shorts after Dec 17, by views; 5 credits)
- One copy over 100K: Guillermo Izquierdo (Spanish, 2.5 min), 166K, Dec 25.
- Next: 13K (Bengali), then about 12 copies between 1K and 4K (one with nearly our title: BeyondMatter, "The Moon Spins.
  So Why Do We See Only One Side?", 2.8K). No 1M+ in the last 2 weeks. **Pass.**
- Risk: many small copies with the same angle; ours differs in the side-by-side "ghost" Moon, the molten young Moon and
  the laser-ranging ending.

## Benchmark (at preview, before narration)
- Sheet: `bench/moon_vs_refs.jpg` (local only; holds other channels' thumbnails).
- Both references are presenter-led (Rober outdoors at night with a hand prop; Abram talking to camera).
- Ours: a space simulation with real surface maps. A real Moon with a red marker locked on Earth next to a translucent
  Moon that does not spin; the far side turning into view as seen from Earth; synced turn/orbit counters; a molten
  young Moon braking; a fly-round to the sunlit far side; a laser pulse to the Moon.
- Verdict: ours shows the mechanism directly, which neither reference does. We cannot match their presenters'
  personality. **Not weaker overall: pass.**

## Hook gate
- Frame 0: the orbit seen from above at an angle, already in motion: the real Moon (front left) with its red marker
  pointing at Earth, and the translucent no-spin Moon behind Earth with its marker pointing away. Labels "SPINS" and
  "NO SPIN" follow them.
- Title on screen from 0 s: "THE MOON SPINS. / THAT'S WHY YOU / NEVER SEE ITS BACK". Narration starts at 0.15 s.
- Ending (2.9 s): the same orbit view, timed to arrive at the frame-0 positions (loop).

## Assets and cost
- Moon and Earth surface maps: Solar System Scope, CC BY 4.0 (via the PyVista example data; based on NASA data).
  Credited on screen and in the description. Clouds and stars are procedural (Wikimedia was rate-limiting this sandbox).
- Narration: 511 characters on the existing ElevenLabs plan (claude/moon-audio 75e57fc). Rendering local. **$0.**

## Published (2026-12-31)
- YouTube: https://youtu.be/YCeT7cpz9GM (moon1-short), scheduled 2027-01-04 20:00 UTC (last-run.log: ok). Jan 4 has one
  other public upload (pitch drop, 18:00).
- TikTok: Buffer post 6b36f7febb0f54f22d2ab00a, same time, isAiGenerated true, title set.
- Media: media-p21 (e1e03ea, S-MOON1.mp4, CRF 21, 41 MB). Queue: publish-queue 49c06ef (+manifest, +4 queue lines).
- QC: 34.54 s, 1080x1920 at 24 fps, full-resolution render (16 samples + denoise, no upscaling), -14.9 LUFS, no freezes
  (n=0.002, d=1.5), 2 quiet whooshes, frame 0 = orbit in motion with the marker locked on Earth + title at 0 s,
  narration at 0.15 s, the last 2.9 s return to the frame-0 positions (loop).
- Weakest points: Earth's clouds are procedural and look soft and slightly streaky in the close shots (tides, laser);
  the last frames of the "no spin" shot let the Moon drift off the left edge; the hook's Moons are fairly small in frame.
