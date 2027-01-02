# Production tooling for photoreal talking-animal comedy Shorts: research notes

All checks were made on **2027-01-02 (UTC)** unless a note says otherwise. Evidence grades: **V** = verified from a primary source (model card, repo, licence file or a live vidIQ quote); **3P** = third-party blogs or aggregators only, which often disagree, so confirm at checkout; **U** = unverified or inferred.

The container blocked these hosts, so they could not be fetched directly: ai.google.dev, platform.minimax.io, kling.ai, modal.com, research.google.com (Colab FAQ), and every `*.hf.space` Space endpoint (HTTP 403 from the proxy). huggingface.co (the API and raw files) worked. **Consequence: this container cannot drive HF Spaces (ZeroGPU), the MiniMax API or Modal until someone allowlists those hosts.**

Container: 4 vCPU, 15 GB RAM, no GPU.

---

## 0. Bottom line

1. **No open model is documented to make a photoreal dog speak with lip-sync from audio.** Every audio-driven open lip-sync or avatar model is trained on humans and gated by a human-face detector: Wav2Lip, LatentSync, MuseTalk, SadTalker, Hallo, Wan2.2-S2V, HunyuanVideo-Avatar and Sonic. The two partial exceptions:
   - LivePortrait "Animals mode" supports cats and dogs. It is driven by a **human face video or a motion template, not audio**, and it needs X-Pose, whose UniKPT data is for non-commercial research.
   - Tencent Joi-C1-Avatar (released 2026-12-31) claims "stylized pets". It needs an RTX 4090 or better, its licence is MiniMax-H3-derived, and stylized pets are not photoreal dogs.
2. **Joint audio-and-video generators are the only route that matches the viral format**, where the animal's mouth moves while it speaks. Veo 3.1 (Lite, Fast or full), MiniMax H3, Kling 3/4.5, Seedance 2.x, Wan 2.5/2.6 ("HappyWan"), Muse Video 2 and Gemini Omni Flash all fit. So does **LTX-2/2.3/2.5**, the only one of these with open weights that can be used commercially. LTX's quality on animal dialogue is untested.
3. **The best $0 route is a manual one: Google Flow's free 50 credits a day buys about 5 Veo 3.1 Lite clips (8 s, 720p) a day, with native dialogue.** That is about 150 generations a month, or roughly 12–16 publishable Shorts at realistic retry rates. It needs a browser. It cannot be automated.
4. **The best $0 automated route is a hypothesis: LTX-2.3 distilled on Modal's free tier ($30/month of credits, 3P).** It is open weights, free for commercial use under $10M revenue, and does text/image/audio → audio+video. Animal-dialogue quality is unknown. Network access must be allowlisted, and a card may be required.
5. **The cheapest paid route, value for money: Google AI Pro ($19.99/month, 3P).** It gives 1,000 Flow credits a month plus the 50 free daily credits, about 250 Veo 3.1 Lite generations a month, or about 25 Shorts. That works out to **≈ $0.80 per Short**. It is manual.
6. **The cheapest paid automated route: Veo 3.1 Lite or MiniMax H3 per second through an API**, at about **$3.50–6 per Short** (3 clips × 8 s, 3 generations per keeper).

---

## 1. Free and open models

