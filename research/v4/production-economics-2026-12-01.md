# Unified Shorts + long-form production: measured costs, schedules, recommendation (2026-12-01)

**Status of the numbers in this document:**
- **Measured:** per-clip prices, generation times, reject rates and cost per usable second come from the benchmark ledgers
  (`production/pilots/H1-microwave/bench/*/ledger.jsonl`), on 3 to 4 shots per model.
- **Projected:** everything per video or per week. **No long-form video or finished Short has been made yet.** These are
  planning estimates, not demonstrated finished-production costs.

## 1. What the benchmark measured
All versions tell the same story with the same narration, sound and captions. Prices are fal's official prices.

| Version | Art | Video model (official price) | Spend | Usable / generated seconds | **$ per usable s** | Main failure |
|---|---|---|---|---|---|---|
| A | 2D | Kling 2.5 Turbo Pro ($0.07/s, 1080p) | $1.13 | 12.6 / 15 | $0.09 | Face simplifies on a head turn |
| B | 2D | Veo 3.1 ($0.20/s, 720p) | $2.40 | 10.0 / 12 | $0.24 | Object duplicates; character morphs mid-shot |
| D | 3D | Kling 2.5 Turbo Pro ($0.07/s, 1080p) | $1.64 | 11.6 / 20 | $0.14 | 1 of 4 clips rejected (chocolate appeared before the reach) |
| **E** | **3D** | **Kling 2.5 Turbo Standard ($0.042/s, 720p)** | **$0.87** | **11.6 / 15** | **$0.075** | Turns away at the end of the reaction (trimmed) |
| F | 3D | Hailuo 02 Standard ($0.045/s, 768p) | $1.05 | ~12 / 17.6 | ~$0.09 | Shot 1 off-brief: walks away from the machine (needs a retake) |
| C | — | Seedance 2.5 (~$0.47/s at 720p) | — | — | — | **Not run (owner: out of budget)** |

Keyframe cost is included: about $0.08 per stylised-3D keyframe, all first-try.

**Measured generation time:**
| Model | Per clip |
|---|---|
| Veo | 47–52 s |
| Kling Standard | 84–102 s |
| Hailuo | 93–100 s |
| Kling Pro | 130–200 s |

**Reframing test, measured (`bench/out/reframe-demo-16x9-to-9x16.mp4`, `production/engine/reframe.py`):**
- One 16:9 Kling Standard clip ($0.21) was auto-reframed to 9:16 with motion tracking, at $0.
- **Composition holds:** the hands and chocolate stay in frame.
- **Sharpness drops:** the crop is 405x720 upscaled 2.7x. It is acceptable on a phone in this smooth 3D style, but visibly softer than native vertical.
- **Expected from a 1080p 16:9 source (Kling Pro):** a 1.8x upscale instead. Inferred, not measured.

### What this means
1. **Art direction matters more than model price.** Stylised 3D on the cheapest Kling tier (E) looks better than 2D on any model.
   The cheap tier also followed the shot instructions as well as Pro did. Its only loss is resolution (720p).
2. **Premium models don't pay for themselves as the default.**
   - Veo 3.1 acted best, but at $0.24 per usable second it costs 3x E.
   - Seedance 2.5 costs 6x E before any retakes.
   - Use a premium model only for a hero shot where the cheaper model has already failed.
3. **One generation can serve both formats.** Long-form shots generated at 16:9 can be reframed for adapted Shorts at no extra cost,
   provided the shot is composed with the subject inside a central "vertical-safe" column.

