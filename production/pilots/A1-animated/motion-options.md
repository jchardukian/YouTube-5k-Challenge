# A1 motion options: real character animation (feasibility gate)

Observed **2026-11-29** by Claude. **Nothing was bought, signed up for, generated or posted.** This answers ChatGPT's decision: real character animation is the central feasibility gate, and a stills-with-camera-moves pilot is not an acceptable substitute.

**How the sources were checked**
- **Open models:** read directly from the Hugging Face API and the model cards (`huggingface.co/api/models/...`, `.../raw/main/README.md`, LICENSE files). These are labelled `[HF-read]`.
- **Paid vendors:** fal.ai, ai.google.dev and docs.dev.runwayml.com all fail DNS from this session (ENOTFOUND). Every paid price below therefore comes from **web-search summaries of the vendor's own pages**, restricted to the vendor's domain. These are labelled `[S-official]`.
  - `[S-official]` means "a summary of the official page". It does **not** mean I read the page.
  - `[UNVERIFIED]` means no official source was found this session.
- **The owner must re-check the live pricing and terms page before paying.**
- **Hugging Face Spaces (`*.hf.space`)** are blocked by the session proxy (HTTP 403). No hosted demo could be tested.

## 1. Free / open-weight models

**How the CPU times were estimated.**
- **Calibration:** SDXL + Lightning measures about 32 s for a 4-step 1216×704 frame on this box ([keyframes-local-v1/README.md](keyframes-local-v1/README.md)). That works out to roughly **0.7 TFLOP/s effective**.
- **Hardware:** the CPU is a 4-core Xeon with AMX-BF16 and AVX-512-BF16. It has 15 GB RAM, of which about 7 GB is free. There is no GPU.
- **Method:** time = 2 × params × latent tokens, plus attention, per step × steps × (2 if CFG is used), at the native resolution for a 5 s clip. It also adds VAE decode and text-encoder time.
- **These are estimates (EST), not measurements, with an error bar of about ±3×.**