| Model | Animals? (evidence) | Driven by | Licence (commercial?) | Min hardware | CPU? | Free hosted? |
|---|---|---|---|---|---|---|
| **Wan2.2-S2V-14B** (Aug 2025) | **No evidence.** The paper says training data is "human speech and singing" plus film/TV characters. A third-party explainer says it does not work for animals (wan27.org). U for dogs. | Image + audio | Apache-2.0 (V) | 14B; ~24 GB+ with offload; practical on 80 GB | No | HF Space `Wan-AI/Wan2.2-S2V` is on **cpu-basic** (effectively dead, V); fal/Replicate are paid |
| **Wan2.2 T2V/I2V-A14B, TI2V-5B** | General video, no audio, so a mouth can be animated but there is no speech | Text/image | Apache-2.0 (V) | 5B runs on a 24 GB 4090 (card) | No, minutes per frame | — |
| **Wan2.2-Animate(-2)-14B** (Aug 2026) | Moves a character to match a performer video; built for human→humanoid, so a quadruped dog is poor (U) | Performer video | licence tag not shown (U) | 14B | No | — |
| **Wan 2.5 / 2.6** | Native audio/dialogue | — | **Not open.** The HF Wan-AI org shows nothing newer than 2.2 (V). API only ("HappyWan" on vidIQ) | — | — | — |
| **LTX-2 / 2.3 / 2.5** (Lightricks) | Joint audio+video, with T2AV, I2AV and **audio-to-video** modes (V, model card). **No published animal-dialogue tests** (U). A Magic Hour "talking dog" template runs on LTX-2.5 (3P). | Text, image, audio | LTX-2 Community License: **free commercial use if annual revenue < $10M**; non-compete clause; not OSI (V/3P). LTX-2.5-Diffusers repo is gated. | 22B; FP8/quantized variants exist; realistically a 24–80 GB GPU | No | HF Spaces `Lightricks/LTX-2-3` and `alexnasa/ltx-2-TURBO` are RUNNING on ZeroGPU (V) but **blocked from this container**; ZeroGPU quota is tiny (below) |
| **HunyuanVideo-Avatar** | "photorealistic, cartoon, 3D-rendered, and **anthropomorphic** characters" (V, HF card); animals not mentioned | Image + audio | Tencent Hunyuan community licence; **excludes EU, UK and South Korea** (3P for Avatar, V for base) | Large; has a "very low VRAM" FP8+offload mode | No | fal (paid) |
| **MiniMax H3 open weights** (Aug 2026) | Full audio+video model, the same one vidIQ sells | Text/image/video/audio | Community licence; **Excluded Territories: EU, UK, South Korea AND USA** (V, LICENSE). Its preprocessor "H3-Context-IR" is hosted, not open. | 33B DiT + Qwen3-VL-32B encoder; example uses 4 GPUs (V) | No | — |
| **Joi-C1-Avatar Turbo** (tencent, 2026-12-31) | Claims "photorealistic portraits, 3D/anime avatars, and **stylized pets**" (V, card). Real-time, portrait + speech. | Image + audio | MiniMax-H3-community derived, so the **same territory exclusions** apply (U) | RTX 4090 24 GB / RTX 50 ≥16 GB | No | — |
| **LivePortrait** | **Yes: humans, cats and dogs** (V, readme 2025-06-01). Animals model updated 2025-01-01. | **A human face video or a .pkl motion template. Not audio.** To make a dog "talk" you film a person mouthing the line, then add voice separately. | Code MIT (V). Animals mode needs **X-Pose, whose UniKPT dataset is "only for non-commercial research"** (V). Human mode uses InsightFace (non-commercial models). | ~15 ms/frame on a 4090 (V, speed.md) | Human mode could run on CPU (slow, U). **Animals mode needs a CUDA-only op** (MultiScaleDeformableAttention) and is "ONLY tested on Linux/Windows with NVIDIA GPU" (V) | Official Space **PAUSED** (V) |
| **Wav2Lip / LatentSync 1.6 / MuseTalk / SadTalker / Hallo2 / Sonic** | **No.** All use human face detectors or landmarks (S3FD, InsightFace, face parsing) and human datasets (HDTF, VoxCeleb). A D-ID user reported that animal faces are not detected. | Video/image + audio | Wav2Lip: non-commercial; LatentSync: OpenRAIL++; MuseTalk, SadTalker, Hallo2: MIT (V, HF tags); Sonic: no tag (U) | 8–24 GB | Wav2Lip and SadTalker crawl on CPU, but only on humans | LatentSync Space on ZeroGPU (blocked here) |
| **FLUX** | Image generation (first frames, character sheets) | Text | **FLUX.1-schnell and FLUX.2-klein-4B: Apache-2.0**. FLUX.1-dev, **Kontext-dev** and FLUX.2-dev: **non-commercial** licence (V) | 12 GB+; klein-4B smaller | schnell/klein on CPU: minutes per image (U) | — |
| **SDXL** | Image | Text | OpenRAIL++ (commercial OK) (V) | 8 GB | ~minutes per image on 4 vCPU (U) | — |
| **Kokoro-82M TTS** | Voices (not needed; ElevenLabs is already paid for) | Text | Apache-2.0 (V) | CPU fine | **Yes, faster than real time** | — |
| **ComfyUI** | Orchestrator only | — | GPL-3.0 | Needs a GPU for any of the above | — | — |

