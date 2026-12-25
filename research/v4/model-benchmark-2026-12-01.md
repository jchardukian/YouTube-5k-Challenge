# Animation model benchmark: Kling vs Veo 3.1 vs Seedance 2.5, plus a stylised 3D test (2026-12-01)

Same story beats in every version: Percy works the radar, reaches into his pocket, finds the melted chocolate, reacts.
Every version uses the same assembly: ElevenLabs narration (Brian), the same SFX, music and captions
(`production/engine/bench_assemble.py`). The only thing that changes is the animation.

- **Model comparison (A, B, C):** same 2D keyframes (`production/pilots/H1-microwave/bench/kf/`) and the same shot instructions
  (`bench/shot-instructions.json`). Only the video model changes.
- **Art-direction comparison (A vs D):** same video model (Kling 2.5 Turbo Pro) and the same actions. The artwork changes, from
  2D hand-drawn to stylised 3D.

## Status
| Test | Model | Status | File |
|---|---|---|---|
| A, baseline | Kling 2.5 Turbo Pro | Done | `bench/out/A-kling25turbo.mp4` |
| B | Veo 3.1 (standard, not Fast) | Done | `bench/out/B-veo31.mp4` |
| C | Seedance 2.5 (standard) | **Skipped by owner decision, 2026-12-01: out of budget** (~$0.47/s). Jobs kept in `bench/seedance/jobs.json`; nothing spent | — |
| E | Stylised 3D + Kling 2.5 Turbo **Standard** ($0.042/s) | Done (added after owner review) | `bench/out/E-3d-kling25std.mp4` |
| F | Stylised 3D + Hailuo 02 Standard ($0.045/s) | Done (added after owner review) | `bench/out/F-3d-hailuo02.mp4` |
| Reframe | 16:9 Kling Standard clip auto-reframed to 9:16 | Done | `bench/out/reframe-demo-16x9-to-9x16.mp4` |
| D | Stylised 3D keyframes + Kling 2.5 Turbo Pro | Done | `bench/out/D-3d-kling25turbo.mp4` |
| Side by side | A, B, D, E, F in sequence, with labels (61 s) | Done | `bench/out/comparison-all.mp4` |

**Why Seedance is waiting.** On this network a direct call is cut at about 300 s, and a cut call may still be billed with no
video returned. You asked me not to risk that, and Seedance's generation time is unknown. The jobs are prepared with the same
keyframes and prompts, and `fal_gen.py` runs them through the queue as soon as `queue.fal.run` has its secret. Veo
(~50 s per clip) and Kling (130–200 s per clip) are measured to finish well inside the limit, so they ran directly.

> Follow-up (same day): E, F, the reframing test and the weekly production economics are in
> [`production-economics-2026-12-01.md`](production-economics-2026-12-01.md). The cheap Kling Standard tier on 3D art (E)
> measured **$0.075 per usable second**, the best value of any version.

## Is Zelva made with Seedance? Unverified
- **Creator's own statements (YouTube About page, read 2026-12-01):** "Filmmaker and animator by trade. Too scared of AI taking
  my job… so here we are, adapting." So the creator does use AI. No tool is named on the About page, the Community tab (empty)
  or the descriptions of five recent Shorts (Nov 21–28).
- **"Made entirely with Claude Code":** unsupported. Claude Code alone can't produce that animation; it would need a video model
  or a renderer.
- **"Made with Seedance 2.5":** plausible speculation. No first-party source was found. x.com, zelva.tv, Instagram and TikTok
  are blocked from here, so a statement there can't be ruled out.
- **Possible source of the claims:** posts promoting a free "claude-animated-shorts" skill (three.js and Remotion, no video model),
  and separate "Claude Code + Seedance" pipeline guides. None of them is about Zelva.
- **Conclusion:** treat Seedance as a strong candidate on its merits, not because Zelva uses it.

## Official specifications and prices
Read 2026-12-01 from fal's own model pages and API schemas (fal.ai/models/…, fal.ai/api/openapi), and from ByteDance Seed's
launch post. All four models are on our existing fal account: no new account or subscription is needed. fal lists every one
of them with `licenseType: commercial`.

