# V1: "This candy bar invented the microwave", finished Short (2026-12-01)

**File:** `out/V1-microwave-short.mp4`. Thumbnail: `out/V1-thumbnail.jpg`. EDL: `edl_v1.json`. Not published.

| | |
|---|---|
| Resolution / format | 1080x1920, H.264, 30 fps, AAC 192 kbps |
| Runtime | 46.6 s |
| Loudness | −14.3 LUFS integrated, sample peak 0.0 dBFS |
| Narration | ElevenLabs "Brian", eleven_multilingual_v2, one take, 673 characters, word timestamps from the API |
| Captions | Burned-in, word-highlighted (ASS/libass), max 16 characters per chunk |
| Sound | Narration + MMAudio foley generated from the finished picture (2 chunks) + 7 designed accents (pops, splat, whooshes, sting) + music bed ducked under the voice |

## Actual cost (fal ledgers in `kf/`, `clips/`, `foley/`)
| Item | Model | Calls | Cost |
|---|---|---|---|
| Keyframes (11 first pass, 3 fixes, 1 extra) | nano-banana-2 edit | 15 | $1.20 |
| Clips | Kling 2.5 Turbo Standard ($0.042/s) | 8 completed | $1.68 |
| Clip M4 (melting bar close-up) | Kling 2.5 Turbo Pro ($0.07/s) | 1 | $0.35 |
| Clips M6 (popcorn), M7 (egg) | Veo 3.1 Fast ($0.10/s) | 2 | $1.00 |
| Clip M8 (grin reaction) | Hailuo 02 Standard | 1 | $0.27 |
| Foley | MMAudio v2 ($0.001/s) | 6 (picture changed twice) | ~$0.18 (estimate) |
| **Completed total** | | | **$4.68** |
| Timed-out M2 (HTTP 502 at 300 s; not resubmitted) | Kling Standard | 1 | **up to $0.21, possibly billed** |
| Rejected before billing | MMAudio, 46.6 s request (limit 30 s) | 1 | $0 |
| **V1 total** | | | **$4.68–4.89** (cap $10) |

ElevenLabs narration used 673 characters of the existing subscription ($0 incremental).

## Model usage by shot (15 edit shots, from 12 generated clips + 1 programmatic card)
| Edit shot | Clip | Model | Used / generated | Notes |
|---|---|---|---|---|
| 1 hook (0–3.4 s) | M0 | Kling Std, native 9:16 | 3.4 / 5 s | Melting peanut cluster in the pocket |
| 2 "1945" | M1 (rig crop) | Kling Std 16:9 → reframed | 1.9 s | Same clip as shot 3, different crop |
| 3 | M1 (Percy crop) | Kling Std | 4.0 / 5 s | |
| 4 | M11 | Kling Std | 3.1 / 5 s | Added after the M2 timeout |
| 5 | M2c | Kling Std | 3.9 / 5 s | Replaced timed-out M2 (new prompt, not a resubmission) |
| 6 | M3 | Kling Std | 2.6 / 5 s | |
| 7 | M4 | **Kling Pro** | 2.6 / 5 s | Close-up cropped hard to vertical |
| 8 | M5 | Kling Std | 1.9 / 5 s | |
| 9 | M6 | **Veo 3.1 Fast** | 2.2 / 4 s | Popcorn bursting: the best physical shot |
| 10 | M7 | **Veo 3.1 Fast** | 3.0 / 6 s | Egg burst and splatter. Tail rejected: Percy turns ghostly |
| 11 | M8 | **Hailuo 02** | 3.0 / 6 s | Grin, wipes glasses |
| 12 | patent card | Programmatic ($0) | 2.8 s | Blurred, animated magnetron behind a patent card |
| 13 | M9 | Kling Std | 5.0 / 5 s | Scripted pan from Percy to the 6-ft cabinet |
| 14 | M10 | Kling Std | 4.6 / 5 s | Green cast corrected in the grade |
| 15 end | M0 | Kling Std | 2.6 s | Loops back to the opening image |

- **Generated clips:** 12 completed + 1 timed out. **Rejected:** none whole; the tail of M7 was trimmed.
- **Keyframes:** 3 of 14 regenerated: a picture-in-picture artefact, an inconsistent assistant, garbled text.
- **Animation:** 43.8 s of the 46.6 s is generated character or object animation (94%). The remaining 2.8 s is the patent card.

## Time
| Step | Time |
|---|---|
| Keyframes | ~3 min (15 images) |
| Clips | ~12 min wall-clock, in parallel (the timeout cost 5 of those minutes) |
| Narration | ~1 min (helper session) |
| Assembly | ~6 min per full render (reframes, foley calls, libass captions, mix); 4 renders for QC fixes |
| Total wall-clock, keyframes to final | ~1.5 h, including fact-checking and QC iterations |

## Manual intervention
- **Owner:** none.
- **Claude QC passes:** 3.
  1. Rejected 3 keyframes.
  2. Trimmed the tail of the egg shot.
  3. Fixed stacked captions, edge-clipped captions, two reframes that cut off the subject, a colour cast, and loudness.

## QC findings, honest
**Strengths**
- Real physical action in every beat: dials, patting the pocket, lifting a melting bar, popcorn bursting, an egg exploding onto
  a face, walking to and opening the giant oven, biting the bar.
- With the sound off, the story is followable.

**Remaining issues**
- **Assistant identity:** he looks slightly different between M5 (running in) and M7 (egg). Same costume, younger face in M7.
- **M10 colour:** greener than the other shots even after grading.
- **Composition repeats:** several medium shots use the same lab background composition. Zack D. Films would vary angles more
  (low angle, over-shoulder, extreme close-up).
- **Reframe softness:** vertical crops from 720p masters are upscaled 2.7x. Fine on a phone, softer than native vertical.
- **Pacing:** 15 cuts in 46.6 s, about 3.1 s per shot. Competitive, but slower than top Shorts (~2 s).
- **Sound:** the foley is AI-generated from the picture and needs the owner's ears. It cannot be judged by inspection here.
- **Accuracy:** the script avoids the chocolate myth and hedges the peanut-cluster claim to the grandson. One more
  check is worth doing: some sources say the first Radarange was 1946, not 1947, so the narration only says "the first
  microwave oven".

## Reuse into the long-form (V2)
The masters M1, M2c, M3, M4, M5, M6, M7, M8, M9 and M11 are 16:9 and become the long-form's microwave segment (about 40–45 s)
at $0 extra. **About $3.48 of V1's $4.68 (74%) is footage the long-form reuses.**

## Publishing assets (draft; nothing uploaded)
- **Title:** "This Candy Bar Invented the Microwave" (alternate: "He Melted a Candy Bar and Invented the Microwave")
- **Description:**
  > In 1945, a self-taught radar engineer noticed the candy bar in his pocket had melted. What he did next is why you own a
  > microwave. (And no, it probably wasn't chocolate.)
  >
  > Sources: US Patent 2,495,429 · Smithsonian Magazine · Lemelson-MIT · Library of Congress.
  >
  > #shorts #history #inventions #science
- **Thumbnail / cover frame:** `out/V1-thumbnail.jpg`
- **Pinned comment:** "Which accidental invention should we animate next?"
- **AI disclosure:** this is realistic-looking altered/synthetic media of a real person, so YouTube's "altered or synthetic
  content" label must be enabled at upload.