## 2. Unit costs used for planning (projected from the measured rates)
| Unit | Method | Projected cost |
|---|---|---|
| **Standalone premium Short** (45–60 s, about 11 shots) | Native 9:16, 3D keyframes, Kling 2.5 Turbo Pro at 1080p for most shots, 1–2 hero shots on Veo 3.1 Fast or Pro. Every rejected clip is regenerated, at a measured 20–40% reject rate | **$6–9** |
| **Long-form, 5 min** (300 s) | 16:9 1080p, Kling 2.5 Turbo Pro. About 55% generated character animation (165 s), 25% programmatic maps, diagrams and mechanisms (75 s, $0), 20% re-used establishing shots, titles and transitions (no new generation). About 4 hero shots | **$18–24** |
| Long-form, 5 min, cheap tier | Same plan on Kling Standard at 720p, upscaled to 1080p | **$11–14**, but 720p long-form looks soft on a TV. Not recommended as the default |
| **Adapted Short** (from long-form footage) | Reframed long-form shots ($0) + 1–2 new native-vertical hook shots + its own narration cut, captions and ending | **$1–2** |
| Narration | ElevenLabs, owner's existing subscription. About 1,000 characters per Short and 5,000 per 5-minute video, so about 10,000 a week | $0 incremental. Confirm the plan's monthly character allowance (I can't see it) |
| Music and SFX | Free libraries (YouTube Audio Library, CC0 sound effects) plus our procedural cues | $0 |
| Storage | About 2–3 GB of masters a week: GitHub for small files, Cloudflare R2 for video at about $0.015/GB-month | < $0.25/week |
| Compute | Generation in fal's cloud; assembly in this Claude session's container | $0 incremental |

**Labour, which costs nothing on the bill but isn't free:**
- Claude's direction and QA: about 1.5 h per Short and 4–6 h per long-form at the start.
- Owner review: about 10 min per video, plus the upload.
- A faster caption and render path is needed for long-form. The current per-frame captioning takes about 5 min per 12 s, which
  would be about 2 h for a 5-minute video. Switching to ffmpeg/libass subtitles brings that to minutes. It is a one-time build of
  about half a day.

## 3. Weekly schedules compared (projected)
| Schedule | Videos/week | Weekly cost | Cost per video | Generated animation, s/week | Footage reused | Quality outlook | Risk |
|---|---|---|---|---|---|---|---|
| **A.** 2 standalone + 1 adapted + 1 long-form (4 min) | 4 | **$31–40** | $1–19 | about 330 | ~10% of delivered seconds; the adapted Short is ~85% reused | High: the most budget per long-form second | Low |
| **B.** 2 standalone + 2 adapted + 1 long-form (5 min), the owner's preferred | 5 | **$35–47** | $1–24 | about 360 | ~17%; the adapted Shorts are ~85% reused | High | Medium: under $50 only if long-form reject rates match the benchmark |
| **C.** 1 standalone + 3 adapted + 1 long-form (5–8 min) | 5 | $35–48 | — | about 420 | ~25% | Medium: the longer long-form gets thinner animation per second, so a slideshow risk | Medium |
| **D.** 4 Shorts + 2 long-forms | 6 | **$55–72** | — | about 560 | ~20% | High only if the long-forms are 3 min | **Over budget** unless each long-form is 3 min on the cheap tier |
| **E. (my proposal) Long-form-first, B at launch.** 1 long-form (4–5 min) planned around 3 self-contained segments; 2 adapted Shorts from it; 2 standalone Shorts (one can preview the next long-form) | 5 | **$35–45** | — | about 350 | ~17% | High | Medium |

All figures include a 25% regeneration contingency and $2–5/week for audio, storage and slack. They exclude subscriptions already
paid (ElevenLabs, Claude).

## 4. Long-form-first vs Shorts-first
| | Long-form-first (plan the long-form, cut Shorts from it) | Shorts-first (make Shorts, assemble a long-form later) |
|---|---|---|
| Animation reuse | High: one 16:9 generation feeds 2–3 Shorts | Low: 9:16 shots can't fill a 16:9 frame without regenerating |
| Short quality | Adapted Shorts need new hook shots and a vertical-safe composition | Native vertical every time: best Short quality |
| Long-form quality | Designed as a story with an arc | Feels like a compilation |
| Cost | Lowest per delivered second | Highest |
| **Verdict** | **Use for the long-form + adapted Shorts** | **Keep only for the standalone premium Shorts, which need vertical-native hooks** |

**So the studio runs one pipeline with two outputs.** Each week:
1. Script the long-form, marking 2–3 standalone segments with their own hook and ending.
2. Make one set of character and environment references for the week.
3. Generate long-form shots at 16:9, composed vertical-safe.
4. Generate the standalone Shorts natively vertical, from the same references.

## 5. Recommendation
1. **Visual direction: stylised 3D** (our own character and palette, warm practical lighting). It is the clearest result in the
   benchmark, and it is the owner's call after watching versions D and E.
2. **Animation:**
   - Default model: Kling 2.5 Turbo, the Pro tier (1080p) for anything that ships in 16:9 or as a Short's hero.
   - Kling 2.5 Turbo Standard for drafts and for low-importance vertical-only shots.
   - Veo 3.1 (Fast first, Pro if needed) only for a shot that fails twice on Kling.
   - Hailuo 02 is a candidate for reaction close-ups: it gave the best reaction hold, but ignored the brief on the action shot.
   - Seedance is not used.
3. **Schedule:** start at **B/E (4 Shorts + 1 long-form of 4–5 min)** with a projected $35–47/week, but only after the pilot
   package below has *measured* the real cost.
4. **Is it competitive?**
   - **Close to Zelva:** plausibly yes, in look and acting, on this tiny sample.
   - **Not yet close to Zack D. Films** on shot variety, camera work, physical accuracy over many shots, and sound design.
   - We don't know yet how much of that gap is the model and how much is direction. The polished Short will tell us.

## 6. Proposed next spend (needs owner approval; nothing below has started)
| Step | What | Projected | Cap requested |
|---|---|---|---|
| 1 | **Polished 45–60 s Short**: "The man who melted his chocolate and invented the microwave". Stylised 3D, about 11 shots, native vertical, final sound mix. Reuses Percy's references | $6–9 | **$10** |
| 2 | **Long-form pilot, about 4 min**: "Five world-changing inventions discovered by accident". The microwave is one segment and reuses step 1's assets. 16:9, vertical-safe composition | $15–22 | **$25** |
| 3 | **2 adapted Shorts** from the pilot (reframed footage + new hooks) | $2–4 | (inside step 2's cap) |

- **Step 1 fits inside the existing $25 evaluation cap.** Up to ~$12.6 of the cap is used, counting the possibly billed timeouts.
- **Steps 2–3 would exceed the cap and need a separate approval.**
- The fal prepaid credit ($20) has about $7–10 left, so step 2 also needs a top-up.

## 7. Update after the first finished Short (measured, 2026-12-01 evening)
**V1 is finished:** "This candy bar invented the microwave", 46.6 s ([report](../../production/pilots/P1-accidental-inventions/V1-report.md)).
- **Measured cost:** $4.68 completed, plus up to $0.21 for one timed-out call.
- **Per second:** **$0.107 per second of finished animation**, counting every keyframe, the reject fixes, 3 premium shots,
  1 Pro shot and foley.
- **Upscaling (measured):** Kling Standard 720p, upscaled with lanczos + unsharp, looked as crisp as Kling Pro's native 1080p on
  our stylised 3D art. So no shot is generated twice; Pro is kept only for close-ups that get cropped hard.

### Reconciling the $0.14/s concern
| Rate | Source | 4 min of all-new animation | 5 min |
|---|---|---|---|
| $0.14/s | Benchmark D: Kling Pro on every shot, 1 of 4 clips rejected | $33.60 | $42.00 |
| **$0.107/s** | **V1 actual: mostly Kling Standard, 3 premium shots, foley** | **$25.70** | **$32.10** |
| $0.075/s | Benchmark E: Kling Standard only | $18.00 | $22.50 |

The long-form does **not** reach its budget by using stills.

**What the long-form (V2, ~270 s) will be made of:**
| Source | Seconds | Share |
|---|---|---|
| New lower-cost animation | ~150 s | 56% |
| New premium animation | ~20 s | 7% |
| **Reused V1 masters** | ~45 s | 17% |
| **Reused segment shots** (cold open and outro) | ~25 s | 9% |
| Short programmatic inserts (each under 7 s, cut between animated shots) | ~20 s | 7% |
| Titles over motion | ~10 s | 4% |

- **Projected V2 cost at the measured V1 rate:** about 170 s new × $0.107 ≈ $18.20, plus about 10% contingency ≈ **$20**.
- **V3 + V4 (adapted Shorts):** about $1 each (1 vertical hook clip + foley each).
- **V2–V4 projected total: about $22, within the proposed $25.**

### Weekly operating cost (projected from V1 actuals)
| Item | Cost |
|---|---|
| 2 standalone Shorts at ~$5 | $10 |
| 1 long-form of 4–5 min | ~$18–20 |
| 2 adapted Shorts | ~$2 |
| Foley | included above |
| Narration | $0 incremental (see below) |
| Storage | < $0.25 |
| 20% regeneration contingency | ~$6 |
| **Total** | **≈ $36–38/week**, under $50 |

**The long-form figure stays projected until V2 is actually made.**

**Recommended schedule:** B (2 standalone + 2 adapted Shorts + 1 long-form of 4–5 min). Move to 2 long-forms only if the
measured V2 cost is ≤ $20 and the audience data justifies it.

### ElevenLabs requirement (measured reading via the API, 2026-12-01)
- **The account behind the stored key reports tier `creator`, not Starter:**
  - Limit: 147,826 characters this cycle (Creator's 100,000/month plus rollover is the likely explanation; unconfirmed).
  - Used: 90,572 before V1, resetting on 3 Dec 2026.
  - The owner believes the plan is Starter (30,000/month), so this needs a check in the ElevenLabs account page.
- **What schedule B needs** with eleven_multilingual_v2 (1 credit per character):
  | Item | Characters |
  |---|---|
  | 2 standalone Shorts | ~1,400 |
  | 1 long-form | ~4,500 |
  | 2 adapted Shorts | ~1,200 |
  | **Per week** | **~7,100** |
  | With about 40% retakes | **~10,000 a week, ~43,000 a month** |
- **Fit against each plan:**
  - **Starter (30,000/month): would not fit**, even before the owner's other projects.
  - **Creator: it fits only if the other projects use under ~57,000 a month.** This cycle they had already used ~90,000.
- **Options before any upgrade:**
  - Use the Flash/Turbo v2.5 models, which cost about 0.5 credit per character, for drafts and retakes.
  - Keep multilingual v2 for final takes only. That would bring the channel's need to about 25,000–30,000 a month.
  - No upgrade recommended until the owner confirms the plan and the other projects' typical monthly usage.