| | Kling 2.5 Turbo Pro | Kling 3 Pro | Veo 3.1 | Veo 3.1 Fast | Seedance 2.5 | Seedance 2.5 Flash |
|---|---|---|---|---|---|---|
| fal endpoint | `fal-ai/kling-video/v2.5-turbo/pro/image-to-video` | `fal-ai/kling-video/v3/pro/image-to-video` | `fal-ai/veo3.1/image-to-video` | `fal-ai/veo3.1/fast/image-to-video` | `bytedance/seedance-2.5/image-to-video` | `bytedance/seedance-2.5/flash/image-to-video` |
| Official price (no audio) | $0.35 per 5 s, +$0.07/s | $0.112/s ($0.168 with audio) | $0.20/s at 720p/1080p ($0.40 with audio; 4K $0.40) | $0.10/s ($0.15 with audio) | Token-priced: about $0.22/s at 480p, **$0.47/s at 720p**, $1.16/s at 1080p (audio included at no extra cost) | About $0.13/s at 480p, **$0.30/s at 720p** |
| Clip lengths | 5 or 10 s | (not tested) | 4, 6 or 8 s | 4, 6 or 8 s | 4–30 s, any whole second | 4–30 s |
| Resolution used / max | 1080p | — | 720p used; 1080p and 4K available | 1080p | 720p planned; 1080p and 4K | 720p max |
| Image inputs | start frame | start frame | start frame; separate first+last-frame and reference endpoints | same | start and end frame; separate reference endpoint (fal: `bytedance/seedance-2.5/reference-to-video`) | same |
| Notable | cheap and consistent | newer Kling | best prompt adherence for physical action in our test | half price | Official: up to 30 s in one pass, multi-shot "one take", up to 30 image / 10 video / 10 audio references (ByteDance launch post, 2026-07-31) | Released on fal 2026-11-15 |
| Measured generation time | 130–200 s per 5 s clip | — | 47–52 s per 4 s clip | — | not run yet | — |

**Geography:** fal served all calls from here (US). ByteDance's own channels (Jimeng, Doubao, BytePlus) were not needed. No
regional block was hit through fal.

## Measured results (actual spend from the ledger, `bench/*/ledger.jsonl`)
| | A: Kling 2D (baseline) | B: Veo 3.1 2D | D: Stylised 3D + Kling |
|---|---|---|---|
| Model and version | Kling 2.5 Turbo Pro | Veo 3.1 (standard), 720p, no audio | nano-banana-2 edit (3D keyframes) + Kling 2.5 Turbo Pro |
| Clips generated / attempts | 3 / 3 | 3 / 3 | 4 / 4 (one retake) |
| Rejected | 0 clips; tails trimmed (face simplifies on a head turn) | 0 whole clips, but half of clip 3 unusable: the melted bar morphs and his face changes into a different man after 1.3–2.2 s | 1 clip: chocolate appeared on his hand *before* he reached into the pocket |
| Generated / usable seconds | 15 s / 12.6 s | 12 s / 10.0 s (plus a 1.4 s still hold so the last line finishes) | 20 s / 11.6 s |
| **Generation cost** | $1.05 (+$0.08 keyframe made earlier) | **$2.40** | **$1.64** ($0.24 keyframes + $1.40 clips) |
| **Cost per usable second** | **$0.08** | **$0.24** | **$0.14** |
| Wall-clock generation | 7.6 min sequential | 2.5 min sequential | 3 keyframes in 40 s, then about 11 min of clips |
| Character consistency | Strong | Strong for 2 clips; failed in the second half of clip 3 | Strong across all shots; the 3D look holds in motion |
| Physical interaction | Good: dials, pocket, melt and drips | Best on clip 1 (tubes flare as he presses the controls) and clip 2 (pull-out, big wide-eyed reaction), but object continuity broke: the wrapper stays in the pocket while he holds the bar | Good: dials, a clean pull-out on the retake; the melt itself is subtler |
| Visual storytelling, sound off | Readable | Most expressive acting, undermined by the continuity errors | Readable, and the most "premium" looking |
| Manual intervention | Choosing trims | Choosing trims; would need a retake of clip 3 in production | One retake decision; choosing trims |