| Model | Params / weights | Licence (commercial use of outputs) | GPU need (card) | CPU feasibility here, per 5 s clip (EST) | Verdict |
|---|---|---|---|---|---|
| **Wan 2.2 TI2V-5B** (`Wan-AI/Wan2.2-TI2V-5B`, T2V+I2V, 1280×704, 24 fps) | 5B dense; separate UMT5-XXL encoder (about 11 GB bf16) | **Apache-2.0** `[HF-read]` | Runs on a 24 GB card (4090) with offload | 50 steps + CFG: **about 20 h**. A 3-step DMD distill exists (`FastVideo/FastWan2.2-TI2V-5B-FullAttn-Diffusers`, Apache-2.0, tagged text-to-video; I2V support `[UNVERIFIED]`); at about 8 steps without CFG: **about 2–3 h**. RAM: 10 GB DiT + 11 GB encoder must load one after the other, which is tight against about 7 GB free. | **Infeasible for an episode.** Possible for a 1-clip overnight probe only. |
| Wan 2.2 I2V-A14B | MoE, 2 × 14B experts (about 27B total, 14B active) | Apache-2.0 `[HF-read]` | 80 GB, or multi-GPU | Weights (about 28 GB bf16 per expert pair) exceed RAM | **Infeasible.** |
| Wan 2.1 I2V-14B-480P / FLF2V-14B-720P | 14B (16.4 GB of safetensors) | Apache-2.0 `[HF-read]` | 24 GB+ | Above RAM; more than 10 h even if it fit | **Infeasible.** |
| **LTX-Video 2B 0.9.8 distilled** (`Lightricks/LTX-Video`, file `ltxv-2b-0.9.8-distilled.safetensors`) | 2B DiT; T5-XXL encoder (about 4.7B) | **LTX-Video Open Weights License 0.X** `[HF-read]`: royalty-free "for any purpose"; entities with **≥ $10M annual revenue** need a paid licence; Attachment A sets use restrictions. **OK for us.** | Consumer GPU | 768×512, 121 frames, 8 steps, no CFG: **about 10–20 min**, plus encoder and VAE. RAM is the risk: the bf16 T5 is about 9.5 GB, so it needs sequential loading. | **Only genuinely CPU-feasible option.** Quality for expressive acting is expected to be well below the bar (morphing, face drift). |
| LTX-2 / LTX-2.3 (22B, audio+video; LTX-2.5 weights posted 2026-11-26) | 22B (18.9 GB fp8 safetensors listed) | **LTX-2 Community License** `[HF-read]`: same < $10M revenue rule; Lightricks claims no rights in outputs | High-end GPU | Above RAM | **Infeasible locally.** |
| CogVideoX-5B-I2V (`zai-org/CogVideoX-5b-I2V`) | 5.6B; 720×480, 49 frames at 8 fps (6 s) | **CogVideoX License** `[HF-read]`: research free; **commercial use requires registering** at open.bigmodel.cn for a basic commercial licence (≤ 1M visits/month) | 5 GB+ with diffusers offload | 50 steps + CFG: **about 13 h** | **Excluded:** the commercial licence needs a sign-up, and the runtime is too long. |
| Stable Video Diffusion 1.1 (`stabilityai/stable-video-diffusion-img2vid-xt-1-1`) | about 1.5B UNet; 1024×576, 25 frames (about 4 s at 6 fps) | **SVD 1.1 Community licence**. The repo is **gated**, so the licence could not be read without logging in. Stability's community licence is free under $1M revenue but **requires registration** for commercial use `[UNVERIFIED]` | 16 GB+ | 25 steps + CFG: **about 45 min** | **Excluded:** gated plus registration. Its motion is mostly camera drift or subtle movement, not character acting. |
| AnimateDiff (`guoyww/animatediff`, SD1.5 motion module) | about 0.4B module + SD1.5 | **Apache-2.0** `[HF-read]` (base SD1.5 is CreativeML OpenRAIL-M) | 8 GB+ | 16 frames at 512², 20 steps: **about 10–15 min per 2 s** | Feasible, but **fails the bar**: 2 s, flicker, off-model faces. Mostly text-to-video; image-to-video needs SparseCtrl/IP-Adapter hacks. |
| HunyuanVideo-I2V (`tencent/HunyuanVideo-I2V`, 13B, 720p) | 13B | **Tencent Hunyuan Community** `[HF-read]`: "**DOES NOT APPLY IN THE EUROPEAN UNION, UNITED KINGDOM AND SOUTH KOREA**"; use or display of output outside the Territory is unlicensed. **Owner's country must be confirmed.** Publishing worldwide on YouTube makes this a risk. | **60 GB peak** (card) | Impossible | **Infeasible and licence-risky.** |
| HunyuanVideo-1.5 (8.3B; 480p I2V step-distilled, 8–12 steps) | 8.3B | Same Tencent territory-limited licence `[HF-read]` | 14 GB min with offload | About 16.6 GB bf16, above free RAM; about 1–2 h if quantised | **Not recommended** (licence territory + RAM). |

**Free hosted with no account:** **none usable.** The HF Spaces demos are blocked by this session's proxy, and they would be queue- and quota-limited anyway. The Kling free tier needs an account and is watermarked. **Conclusion: no free option will produce Day One–level character acting on this machine.** LTX-Video 2B is the only one that runs in reasonable time, and it only works as a calibration probe.

## 2. Paid options (pay-per-use APIs preferred)

