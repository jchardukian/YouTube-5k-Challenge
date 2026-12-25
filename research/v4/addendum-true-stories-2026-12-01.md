# Addendum: Zelva-style true-story channel vs the other candidates (2026-12-01)

Independent evaluation. All numbers below were fetched from youtube.com today unless marked otherwise.

## 1. Zelva (@zelvastudio): verified
| Measure | Value |
|---|---|
| Subscribers | 31.4K |
| Total views | 9,941,863 |
| Joined | Apr 9 2026 (repurposed-channel flag: first upload about 7 months later) |
| Shorts | 13: 2.7M, 2.1M, 1.4M, 910K, 799K, 727K, 670K, 415K, 120K, 99K, 91K, 47K, 38K |
| Median / mean / min | **670K / 778K / 38K** for the 13 Shorts. The scan agent's figure of 543K median includes the long video |
| Newest uploads | 91K, 670K, 799K, 47K: still strong, with no collapse |

The subscriber trajectory in the brief comes from vidIQ (not independently re-derived). It is consistent with today's 31.4K against 30.3K on Nov 30.

**Verdict:** genuinely repeatable within this channel (9 of 13 Shorts above 99K). It is still one channel.

## 2. The niche (14 channels): [history-channels-2026-12-01.md](history-channels-2026-12-01.md)
**Strong new entrants:**

| Channel | Subscribers | Median views |
|---|---|---|
| maplore568 | 111K | 1.1M |
| TheLastLineDive | 25K | 438K |
| Zelva | 31K | — |

**Most small entrants stall:** UntoldWorld, TalesBeforeUs and UntoldChapterFiles have medians of 85 to 1K. The median across the 8 new entrants is about 13K. That is comparable to the what-if format (31K) but with a much higher ceiling.

**Weak subscriber conversion is common:** WobbleWorks55 has 1.5M views but 347 subs; thewarwolf has 6.3M views but 1.4K subs.

**Copying is fast:** at least 5 uploads reused Zelva's exact title within days. Photoreal AI-still channels are crowded and have weaker medians. Zelva's editorial-cartoon look is rare, and that is the gap.

**Benchmarks show the ceiling:** HeyHistorically (1.67M subs, median 4.2M) and Thehistorygirlyt (109K subs, median 715K).

## 3. Trey's prompt and the independent test
- **Not read:** X, theindependentai.com and zelva.tv are blocked from this environment.
- **Found by search:** an open-source repo, **celshorts** (github.com/BaselAshraf81/celshorts), describes itself as based on @treyscalez's prompt. It is Python + Pillow + numpy + ffmpeg, inking every frame in code. That is the same family as our engine, so it would not speed us up materially.
- **Not attached:** I did not attach that repository to this session, because it is outside the session's repository scope.
- **Owner action, optional:** add celshorts to the session if you want its prompt studied in detail.

## 4. Production test: same original script, two methods
**Script:** "The man who invented the microwave was reportedly paid $2 for it" (Percy Spencer, Raytheon, 1945).

**Fact basis**, widely reported: the melted candy bar, the popcorn test, the 1947 Radarange at about 6 ft and about 750 lb, and the $2 patent bonus (worded "reportedly", because it rests on family and press accounts).

| | **Hybrid 2.5D** (`h1-microwave-hybrid.mp4`) | **Fully coded** (`h1-microwave-code.mp4`) |
|---|---|---|
| Look | Textured editorial illustration, expressive faces, cinematic framing | Flat big-head cartoon; reads like a children's explainer |
| Character consistency | Same face in all 6 scenes, from one reference image | Perfect, but generic |
| Motion | Background and character on separate layers (parallax), push and pan, breathing and sway, code-drawn popcorn, camera shake, flash cuts, film grain | Simple character motion and code particles |
| Incremental cost | About $1.04 (13 nano-banana-2 images at about 8¢) + 6 background-removal calls (a few cents). **About $1.10 per Short.** Optimised (no clean background plates) about $0.60 | **$0** |
| Render time (4-core CPU) | 433 s for 41 s | 85 s for 41 s |
| Development time | About 2 h, including the reusable `hist_hybrid.py` | About 30 min, reusing `arena.py` |
| Manual steps per Short | Fact-check sign-off only; script, images, animation, audio and captions are automated | Same |
| Voice | Free Kokoro placeholder. ElevenLabs would improve narration, but its key is not in this environment | Same |

