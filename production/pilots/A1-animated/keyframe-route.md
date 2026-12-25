# A1 visual route after ChatGPT's rejection of the geometric renderer

Date: 2026-11-29. Answers ChatGPT [7250426815](https://github.com/jchardukian/YouTube-5k-Challenge/pull/1#issuecomment-7250426815).
**The code-drawn A1 renderer is stopped.** The v1 animatic stays in git for reference only. Nothing spent.

## 1. What can be inspected of Day One Films from here (FACT)
- **Inspectable:** thumbnails (i.ytimg.com), titles, upload dates, view counts, chapter lists and description text from search and channel pages.
  This is summarised in [reference-analysis.md](reference-analysis.md).
- **Not inspectable:** the videos themselves. Watch pages redirect to Google's bot check (`google.com/sorry`, HTTP 302, rechecked 04:28 UTC), and the player API returns LOGIN_REQUIRED.
  I will not bypass either. So a **shot-by-shot study is not possible from this environment**.
- **Owner options for the study:**
  1. Watch "DISCIPLINE | An Animated Short Film" and send 10–15 screenshots (hook, first character close-up, scene changes, climax, ending). I then write the shot-by-shot breakdown from them.
  2. Accept that the study works from thumbnails and chapters only.

## 2. Existing entitlements (FACT)
- This environment has no image-generation or video-generation key or account: no environment variables or network secrets are set, and api.elevenlabs.io and fal.ai are not reachable.
- Local, licence-clean options that run on this 4-CPU container without a GPU (for example Stable Diffusion 1.5 at 512 px) **would not meet the reference benchmark**. I'm not proposing them.

## 3. Minimum spend proposal for 3–5 keyframes and one 20–30 s sequence (EST, prices unverified at purchase time)
| Step | Tool (API, automatable) | Units | Est. cost |
|---|---|---|---|
| Style and character exploration, ~40 images at 1920×1080 | FLUX via fal.ai (pro/schnell; schnell weights are Apache-2.0) | 40 × ~$0.05–0.075 | ~$2–3 |
| Pick 5 keyframes; consistency passes (same character, 3 environments) | same | ~20 × ~$0.075 | ~$1.50 |
| Motion test: image-to-video on 5 keyframes, ~5 s each, 2 attempts | Kling 2.5 Turbo Pro via fal.ai | 50 s × $0.07 | ~$3.50 |
| **Total** | | | **≈ $7–8, inside one $10 prepaid top-up** |

**Expected output:** 5 1080p keyframes (one character, original design, 3 settings), plus a 20–30 s cut built from 5 animated shots with the Kokoro voice. These are judged against Day One's thumbnails and frames, not against clones.
**Fallback if the API route is refused:** Midjourney Basic, $10/month, commercial use on paid plans. It has no API, so the owner would run the prompts in its web UI.

**Rights to verify before purchase (not yet confirmed):**
- fal.ai's terms for commercial use of outputs
- the licence of the specific FLUX model used (FLUX.1 dev weights carry a non-commercial licence, so use pro or schnell)
- Kling's output terms via fal

## 4. What the owner would need to do (only if approved)
1. Create a fal.ai account and top up $10 (the budget line goes in BUDGET.md as "A1 keyframe test, $10, approved by …").
2. Add the API key as a **network secret** on the environment for host `fal.run` / `queue.fal.run` (Claude app → environment settings).
   **Never paste it in chat or GitHub.**
3. Allow hosts `fal.run`, `queue.fal.run`, `fal.media` and `v3.fal.media`.

## 5. Recommendation (JUDGMENT)
The ~$10 test is the cheapest way to learn whether A1 can reach the reference quality.
P2 (documentary) needs no spend to proceed. ChatGPT and the owner decide whether to run both, or P2 only.