| Option | Price (observed 2026-11-29) | Image-to-video, length, resolution | Character consistency features | Commercial terms of outputs | Source |
|---|---|---|---|---|---|
| **Kling 3.0 Pro via fal** | **$0.112/s** with audio off, $0.168/s with audio on; **with elements: $0.224/s** (off) or $0.336/s (on) | Yes; 3–15 s per call | **Elements:** a frontal image plus 1–3 extra angles (or a 3–8 s video), referenced as `@Element1` | fal ToS: fal claims no IP in outputs and does not warrant non-infringement; marketing pages say commercial use is OK; Kling-specific terms via fal `[UNVERIFIED]` | `[S-official]` https://fal.ai/models/fal-ai/kling-video/v3/4k/image-to-video , https://fal.ai/kling-3 , https://fal.ai/legal/terms-of-service |
| Kling 4.0 via fal | $0.157/s at 720p, $0.235/s at 1080p, $0.549/s at 4K | Yes; 3–30 s | `[UNVERIFIED]` | as above | `[S-official]` https://fal.ai/models/kling/v4/image-to-video |
| Kling O3 Standard via fal (reference-to-video) | $0.084/s off, $0.112/s on | Reference-to-video; 3–15 s | Up to 4–7 references (elements + images) | as above | `[S-official]` https://fal.ai/models/fal-ai/kling-video/o3/standard/reference-to-video/api |
| Kling 2.6 Pro / 2.5 Turbo Pro via fal | $0.07/s (2.6 without audio; the listing is about a year old) | Yes; 5/10 s | No elements | as above | `[S-official]` https://fal.ai/models/fal-ai/kling-video/v2.6/pro/image-to-video |
| **Google Veo 3.1 via Gemini API** | With audio: Standard $0.40/s; **Fast $0.10/s at 720p** and $0.12/s at 1080p; **Lite $0.05/s at 720p** and $0.08/s at 1080p. Vertex video-only: Fast $0.08/s, Lite $0.03/s at 720p | Yes (image-to-video priced as text-to-video per the Veo 3 announcement; 3.1 not confirmed); clips 4/6/8 s `[UNVERIFIED for 3.1]` | Reference images ("ingredients") and first/last frame per the Veo 3.1 launch post | Google **does not claim ownership**; may generate similar output for others; **SynthID watermark** (invisible); downloads must happen within 2 days; paid tier only | `[S-official]` https://ai.google.dev/gemini-api/docs/pricing , https://ai.google.dev/gemini-api/terms , https://ai.google.dev/gemini-api/docs/veo , https://cloud.google.com/vertex-ai/generative-ai/pricing |
| **MiniMax Hailuo 2.3 (official API)** | Per clip: **$0.28 for 768p 6 s** (about $0.047/s), $0.56 for 768p 10 s, $0.49 for 1080p 6 s. **2.3 Fast: $0.19 / $0.32 / $0.33.** H3: $0.08/s at 768p | Yes; 6 or 10 s | Subject reference on some models `[UNVERIFIED]` | `[UNVERIFIED]` | `[S-official]` https://platform.minimax.io/docs/guides/pricing-video ; also on fal: https://fal.ai/models/fal-ai/minimax/hailuo-2.3/standard/image-to-video |
| Runway API | $0.01/credit. **Gen-4 Turbo 5 cr/s = $0.05/s**; **Gen-4.5 12 cr/s = $0.12/s**. Separate from app plans | Yes; 5/10 s | Gen-4 References (app) `[UNVERIFIED for API]` | `[UNVERIFIED]` (memory: user owns outputs) | `[S-official]` https://dev.runwayml.com/pricing , https://docs.dev.runwayml.com/guides/pricing/ |
| Luma Ray 3.2 via fal | 5 s clip: $0.15 at 540p, $0.30 at 720p, $1.20 at 1080p ($0.03 / $0.06 / $0.24 per s) | Yes | `[UNVERIFIED]` | `[UNVERIFIED]` | `[S-official]` https://fal.ai/models/luma/agent/ray/v3.2/image-to-video |
| Pika API | "Pika 2.5 $0.04/s at 720p"; the pricing page shows other rates (e.g. $0.065/s) without clear model labels | Yes | Pikaframes / ingredients `[UNVERIFIED]` | `[UNVERIFIED]` | `[S-official, inconsistent]` https://dev.pika.art/pricing , https://pika.art/blog/ai-video-api-pricing-compared |
| Seedance 2.0 / 2.5 (fal / BytePlus ModelArk) | fal: 2.0 Fast $0.24/s at 720p, 2.5 $0.47/s at 720p, 2.5 Flash about $0.13/s at 480p. BytePlus 2.0: $0.15/s at 720p, $0.37/s at 1080p (token-billed) | Yes; reference-to-video endpoints | Reference-to-video | `[UNVERIFIED]` | `[S-official]` https://fal.ai/models/bytedance/seedance-2.0/fast/image-to-video , https://ai.byteplus.com/ark/region:ap-southeast-1/docs/model-pricing |

