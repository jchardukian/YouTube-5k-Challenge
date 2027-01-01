# Status

Last updated: 2026-12-02 by Claude. Current state only; history is in git, PR #1 and `decisions/`.

## Current focus (2026-12-02): get the channel live
- **Channel:** **Son of a Story**, @SonOfAStory, "Extraordinary stories. Extraordinary worlds."
  - Avatar, banner and description are final in [`brand/`](brand/naming-and-branding.md) ($0).
  - Pending: the owner's trademark check.
- **P1 launch package:** four videos, finished and approved.
  [`launch-readiness.md`](production/pilots/P1-accidental-inventions/launch-readiness.md) and
  [`publishing.md`](production/pilots/P1-accidental-inventions/publishing.md).
- **Uploaded and scheduled** through the YouTube API publish queue, with Shorts also on TikTok via Buffer:
  | Publishes (CT) | Video | YouTube ID |
  |---|---|---|
  | Thu Dec 3, 7:55 pm ✅ | P1 V2 long-form, "5 Accidental Discoveries" | jbn5yGEktFg |
  | Sat Dec 5, 6:00 pm | P1 V3 X-ray Short | bgz6M7t8EcQ |
  | Mon Dec 7, 12:00 pm | P1 V1 microwave Short | iI1CGaNDnaE |
  | Tue Dec 8, 7:00 pm | P2 long-form, "You're on the Titanic. Can You Survive?" | MrAufa3BzWg (v2 with "You pick the next story" end card; v1 NnBdbmlJMFc unscheduled, private) |
  | Wed Dec 9, 7:00 am | P1 V4 glue Short | 1-bCfaOcP-s |
  | Thu Dec 10, 7:00 pm | P2 Turn Short | 2opEcTwxALg |
  | Sat Dec 12, 12:00 pm | P2 Mariana Short | ZV72jk0drvs |
  | Mon Dec 14, 7:00 am | P2 Flooding Short | UNAWe-t4fX8 |
  - **Next batch (P3)** needs to be ready to publish from about Dec 15.
- **Owner actions:**
  1. Normal-speed watch and listen approval.
  2. Trademark check.
  3. Create the channel with phone verification, and apply the avatar, banner and description.
  4. Upload in YouTube Studio per `publishing.md`, with "Altered or synthetic content" on.
- **After the channel exists:** evaluate securely reusing the owner's existing YouTube API and publishing (Buffer)
  infrastructure instead of building new. Target: automated production, QC, scheduling and reporting, with the owner approving
  weekly content and budget.
- **Weekly operating targets:**
  - 1 long-form, 2 adapted Shorts and 1 standalone Short (4 uploads).
  - $17–20 a week, hard ceiling $25.
  - Paid P2 production, top-ups and subscriptions still need the owner's approval.
- **P2 (Titanic):** no-cost preparation only: scripts, protagonist design and programmatic cutaways. Paid generation is not
  authorised.
- **Spend:** cumulative ≈ $32.0 of $43. No new spend.

> The sections below are older context. The launch plan, brand and strategy sections from before 2026-12-01 are superseded
> by the above.

## Goal and constraints
- 5,000 genuine subscribers by **2026-12-31 (Central)** and ≤30 days from first upload ([D-0006](decisions/0006-deadline-dec-31-and-no-paid-promotion.md)). Target launch Dec 3, conditional on quality.
- (Superseded) Budget is now **$25/week** (owner, 2026-12-04); see [BUDGET.md](BUDGET.md).

## Launch plan (D-0010, Claude leading)
| When | What | Who |
|---|---|---|
| Now | Episodes 1 and 2 rendered ($0). Episode 3 next; then trim all three to the 2:20–3:00 format target | Claude |
| **Owner, once** | **Create the YouTube channel and verify the phone** (custom thumbnails need it). Name suggestion and banner from Claude on request | Owner, ~15 min |
| Dec 2 | Final QA. Each upload pack: video + 3 thumbnails (for Test & Compare) + title + description + tags | Claude |
| **Dec 3** | Launch with episode 1; episode 2 on Dec 5, episode 3 on Dec 7; then 3 a week (Mon/Wed/Fri) | Owner uploads the prepared packs (~5 min each), or authorises an upload API |
| Weekly | Read YouTube Studio numbers (owner screenshots or analytics access kept out of git); double down on the winning topic and thumbnail style | Claude |

