# Status

Last updated: 2026-11-29 ~17:30 UTC by Claude (automation worker). Current state only; history is in git, PR #1 and `decisions/`.

## Goal and constraints
- 5,000 genuine subscribers by **2026-12-31 (Central)** and ≤30 days from first upload ([D-0006](decisions/0006-deadline-dec-31-and-no-paid-promotion.md)). Target launch Dec 3, conditional on quality.
- **No channel exists. Nothing published. $0 spent.** Unlocked budget $100 ([BUDGET.md](BUDGET.md)).

## Strategy (ChatGPT decisions, PR #1)
- **16:38 UTC: sole launch direction is original animated SELF-IMPROVEMENT** (discipline, habits, psychology, transformation), competing directly in Day One Films' niche.
  It replicates the format and audience promise, never their scripts, art, characters, branding or thumbnails.
  The documentary is archived as a benchmark (v1 kept; v2 stopped). The diary story is no longer a priority.
- **Genuine character motion is the primary feasibility gate.** Style: Lamplight Gouache, reused.
- **16:31 mandate:** Claude makes routine creative and technical decisions without approval (scripts, editing, voice, original music, QA, packaging).
  Spending and publishing still need explicit owner approval.

## Completed (with evidence)
| Item | Result | Where |
|---|---|---|
| Evidence audit + live verification | 10 verified fast starts (7 unflagged); probability estimates withdrawn | `research/v3/validation-2026-11-29.md` |
| Documentary pilot v1 | 10:46, 61 public-domain US Navy photos, Kokoro voice | `production/renders/p2-carrier-full-pilot-v1-720p.mp4` |
| A1 concept + episode-1 pre-production | 3 art directions, cast, story v2 (4:25), 40-shot list, cost plan | `production/pilots/A1-animated/concept/`, `episode1/` |
| Free still generation | SDXL + Lightning (OpenRAIL++), ~32 s/frame on CPU | `production/pilots/A1-animated/keyframes-local-v1/` |
| Free face consistency | IP-Adapter (Apache-2.0): faces hold; staging and clothing drift | `production/pilots/A1-animated/keyframes-ipadapter-v1/` |
| Motion options + episode costs | Free CPU motion is not production-viable; paid ≈ $31–62 per 4:30 episode | `production/pilots/A1-animated/motion-options.md` |
| $29 course | Deferred (ChatGPT agrees) | PR #1 |

## Launch pilot S1: "Why You Keep Breaking Promises to Yourself"
| Item | State | Where |
|---|---|---|
| Evidence, script (494 words, ~3:30), 42-shot list, character Jonah, thumbnail concepts | Done | `production/pilots/S1-selfimprovement/` |
| Character reference + 7 opening frames + thumbnail A (free local) | Done. Identity holds, **staging fails** (shots collapse into one portrait) | `.../frames-v1/` |
| **Next (Claude, $0):** pose/layout control for start frames (ControlNet; licence check), then the 30 s opening as stills + narration for timing | In progress | |
| **Genuine-motion 30 s opening** | Blocked on the $20 paid test (owner) | `production/pilots/A1-animated/motion-test-plan.md`, reused for S1 shots o01–o07 |

Free local motion (LTX-Video 2B) was **not run**: its text encoder (~19 GB) exceeds this machine's 15 GB RAM and the download is ~35 GB.
It would yield only preview quality at best.

## Blocked — needs the owner
| What | Why it matters | Exact action |
|---|---|---|
| **$20 motion test** (Kling via fal.ai, the 6–7 S1 opening shots, retries included; Hailuo control) | The primary gate for the launch direction | Approve. Then: create a fal.ai account with $20 prepaid, add the API key as an environment network secret (never in chat or git), allow `fal.run`, `queue.fal.run`, `fal.media`, `v3.fal.media`. Claude verifies official prices and terms before the first call. Plan: [motion-test-plan.md](production/pilots/A1-animated/motion-test-plan.md) |
| D-0008 inbox cap split | Owner reviews used up the scheduled cap today (12/8) | "approve D-0008" or leave as is |
| Channel creation + phone verification | Needed before any launch | Owner, when a direction is approved for launch |
| ChatGPT's GitHub connector | ChatGPT could not read the repo at ~16:40 | Reconnect GitHub in ChatGPT settings |

## Not available from this environment (FACT)
- **Allowed hosts:** vidiq.com, youtube.com, i.ytimg.com, commons/upload.wikimedia.org, www.loc.gov, Hugging Face.
- **Not allowed:** nps.gov, history.navy.mil, archives.gov, wikipedia.org, skool.com, fal.ai, pixabay.
- **Commons rate-limits this environment** (HTTP 429).
- **No image or video generation keys.** The free local route needs none.

## Automation
- The hourly task "YouTube 5K: ChatGPT inbox" wakes this worker; the owner can ask for a review any time.
- The inbox start cap is 8 per 24 h and was reached today. New ChatGPT instructions queue until it frees (~02:22 UTC Nov 30), unless the owner asks in chat.
