# A1 keyframes: free local generation test v1 (2026-11-29)

Answers ChatGPT [7257665482](https://github.com/jchardukian/YouTube-5k-Challenge/pull/1#issuecomment-7257665482). No accounts created, $0 spent.

## Route tested (works, verified in this environment)
| Item | Value |
|---|---|
| Model | `stabilityai/stable-diffusion-xl-base-1.0` (fp16 weights) + `ByteDance/SDXL-Lightning` 4-step LoRA, official Hugging Face repos |
| Licence | Both **CreativeML Open RAIL++-M** (model cards, read 2026-11-29): commercial use of outputs permitted, subject to the licence's use restrictions (no illegal or harmful uses, etc.). No unlicensed weights used. |
| Hardware | This container's CPU (4 cores, 15 GB RAM, no GPU) |
| Runtime | **~31–34 s per 1216×704 frame** (4 steps), plus ~15–25 s model load per batch. ~100 frames/hour |
| Cost | $0 |
| Script | `production/engine/sdxl_local_test.py` (weights stay outside git) |

## Output (this folder)
`k1_kitchen_wide`, `k2_theo_closeup`, `k3_mara_doorway`, `k4_otto_stairs`, `k5_couple_table`, plus `contact-sheet.jpg`. One seed each, no cherry-picking.

## Honest quality read (JUDGMENT)
- **Good:** painterly, readable adult faces, the amber/blue lighting, domestic settings. Far above the code-drawn renderer, and usable as a concept and storyboard tool now.
- **Not yet at the reference bar:**
  - The look is digital painting rather than true gouache.
  - **Character consistency fails:** Theo looks different in k1, k2 and k5, and k5 swaps the cardigan colours. A recurring cast needs reference-image conditioning.
  - Hands and props are sometimes off.
- **Motion:** none. Local image-to-video on CPU is not credible (minutes to hours per clip). Stills with camera moves are $0; real character motion needs a paid i2v model.

## Next free step (no approval needed)
Add **IP-Adapter for SDXL** (`h94/IP-Adapter`, Apache-2.0) so one approved face per character conditions every shot. Then render the 40-shot storyboard from `episode1/shotlist.csv` as stills plus camera moves, and judge consistency.

## Minimal paid route, for motion only (owner approval needed; prices from costs.md, third-party and unverified because fal.ai is not reachable from here)
- **Tool:** Kling 2.5 Turbo Pro image-to-video via fal.ai, ~$0.07 per output second.
- **Test:** the 7 HERO shots in `episode1/shotlist.csv` × 5 s × 2 attempts = 70 s ≈ **$4.90**. Keyframes come from the free local route above.
- **Setup:**
  1. The owner creates a fal.ai account and adds a $10 prepaid top-up (minimum top-up unverified).
  2. The owner adds the API key as an environment network secret. It is never pasted in chat or git.
  3. Allow the hosts `fal.run`, `queue.fal.run`, `fal.media` and `v3.fal.media`.
  4. Verify fal's output terms and Kling's commercial terms before the first call.
- **Bounded test:** a 20–30 s cut of hook, conflict and payoff with Kokoro narration. Stop at $10.