## Brand (ChatGPT 17:47 UTC, [7259972211](https://github.com/jchardukian/YouTube-5k-Challenge/pull/1#issuecomment-7259972211))
**Original cinematic short films about the gap between who we are and who we want to become:** discipline, ambition, struggle, relationships, personal growth.
- **Story is the main driver.** Each film stands alone, with concrete conflict, escalation, an emotional reversal and an earned payoff. No mandatory three tips.
- Jonah recurs but is not mandatory.
- **Monetisation:** audience first, ads initially. No creator course for now.
- Day One Films is an upside benchmark, not a forecast.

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
| Day One workflow evidence: their in-video frames show **flat 2D vector rig animation** with HUD overlays, not image-to-video. Course verified as the creator's ($29/mo, 13 courses / 70 modules, 3.9★ from 11) | Done | `.../workflow-evidence.md` |
| **30 s opening v1 with genuine articulated motion, $0** (own 2D rig `production/engine/rig2d.py`, Kokoro voice, original score) | Done 17:20 UTC, 28.9 s, rendered in 2.5 min | `production/renders/s1-opening-v1.mp4` |
| Rig improvement round (D-0009): key/rim lighting, cast and wall shadows, silhouettes, eyelids and a wider brow range, slump, mitten hands, overshoot easing | Done | `production/engine/rig2d.py` |
| Full episode v1 (42 shots, 3:13) | Superseded (arm flailing) | `production/renders/s1-episode-v1.mp4` |
| **Full episode v2:** rig-level motion fix, rebuilt shots, cut QA | Done 18:20 UTC; **not for publication** | `production/renders/s1-episode-v2.mp4`, `production/pilots/S1-selfimprovement/qa-v2.md` |
| **Episode 2 v1 rendered** (3:57, cut QA, audio normalised) | Done 19:45 UTC | `production/renders/s2-episode-v1.mp4` |
| Episodes 2 and 3 **rewritten story-first** as standalone films: S2 "The First Thing You Touch Every Morning" (Jonah and his sister Mari), S3 "The Box You Keep Moving to Tomorrow" (new character Danny) | Done; S2 production next | `production/pilots/S2-phone-first-touch/`, `S3-task-moved-to-tomorrow/` |

Free local motion (LTX-Video 2B) was **not run**: its text encoder (~19 GB) exceeds this machine's 15 GB RAM and the download is ~35 GB.
It would yield only preview quality at best.

## Blocked — needs the owner
| What | Why it matters | Exact action |
|---|---|---|
| $20 motion test (Kling via fal.ai) | **Deprioritised:** the owner wants the course verified first, and the 2D-rig route now gives genuine motion at $0 | Approve. Then: create a fal.ai account with $20 prepaid, add the API key as an environment network secret (never in chat or git), allow `fal.run`, `queue.fal.run`, `fal.media`, `v3.fal.media`. Claude verifies official prices and terms before the first call. Plan: [motion-test-plan.md](production/pilots/A1-animated/motion-test-plan.md) |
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