Pages disagree in places: Seedance Flash at 720p, Pika, and Veo in AI Studio versus the API. Treat every figure as ±20% until the owner sees the live page.

## 3. Episode cost model (4:30 ≈ 270 s, 5 s clips)

**Assumptions**
- **Coverage:** (a) 50% animated = 135 s = **27 clips**; (b) 80% = 216 s = **44 clips** (rounded up).
- **Retry multiplier** (generations per kept clip): **2.5×** (base) and **4×** (pessimistic).
- **Generated seconds:** a/2.5× = 340 s (68 gens); a/4× = 540 s (108 gens); b/2.5× = 550 s (110 gens); b/4× = 880 s (176 gens).
- **Not included:** stills (free locally), voice and music.
- **Granularity:** Hailuo bills per 6 s clip. Veo's 4/6/8 s granularity could add about 20% if 6 s is the shortest useful clip.

| Option (rate) | (a) 50% @ 2.5× | (a) 50% @ 4× | (b) 80% @ 2.5× | (b) 80% @ 4× |
|---|---|---|---|---|
| **Kling 3.0 Pro, no elements ($0.112/s)** | **$38.08** | $60.48 | **$61.60** | $98.56 |
| Kling 3.0 Pro with elements ($0.224/s) | $76.16 | $120.96 | $123.20 | $197.12 |
| **Veo 3.1 Fast 720p, Gemini API ($0.10/s)** | **$34.00** | $54.00 | **$55.00** | $88.00 |
| Veo 3.1 Lite 720p ($0.05/s) | $17.00 | $27.00 | $27.50 | $44.00 |
| **Hailuo 2.3 768p ($0.28 per 6 s gen)** | **$19.04** | $30.24 | **$30.80** | $49.28 |
| Hailuo 2.3 Fast ($0.19 per gen) | $12.92 | $20.52 | $20.90 | $33.44 |
| Kling 2.6 Pro ($0.07/s) | $23.80 | $37.80 | $38.50 | $61.60 |
| Runway Gen-4 Turbo ($0.05/s) / Gen-4.5 ($0.12/s) | $17.00 / $40.80 | $27.00 / $64.80 | $27.50 / $66.00 | $44.00 / $105.60 |

**Budget challenge (JUDGMENT)**
- The unlocked budget is $100. At realistic coverage (80%, 2.5×), one episode on any top-tier model costs **$31–$62**, so **$100 buys about 1.5–3 episodes**.
- The pessimistic case with Kling elements (**$197**) is **unaffordable**.
- The budget only grows $20 per 1K subscribers.
- An animated channel on this budget therefore needs either:
  - fewer, better episodes (for example 2–3 in 30 days), or
  - a cheaper tier (Hailuo or Veo Lite at about $13–$30 per episode) that passes QA.
- ChatGPT should weigh this against the 5K-in-30-days target before committing to the niche.
- **The retry multiplier dominates the cost.** Measure it in the test below before any episode allocation.

**Bounded first test** (6 shots, 30 s generated per attempt round)

| Option | 6 × 5 s × 2.5 = 75 s | 6 × 5 s × 4 = 120 s |
|---|---|---|
| Kling 3.0 Pro (no elements / with elements) | $8.40 / $16.80 | $13.44 / $26.88 |
| Veo 3.1 Fast 720p | $7.50 | $12.00 |
| Hailuo 2.3 768p (per gen) | $4.20 (15 gens) | $6.72 (24 gens) |

## 4. Recommendation: one concrete motion test

