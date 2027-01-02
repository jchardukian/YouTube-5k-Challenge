# Episode 1 cost plan (stills and image-to-video)

Written 2026-11-29 by Claude. **Nothing has been bought, signed up for or generated, and no budget has been allocated.** Unit prices come only from [../costs.md](../costs.md) (observed 2026-11-29 from web-search snippets). Its labels are kept here: `[S-official]` = a vendor-page snippet, `[S-3p]` = a third-party page, `[UNVERIFIED]` = not checked this session. The owner must re-check every price and licence before paying. Spending also needs a documented strategy and an allocation line in [BUDGET.md](../../../../BUDGET.md) (CLAUDE.md). Unlocked budget: **$100**.

## 1. What the episode needs (counted from [shotlist.csv](shotlist.csv))
- **40 shots, 265 s (4:25).** 7 hero shots get image-to-video (i2v). 33 are stills with a camera move, dissolve or lettering added in the edit (ffmpeg or Pillow, $0).
- **Hero shots:** 01 hook, 07 breakfast, 16 caught, 27 low-point wide, 31 Otto through the door, 37 payoff "look at me" (10 s, so **2 chained 5 s clips**), 38 "kept going".
- **Extra stills beyond the shots:** 3 character sheets (Theo, Mara, Otto), 1 cast line-up for a scale check, and 2 thumbnails (A and B from [../concept/story.md](../concept/story.md)).

| | Minimum viable (MVP) | Target |
|---|---|---|
| Cut | 38 shots, about 4:12 (drop optional shots 23–24) | 40 shots, 4:25 |
| Unique stills | 38 + 3 + 1 + 2 = **44** | 40 + 3 + 1 + 2 = **46** |
| Attempts per still (EST) | 2 | 4 (more consistency rerolls) |
| **Still generations** | **88** | **184** |
| Hero clips | 5 × 5 s (01, 16, 27, 31, 37 as one clip). 07 and 38 become stills with a push-in. | 8 × 5 s (7 shots; 37 takes 2 clips) |
| i2v seconds used in the cut | 25 s | 40 s |
| Attempts per clip (EST) | 3 (drift rejects; see [../concept/shot-briefs.md](../concept/shot-briefs.md)) | 3 |
| **i2v seconds generated** | **75 s** | **120 s** |
| Voice | 566 words, about 2,950 characters × 2 takes, so **about 6,000 TTS credits** [UNVERIFIED: about 1 credit per character] | same |

Attempts per still and per clip are estimates (EST) and the main source of uncertainty. Measure them on the first test and update this table.

## 2. Cost at the prices in costs.md
| Line | Unit price (label) | MVP | Target |
|---|---|---|---|
| Stills: FLUX.1 schnell via fal | $0.009 per 1080p frame (billed as 3 MP) `[S-official]` | 88 × = **$0.79** | 184 × = **$1.66** |
| Stills: FLUX.1 dev via fal | $0.075 per 1080p frame `[S-official]`; commercial use of dev outputs via fal `[UNVERIFIED]` | **$6.60** | **$13.80** |
| Stills: Midjourney Basic | $10/month `[S-official]`; monthly image allowance **not recorded** `[UNVERIFIED]` whether 184 fit | $10 | $10 (possibly Standard, $30) |
| Stills: ChatGPT image generation (the route that made the concept still) | Not in costs.md. $0 marginal *if* the owner's existing plan covers it `[UNVERIFIED: limits, commercial terms]` | $0 | $0 |
| i2v: Kling 2.5 Turbo Pro via fal | $0.07/s `[S-3p]` | 75 s = **$5.25** | 120 s = **$8.40** |
| i2v: Hailuo 2.3 Fast (MiniMax API) | $0.0317/s at 720p `[S-3p]`; output licence `[UNVERIFIED]` | **$2.38** | **$3.80** (720p, would need upscaling) |
| i2v: Kling app Standard | $8.80/month for 660 credits, 8 credits/s at 1080p ($6.99 first month) `[S-3p]`; commercial use `[UNVERIFIED]` | 600 credits fit: **$6.99–$8.80** | 960 credits **do not fit** in one month |
| i2v: Runway Standard | about $15, about 52 s/month `[S-3p]` | 75 s does not fit | does not fit |
| Voice: ElevenLabs Starter | $6/month, 30,000 credits, commercial licence `[S-official]` | $6 (or Kokoro at $0 `[UNVERIFIED licence]`) | $6 |
| Music | YouTube Audio Library $0 `[UNVERIFIED]` | $0 | $0 |

### Totals (marginal, per episode 1)
| Version | Cheapest compliant stack | Cost | Recommended stack | Cost |
|---|---|---|---|---|
| **MVP** | ChatGPT stills ($0, if covered) + Hailuo ($2.38) + Kokoro ($0) | **about $2.38** | FLUX schnell ($0.79) + Kling via fal ($5.25) + ElevenLabs Starter ($6) | **about $12.04** (cash committed: one $10 fal top-up `[EST, per ../keyframe-route.md]` + $6) |
| **Target** | ChatGPT stills ($0) + Kling via fal ($8.40) + ElevenLabs Starter ($6) | **about $14.40** | FLUX dev ($13.80) + Kling via fal ($8.40) + ElevenLabs Starter ($6) | **about $28.20** |

Both versions fit inside the $100 unlocked budget. The real constraint is consistency, not money: these figures assume the 2–4 still attempts and 3 clip attempts are enough.

## 3. Caveats and challenges
- **FLUX schnell has no character-reference input as recorded in costs.md** `[UNVERIFIED]`. Text tokens alone may not hold Theo's and Mara's faces across 40 shots. A reference-capable model (an edit or reference endpoint, Midjourney's character reference, or ChatGPT with the approved sheet attached) may be needed. Its price is **not recorded** in costs.md, so it must be checked before allocation.
- **FLUX.1 dev weights carry a non-commercial licence** ([../keyframe-route.md](../keyframe-route.md) §3). Use dev only if fal's terms clearly cover commercial use of API outputs. Otherwise use schnell, pro or another licensed route.
- **The fal and MiniMax hosts are not reachable from this environment**, and no keys exist. Any paid route needs the owner to sign up, top up and add a network secret ([../keyframe-route.md](../keyframe-route.md) §4).
- **Free tiers are not usable for the published film.** Kling free is watermarked and the ElevenLabs free plan has no commercial rights ([../costs.md](../costs.md)).
- **Synthetic-content disclosure:** check YouTube's altered or synthetic content setting before upload `[UNVERIFIED: current policy]`.

## 4. Proposed cheapest first test (before any allocation for the full episode)
1. **$0:** in ChatGPT, generate the Theo and Mara sheets plus the stills for hero shots 01, 16, 27 and 37 from shotlist.csv, pasted verbatim. Judge them against the visual gate in [../concept/README.md](../concept/README.md), especially criterion 3 (consistency across the shots).
2. **Only if step 1 passes and ChatGPT and the owner allocate it in BUDGET.md:** run i2v on those 4 stills × 2 attempts = 40 s. That is about **$2.80** on Kling via fal or **$1.27** on Hailuo (prices as above). The motion test is the real validation the concept still is not.
3. Then fill in the measured attempts per still and per clip in §1 and recompute.