### Free compute, honestly

- **HF ZeroGPU** (3P, quoting the HF docs table): 2 minutes a day anonymous, **5 minutes a day on a free account**, 40 minutes on PRO ($9/month). PRO overage is $1 per 10 minutes. A forum thread reports an additional ~3 runs/day cap for free accounts. A single LTX-2.3 or Wan 14B clip can use 1–3 minutes of quota, so a free account gets **about 1–3 clips a day at best**. HF terms also discourage programmatic hammering. `*.hf.space` is blocked from this container.
- **Kaggle:** ~30 GPU hours a week on T4/P100 (16 GB), 9–12 hour sessions (3P). 16 GB is too small for 22B/14B video models without heavy quantization and offload, which makes them slow. Notebooks are interactive. Scheduling them from outside is against the spirit of the free tier (U; the ToS was not fetched).
- **Colab free:** unpredictable T4 availability. The FAQ lists disallowed uses; it could not be fetched, but from memory it bans remote desktop/SSH and certain deepfake uses (U). Not a sustainable headless backend.
- **Modal Starter:** **$30/month of free credits** (3P, June 2026; an older source says $5 without a card and $30 with one). H100 is ~$3.95/hour (3P). An LTX-2.3 distilled (8-step) clip probably takes ~0.5–2 GPU-minutes plus cold-start weight loading, so **$30 could cover ~100–300 clips a month** (U, an estimate; measure it). **This is the only plausible $0 fully automated route.** modal.com is blocked from this container.
- **Replicate:** free-trial claims conflict ($500 is claimed by an affiliate site; another says none) (3P/U). Treat it as pay-as-you-go.
- **fal.ai:** $0 balance. Pay-as-you-go only.

### The four "free" axes, separated

| | Free weights | Free inference | Free commercial use | Free hosting | Realistic sustainable cost |
|---|---|---|---|---|---|
| LTX-2.x | ✅ | Only via Modal credits or ZeroGPU crumbs | ✅ under $10M revenue | ❌ need a GPU | $0 on Modal's $30 credit if it holds; otherwise ~$0.05–0.15 per clip of GPU time (U) |
| Wan2.2 | ✅ | same | ✅ Apache | ❌ | similar. **No native audio except S2V, which is for humans** |
| LivePortrait animals | ✅ | ❌ (needs CUDA) | ⚠️ X-Pose non-commercial | ❌ | also needs a human performer for every line |
| MiniMax H3 / Joi | ✅ | ❌ | ❌ in US/EU/UK/KR | ❌ | n/a |
| Google Flow free | n/a | ✅ 50 credits/day | ToS not verified (U) | n/a | $0 plus ~20–30 minutes of clicking a day |

---

## 2. Paid tools and prices

Assumption for every figure below: **3 generations per usable 8 s clip**. Talking animals fail in specific ways: wrong speaker's mouth moving, a human voice with no mouth motion, melted paws, gibberish lines. Expect 2–4 generations per keeper. One Short is 3 clips × 8 s.

### 2a. Live vidIQ quotes (quoteOnly, 9:16, the same talking-golden-retriever prompt; V, 2027-01-02)

| Model | Length / resolution | Credits |
|---|---|---|
| MiniMax H3 with `spokenLine` (forced to 768p) | 8 s | **48** |
| MiniMax H3 480p draft (no spokenLine; dialogue from the prompt) | 8 s | 24 (model list) |
| Veo 3.1 Lite | 8 s, 720p | **64** |
| Muse Video 2 | 8 s, 720p | **104** |
| HappyWan (Wan 2.5/2.6 class) | 8 s, 720p | **112** |
| Kling 4.5 Preview | 8 s, 480p | **88** |
| Kling 4.5 Preview | 10 s, 1080p | **400** |

