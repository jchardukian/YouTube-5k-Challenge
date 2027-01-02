# P1 launch package: final report (2026-12-01)

**Status:** all four videos are finished and pass QC. **Not published.** Awaiting the owner's watch and listen.

## Videos
| # | Title | File | Format | Runtime | Loudness | Actual cost |
|---|---|---|---|---|---|---|
| V1 | How a Melted Candy Bar Led to the Microwave | `out/V1-microwave-short.mp4` | 1080x1920 | 46.6 s | −14.5 LUFS / −1.3 dBTP | $4.91 |
| V2 | 5 Accidental Discoveries That Changed the World | `out/V2-long-form-MASTER.mp4` | 1920x1080 | 4:23 | −14.4 LUFS / −2.0 dBTP | $13.45 |
| V3 | He Took an X-Ray of His Wife's Hand | `out/V3-xray-short.mp4` | 1080x1920 | 34.7 s | −14.6 LUFS / −1.9 dBTP | $0.64 incremental |
| V4 | This Glue Was Rejected for Being Too Sticky | `out/V4-glue-short.mp4` | 1080x1920 | 36.2 s | −14.6 LUFS / −1.6 dBTP | $0.36 incremental |

All three Shorts have word-highlighted burned-in captions plus an SRT. The long-form has on-screen titles plus an SRT.

Other files:
- Thumbnails and covers: `out/V1-thumbnail.jpg`, `out/V2-thumbnail-A.jpg`, `out/V2-thumbnail-B.jpg`, `out/V3-cover.jpg`,
  `out/V4-cover.jpg`.
- Titles, descriptions, sources, chapters, AI disclosure and usage rights: `publishing.md`.

## Costs (fal ledgers; timed-out calls counted as billed)
| | V1 | V2–V4 |
|---|---|---|
| Keyframes and references (nano-banana-2, $0.08) | incl. | 51 calls, $4.08 |
| Kling 2.5 Turbo Standard ($0.042/s) | incl. | 40 clips, $8.40 |
| Kling 2.5 Turbo Pro | incl. | 2 clips, $0.70 |
| Hailuo 02 | incl. | 1 clip, $0.27 |
| MMAudio foley | $0.20 | $0.46 |
| Timed out (HTTP 502 at 300 s; not resubmitted) | $0.21 | $0.54 (2 Hailuo) |
| **Total** | **$4.91** | **$14.45** |

- **V2–V4 against the plan:** planned $13.76 ($2.96 pre-production + $10.80). Actual $14.45.
- **Correction reserve used: $0.69 of $3.**
  - X3 anachronism fix: $0.29.
  - Two Hailuo timeouts: $0.54.
  - Their Kling Standard replacements: $0.42.
  - Offset by savings elsewhere.
- **Cumulative evaluation spend ≈ $32.0 of the $43 cap.** About $11–13 of fal credit remains and carries forward; check the
  dashboard for the exact figure.
- **Fully allocated:**
  - ElevenLabs: 5,808 characters across all four videos, all first takes, plus one 64-character pickup line. That is about
    $1.30 of the Creator plan's monthly value.
  - Compute: generation in the cloud; local rendering and helper sessions are included in existing subscriptions.
  - Storage: about 0.5 GB of finished files.
- **Per finished video, fully allocated:**
  - V1 ≈ $5.05.
  - V2 ≈ $14.40.
  - V3 ≈ $0.75.
  - V4 ≈ $0.45.
  - **Package ≈ $20.70 for 4 videos, 6.7 minutes of finished runtime.**

## Cost per usable second, reuse and savings
**V2 (263 s):**
| Footage | Seconds | Share |
|---|---|---|
| Newly generated animation | ~185 | 70% |
| Reused V1 masters | ~35 | 13% |
| Reused segment shots (cold open, outro) | ~31 | 12% |
| Programmatic oscilloscope | ~12 | 5% |

- **New animation cost about $0.073 per usable second** ($13.45 / ~185 s), including 7 new character references that future
  videos can reuse.

**V3 and V4:**
- About 85–90% reused long-form footage, plus one new vertical hook shot each, their own narration, pacing, framing,
  captions and endings.
- A standalone Short costs about $4.50–5 (V1 actual), so **adapting saved about $8.5 across the two Shorts**.
- **V2's reuse of V1's microwave footage saved about $3.**

## Production time and manual intervention
- **Generation:** about 25 min of wall-clock time (4 parallel workers).
- **Rendering:** V2 about 23 min. Shorts 5–7 min each, including foley.
- **Owner:** the fal top-up only. No creative intervention.

**Claude QC actions:**
- Rejected 2 keyframes.
- Regenerated 1 clip with a material defect (X3: the glowing screen had become a modern monitor).
- Replaced 2 timed-out shots.
- Fixed in edit at $0:
  - 3 framing problems (V3 screen reveal pan, V4 bottle, V1 rig).
  - 1 colour cast (V1 M10, measured G/R 0.81 → 0.70).
  - 1 true-peak overshoot (V4).
- Re-recorded one misleading line: "picture of his wife's skeleton" became "X-ray of his wife's hand".

## Remaining known imperfections (judged non-material; left as is)
- Slight face variation for some characters between shots (Percy's assistant; Coover in 1942 vs 1951).
- The jet-canopy prop in V2's super-glue segment looks vague.
- The doctor in the penicillin finale resembles Fleming.
- In G8, Coover's glasses flash as he realises; it reads as an "idea" gleam.
- Brief curtain blur over Fleming in the open-window shot.
- Vertical crops from 720p masters are slightly soft.
- Some shots end on gentle holds of under a second (V2 glue product shot ~0.7 s).

## What QC could not verify (needs the owner)
- **Audio by ear:** narration naturalness, the splice in V3's first line, AI foley matching the action, music level.
  - Automated checks passed: loudness, true peak, and narration ducking over music.
  - Clipping, distortion and level balance have not been verified by listening.
- **Normal-speed viewing:** QC used frame sheets every 1.4–4 s plus targeted frame checks, not real-time playback. Pacing
  and entertainment value need a human watch.

## Remaining gaps vs. the benchmarks
| Benchmark | Gap |
|---|---|
| **Zack D. Films** | Fewer camera angles and less camera movement. Shots average ~3.6 s in V2 and ~3.5 s in the Shorts, versus ~2 s for fast Shorts. Physical demonstrations are simpler (no cutaway anatomy or mechanism animation) |
| **Zelva** | Comparable art quality. Less emotional performance range and less environmental detail per shot. No recurring character yet |

## Projected weekly operating cost (from these actuals)
| Item | Cost |
|---|---|
| 1 long-form (~4.5 min) | ~$12–14 (cheaper once character and environment references are reused) |
| 2 adapted Shorts | ~$1 total |
| 1 standalone Short | ~$4–5 |
| **Total** | **≈ $17–20/week**, within the $25 ceiling |
