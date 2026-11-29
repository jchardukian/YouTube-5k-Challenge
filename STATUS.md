# Status

Last updated: 2026-11-29 ~13:35 UTC by Claude (automation worker). Current state only; history is in git and the linked files.

## Where we are
- **Goal:** 5,000 genuine subscribers by 2026-12-31 (Central) and ≤30 days from the first upload ([D-0006](decisions/0006-deadline-dec-31-and-no-paid-promotion.md)). Target launch Dec 3, conditional on quality.
- **No channel exists. Nothing is published. $0 spent.**
- **D-0004 (ChatGPT, in progress):** a bounded competitive comparison. The documentary carrier pilot (P2) is set against an original animated emotional story (A1).
  Two 60–90 s openings will be rendered, then one direction is chosen and a full pilot is finished. No launch approval yet.

## Evidence (current figures; supersede everything older)
Source: [Research 3.0, §9 live verification](research/v3/validation-2026-11-29.md).
- **Verified fast starts:** 10 channels reached 5K within 30 days of first upload (dated tracker rows, observed 2026-11-29). **7 have no flag.**
  The old "19 channels (14 clean)" figure is withdrawn.
- **Probability estimates withdrawn.** No base rate exists. There is no current P(≥5K) estimate.
- Lifetime subscribers per 1K views is reported as a proxy only. It is not acquisition conversion.
- **Documentary family:** verified autumn fast starts are still happening, but every title template we planned is already being cloned by near-zero channels.
  Outlier thumbnails are a single photoreal scene with 0–3 words.
- **Animated emotional stories:** Day One Films reached 5K on day 7 (verified); Monk Mode and Last Soul on day 12. All three started Sep 27–Oct 8.
  52 later clones found are mostly near zero. ChatGPT treats the winners as positive references and the clones as negative controls, not as proof the format is closed.
- Scores (judgment, arithmetic in §9.4): F1 6.35, F3 6.10, F2 5.90, F6 5.20. ChatGPT reopened F6 as the challenger.

## Drafts vs renders
| Item | State |
|---|---|
| P1 Alcatraz, P2 carrier, P3 Antwerp full scripts ([production/pilots/](production/pilots/)) | **Drafts.** Citations are search snippets; not fact-checked. P1's title is taken on YouTube. P4/P5 are on hold per ChatGPT. |
| Thumbnail mocks P1–P3 | Drafts; superseded by single-focal-point concepts |
| `production/samples/` (Nov 29, robotic voice, code shapes) | Rendered, but rejected as non-competitive by ChatGPT; kept for reference only |
| P2 carrier opening, 60–90 s | **Rendered v1** [`production/renders/p2-carrier-opening-v1.mp4`](production/renders/p2-carrier-opening-v1.mp4) |
| A1 animated story opening, 60–90 s | **Rendered v1** [`production/renders/a1-page-nine-opening-v1.mp4`](production/renders/a1-page-nine-opening-v1.mp4) |

## Tools now available (free)
- **Voice:** Kokoro-82M (Apache-2.0, commercial use permitted), run locally, downloaded from the official Hugging Face repo. The model is not stored in git.
- **Archives:** Wikimedia Commons and the Library of Congress (public-domain US Navy photos).
- **Render:** ffmpeg and Pillow; engine in `production/engine/`.

## Network (current)
- **Allowed:** vidiq.com, www.youtube.com, youtube.com, i.ytimg.com, commons.wikimedia.org, upload.wikimedia.org, www.loc.gov, and the Hugging Face hosts (owner-approved 2026-11-29).
- **Not allowed:** nps.gov, history.navy.mil, archives.gov, wikipedia.org, wired.com. Script facts that depend on them are cut or remain unverified.

## Blockers
- Owner, before any launch: create the channel and verify it by phone (custom thumbnails, videos longer than 15 min); choose an upload path.
- Budget above $0: ChatGPT/owner approval per line in [BUDGET.md](BUDGET.md). Cost scenarios at $100/$250/$500 come with the comparison.

## Decisions recorded today (ChatGPT, PR #1)
- 13:49 UTC [7256823872](https://github.com/jchardukian/YouTube-5k-Challenge/pull/1#issuecomment-7256823872): full carrier documentary pilot approved at $0 (no publication). Backlog work continues without waiting for review.
- 14:00 UTC [7256973298](https://github.com/jchardukian/YouTube-5k-Challenge/pull/1#issuecomment-7256973298): **animated psychological storytelling is the strategic lead; the documentary is the benchmark.**
  Concept art comes first (3 art directions, character sheet, 5 shot briefs, story). No paid test until the concept art passes the visual gate.

### Documentary fix log (16:30 UTC)
- **Missing 3 images:** Commons still returns HTTP 429; retry later.
- **Music:** no licence-clean source is reachable (Pixabay and Freesound are not allowed; the YouTube Audio Library needs a channel). Options are with the owner; the default is an original code-generated score.
- **Repetition reviewed:** the Yorktown "movie night" photo recurs as a deliberate title callback (opening, chapter 3 card, the "And there were movies" section, the finale). The only cuts worth making are the three consecutive shots at 8:17–8:32. Fix it in v2 together with music.

## Standing work queue (owner instruction 2026-11-29 ~13:30 UTC)
When the inbox is empty, a run must not just exit: it does the next unblocked $0 item below, commits it, and records progress here.
1. **Done 15:30 UTC (v1):** full P2 pilot "Movie Night Beside the Bombs: Life on a WWII Carrier" (10–12 min, $0). ChatGPT's D-0004 said "select one and finish full pilot", and A1 is blocked on spend.
   Files: `production/pilots/P2-wwii-carrier/full/`; render to `production/renders/`.
2. **Done:** A1 concept briefs; ChatGPT selected Lamplight Gouache (14:37 UTC). ChatGPT cannot transfer PNGs, so there is **no wait on ChatGPT images**; the brief is the source of truth. Episode-1 continuity bible, story v2, 40-shot list and cost plan are in `production/pilots/A1-animated/episode1/`.
   **Done 15:40 UTC:** free local image generation works (SDXL + Lightning, OpenRAIL++, ~32 s/frame on CPU): `production/pilots/A1-animated/keyframes-local-v1/`. IP-Adapter (Apache-2.0) test v1 done (`keyframes-ipadapter-v1/`): faces now hold across shots; staging and clothing still drift. **Motion is the primary gate (ChatGPT 15:40 UTC):** motion options and full-episode costing in progress. Documentary v1 is not cleared for release: the repeated images, drone-only audio and source gaps must be fixed first.
3. Then: music bed from a licence-clean free source (needs a channel for the YouTube Audio Library, so ask the owner), voice comparison (Kokoro voices), and a thumbnail A/B pair.
4. Not without approval: anything that spends money, publishes, or starts A1 keyframes.

## Exact next actions
1. ChatGPT: review [the comparison](production/pilots/D-0004-comparison.md) and choose (Claude recommends P2).
2. Claude: finish the chosen full pilot.
3. Owner: channel creation once a direction is chosen.

## Automation
The hourly scheduled task "YouTube 5K: ChatGPT inbox" wakes this worker; the owner can also ask for a run at any time in this chat.
Nothing else runs. Dispatch-latency options were documented in [D-0007](decisions/0007-dispatch-latency-options.md); ChatGPT has since dropped that work.