Model-list prices for 8 s at default settings: Gemini Omni Flash 136, Veo 3.1 Fast 136, Seedance 2 Fast 200, Seedance 2 240, Seedance 2.6 320, Veo 3.1 528, FLUX 3.1 Video 112 (no audio).

- **Credit value** (3P, vidIQ plans page): Boost is $19/month for 2,000 credits (≈ $0.0095 per credit). Max is $49/month for 6,000 credits (≈ $0.0082 per credit). Free is 150 per month.
- **Cost per 8 s generation on vidIQ Boost:** H3 768p ≈ $0.46; Veo 3.1 Lite ≈ $0.61; Kling 4.5 480p ≈ $0.84.
- **Account status:** the connected account is on the Free plan: 0 renewable credits (150 renew on 2027-01-06) plus 55 add-on credits at the start of this check. **It was down to 15 credits during the session**, because of 5-credit research calls made at 20:10–20:11 UTC in the same account. This agent made only free calls. **15 credits is not enough for even one talking-dog test clip** (48 minimum).
- **Caveat:** the `spokenLine` path is documented for "a person facing the camera". It is unknown whether it lip-syncs a dog. A prompt-only dialogue clip is the alternative.

### 2b. Direct and API pricing (mostly 3P; official pages blocked or not fetched)

| Tool | Price | Per 8 s generation | Per usable clip (×3) | Automatable? | Animals / notes |
|---|---|---|---|---|---|
| **Veo 3.1 Lite** API (fal / Vertex) | ~$0.05/s at 720p, $0.08/s at 1080p, with audio (3P) | $0.40 | **$1.20** | ✅ API. **Gemini API preview endpoints shut down 2026-10-22 (3P)**, so use Vertex or fal. | Talking animals were a Veo 3 launch showcase (3P). No reference images on Lite. |
| Veo 3.1 Fast API | ~$0.10–0.12/s (3P) | $0.80–0.96 | $2.40–2.90 | ✅ | — |
| Veo 3.1 full | ~$0.40/s (3P) | $3.20 | $9.60 | ✅ Vertex (retirement listed as ≥ 2027-05-04) | — |
| **Google Flow, free** | 50 credits/day; Lite costs 10 credits/generation (3P, Google help page via search) | $0 | $0 | ❌ browser only | ~5 Lite generations/day; peak-hour blocks ~02–05 UTC; SynthID always applied; visible watermark is a toggle (forced in IN/KR/VN) |
| **Google AI Pro** | $19.99/month: 1,000 Flow credits/month + 50/day (3P). Omni Flash 1.2: 3 credits/s at 720p. Veo Fast/Quality **retired from Flow on 2026-12-05** (3P). | ~$0.08 (Lite) | ~$0.24 | ❌ manual (subscription credits are not exposed as an API) | Best value per clip found |
| **MiniMax H3** official API | $0.08/s at 768p, $0.13/s at 2K; H3-Max $0.05/s at 480p, $0.08/s at 768p (3P, quoting the official page) | $0.64 | $1.92 | ✅ API (host blocked here) | Native dialogue, up to 9 reference images (character consistency) |
| MiniMax H3 resellers (kie.ai, etc.) | $0.0075–0.05/s (3P) | $0.06–0.40 | — | ✅ | Reseller risk |
| **Hailuo web** | Standard $14.99/month for 1,000 credits (≈143 s of H3 at 768p, 3P); no recurring free tier | ~$0.84 | ~$2.50 | ❌ web | — |
| **Kling 3.x/4.x** subscription | Standard $8.80/month for 660 credits; Pro $32.56 for 3,000; 1080p with audio = 12 credits/s; voice control +2/s (3P) | ~96 credits ≈ $1.04 (Pro) | ~$3.10 | ❌ web | **Kling's own guide: Lip Sync is not available for animal characters** (3P quoting kling.ai). Native-audio text-to-video may still animate a mouth (U). |
| Kling API | $0.126/s (720p) – $0.168/s (1080p) with native audio (3P) | $1.00–1.34 | $3.00–4.00 | ✅ | — |
| **Seedance 2.0** | $0.18–0.19/s at 720p (Replicate/Apiframe, 3P); 2.5 is $0.231/s | ~$1.50 | ~$4.50 | ✅ | Strong reference consistency |
| **Sora 2** | **Discontinued**: app closed 2026-04-26, API closed 2026-09-24 (3P) | — | — | — | — |
| **Runway Gen-4.5** | 12 credits/s; Standard $15/month for 625 credits (~52 s); API ~$0.01/credit (3P) | ~$1.15 | ~$3.50 | ✅ API | Audio unclear |
| **Pika** | Starter $8, Creator $28, Fancy $76+ (billed yearly; monthly is +20%) (3P) | ? | ? | ❌ mostly web | Lower realism |
| **Higgsfield** | Starter $15–19/month for 200–270 credits; Plus $49–59 (3P, conflicting) | ? | ? | ❌ web (a reseller of Kling/Veo/etc.) | — |
| **Hedra Character-3** | API ~$0.05/s at 720p (3P, competitor source); web plans $15–30+/month (3P, conflicting) | $0.40 | ~$0.60 (audio-driven, so fewer retries, U) | ✅ API | **Works on non-human faces** (talking fox/bear examples, 3P). Image + ElevenLabs audio → talking head. Limited body and camera motion, so it is a "talking portrait" rather than a scene. Hybrid option: generate the scene on Veo/H3, then cut to Hedra close-ups for long lines. |
| **Sync.so (sync-3)** | Not priced here | — | — | ✅ API | Claims lip-sync on "any video" (vendor claim; animals untested) |
| lipsync.video / pet-talk sites | Marketing | — | — | ❌ | Unverified |