## End card: "You pick the next story" (2026-12-05)
- Slots in `production/next-story/slots.json`: 1 Pompeii, 2 Apollo 13, 3 Shackleton, 4 Hindenburg. Each finished thumbnail (`thumbs/final/`) becomes that episode's real thumbnail. Refill a slot when it's produced ($0.08).
- Generator: `production/engine/endcard.py` (thumbnails + card), `append_endcard.py` (appends an 8.5 s card with narrator line EC_01 and the episode's own score continued).
- Long-form only. Shorts don't get the card, because it would hurt looping and retention.
- Honesty rule: never say "you voted for this" unless the comments actually show it.
- Cost: $0.40 fal (4 thumbnails + 1 logo fix), 206 ElevenLabs characters.
- Publish queue has new ops: `refresh_snippet` (re-fill a description), `clear_schedule` (YouTube keeps publishAt unless it is nulled) and `requires` (wait for another upload first). Updates are read back from YouTube.

## Titanic spin-off Shorts (2026-12-06)
| When (CT) | Short | YouTube | TikTok |
|---|---|---|---|
| Fri Dec 11, 4:00 pm | "Titanic's First Lifeboat Left Half Empty" | 00c-NzcEWGQ | Buffer, same time |
| Sun Dec 13, 10:00 am | "The Ship That Raced Through Ice to Save Titanic's Survivors" | ulmRjEznvq0 | Buffer, same time |
- Built from existing P2 footage plus new narration. Two new Carpathia shots (R1 ship at speed, R2 bow lookouts) were made because the old dawn shot shows a four-funnel ship. Cost $0.58.
- Both are new slots for the posting-time experiment (Fri afternoon, Sun morning).
- Week Dec 1-7 spend: about $16.75 of $25.

## P3 Pompeii: clip QC, batch 1 (2026-12-07, 21 clips, ≈ $4.98)
- Passed: O1, N4, M1 (the Veo hero shots), O2, O3, T1, T2, T4, Q1, Q2, Q3, K2-K6, N1, N5.
- Trimmed (free fixes):
  - T3: a splash glitch at 2.5 s; capped at 1.9 s.
  - N2: ends on people under the collapsing roof, too direct; capped at 2.0 s.
  - N3: a blurry head crosses the camera at the end; capped at 3.4 s.
- Remaining: 10 Kling clips plus 3 Short shots, Dec 8 at 7 a.m. CT (new budget week).

## P3 Pompeii: QC passed, scheduled (2026-12-08)
| When (CT) | Video | YouTube | TikTok |
|---|---|---|---|
| Tue Dec 15, 5:00 pm | "You're in Pompeii. Can You Survive?" (long-form, 3:10 incl. end card) | P4oon4osXHw | n/a |
| Wed Dec 16, 6:00 pm | "Pompeii's Final 18 Hours" | abRsOtQfl8k | Buffer |
| Thu Dec 17, 12:00 pm | "These Pompeii Victims Were Never Mother and Child" | OOQaHguDvLg | Buffer |
| Fri Dec 18, 8:00 am | "The Admiral Who Sailed Toward Vesuvius" | yE9mCoK2Dvg | Buffer |

QC record (all four checklist gates):
- **Script:** facts sourced.
- **Visuals:**
  - Lava removed in N8: regenerated, then trimmed.
  - Fiery wall in M2: trimmed.
  - Collage keyframe H2b: regenerated.
  - Overly direct roof moment N2: trimmed.
  - Glitches T3 and N3: trimmed.
  - Child-like protagonist ref: regenerated.
  - Wrong-era extras in the afterward keyframes: regenerated.
- **Edit:** motion rule enforced by the builders. Night and morning sections got 2 new shots and a reuse instead of holds.
- **Audio:** -14 to -15 LUFS.
- **Publish:** AI disclosure, sources, synthetic flag.

Total P3 cost ≈ $12.30. Next-story grid is now Apollo 13, Shackleton, Hindenburg, Chernobyl. vidIQ credits are at 0 until Jan 6.

## P4 Apollo 13 week: queued (2026-12-08)
YouTube (CT): SA1 Sat Dec 19 12pm (-Mo7QwhMNMg) · SX1 Sun Dec 20 10am (3p8CP2rhrEE) · SA2 Mon Dec 21 7pm (I8SQeIMuupU) · SA3 Tue Dec 22 7am (7Ow_Z9Yi_Iw) · Apollo long-form Tue Dec 22 5pm (IyMNbsMrQM8, thumbnail + captions set).
Pompeii SP1 v2 (s_NDcAf2MbE) replaces v1 in the Wed Dec 16 6pm slot; v1 (abRsOtQfl8k) set private, unscheduled.
**Blocked by YouTube daily upload cap (uploadLimitExceeded, 7 uploads in one day):** SX2 violin (Dec 23 12pm), SA4 (Dec 24 4pm), SX3 (Dec 25 10am) are still in queue.json. Next action: re-trigger the publish-queue workflow on Dec 9 (any queue.json touch); upload ≤ ~5/day from now on.
TikTok (Buffer): all 7 Apollo-week Shorts scheduled at the same CT times; SP1 post now uses media-p4/S-SP1b.mp4.
Spend week Dec 8–14: ≈ $18.96 of $25.

## X2: proven-topic Shorts in the new realistic style (2026-12-09)
- **New format**:
  - realistic 3D look;
  - about 17 cuts per Short from 8–9 Kling clips, two shots per clip;
  - narration at 1.08x;
  - a whoosh on each cut;
  - word captions;
  - about $2 per Short.
  - Keyframes come from 4K 2x2 grids (4 frames per $0.16 call), split by `v2/split.py`.
- **Scheduled on YouTube and TikTok**:
  - Demon Core: Sat Dec 12, 12 pm CT (pnY0rzczCLk)
  - Hachiko: Sun Dec 13, 10 am CT (mMp-tsTUHdI)
- **Moved to Week B**: Mariana pressure Short to Dec 26 and Rescue Short to Dec 27, on YouTube and TikTok.
- **Upload cap cleared**: SX2 C4MhUqHZ34s (Dec 23), SA4 g-6vNa_NEQ8 (Dec 24) and SX3 0LJADT5OzAs (Dec 25) are now uploaded.
- **Publisher fix**: moving a schedule now repeats the update until YouTube reads it back. The first attempt silently kept the old dates.
- **Spend**: week of Dec 8–14 ≈ $25.39 of $25 (≈ $0.39 over; owner told).
- **Next**: 5 more proven topics for Week B (Wojtek, Yamaguchi, Bågenholm, Lake Peigneur, Laika) in the same format.

## X3: five more proven-topic Shorts (2026-12-09, owner approved generating now)
- **Process**: fact-checked by a research pass that found six corrections, all applied before narration. Same realistic, fast-cut format as X2; about $2.06 per Short.
- **Scheduled on YouTube and TikTok, each in an existing slot**:
  - Wojtek: Dec 14, 7am CT (64X2XYQVdy8)
  - Yamaguchi: Dec 18, 8am (sQtSCTAEUXk)
  - Bågenholm: Dec 20, 10am (_tWmjIu0TOI)
  - Lake Peigneur: Dec 23, noon (99ujUi1NAoo)
  - Laika: Dec 25, 10am (v0g7MAIYG6w)
- **Bumped Shorts moved on both platforms**:
  - Flood v2 to Dec 28
  - SP3 admiral to Dec 29
  - SX1 Herculaneum to Dec 30
  - SX3 Mariana life to Dec 31
  - SX2 violin to Jan 1
- **Next**: review the Demon Core and Hachiko results (Dec 12–14). If they work, the next batch comes from the research list: dancing plague, Little Albert, Rat Park, Tsar Bomba, Vesna Vulović.

## X4 + X5 (2026-12-10)
- **Built and QC'd**: 9 X4 Shorts (Ham, Rat Park, Tunguska, pitch drop, beer flood, bat bombs, dancing plague, Balloonfest, Kola) and 2 X5 body Shorts (one cell → you; first IVF baby). Mike dropped.
- **Balloonfest and Kola**: assembled up to the foley step. They need a fal top-up (≈ $0.08), then rerun short_assemble.
- **Uploads**: media on `media-p7`; queued on publish-queue, but YouTube's upload limit was hit (10 uploads in 24 h). The retry is scheduled for Dec 10 23:15 UTC.
- **TikTok (Buffer)**: all 9 scheduled:
  - Dec 14, 7 pm: One Cell
  - Dec 16, 8 am: Tunguska
  - Dec 19, 7 pm: IVF
  - Dec 21, 10 am: Bat Bombs
  - Dec 26, 7 pm: Ham
  - Dec 28, 7 pm: Rat Park
  - Jan 2: Dancing Plague
  - Jan 3: Beer Flood
  - Jan 4: Pitch Drop
- **Pending slots**: Balloonfest Jan 5 and Kola Jan 6, noon CT.
- **Disk**: about 6 GB free. Old caches in /tmp/claude-0 (sdxl, i2v) and the production/renders/*_work folders take about 20 GB; deletion was blocked by the permission check.

### 2026-12-10 23:17 UTC upload retry
- **Uploaded and scheduled**:
  - One Cell (UiozeusuWmU)
  - Tunguska (EuLOADQOkw0)
  - IVF (cBLfF3L3-_8)
  - Bat Bombs (pjdVqBRQ8Ko)
  - Ham (Cdj8YJgcYPs)
  - Rat Park (qeMsv1EfKRY)
  - Dancing Plague (xg3xilRnqxE)
  - Beer Flood (NuCBzfzlMYA)
  - Pitch Drop (bEIzRjxqk3Y)
  - Balloonfest (-e-evQHVBR8)
- **Kola**: hit the limit again (the cap appears to be 10 uploads per 24 h). Retry scheduled for Dec 11 23:30 UTC.

## 2026-12-11 bar race series (Claude)
- Uploaded and scheduled on YouTube (publish-queue run 2026-12-11 ~23:35Z), all OK:
  - Kola Short (Jan 6 18:00Z); Space race Short v5 (Dec 24 01:00Z) + long (Jan 5 23:00Z)
  - Tallest buildings Short v2 (Dec 26 18:00Z) + long (Jan 12 23:00Z): photo + country-flag badge per #1; Burj Khalifa photo CC0 (owner accepted UAE no-FoP risk)
  - Fastest humans Short (Dec 30 18:00Z) + long (Jan 19 23:00Z): real photos only, no icons
- TikTok (Buffer) posts scheduled for all three bar race Shorts, pointing at the final files on media-p8.
- All bar races now end with an animated follow button (2.4 s hold on Shorts).
- Pending: owner to connect Son of a Story to vidIQ for retention data (only "The Bible Lived" is connected; 20 credits left, 150 renew Jan 6). Next race candidates: astronauts by time in space, nuclear warheads, largest cities.

## 2026-12-12 SEO pass (Claude)
- Owner flagged the latest Short (Titanic Lifeboats) getting almost no impressions; the inventions Shorts are doing best so far (qualitative only; numbers stay private).
- Snippet-only refresh applied to 46 uploaded videos (all OK): 12-20 tags each incl. vidIQ-checked terms, hashtags on every description, keyword-first titles for Lifeboats and two bar race Shorts, fixed "#1" being parsed as a hashtag in the buildings descriptions.
- Not changed: schedules, videos, thumbnails.

## 2026-12-13: X6 batch scheduled (new production rules)
- Four Shorts made under the new rules (unique shot every 1-5 s, phrase-synced cuts, digit captions, spoken follow line), QC'd frame by frame, owner-approved:
  Tsar Bomba (Dec 15 12:00 CT), Cannae (Dec 18 19:00 CT), Lake Nyos (Jan 2 12:00 CT), Radium Girls (Jan 6 12:00 CT). YouTube and TikTok at the same times.
- Lake Nyos re-cut at $0 to open on the eruption; owner made the hook gate a standing rule (decisions/0012).
- Spend ≈ $13.3 (BUDGET.md). Media on media-p8 (S-N1..S-N4).
- Next: watch first-48 h results of these four vs the older style; trend watch runs every 2 days.

## 2026-12-13: hook-gate audit of all scheduled Shorts
- Checked the first 2 s of all 33 unposted Shorts against the new hook gate. 6 failed and were re-cut from their own clips
  (Pompeii casts, Apollo 13 quote, LM lifeboat, Mariana, Mariana life, Titanic violin). Replacements uploaded at the same
  times (slugs *-h); old versions set private; TikTok posts re-pointed. Duct-tape recut rejected (smiling faces under
  "being poisoned"), original kept. Cost ≈ $0.25 foley. Script: production/hookfix/recut_hooks.py.

## 2026-12-28: weekly review (Claude)
- **Review:** [reviews/2026-12-28-weekly.md](reviews/2026-12-28-weekly.md). Competitor section appended to research/competitor-watch.md; experiment verdicts in experiments/E-competitor-learnings.md; playbook additions in production/playbook/hooks-and-thumbnails.md (paradox claim first, no dead frames, quality bar for the engine, 2 uploads a day max).
- **Findings:** MTN1 flopped at 7 d. BRACH1 had the fastest start on the channel (early read; judge at 72 h, Dec 30 20:00Z). The physics-framed Apollo turnaround Short beat its Apollo siblings. History stays far below science.
- **Next:** GYM1 (Dec 29 20:00Z) and JELLY1 (Dec 31 20:00Z) are scheduled. Then judge BRACH1 at 72 h. If it holds, start proposal A (fired vs dropped bullet) after re-running the gates.
- **Owner:** Studio screenshots (BRACH1, MTN1, Apollo turnaround, GYM1) and a decision on the queue recommendation. Claude did not change the queue.
- **Spend:** $0 this week.

## 2026-12-29: trend watch (Claude)
- **File:** [research/2026-12-29-trend-watch.md](research/2026-12-29-trend-watch.md). Breakout lanes this week: 30 s inside-the-body questions (2–21M on small channels, low like rates) and "you invent it" object chains (2–10M).
- **New $0 proposals, ranked (none started):** 1. Onions make tear gas only when cut; 2. Tattoos last because cells eat the ink (needs a benchmark against the 43M/41M references); 3. Popcorn jumps on a starch leg; 4. Bee stinger keeps stinging without the bee (benchmark risk vs Zack). All pass the 1M+ and traction-freshness gates as of Dec 29; re-run freshness the day before production.
- **Spend:** $0. vidIQ: 10 credits from the free daily claim.

## 2026-12-30: owner decision
Owner: keep going until Jan 12. One $0 science Short per day (daily routine). Hard review on 2027-01-12: if no Short has passed 10K views, stop or change format completely. No number predictions in owner updates; report actuals only.
## 2026-12-31: trend watch (Claude)
- [research/2026-12-31-trend-watch.md](research/2026-12-31-trend-watch.md): body questions became a volume game (7–14M hits beside sub-5K misses); paradox titles earn far higher like rates. Ranked $0 ideas (none started): 1. You breathe out the fat you lose; 2. The Moon does spin (tidal locking); 3. Goosebumps' muscle has a second job; 4. Tattoos (carried over, benchmark risk now confirmed). Knuckles on hold (re-check Jan 2); popcorn and bee dropped (macro organic CG).
- Spend: $0. vidIQ: 10 credits from the free daily claim. Re-run freshness the day before production.
## 2027-01-01: trend watch, light (Claude)
- [research/2027-01-01-trend-watch.md](research/2027-01-01-trend-watch.md): a space-station Short hit 27M in 4 days; copy farms now clone titles within hours. Carry-overs re-checked: goosebumps passes (retitled), tattoos formally pass but our relay angle is taken (reserve), knuckles pass but stay on hold. Ranked $0 builds for Jan 2–5 (none started): 1. The Sun isn't yellow (space sim); 2. Your eye sees the world upside down (optics sim + retina micrograph); 3. Goosebumps are useless, their muscle isn't.
- Spend: $0. vidIQ: 15 credits from the free daily claim. Re-run freshness and the exact-title check the day before production.