Assembly for each version (narration placement, SFX, captions, mix and render) is automated and takes about 4–5 minutes of
CPU here. ElevenLabs narration cost 272 characters on the owner's existing subscription for two voices × three lines.

### My honest read (from frame-by-frame inspection; the owner should judge the playable files)
1. **Model (A vs B, same art).** Veo 3.1 acts better: bigger, clearer actions and reactions. But it made two continuity errors in
   three clips, and at $0.20/s it costs 3× Kling per usable second. Kling 2.5 Turbo is calmer, more consistent and much cheaper.
   **Neither is a clear winner on a 3-clip sample.** Veo's strength is the "hero" physical moments. Kling is good enough for
   connective shots.
2. **Art direction (A vs D, same model).** The stylised 3D direction is the bigger visible jump in quality. It reads as
   higher-budget animation, closer to the production feel of Zack D. Films' renders while staying our own design (our character,
   our palette, warm practical lighting). It costs about $0.10 more per shot, for the restyled keyframe.
3. **Not yet known:** whether Seedance 2.5 beats both on expressive movement and continuity. Its official 30 s single-pass,
   multi-shot generation could also replace several cuts with one clip. At 720p it costs 2.4× Veo per second, so it needs to be
   clearly better to justify that.

## Expected cost per finished 45–60 s Short (projection from measured cost per usable second)
Assumes 11–13 shots, 45 s of usable animation, about 1.5 keyframe attempts per shot, and the measured reject rates.
| Method | Animation | Keyframes | Narration, music, SFX, render, storage | **Per Short** |
|---|---|---|---|---|
| A. 2D + Kling 2.5 Turbo | ~$3.75 | ~$1.30 | ~$0 (ElevenLabs subscription; local render) | **~$5** |
| D. 3D + Kling 2.5 Turbo | ~$6.40 | ~$2.60 | ~$0 | **~$9** |
| D + Veo 3.1 for the 3–4 hardest shots (hybrid) | ~$9–10 | ~$2.60 | ~$0 | **~$12–13** |
| B. Veo 3.1 throughout | ~$10.80 | ~$1.30 | ~$0 | **~$12** |
| C. Seedance 2.5 720p throughout (if its reject rate matches Veo's) | ~$25 | ~$1.30 | ~$0 | **~$26 (unmeasured)** |
| Seedance 2.5 Flash 720p | ~$16 | ~$1.30 | ~$0 | **~$17 (unmeasured)** |

**Not in the API bill but real:**
- Claude's direction and QA time: about 1–2 hours per Short at this stage.
- Your review time.
- The ElevenLabs subscription, already paid.
- Occasional pipeline maintenance as models and endpoints change.

## Asynchronous generation (implemented: `production/engine/fal_gen.py`)
- Every call is written to a ledger (`ledger.jsonl`) with the model, a hash of the payload, the estimated cost, the timing and the
  outcome.
- **Queue mode:** submit, record the request ID, and poll. `resume` picks up unfinished requests by ID after a crash or restart.
- **Duplicate guard:** a job already submitted is polled, never resubmitted. A completed job is reused.
- **Timeout guard:** a direct call that times out is logged as "may be billed" and is **not** resubmitted without an explicit
  `--force` (after checking the fal dashboard).
- Queue mode is written but **untested**, because `queue.fal.run` is still blocked. Its first real use will be the Seedance test.

## Spend for this benchmark
| Item | Cost |
|---|---|
| Veo 3.1: 3 × 4 s at $0.20/s | $2.40 |
| 3D keyframes: 3 × nano-banana-2 edit | ~$0.24 |
| Kling 2.5 Turbo: 4 × 5 s (incl. 1 retake) | $1.40 |
| **Spent today, against the $10 approval** | **~$4.04** |
| Reserved for Seedance 2.5: 3 × 4 s at 720p (~$1.85 each) | ~$5.55 |
| **Total if Seedance runs** | **~$9.59 of $10** |

Evaluation total, counting everything ever spent on fal (Big Willy work included) plus the possibly billed timeouts: about
$7.9 confirmed + up to $2.9 uncertain = **up to ~$10.8 of the $25 cap**. With Seedance it would be up to ~$16.4.
