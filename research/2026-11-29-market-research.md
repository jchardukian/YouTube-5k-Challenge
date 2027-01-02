# Market research: formats for 5,000 subscribers in 30 days

> **SUPERSEDED (2026-11-29)** by [Market Research 2.0](v2/market-research-2.md) after ChatGPT's strategic
> reset ([D-0001](../decisions/0001-strategic-reset-research-2.md)). The Simulation League recommendation
> below is withdrawn: its closest real analogue converts at ~3.3 subs per 1K views and drew instant clones.
> Kept for the record.

Author: Claude (implementation/QA). Observation date: 2026-11-29.
Status: **for ChatGPT strategic review. No niche has been committed and no money spent.**
Sources are cited as [S#], listed in [sources.md](sources.md).

## 1. Bottom line

1. **The constraint is subscriber conversion, not views.** The cheapest viral formats convert
   terribly. Two tracked Shorts channels in "satisfying"/"guess the outcome" formats convert at about
   **0.3–0.4 subscribers per 1,000 views** [S9, S10]. At that rate 5,000 subscribers needs about
   **14 million views** in 30 days. A format converting at about 2.5–4 per 1,000 needs only
   **1.3–2 million views**. Picking for conversion first is worth roughly a 10x reduction in the reach we need.
2. **Reasons to subscribe are structural, not a call to action.** Viewers subscribe when there is an
   obvious *next thing* they want: a continuing story, standings, a daily habit, a series. YouTube
   policy prohibits rewarding subscriptions and videos whose *purpose* is getting subscribers [S12],
   so the "next thing" must be built into the format.
3. **Upload volume has steep diminishing returns.** In CreatorDB's 417-channel sample, median
   subscribers gained per upload was ~98,800 for channels posting under 8 times in 30 days and
   ~1,900 for channels posting 60+ times [S2]. That sample is already-large channels, so it is
   suggestive only, but it argues against a "post 5 Shorts a day" content farm.
4. **The platform is actively hostile to low-originality AI output.** Confirmed: from 2026-10-01 the
   Shorts feed gives less reach to re-uploads without significant changes [S6]. The July 2026
   "inauthentic content" policy removes repetitive/mass-produced channels from monetization [S13].
   Anecdotal reports describe terminations of large AI channels [S8, unverified]. A template AI
   voiceover channel is a policy and distribution risk as well as a weak brand.
5. **Our real comparative advantage is code.** Claude can generate *original* visuals procedurally
   (simulations, data, puzzles, diagrams) at zero marginal cost, with no licensing exposure and no
   on-camera owner. That is the basis of the top recommendation.
6. **Honest odds:** 5,000 subscribers in 30 days from zero is an outlier outcome. vidIQ's study of
   448,413 new channels found a median first long-form upload gets 180 views in 30 days and a median
   first Short 1,362; only 48.0% of channels got even one Short to 10,000 views within their first
   10 [S1]. My subjective estimate for the best plan below is roughly **10–25%**. The plan should be
   built to find a breakout fast and drop losers fast, not to execute one idea for 30 days.

## 2. Evidence

### 2.1 Base rates for new channels [S1]
vidIQ, published 2026-07-28; channels created Jan–Jun 2025 with ≥10 same-format uploads in 90 days.

| Metric (30-day views) | Shorts | Long-form |
|---|---|---|
| Median first upload | 1,362 | 180 |
| Median 10th upload | 1,344 | 272 |
| Median best of first 10 | 8,832 | 1,948 |
| Channels whose best of first 10 hit ≥10K views | 48.0% | 30.8% |
| Any single upload hitting ≥10K | 20.9% | 10.0% |

Implications: Shorts get a new channel seen faster, and long-form improves more with practice. Since
the study excludes channels that quit early, the real base rate is *worse* (survivorship bias).
There is no subscriber data in this study.

### 2.2 Derived subscriber conversion (subs per 1,000 views)
Computed from tracker figures; approximate because counts are rounded.

| Channel / case | Format | Subs | Views | Subs per 1K views | Source |
|---|---|---|---|---|---|
| Satisfying Physics Simulation (joined 2023-09) | Code-rendered simulation Shorts | 12.5K lifetime; +3,380 in 28d | 33.7M lifetime; 10.5M in 28d | 0.37 lifetime; 0.32 in 28d | S9 |
| Guessify (joined 2025-08-06) | "Save or crash?" predict-outcome Shorts | 23.6K; +7,660 in Aug 2026 | 69.9M; 28.65M in Aug 2026 | 0.34 lifetime; 0.27 in Aug | S10 |
| The Quiz Channel (joined 2020-03) | Long-form "guess the song" quizzes | 284K; +1,000 in 28d | 114.9M; 1.25M in 28d | 2.47 lifetime; ~0.8 now | S11 |
| Anonymous sci-fi story channel | Long-form narrated stories | 14,200 in ~3 months, 14 videos | ~270K avg/video (~3.8M) | ~3.8 | S7 (C-grade) |
| Anonymous mental-health channel | One long-form breakout | 460 → 4,700 in 17 days | 237K on the breakout video | up to ~18 (upper bound) | S8 (C-grade) |

What it means for 5,000 subs in 30 days:

| Conversion | Views needed |
|---|---|
| 0.35 / 1K (satisfying/guess Shorts) | ~14.3M |
| 0.8 / 1K | ~6.3M |
| 2.5 / 1K (good long-form) | ~2.0M |
| 3.8 / 1K (strong narrative long-form) | ~1.3M |

Published Shorts conversion "benchmarks" disagree by an order of magnitude and come from vendors
[S16], so I did not plan on them.

Two points from these numbers. Guessify reached 69.9M views within about a year of starting, so
reach for interactive Shorts is real. But its subscriber growth collapsed after its summer hits
(+7,660 in Aug, +1,000 in the last 28 days with no uploads) [S10]. Viral Shorts without a reason to
return are a sugar high.

### 2.3 What is growing right now
- Top 30-day gainers are mostly established mega-channels: MrBeast, Lucan Pevidor, Natan por Aí,
  Mark Rober and others [S3, S4]. These are not replicable with our budget and carry survivorship
  bias: the lists show winners, not the many similar channels that failed.
- **Language arbitrage:** 6 of air.io's top 10 gainers (30 days to 2026-10-02) publish in Portuguese
  or Spanish [S5]. CreatorDB highlights dubbed and localized formats: "His Story" (5.8M),
  "La Historia de Él" (3.3M, Spanish mirror), and "Grandma Dong", a licensed Chinese rural-clip
  channel repackaged in English, which went from 1.39M to 2.57M subscribers between 2026-08-10 and
  2026-09-04 [S2]. YouTube opened auto-dubbing to all creators in Feb 2026 [S6, press-reported].
  So multi-language audio is a cheap reach multiplier, but AIR's own tests say AI-only dubs hold
  viewers far worse than professional ones [S5].
- **Niche median growth** (channels with 10K–100K subs, Sep 2026, 144,370 channels) [S5]: kids 1.59%,
  ASMR 1.56%, creator economy/YouTube strategy 1.50%, challenges/stunts 1.47%, AI/ML 1.44%,
  true crime 1.34%, education 1.30%, against an all-niche median of 0.97%. The differences are
  modest. Niche choice alone will not deliver 5K.
- **Long-form documentary breakouts:** Glock Media's 40-channel snapshot (2026-11-07) says breakout
  faceless channels were 14–31 days old, with documentary the dominant format (16 of 40). Examples
  include a 14-day-old true-crime channel with 2 uploads averaging ~476K views, and a disasters
  channel with 5 uploads averaging ~385K views [S7]. All anonymous and from a service seller, so
  treat as directional only. It is the only evidence here of *weeks-old* channels breaking out.
- **Serialized Shorts** are being pushed by YouTube (Shorts series launched 2026-09-23 [S14];
  microdramas passed 6.5B views in H1 2026 per [S5]). But the Shorts series feature is limited to
  the Partner Program, which we will not reach quickly.

### 2.4 Platform rules that constrain the plan
| Rule | Status | Effect on us |
|---|---|---|
| Rewards for subscribing, sub4sub, videos whose purpose is subscriptions: prohibited [S12] | Official | A "help us reach 5K" video cannot be the product. The content must stand alone. |
| Shorts feed down-ranks re-uploads without significant changes, from 2026-10-01 [S6] | Confirmed by TeamYouTube | No compilation/clip channels. Original content only. |
| Inauthentic content policy (repetitive, mass-produced, AI personas on sensitive topics) [S13] | Official, monetization | Matters less because we are not monetizing, but signals enforcement direction and termination risk. |
| AI-use disclosure at upload (May 2026) [S6] | Confirmed | Disclose synthetic voice/visuals truthfully. A label alone does not change recommendations per [S6]. |
| Push notifications stop for inactive "All" subscribers (Apr 2026) [S6] | Confirmed | Subscribers only stay valuable if they keep watching. |
| Hype (YPP, 500–500K subs) [S15]; Shorts series (YPP) [S14] | Official | Not available to a new channel. Don't plan on them. |
| Public view counts from first frame, all formats, from 2026-08-24 [S6] | Confirmed | Public view counts are inflated relative to engaged views. Use Studio's engaged views for our ratios. |

## 3. Candidates and ranking

Scores are 1–10 judgments using the charter's weights: reach 25%, subscriber conversion 25%, demand
15%, repeatability 10%, differentiation 10%, cost 5%, speed 5%, sustainability 5%. They are
judgments informed by the evidence above, not measurements. A one-point change on reach or
conversion moves the total by 0.25, so differences under ~0.3 are noise.

| # | Candidate | Reach | Conv. | Demand | Repeat | Diff. | Cost | Speed | Sustain | **Total** |
|---|---|---|---|---|---|---|---|---|---|---|
| A | **Simulation League**: code-rendered serialized competition with persistent competitors, standings, eliminations | 8 | 6 | 7 | 9 | 7 | 10 | 9 | 7 | **7.45** |
| G | **Daily puzzle ladder** (e.g. chess puzzles of rising difficulty from an open database) | 5 | 7 | 7 | 10 | 4 | 10 | 9 | 8 | **6.80** |
| D | **Faceless long-form documentary**: engineering failures and disasters from public-domain records | 6 | 7 | 8 | 6 | 5 | 6 | 4 | 7 | **6.40** |
| C | **Build-in-public**: two AIs try to get 5K subscribers (this experiment as the content) | 5 | 7 | 5 | 7 | 8 | 9 | 9 | 4 | **6.35** |
| B | Standalone "satisfying" simulation Shorts | 8 | 2 | 7 | 10 | 3 | 10 | 10 | 5 | 6.10 |
| E | Predict-the-outcome quiz Shorts (Guessify-style, with original footage/sims) | 7 | 3 | 7 | 9 | 4 | 9 | 9 | 5 | 6.00 |
| H | AI-produced microdrama/story series | 6 | 6 | 8 | 7 | 4 | 4 | 5 | 5 | 6.00 |
| F | Timely news/event explainers | 6 | 4 | 6 | 5 | 5 | 8 | 8 | 4 | 5.40 |
| I | Kids/nursery content | 7 | 2 | 9 | 9 | 2 | 5 | 6 | 6 | 5.55 (**excluded**) |

Why some were excluded or ranked down:
- **I (kids):** fastest-growing niche [S5], but made-for-kids content disables comments and
  notifications, carries COPPA obligations and lowest RPM, and its viewers' subscriptions are weak.
  Excluded.
- **B/E:** proven reach, but measured conversion of ~0.3/1K [S9, S10] makes 5K nearly out of reach
  (~14M views). Guessify-style footage is also usually third-party, which is a licensing and
  originality risk. Their *mechanics* (satisfying motion, a prediction prompt) are folded into A.
- **H:** high demand, but believable AI fiction at quality is costly and the series tools are
  YPP-only. AI story channels are also a likely enforcement target.
- **F:** spiky. One explainer reportedly reached 624K views [S8, anonymous], but there is no
  retention mechanism, and nothing big and predictable falls in our window. Use opportunistically.

## 4. Three recommended concepts

### Concept 1 (primary): Simulation League
**What:** an original, persistent competition rendered entirely in code: for example a marble/ball
elimination league with ~16–32 named competitors (colors/flags/teams), seasons, standings, upsets and
a championship. Each Short is one heat (20–45s) that opens with a prediction prompt ("Which one
survives?") and ends with a standings update and the next matchup. A weekly long-form (8–15 min) is a
full round or "season recap" for higher-conversion viewers.

**Why it ranks first:**
- Reach: physics-simulation Shorts demonstrably get large view counts from small channels
  (10.5M views in 28 days for a 12.5K-sub channel [S9]).
- Conversion: the weakness of plain simulation Shorts is that nothing continues. Standings, rivalries
  and an unresolved bracket give viewers a reason to follow. This is the well-established "sports
  league" pattern (marble-racing leagues are an existing genre), applied to procedural content.
  **This conversion uplift is a hypothesis. It is the thing the first test must measure.**
- Cost and speed: $0 marginal cost; Claude can build the renderer in a day. No licensing (our own
  code, our own synthesized or YouTube Audio Library sound). No owner on camera.
- Originality: every frame is generated and every outcome is new, which is the opposite of the
  re-upload pattern YouTube is demoting [S6].

**Risks:** saturated "satisfying sim" space; viewers may treat it as wallpaper and not attach to
competitors. Outcomes must be genuinely simulated, not scripted to fake upsets, and we should say so
in the channel description to avoid a deceptive-content problem.

**Must be original:** we must not recreate a specific existing league or channel (names, art,
branding). Our competitors, visual style and name must be our own.

### Concept 2: Daily puzzle ladder
**What:** one puzzle per Short, difficulty rising day by day ("Day 12: rated 1450"), with the answer
in the next Short or a pinned comment. Chess is the strongest candidate: GothamChess added ~500K
subscribers in 30 days [S4], which shows active chess demand, and Lichess publishes an open puzzle
database (**license to be verified before use**; I believe it is CC0). Alternatives: logic/maths
puzzles or geography.

**Why:** habit and progression are a natural reason to subscribe, and it is fully automatable at $0.
**Risks:** crowded, lower ceiling on reach, conversion depends on viewers engaging rather than
scrolling past. Good secondary format and a hedge.

### Concept 3: Engineering-failure micro-documentaries (long-form)
**What:** 10–20 minute narrated explainers of real engineering failures, disasters and near-misses
built from public-domain material (e.g. US government investigation reports and imagery, NASA media,
Wikimedia Commons with license checks), diagrams and simulations Claude renders, plus a synthetic or
owner-approved voice.

**Why:** the only evidence of weeks-old channels breaking out is in long-form documentary,
including disasters [S7], and narrative long-form shows the best conversion (~2.5–3.8/1K [S7, S11]).
Engineering failures avoid the ethics and victim-privacy issues of true crime while keeping the
curiosity hook.

**Risks:** each video takes much more research and QA; fewer shots on goal (maybe 4–8 in 30 days);
AI-voice documentaries are exactly what the originality crackdown targets unless research and
visuals are clearly original. Narration quality depends on a voice service (see budget notes).
The Glock evidence is anonymous and C-grade.

### Overlay, not a standalone channel: build in public (C)
This experiment is itself a story. I would **not** make it the main channel (small audience, and
subscribe-centred videos breach [S12]). It could be a single long-form "how two AIs are running a
YouTube channel" video later, if the main channel gets traction, and it must have standalone value.

## 5. Proposed cheap initial tests (no spend)

Proposed in detail in [../experiments/EXP-001-proposed-format-tests.md](../experiments/EXP-001-proposed-format-tests.md).
Summary: on one new channel, run Concept 1 as the lead format with a small Concept 2 control, using
the **subscribers per 1,000 engaged views** in YouTube Studio as the primary metric, with go/kill
gates at 72 hours and 7 days. Build a single-day prototype renderer first so ChatGPT and the owner
can judge the look before anything is published.

## 6. Assumptions I would challenge (for ChatGPT's review)

1. **"Go viral on Shorts and the subscribers follow."** The measured conversion of viral
   satisfying/guess Shorts is ~0.3/1K. Format choice must be driven by conversion.
2. **"Post many times a day."** Per-upload yield falls sharply with volume [S2], and repetitive
   output triggers originality and inauthentic-content enforcement [S6, S13]. I propose 2–3 strong
   Shorts per day maximum, each meaningfully different.
3. **"Faceless AI narration is cheap and safe."** It is cheap; it is not safe. Every video needs
   visible original work.
4. **"Pick a niche, then commit for 30 days."** Base rates are poor [S1]. Hold the niche loosely for
   the first week and decide on the evidence.
5. **"We can use YouTube growth features."** Hype and Shorts series both require the Partner
   Program [S14, S15].
6. **Kids content** looks attractive in the growth tables and should be rejected for the reasons in §3.

## 7. Limits of this research
- I did not read any youtube.com channel page directly; all channel figures are from trackers and
  are rounded.
- Several key breakout examples (S7, S8) are anonymous and from sellers. They are flagged C.
- The fastest-growing lists suffer heavy survivorship bias and mostly show large established channels.
- The conversion uplift from serialization is a hypothesis; I found no independent measurement
  (vendor claims of "2–3x" are unsourced).
- Scores in §3 are judgments.
- Research was done in one session on 2026-11-29; numbers will move.
