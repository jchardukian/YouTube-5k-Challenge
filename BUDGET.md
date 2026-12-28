# Budget ledger

**Rule (owner, 2026-12-04): up to $25 per week for production. This replaces the old $100 lifetime cap (+$20 per 1,000
subscribers).** Weekly spend is reported in each Monday review. Old rule, kept for history: $100 initial; +$20 per 1,000 genuine subscribers achieved. Never exceed the unlocked
budget. No spending before a documented strategy and budget allocation.

| Item | Value |
|---|---|
| Genuine subscribers (verified) | 0 (channel not created) |
| Unlocked budget | $100.00 |
| Committed | $0.00 |
| Actual spend | $0.00 |
| Remaining unlocked | $100.00 |

## Ledger
| Date | Item | Committed | Actual | Approved by | Notes |
|---|---|---|---|---|---|
| — | — | — | — | — | No entries. |

## Conditional allocations (not purchased)
| Date | Line | Cap | Condition | Status |
|---|---|---|---|---|
| 2026-11-29 | Day One Films creator course, 1 month | ≤ $29 | Owner conditionally approved (via ChatGPT [7257698624](https://github.com/jchardukian/YouTube-5k-Challenge/pull/1#issuecomment-7257698624)), subject to Claude's pre-purchase assessment | **Cancelled (D-0009)**; $0 spent |
| 2026-11-29 | A1 motion test (fal.ai image-to-video) | ≤ $10 | Awaiting owner approval ([7258205477](https://github.com/jchardukian/YouTube-5k-Challenge/pull/1#issuecomment-7258205477)) | **Cancelled (D-0009)**; $0 spent |

## Proposed (not approved, nothing purchased)
From [Market Research 2.0 §8](research/v2/market-research-2.md). Prices are unverified estimates, to be
checked at the time of purchase.

| Line | Purpose | Est. month-1 cost | Status |
|---|---|---|---|
| Premium TTS subscription | Narration quality | ~$22 | Deferred: free Kokoro-82M (Apache-2.0) is in use |
| AI illustrations / thumbnails | Visuals not available in public-domain archives | ≤ $20 | Proposed |
| Reserve | Second-phase needs after a hit (e.g. localization) | remainder | Held |
| Paid promotion | — | $0 | Recommended against (D-0005) |

## Notes
- The session environment has proxy access to some paid APIs (e.g. a voice-synthesis API and an
  LLM API). Whether their usage is billed against this challenge is **unknown**. Claude has not used
  them for this work and will not use them for production until a budget line is approved here.
- The proposed initial tests (EXP-001) need $0.

## Proposed 2026-11-29: AI video test, $10 (awaiting owner approval; nothing spent)
- **Why:** after four rounds, the free code-drawn pipeline scores 6–7/10, and the owner judges it far below the benchmark. The owner has offered to pay about $10 for a quality video generator.
- **Allocation:**
  - $10 prepaid on fal.ai.
  - About $1 for consistent character keyframes with an image model that takes reference images.
  - About $9 for image-to-video clips. Kling 2.6 Pro without audio is listed at about $0.07 per second on fal, which buys roughly 120 s including retakes.
  - Voice, music and edit stay free and local.
- **Test:** the 25 s slice of episode 2 (opening, low point, hug). Its independent review is set against the v3 code-drawn scores.
- **Stop rule:** if the test slice doesn't beat 8/10 on picture, no further spend.
- **Full episode estimate if adopted:** about $12–15 per 2.5 min film. Within the unlocked $100, that is about 5–6 films before the next $20 unlock.
- Exact prices are checked on fal's own model pages before the first call.

## Owner approval, 2026-11-30: character creation, one-time, up to $50
- **Owner's words:** "more than happy to pay up to $50 one time to create the character if there's no ongoing costs for other videos."
- **Plan:**
  - About $10 prepaid on fal.ai (the owner creates the account and saves the key in the environment's Network secrets).
  - Use an image model with reference-based editing to make a consistent puppet kit: base poses, mouth shapes, blinks, expressions.
  - Expected use: about $3–8. The rest is held for retries. Nothing above $50 without new approval.
- **After that, per video:** $0 for visuals (Claude animates the puppet locally) and $0 for voice if a free voice passes. Any paid voice is a separate decision.
- **Actual spend to date:** $0.

## Spend log
| Date (UTC) | Item | Est. cost |
|---|---|---|
| 2026-11-30 | Owner bought $10 of fal.ai credit (Black Friday bonus: $20 credit), one-time, auto-recharge off | $10.00 actual (owner) |
| 2026-11-30 | fal nano-banana-2/edit: 2 master images of Big Willy | about $0.16 of credit, estimated from fal's listed ~125 images per $10; confirm on the fal dashboard |
| 2026-11-30 | fal nano-banana-2/edit: 2 ripped masters + 12 kit images (poses, throne, mouths) | about $1.12 of credit, estimated; running total about $1.28 of the $20 credit |
| 2026-11-30 | Owner-approved avatar test (fal kling-video/ai-avatar/v2/standard), 7.7 s clip | about $0.43 at $0.0562/s. Two earlier 21.8 s attempts were cut off after 5 min (HTTP 502); unknown whether they were billed (up to about $2.45 more). Check the fal dashboard |
| 2026-11-30 | Owner-approved calm avatar re-test (7.5 s) | Cut off after 5 min (HTTP 502) through fal.run. Unknown whether billed (up to about $0.43). queue.fal.run is still not on this environment's secret, so no retry |
| 2026-12-01 | Evaluation prototypes (fal, within the owner's $25 evaluation cap): 13 nano-banana-2 images + 6 background removals for the history Short | About $1.10 estimated. Running fal total about $2.8 confirmed plus up to $2.9 possible from timed-out avatar calls; check the dashboard |
| 2026-12-01 | Animation benchmark: 1 nano-banana-2 keyframe + 3 Kling 2.5 Turbo Pro 5 s image-to-video clips | About $1.13 estimated. Running fal total about $3.9 confirmed plus up to about $2.9 possibly billed for timed-out calls (within the owner's $25 evaluation cap) |
| 2026-12-01 | Owner approved up to $10 more for the benchmark, inside the $25 evaluation cap | — |
| 2026-12-01 | Benchmark B: Veo 3.1 image-to-video, 3 × 4 s at 720p, no audio ($0.20/s, official fal price) | $2.40 |
| 2026-12-01 | Benchmark D: 3 nano-banana-2 3D keyframes (~$0.24) + 4 Kling 2.5 Turbo 5 s clips incl. 1 rejected retake ($1.40) | ~$1.64 |
| 2026-12-01 | **Running fal total:** about $7.9 confirmed + up to $2.9 possibly billed timeouts = up to ~$10.8 of the $25 cap. Seedance test (~$5.55) reserved, not yet run | |
| 2026-12-01 | ElevenLabs narration, 272 characters, owner's existing subscription (no new charge) | $0 incremental |
| 2026-12-01 | Owner: skip the Seedance test (out of budget). Nothing was spent on it | $0 |
| 2026-12-01 | Benchmark E: Kling 2.5 Turbo Standard, 3 × 5 s on the 3D keyframes ($0.042/s official) | $0.63 |
| 2026-12-01 | Benchmark F: Hailuo 02 Standard 768p, 3 × 6 s ($0.045/s official) | $0.81 |
| 2026-12-01 | Reframe test: 1 × 16:9 3D keyframe (~$0.08) + 1 × Kling Standard 5 s clip ($0.21) | ~$0.29 |
| 2026-12-01 | **Benchmark total ~$5.77 of the $10 approval. fal total about $9.7 confirmed + up to $2.9 possibly billed timeouts = up to ~$12.6 of the $25 evaluation cap.** About $7–10 of the $20 prepaid fal credit remains | |
| 2026-12-01 | Foley test (MMAudio, 5 s) | ~$0.01 |
| 2026-12-01 | **V1 microwave Short (inside the evaluation cap, ≤ $10 owner limit):** 15 keyframes $1.20, 8 Kling Std clips $1.68, 1 Kling Pro $0.35, 2 Veo 3.1 Fast $1.00, 1 Hailuo $0.27, MMAudio foley ~$0.18 | $4.68 |
| 2026-12-01 | V1 clip M2 timed out (HTTP 502 at 300 s); not resubmitted | up to $0.21, possibly billed |
| 2026-12-01 | **Running evaluation total:** about $14.4 confirmed + up to $3.1 possibly billed timeouts = **up to ~$17.5 of the $25 cap**. fal prepaid credit left: about $2.5–5.6 of $20 | |
| 2026-12-01 | **Pending owner decision:** V2–V4 (long-form + 2 adapted Shorts), cap $25. Needs (a) the evaluation cap raised to ~$43 and (b) a fal credit top-up of **$25** (the remaining $2.5–5.6 credit isn't enough) | not spent |
| 2026-12-01 | **Owner approval:** V2–V4 production, ≤ $25 additional (10–15% reserve), evaluation cap raised to $43 including possibly billed timeouts. $25 fal top-up by the owner (funding, not extra authorisation) | — |
| 2026-12-01 | V2–V4: 7 character references + 30 keyframes (nano-banana-2 edit, $0.08 each) | ~$2.96 |
| 2026-12-01 | fal balance exhausted mid-batch (2 keyframes refused, $0). Ledgered spend now ≈ $20.5 against the $20 credit, so **the earlier timed-out calls are treated as billed** ($3.1 moved from "possible" to "spent") | — |
| 2026-12-01 | **Running evaluation total ≈ $20.5 of $43. V2–V4 spend so far ≈ $2.96 of $25.** Remaining V2–V4 plan ≈ $12.6 (13 keyframes, 42 clips, foley), leaving ≈ $9 reserve | |
| 2026-12-01 | ElevenLabs: 9 takes, 5,071 characters (V2 4,958 + V3 571 + V4 542; all first takes, no retakes), plus V1's 673. Creator plan, no upgrade | $0 incremental |
| 2026-12-01 | **Owner directive: limits are ceilings, not targets; finish V2–V4 for ~$13–16.** Plan cut: Kling Pro→Standard (12 shots) and Veo→Standard (2 shots; escalate only on diagnosed failure). Remaining projection ≈ $10.5 (13 keyframes $1.04, 42 clips $9.00, foley ~$0.45) + ~$3 correction reserve ≈ **$13.5**. Smallest sensible fal top-up: **$15** | not spent |
| 2026-12-01 | Owner topped up fal $25 (balance was −$0.47) | funding |
| 2026-12-01 | **V2–V4 final:** 51 refs/keyframes $4.08, 40 Kling Std $8.40, 2 Kling Pro $0.70, 1 Hailuo $0.27, foley $0.46, 2 Hailuo timeouts $0.54 (counted as billed) | **$14.45** (plan $13.76; reserve used $0.69 of $3) |
| 2026-12-01 | V1 remaster foley | ~$0.03 |
| 2026-12-01 | **Cumulative evaluation spend ≈ $32.0 of $43.** About $11–13 of fal credit left, carried forward. No new package started | |
| 2026-12-02 | **fal reconciliation:**<br>– $20 original credit − ~$6.8 early unledgered work − $13.63 ledgered pre-lock ≈ −$0.4 (fal showed −$0.47).<br>– Owner then added **$25 (not $15)** → $24.53.<br>– Since then: $10.97 completed + $0.54 timeouts.<br>– **Balance ≈ $13.0–13.6**, carried forward. | — |
| 2026-12-02 | Accuracy pickups: ~75 ElevenLabs characters (V2/V4) + 64 (V3). V4 re-render foley ~$0.04 | ~$0.04 |
| 2026-12-02 | **Owner approval:** up to **$3** for P2 explainer inserts at P1 quality (flooding, turning, Mariana pressure) | — |
| 2026-12-02 | P2 inserts: 9 nano-banana-2 edit plates ($0.08 each; 1 request refused with HTTP 422, no output, not counted) | **$0.72 of $3** |
| 2026-12-02 | Insert sound beds: 5 MMAudio foley calls (owner noticed the inserts were silent) | ~$0.10 (inserts total ≈ $0.82 of $3) |
| 2026-12-02 | **Cumulative ≈ $32.9.** fal balance ≈ $12.2–12.8. Paid P2 production (≈ $16) still not authorised | |
| 2026-12-04 | **Owner:** P2 approved (≈$16); fal credit added by owner; weekly budget $25/week replaces the $100 lifetime cap | — |
| 2026-12-05 | **P2 production:** 13 refs $1.04; 44 keyframes $3.52; 43 clips (Kling Std + 3 Veo Fast) $9.60; 1 dropped-connection request counted as possibly billed $0.21; foley $0.56 | **$14.93** (approved ≈ $16, ceiling $18). Plus earlier inserts $0.82 |
| 2026-12-05 | **Week of Dec 1–7:** ≈ $15.75 of the $25 weekly budget | |
| 2026-12-06 | End card: 4 slot thumbnails + logo fix $0.40; Titanic spin-off Shorts Carpathia shots $0.58; P3 Pompeii refs $0.40 + 31 keyframes $2.48 + 4 keyframe fixes $0.32 | **Week of Dec 1–7: ≈ $19.95 of $25.** The P3 clips (≈ $7.08) are held until Dec 8 so this week stays under $25 |

**Note (2026-12-07):**
- The fal account and its credits are shared with another of the owner's channels, so fal's "usage this month" ($90.98 on Dec 7) includes that channel.
- This project's spend is tracked from our own fal ledgers (`*/ledger.jsonl`), at estimated per-job prices.
- The owner's fal account is on the Standard plan ($50/month, 5% off). Combined usage across both channels is above $50/month, so the plan pays for itself.
- Risk: the other channel can drain the shared balance. If a job fails with "Exhausted balance", tell the owner; never retry blindly.
| 2026-12-07 | P3 Pompeii clips batch 1 (3 Veo + 18 Kling) | ≈ $4.98; **week of Dec 1–7 total ≈ $24.93 of $25** |
| 2026-12-08 | P3: last 10 clips $2.10; 2 extra night shots (kf+clip) $0.66 incl. N8 regen; Short shots 3 kf + regen $0.32 + 3 clips $0.63; Chernobyl slot $0.08; foley ≈ $0.30 | ≈ $4.09; **week of Dec 8–14: ≈ $4.09 of $25** |
| 2026-12-08 | P4 Apollo 13: refs $0.48, 33 keyframes $2.64 + 6 accuracy fixes $0.48, 33 clips $7.69; X1 spin-offs: 10 hook keyframes + 1 fix $0.88, 10 clips $2.10; Everest slot $0.08; foley ≈ $0.52 | ≈ $14.87; **week of Dec 8–14: ≈ $18.96 of $25** |
| 2026-12-09 | X2 (Demon Core + Hachiko): 6 refs $0.48, 14 keyframes $1.12; 4 keyframes refused (fal "Exhausted balance", 403, not billed) | ≈ $1.60; **week of Dec 8–14: ≈ $20.56 of $25** |
| 2026-12-09 | X2 v2 (realistic restyle): 4 refs $0.32; 4 keyframe grids (4K, 4 frames each) $0.64; 18 Kling clips $3.78; foley ≈ $0.09. LTXV test refused (endpoint retired, HTTP 410, not billed). The 14 earlier stylised keyframes ($1.12) were not used | ≈ $4.83; **week of Dec 8–14: ≈ $25.39 of $25 (≈ $0.39 over; owner to be told)** |
| 2026-12-09 | **Owner approval:** generate the five X3 Shorts now, about $11 over this week's $25 | — |
| 2026-12-09 | X3 grids: 10 × 4K grids $1.60 + 1 Laika cabin frame (2K) $0.12; 1 grid refused (HTTP 422, not billed) | ≈ $1.72 |
| 2026-12-09 | X3 clips: 39 Kling clips $8.19 (1 refused, 422, not billed) + K7 retry $0.21; foley ≈ $0.20 | ≈ $8.60; X3 total ≈ $10.32. **Week of Dec 8–14 ≈ $35.71 (owner approved ≈ $11 over $25)** |
| 2026-12-10 | Model comparison test (owner approved): 2 Seedance Pro Fast ≈ $0.21, 2 Wan 2.2 5B $0.30, 2 Hailuo-02 512p ≈ $0.20 | ≈ $0.71 |
| 2026-12-10 | **Owner approval:** 10 more Shorts on Seedance Pro Fast, about $12 (week of Dec 8–14 then ≈ $48) | — |
| 2026-12-10 | X4 (10 topics, Seedance): 15 grids/frames at 2K ≈ $1.80; 85 Seedance clips ≈ $8.50 (4 dropped connections re-run; up to $0.40 possibly double-billed); foley ≈ $0.15. Mike the headless chicken dropped in QC (the video model re-adds the head); Little Albert replaced by Tunguska; Vulović replaced by Balloonfest | ≈ $10.45 (approved ≈ $12) |
| 2026-12-10 | X5 body tests (owner approved ≈ $2.40): 7 frames/grids ≈ $0.84; 17 Seedance clips ≈ $1.70; foley ≈ $0.03 | ≈ $2.57 |
| 2026-12-10 | fal balance exhausted again (shared account) while adding foley to Balloonfest and Kola (≈ $0.08 left to do) | — |
| 2026-12-12 | X6 (Tsar Bomba, Lake Nyos, Radium Girls, Cannae; owner approved ≈ $12–13): 24 keyframe grids + 1 fix grid + 1 Cannae frame $3.12; 98 Seedance clips $9.80 (incl. 2 spare-shot clips, 1 replacement for the Cannae test clip whose banners showed an emblem, 2 QC re-takes: bomber shown exploding, stray figure); foley ≈ $0.36 (+ $0.03 dropped call possibly billed) | **≈ $13.3** (≈ $0.3 over the estimate, all QC fixes) |
| 2026-12-13 | Hook-gate recuts of 6 scheduled Shorts: foley regenerated for 7 renders (1 recut rejected) | ≈ $0.25 |
| 2026-12-13 | **Owner approval:** X7 (Gimli Glider, Pisa, Paul Alexander) ≈ $7. Then **spend freeze until ≈ 2026-12-27** (decision 0013) | — |
| 2026-12-13 | X7 (Gimli, Pisa, Paul Alexander): 23 grids/edits $2.76, 55 Seedance clips $5.50, 1 dropped call possibly billed $0.10, foley ≈ $0.26 | **≈ $8.6 (approved ≈ $7; ≈ $1.6 over)**. Overrun breakdown: about $0.6 from re-running Gimli grids after a prompt change (process mistake: the step-1 grid was regenerated); about $1.0 from accuracy fixes (Paul Alexander shown moving, collapsed-nose-gear shots, Pisa tower breaking apart in a clip). **Spend freeze starts now (decision 0013).** |
| 2026-12-28 | Week of Dec 22–28: BRACH1, GYM1, JELLY1 made at $0 (Blender, narration on the existing ElevenLabs plan); vidIQ 10 credits from the free daily claim | **$0** (committed $0) |
