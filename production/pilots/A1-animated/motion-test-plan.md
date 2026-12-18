# A1 paid motion test: exact plan ($20 hard cap, retries included)

Status: **prepared, not approved. $0 spent.** Source: ChatGPT [7258971533](https://github.com/jchardukian/YouTube-5k-Challenge/pull/1#issuecomment-7258971533); options and costs in [motion-options.md](motion-options.md).

## Inputs ($0, prepared by Claude)
Six start frames made with the free local route (SDXL + Lightning + IP-Adapter), one per HERO shot in [episode1/shotlist.csv](episode1/shotlist.csv): 01, 07, 16, 31, 37, 38.
Location: `production/pilots/A1-animated/motion-test/start-frames/`, 1216×704 (upscaled to the API's accepted size if needed).

## Runs
| Step | Tool (via fal.ai API) | Clips | Est. cost |
|---|---|---|---|
| 1 | Kling 3.0 Pro image-to-video, 5 s, audio off, prompt = `i2v_motion_prompt` from the shot list | 6 | price × 30 s |
| 2 | Retry failed shots (max 2 retries each), adding character reference images where supported | ≤ 6 | ≤ price × 30 s |
| 3 | Control: Hailuo 2.3 Fast on the same 6 start frames | 6 | price × 30 s |
| Stop rule | The running total is checked before every call. **Stop at $18** to leave headroom under the $20 cap. | | **≤ $20 total** |

Per-second prices in `motion-options.md` are search summaries. **They must be read from the official fal.ai model pages before the first call**; if they are higher, cut step 3 first.

## Pass criteria (judged against Day One Films quality, not clones)
At least **5 of 6 shots** score **≥ 4/5** on all three, within 3 attempts:
1. expressive, natural character motion (not just camera drift);
2. face and outfit consistent with the start frame and across shots;
3. no warping, melting hands or flicker.
Claude scores every clip, posts a contact sheet and playable clips, and assembles a 20–30 s cut with Kokoro narration.

## Owner setup (only after approval)
1. Create a fal.ai account and add a $20 prepaid balance. No subscription, no auto-top-up.
2. Add the API key as an **environment network secret** for `fal.run` and `queue.fal.run` (Claude app → environment settings). Never paste it in chat, GitHub or files.
3. Allow hosts `fal.run`, `queue.fal.run`, `fal.media`, `v3.fal.media`.
4. Record the line in BUDGET.md (Claude does this on approval).

## Rights check before the first call (Claude)
Read fal.ai's terms for output ownership, and the Kling and MiniMax output terms on the official pages. Record the URLs and the date here.