**Winner: hybrid 2.5D.** It is clearly better on quality, and the owner values quality over the cheapest cost. The Day One method was not repeated: its rig is the coded method's style, and reviewers scored it 6/10 on picture.

## 5. Scores (weights as in the brief; my ratings)
| Criterion (weight) | **True stories, hybrid 2.5D** | What-if survival series | 100-player competition | Big Willy / Day One concept |
|---|---|---|---|---|
| Viral (15%) | 8.5 | 8 | 6.5 | 6 |
| Repeatable demand (15%) | 8 | 8 | 4.5 | 5 |
| Subscriber conversion (10%) | 6 | 8.5 | 5 | 5 |
| Automation (15%) | 8 | 8 | 8.5 | 6 |
| Visual / entertainment (10%) | 8.5 | 7 | 6.5 | 5 |
| Monetization (10%) | 8 | 7 | 6 | 6 |
| Cost (10%) | 8 | 9 | 9.5 | 4 |
| Speed to launch (5%) | 8.5 | 8 | 9 | 6 |
| Long-form (5%) | 9 | 9 | 6 | 6 |
| Scalability (5%) | 8.5 | 8 | 7 | 5 |
| **Weighted** | **8.0** | **8.0** | **6.7** | **5.4** |

**ChatGPT's ratings are too high:**
- **True stories: 9.1 → 8.0.** Subscriber conversion is weak across the niche, the format is cloned quickly, and most entrants stall.
- **Competition: 8.6 → 6.7.** New "100 players" channels have medians of 1–3K.
- **Day One / Big Willy: 7.9 → 5.4.** The self-improvement niche is hit-driven, and its production costs and quality are both unsolved.

**Neither leader reaches 8.5 on evidence.** The tie breaks toward true stories:
- There is a working, high-quality prototype today.
- No cross-episode character consistency is needed.
- It is evergreen and suits long-form.
- It is advertiser-friendly (avoid gore and graphic violence).
- It has the highest ceiling (benchmarks with 100K to 1.67M subscribers).

## 6. Recommendation: Option C, pivot to "unbelievable true stories" (hybrid 2.5D), gated by a 14-day test
- **Keep:**
  - the audio stack (Kokoro / ElevenLabs, score, sound effects, loudness);
  - captions;
  - `hist_hybrid.py` and the fal helper;
  - the research.
- **Shelve:** Big Willy, the Day One-style films, and `arena.py` (kept as a cheap fallback).
- **Build next (2–3 days):**
  - a story pipeline: topic list → sourced fact sheet with URLs → script → shot list → images → render;
  - a fact-check gate before rendering;
  - faster rendering;
  - an ElevenLabs voice, if the owner adds the key.
- **Costs:**
  - **Startup:** about $5 of the existing fal credit for 4–5 test Shorts.
  - **Ongoing:** about $0.60–1.10 per Short in images → **$18–33/month at 30 Shorts, $36–66 at 60.** That is above the old $0.50 target, but this is the quality-first choice the owner asked for.
  - **Long-form:** a 5-minute video at about 25 images is about $2–3; a 10-minute video about $4–6.
  - **Fixed:** ElevenLabs within the existing subscription.
- **Test:** 1–2 Shorts a day for 14 days, publishing only with owner approval. Go/no-go criteria are as in the main evaluation:
  - median ≥ 3K views;
  - at least 60% of viewers choose to watch rather than swipe away;
  - average share of each Short watched ≥ 70%;
  - at least 2 subscribers per 1,000 views;
  - at least 5 of 20 above 10K.
- **Risks:**
  - historical accuracy, so every claim is sourced;
  - fast copycats;
  - weak subscriber conversion: counter with a recognisable narrator voice and art style, plus "Part 2" hooks on the biggest stories;
  - YouTube's inauthentic-content rule: every Short needs a new story and new art.