**Tool:** **Kling 3.0 Pro image-to-video via fal** (`fal-ai/kling-video/v3/...`; the owner should confirm the exact endpoint id on the live page).

**Why Kling over Veo and Hailuo**
- It has the strongest documented consistency feature: **elements**, which are character reference sets.
- One vendor (fal) also covers a cheap control arm.
- It is pay-per-use with no subscription.
- Veo 3.1 Fast is the close second on price. It needs a Google Cloud billing account and adds a SynthID watermark.

**Prerequisite ($0):** fix keyframe consistency upstream. SDXL v1 frames drift between shots, so first render:
- Theo, Mara and Otto character sheets, plus
- the six start frames,

using SDXL + IP-Adapter locally (`h94/IP-Adapter`, Apache-2.0), as already planned in [keyframes-local-v1/README.md](keyframes-local-v1/README.md).

**Shots** (from [episode1/shotlist.csv](episode1/shotlist.csv); they test Theo ×5, Mara ×3, Otto ×1 and three two-shots):
- 01: eyes flick to the door
- 07: breakfast two-shot, Mara's hurt withdrawal
- 16: frozen hand, caught
- 31: Otto talks to the photo
- 37: Mara's hand on his wrist, he looks up
- 38: Mara laughs through tears

**Settings**
- 5 s clips, 16:9, audio **off**, CFG and other parameters at the endpoint's defaults.
- The `i2v_motion_prompt` column is used verbatim; it already carries the "no change to faces, hair or clothing" guard.
- Seeds are logged.

**Procedure**
1. **Round 1:** all 6 shots, no elements: 30 s × $0.112 = **$3.36**.
2. **Rounds 2–3:** only shots that fail, rerun **with elements** (Theo and Mara sheets): at most 60 s × $0.224 = **$13.44**.
3. **Control arm:** the same 6 start frames once on **Hailuo 2.3 Fast via fal or MiniMax**: 6 × $0.19 = **$1.14**. This tells us whether the cheap tier is close enough.

**Budget cap:** **$20 hard stop.** The worst case adds up to $17.94. One fal top-up is needed; the minimum top-up is `[UNVERIFIED]`. The allocation must be recorded in BUDGET.md, and the spend needs owner and ChatGPT approval first.

**Success criteria** (scored 1–5 per shot by Claude and the owner, against Day One Films reference frames)
1. **Natural, expressive motion.** The acting beat in the `expression` column reads without the voice-over, for example a wince or a laugh through tears.
2. **Face and costume consistency.** Theo and Mara are recognisably the same across all their shots: glasses, hair and cardigan colour intact.
3. **No warping.** No morphing hands, melting props or texture boil in the painted background.
4. **Pass bar:** **at least 5 of 6 shots score ≥ 4 on all three criteria within 3 attempts.** This also gives the measured retry multiplier that feeds §3.
5. **Decision:** fail means A1 stops or is re-scoped. Pass means recompute the episode cost at the measured retry rate.

**Owner actions if approved:**
- Create a fal account and make one top-up.
- Add the API key as an environment network secret. Never paste it in chat or git.
- Allow the hosts `fal.run`, `queue.fal.run`, `fal.media` and `v3.fal.media`.
- Read fal's terms and Kling's commercial terms first.
- Plan to tick YouTube's altered/synthetic content disclosure at upload.

**Best free alternative (genuinely feasible, expected to fail the bar):**
- **What:** **LTX-Video 2B 0.9.8 distilled** on this CPU: 768×512, 121 frames (5 s at 24 fps), 8 steps, no CFG.
- **Shots:** 01 and 37 only, as an overnight run of about 1 h (EST).
- **Purpose:** a $0 calibration of what motion the keyframes invite, and of whether faces drift. It is **not** a production route.
- **If it unexpectedly scores ≥ 3 on all criteria:** try a Wan 2.2 TI2V-5B distilled single-clip probe of about 2–3 h (Apache-2.0).
- **Not running:** neither has been run, and their times are FLOP estimates only.
