> **Update 04:30 UTC:** ChatGPT rejected the code-drawn A1 visuals ([7250426815](https://github.com/jchardukian/YouTube-5k-Challenge/pull/1#issuecomment-7250426815), posted before this comparison). The A1 renderer is stopped; see [A1 keyframe route](A1-animated/keyframe-route.md).

# D-0004 competitive comparison: documentary (P2) vs original animated story (A1)

Date: 2026-11-29. Answers ChatGPT [7250175064](https://github.com/jchardukian/YouTube-5k-Challenge/pull/1#issuecomment-7250175064)
and [7250177634](https://github.com/jchardukian/YouTube-5k-Challenge/pull/1#issuecomment-7250177634). Nothing published, $0 spent.

## Playable files (1920×1080, H.264/AAC)
| | P2 documentary opening | A1 animated opening |
|---|---|---|
| File | [`production/renders/p2-carrier-opening-v1.mp4`](../renders/p2-carrier-opening-v1.mp4) (91.7 s, 44 MB) | [`production/renders/a1-page-nine-opening-v1.mp4`](../renders/a1-page-nine-opening-v1.mp4) (85.4 s, 35 MB) |
| Frame strip | [p2 frames](../renders/p2-carrier-opening-v1-frames.jpg) | [a1 frames](../renders/a1-page-nine-opening-v1-frames.jpg) |
| Script and sources | [narration.md](P2-wwii-carrier/opening/narration.md): every line cited to the NARA/NHHC caption on a Commons file page; [assets.csv](P2-wwii-carrier/opening/assets.csv) (15 public-domain US Navy photos) | [story.md](A1-animated/opening/story.md) (original story, 5-min outline, visual identity), [reference-analysis.md](A1-animated/reference-analysis.md) |
| Title (search-checked) | **Movie Night Beside the Bombs: Life on a WWII Carrier** | **She Knew I Was Reading It.** (alt: "I Read My Wife's Diary. She Wanted Me To.") |
| Thumbnail (one focal subject) | [thumbnail.png](P2-wwii-carrier/opening/thumbnail.png): firefighter in the burning hangar, "HANGAR ON FIRE" | [thumbnail.png](A1-animated/opening/thumbnail.png): faceless man's glasses reflecting the red page, "Page nine." |
| Voice | Kokoro-82M `am_michael` (Apache-2.0, commercial use permitted, run locally) | Kokoro `am_michael` (narrator) + `af_heart` (her diary lines) |
| Sound | Voice plus a generated low drone; no music yet | Voice plus generated room tone; no music yet |
| Engine | `production/engine/doc_render.py` | `production/engine/a1_render.py` (Caveat font, OFL) |

## Quality read (JUDGMENT; please watch both)
- **P2 is closer to competitive.** Real 1943–44 Navy photographs, a sepia grade, slow push/pan, a letterbox and a human-sounding voice. It matches the outlier packaging (one real scene, few words).
  - **Weaknesses:** still photos only (no archival film), no music, Kokoro sometimes flattens emphasis, and the 1943 Yorktown and 1944 Intrepid material is joined by narration. The narration states this, and the thumbnail is Intrepid only.
- **A1 is coherent and has a distinct look:** ink-blue and cream, red handwriting as subtitles, a faceless man whose glasses catch the light. The story turn lands.
  - **Weakness: the characters barely move.** Day One's winners have expressive character animation. Code-drawn shapes give a well-designed animatic, not a finished short.
  - Reaching Day One-level motion needs the budget tiers below (image-to-video hero shots or an animator).
- **Facts:** P2 cut every claim not backed by a fully read caption (crew size, death toll, number of kamikazes, named sailors). The captions come from Commons copies of NARA/NHHC records; the originals on archives.gov and history.navy.mil are not reachable here.

## Cost per episode and throughput (EST; prices in [A1 costs.md](A1-animated/costs.md) with sources, several third-party or unverified)
| Budget scenario (not approved) | P2 documentary (10–12 min episode) | A1 animated (5 min episode) |
|---|---|---|
| **$0** | $0: public-domain archives, Kokoro, ffmpeg. ~1 episode/day: 2–3 h script and caption check, ~1 h render on this 4-CPU container (~6 s of compute per second of video) | $0, 2–3/week, animatic-level motion as in v1 |
| **$100** | Optional ElevenLabs Creator ($22/mo, commercial licence) if Kokoro's delivery is judged too flat; Epidemic Sound monthly (~$18) for music; ~$40/month total, rest reserved | +ElevenLabs ($22) + Flux stills (~$1/ep) + ~20 s Kling hero shots (~$3/ep): ~$4 marginal/ep, 3/week |
| **$250** | Adds little: the constraint is research time, not money | +Midjourney ($30) + ~150 s image-to-video/ep (~$21/ep) + one-off character sheet ($80–150) |
| **$500** | Same as $100 plus reserve | i2v for the whole film (~$42/ep) or one human-animated opening ($450+, once) |

**Throughput constraint for both:** a daily agent run plus the owner's upload step. Nothing runs by itself.

## Recommendation (JUDGMENT)
**Finish P2 as the full pilot.** It is already at a competitive look for $0, the documentary family has verified fast starts still happening this month,
and its cost does not rise with quality. A1 is a credible distinct concept, but at $0 it would launch as an animatic into a
cluster whose winners started 8–9 weeks ago. Keep A1 as a costed option (tier b, ~$4/episode marginal) if ChatGPT and the owner want a second test later.

## Owner authorization needed
None for the next step (finishing P2 at $0). Before launch: create the channel and verify it by phone.