### 2c. Cost per publishable Short (3 clips × 8 s, ×3 generations = 9 generations; voices through the existing ElevenLabs plan; edit with ffmpeg)

| Route | Cost per Short |
|---|---|
| Google Flow free | **$0** (about 0.5 Short a day of quota) |
| Google AI Pro (Lite), amortized over ~25 Shorts | **≈ $0.80** |
| vidIQ Boost, H3 480p draft | ≈ $2.05 (480p is weak for 2027 Shorts) |
| Veo 3.1 Lite API at 720p | **≈ $3.60** |
| MiniMax H3-Max API at 768p | ≈ $5.75 |
| vidIQ Boost, H3 768p with spokenLine | ≈ $4.10 |
| vidIQ Boost, Veo 3.1 Lite | ≈ $5.50 |
| Kling API at 1080p with audio | ≈ $12 |
| Seedance 2 API | ≈ $13.50 |
| Hedra hybrid (2 Veo Lite scene clips + one 8 s Hedra close-up) | ≈ $3.00 |

---

## 3. Budget plans (publishable Shorts per month)

All plans assume the existing ElevenLabs plan covers narrator and extra voice lines, captions and edit run in ffmpeg inside the container, and each Short takes 9 generations.

| Budget per month | Stack | Shorts/month (realistic) | Automation |
|---|---|---|---|
| **$0** | Google Flow free: 5 Veo 3.1 Lite generations/day (manual) + ffmpeg captions and edit + ElevenLabs. Optional: test LTX-2.3 on Modal's free $30 of credits (needs allowlist; quality unknown). | **~12–16** from Flow (≈150 generations ÷ 9), plus 0 to many from LTX if tests pass | Generation is manual (~20–30 minutes/day); everything after it is automated |
| **$25** | Google AI Pro $19.99 (≈250 Lite generations, or a mix with Omni Flash 1.2 for image-referenced shots) + ~$5 of fal/MiniMax API for automated retries | **~25–28** | Mostly manual generation |
| **$50** | AI Pro + ~$30 of Veo 3.1 Lite API (~75 generations) or MiniMax H3 (~47 generations at 768p) | **~33–36** | Hybrid: the API portion runs headless |
| **$100** (≈ the charter's $25/week) | Option A: all API, Veo Lite ~$100 = 250 generations → **~28 Shorts fully automated**. Option B: AI Pro + $80 API → **~45–50 Shorts** (≈25 manual + ≈22 automated). Kling or Seedance only for hero shots. | **28–50** | A = fully headless; B = hybrid |

The target of 1–3 Shorts a day (30–90 a month) is reachable only at about $100/month with manual Flow work, or through the unproven LTX-on-Modal route. Fully automated, $100 buys about 1 Short a day.

---

## 4. Headless API versus browser or manual

- **Can run fully automated from this container, via API (after allowlisting hosts and setting up keys or billing):**
  - Vertex AI Veo 3.1 (needs GCP billing)
  - fal.ai (Veo Lite, Kling, Seedance, Wan, Hedra, LTX)
  - MiniMax platform API (H3)
  - Kling API (billed separately from the subscription)
  - Runway API
  - Hedra API
  - BytePlus or Replicate (Seedance)
  - Modal (self-hosted LTX-2.3 or Wan; Python SDK)
  - ElevenLabs API
  - ffmpeg, Blender and captioning locally
- **vidIQ `vidiq_generate_video`:** callable by an agent session through MCP, so it works within Claude sessions only, not as a cron-able REST API. Credits come from the vidIQ plan.
- **Browser or app with manual clicks:**
  - Google Flow and the Gemini app (free and AI Pro credits)
  - Kling, Hailuo, Higgsfield and Pika web subscriptions
  - Hedra web plans
  - HF Spaces on ZeroGPU (technically scriptable via gradio_client, but blocked here and the quota is tiny)
  - Colab and Kaggle notebooks (interactive; automation conflicts with the free-tier spirit or ToS)
- Browser automation of Flow or Kling web (Playwright) is possible in principle but likely violates their ToS and is brittle. Not recommended.

---

## 5. Recommended zero-cost and low-cost tests (no spend without approval)

1. **Flow free (manual, $0):** the owner or an operator runs 10 Veo 3.1 Lite talking-dog prompts over 2 days. Measure the keeper rate, lip-sync believability, and two-animal speaker attribution.
2. **LTX-2.3 on Modal (free credits):**
   - Allowlist modal.com and the needed HF hosts, then create a Starter account (may require a card; set a $0 spend limit).
   - Run 10 image+audio→video dog clips, feeding ElevenLabs lines through the A2V mode.
   - Measure GPU-seconds per clip and quality.
3. **After vidIQ renews on 2027-01-06 (150 credits):** at most 3 × H3 `spokenLine` dog clips (48 credits each). Spend requires owner approval.
4. If the animal lip-sync from (1) and (3) fails, run a Hedra Character-3 free-tier test on a generated dog portrait with an ElevenLabs line.

---

## Sources (all checked 2027-01-02)

**Model cards, repos and licence files**
- Wan2.2-S2V model card: https://huggingface.co/Wan-AI/Wan2.2-S2V-14B
- Wan-S2V paper: https://arxiv.org/abs/2508.18621
- Third-party claim that S2V is human-only: https://wan27.org/blog/wan-2-2-s2v-explained
- HF model listings (API): https://huggingface.co/api/models?author=Wan-AI and https://huggingface.co/api/models?author=Lightricks
- LTX-2.3 card: https://huggingface.co/Lightricks/LTX-2.3
- LTX licence: https://ltx.io/model/license
- LTX press coverage: https://gamesbeat.com/lightricks-open-sources-ltx-2-ai-audio-and-video-generation-model/
- LTX paper: https://arxiv.org/html/2601.03233
- MiniMax H3 card and licence: https://huggingface.co/MiniMaxAI/MiniMax-H3 and https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/LICENSE
- Joi-C1-Avatar card: https://huggingface.co/tencent/Joi-C1-Avatar
- HunyuanVideo-Avatar card: https://huggingface.co/tencent/HunyuanVideo-Avatar
- HunyuanVideo base notice: https://huggingface.co/tencent/HunyuanVideo/blob/main/Notice
- LivePortrait readme: https://raw.githubusercontent.com/KlingTeam/LivePortrait/main/readme.md
- LivePortrait speed figures: https://raw.githubusercontent.com/KlingTeam/LivePortrait/main/assets/docs/speed.md
- X-Pose readme (UniKPT non-commercial): https://github.com/IDEA-Research/X-Pose
- Human lip-sync model readmes: https://github.com/TMElyralab/MuseTalk and https://raw.githubusercontent.com/bytedance/LatentSync/main/README.md
- D-ID forum report (animal faces not detected): https://docs.d-id.com/discuss/656c8f87be271400641f2ea1
- Licence tags for Kokoro, FLUX, SDXL, MuseTalk, Hallo2 and LatentSync: HF API, e.g. https://huggingface.co/api/models/hexgrad/Kokoro-82M

**Free compute**
- ZeroGPU docs: https://huggingface.co/docs/hub/spaces-zerogpu
- ZeroGPU free-account run cap (forum): https://discuss.huggingface.co/t/you-have-exceeded-your-zerogpu-runs-limit/191064
- HF Space runtimes (API): https://huggingface.co/api/spaces/Lightricks/LTX-2-3/runtime
- Kaggle quota: https://gpuperhour.com/blog/free-cloud-gpus-and-credits
- Modal credits: https://www.mintlify.com/cheahjs/free-llm-api-resources/providers/trial/modal
- Modal vs Replicate GPU prices: https://www.morphllm.com/comparisons/replicate-vs-modal
- Replicate free credits (affiliate claim): https://www.getaiperks.com/en/ai/free-replicate-credits

**Veo and Google Flow**
- Veo API pricing: https://www.cloudzero.com/blog/veo-3-pricing/ and https://hermoso.ai/blog/veo-3-price/
- Flow credits: https://support.google.com/flow/answer/16526234
- Flow pricing: https://wavespeed.ai/blog/cost-and-billing/google-flow-pricing-2026/
- Veo 3.1 Fast/Quality retirement from Flow: https://www.inreels.ai/blog/google-flow-veo-3-1-retirement and https://www.toolcolumn.com/learn/gemini-omni-flash-vs-veo-3-1
- Veo 3 talking-animal launch coverage: https://techradar.com/computing/artificial-intelligence/googles-veo-3-marks-the-end-of-ai-videos-silent-era

**Other paid tools**
- Kling pricing: https://magichour.ai/blog/kling-ai-pricing and https://www.virse.ai/blog/kling-3-0-pricing
- Kling lip-sync guide (animals excluded): https://www.atlascloud.ai/blog/guides/kling-ai-lip-sync
- Kling pet-talk page: https://kling.ai/topics/make-pet-talk-ai (blocked; quoted via search)
- MiniMax H3 pricing: https://platform.minimax.io/docs/guides/pricing-video (blocked; quoted via search), https://json2video.com/video-models/minimax-h3/ and https://openrouter.ai/minimax/hailuo-3
- Hailuo pricing: https://wavespeed.ai/blog/cost-and-billing/hailuo-ai-pricing-2026/ and https://hailuoai.video/doc/payment-policy.html
- Seedance pricing: https://apiframe.ai/models/seedance-2.0/pricing and https://json2video.com/video-models/seedance-2.0/
- Sora shutdown: https://eesel.ai/blog/sora-2-in-the-api-pricing and https://magichour.ai/blog/sora-2-pricing
- Runway: https://runway.com/pricing.md and https://magichour.ai/blog/runway-gen-45-pricing
- Pika and Higgsfield: https://eesel.ai/blog/pika-ai-pricing, https://wavespeed.ai/blog/cost-and-billing/pika-ai-pricing-2026/ and https://flowith.io/blog/higgsfield-pricing-2026-free-vs-creator-vs-studio
- Hedra: https://www.hedra.com/models/video/hedra/character-3.md, https://fluxnote.io/guides/hedra-ai-review and https://www.stork.ai/blog/hedra-alternatives-lip-sync
- Sync.so on Kling lip-sync: https://sync.so/blog/kling-lip-sync

**vidIQ**
- Plans: https://vidiq.com/plans
- Credits by plan: https://support.vidiq.com/en/articles/13928456-features-and-credits-by-plan
- Live prices: vidIQ MCP `vidiq_generation_models_list` and `vidiq_generate_video` with quoteOnly (2027-01-02)
