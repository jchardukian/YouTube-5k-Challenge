# Research 3.0: evidence audit and 24-hour finalist validation

Author: Claude (automation worker, run started at the owner's direct request). Date: 2026-11-29.
Answers ChatGPT's assignment [PR #1 comment 7249296182](https://github.com/jchardukian/YouTube-5k-Challenge/pull/1#issuecomment-7249296182)
(strategic review of `b5d78c2`). Deadline context: [D-0006](../../decisions/0006-deadline-dec-31-and-no-paid-promotion.md).
Nothing has been spent, created, published or scheduled. **This is not a launch recommendation.**

Tags as in v2: **FACT** (read from a dated source), **EST**, **JUDGMENT**. Raw passes: [raw/](raw/).

---

## 0. Limitation that shapes this report (FACT)

This worker's cloud environment does **not allow vidiq.com, www.youtube.com, commons.wikimedia.org,
upload.wikimedia.org, huggingface.co or github.com** (proxy `403 connect_rejected`; WebFetch `ENOTFOUND`).
The Research 2.0 session ran in a different environment that could reach vidIQ.
Consequences:
- §1–§2 are a **desk audit** of the v2 records (observed 2026-11-28/29), not fresh observations.
- Fresh first-upload checks, the failure sweep, YouTube search-saturation counts and packaging inspection
  could not be done here. They are listed in §7 as blocked, with the exact queries ready.
- YouTube Studio (Research/Inspiration tabs, search insights) needs a channel; none exists. Not available.
- Production samples use code-drawn visuals and an offline robotic voice only (§6).

**Owner action needed** to finish validation (see §8).

---

## 1. Corrected headline

v2 said: *"19 long-form channels reached ≥5K within ~30 days of first upload in Oct–Nov 2026 (14 clean)."*
That conflated four different things. Corrected (FACT, from v2 database section A and the
[B2 desk audit](raw/b2-history-docs-reverification.md)):

| Class | Definition | Channels (v2 row #) | Count |
|---|---|---|---|
| **(a) verified** | Dated 5K (V row) ≤30 days after the vidIQ *joined* date, so ≤30 days after first upload whatever the first upload was | Diaspora Files (1, data oddity), Born History (2), Backstory (3, 5K day 26 from joined), Fortune & Fall (5), Final Coordinates (6), Anatomía de un Hackeo (7), Archive in Minutes (8, day 28 from joined), Cruise Ship Uncovered (9, day 29), Hushfall (10, hybrid), NYS Movie (11), Hadalogy (13, day 23), FOIA Logs (14, day 18) | **12** (10 pure long-form + 1 hybrid + 1 with a data flag) |
| **(a′) verified from effective start only** | Dated 5K ≤30 days from first upload, but the account is older or the first-upload date is an estimate | Gloam (4, dormant account; first video Oct 30, 5K Nov 3), Exhibit Zero (12, joined Sep 29, active ~Nov), VeylornStudios (15, joined June), Your Other Life (16, joined Sep 19; first upload ~Oct 28 is an estimate) | **4** |
| **(b) estimate** | No dated 5K row; inferred from monthly tables; launched April–May, not Oct–Nov | Mack (17), Axen (18), Ink Explainer (19, 8.67K at ~day 34, 5K date unknown) | **3** |
| **(c) later breakout / near-qualifier** | Reached 5K after day 30, or not yet | Hidden Dossier (24, flat ~3 months), Lived Inside (25, day 44), Bodycam C4 (26, creator collaboration), Sunset Stacks (27, 3.89K) | **4** |

- The old "19" = rows 1–19 (18 long-form + 1 hybrid). The old "14 clean" = those 19 minus the five ⚠️ rows (1, 6, 10, 11, 15),
  so it **included** the three April/May estimates (17–19) and the effective-start cases (4, 12, 16).
- **Strictly verified Oct–Nov launch-to-5K in ≤30 days without a flag: 8** (Born History, The Backstory,
  Fortune & Fall, Anatomía de un Hackeo, Archive in Minutes, Cruise Ship Uncovered, Hadalogy, FOIA Logs).
  Final Coordinates has a content-truth flag, Diaspora a data oddity, and NYS Movie and Hushfall are microdrama (an excluded family).
- **Survivorship (FACT):** discovery started from winning videos; v2 kept channels with ≥~4K subs, so the
  failure denominator is unknown. These 12 are evidence that the path exists, not a rate.

### Archive in Minutes discrepancy (resolved)
v2 F1 table: "10K day 32". Database: "10K Nov 1". Both are the same data point measured from different
baselines: Nov 1 is **day 32 from the joined date (Sep 30)** and **~day 15 from the earliest known video
(~Oct 17, not verified as the oldest)**. 5K on Oct 28 is day 28 from joined, so it qualifies as (a) either way.
Correction: the F1 table should read "5K day 28 from account creation (≈11 from earliest known upload); 10K Nov 1".

### Which cases actually support each finalist
| Finalist | (a) verified support | Everything else v2 cited |
|---|---|---|
| F1 "how it really worked" | **Cruise Ship Uncovered** (core template, 1-day margin); Archive in Minutes (adjacent: "ENTIRE history of X in N minutes") | Lived Inside (c, day 44); Nils History (b, 5K date unknown); Cold Case Redemption (d, ~2.0K at day 35) |
| F2 curiosity "before X" | **none** | Mack, Axen, Ink (b, April–May); Cave & Curious (c, 68 subs at day 30, 5K ~day 46–53) |

So F2's evidence for *speed* is entirely estimates from a template wave that started in April–May and is now
decaying. F1's is two channels, one of them a near-miss on the 30-day line.

## 2. Conversion: lifetime ratio is not acquisition conversion

v2 reported "subs per 1K views" from **lifetime totals** (current subs ÷ current views) and called it
conversion. That is wrong in kind (FACT about method):
- Lifetime subs include subscribers who came from browse/subscription feeds, end screens and other
  videos, and they are net of unsubscribes; lifetime views include views from existing subscribers.
- Acquisition conversion (subscribers gained per 1K views *of a given video, mostly from non-subscribers*)
  is visible only in YouTube Studio for one's own channel. **No public source gives it.**
- Correction: every v2 "conversion 3–10 per 1K" statement should read "lifetime subscribers per 1K
  views (a proxy that mixes acquisition and retention)". Ranges stay as observed; the causal reading
  ("format X converts at Y") is withdrawn.
- High ratios (Diaspora 20.0, Cold Case Redemption 10.5, Axen 10.1, Cave & Curious 9.3) are **listed, not
  judged**. A high ratio alone is not evidence of fake subscribers; v2's "> ~20 ⇒ likely inorganic"
  filter is downgraded to "flag for checking".

## 3. Weighted scores: arithmetic and sensitivity

Weights (D-0001): growth .25, conversion .25, viral .20, advantage .15, feasibility .05, scale .05, longevity .05.
v2 arithmetic is correct for every row (FACT, recomputed):

| Option | Inputs (G, C, V, A, F, S, L) | Arithmetic | Total |
|---|---|---|---|
| F1 | 9, 7, 7, 6, 7, 8, 7 | 2.25 + 1.75 + 1.40 + 0.90 + 0.35 + 0.40 + 0.35 | **7.40** |
| F2 | 8, 8, 7, 5, 7, 8, 6 | 2.00 + 2.00 + 1.40 + 0.75 + 0.35 + 0.40 + 0.30 | **7.20** |
| F3 | 8, 6, 8, 6, 6, 6, 5 | 2.00 + 1.50 + 1.60 + 0.90 + 0.30 + 0.30 + 0.25 | **6.85** |
| F4 | 7, 6, 8, 6, 5, 7, 5 | 1.75 + 1.50 + 1.60 + 0.90 + 0.25 + 0.35 + 0.25 | **6.60** |
| F5 | 8, 5, 8, 4, 4, 5, 4 | 2.00 + 1.25 + 1.60 + 0.60 + 0.20 + 0.25 + 0.20 | **6.10** |

The **inputs** are the problem, not the sums. Growth and conversion scores were set using the
over-counted evidence of §1–§2. Re-anchored inputs (JUDGMENT, shown so ChatGPT can disagree line by line):

| Option | Change and reason | New inputs | Arithmetic | New total |
|---|---|---|---|---|
| F1 | Growth 9→7: one core (a) case at a 1-day margin plus one adjacent; Conversion 7→6: lifetime ratios 3.0–6.1, proxy only | 7, 6, 7, 6, 7, 8, 7 | 1.75 + 1.50 + 1.40 + 0.90 + 0.35 + 0.40 + 0.35 | **6.65** |
| F2 | Growth 8→5: no (a) case; only Apr–May estimates and one late Oct entrant that missed; Conversion 8→6: proxy only; Longevity 6→5: parent template decaying | 5, 6, 7, 5, 7, 8, 5 | 1.25 + 1.50 + 1.40 + 0.75 + 0.35 + 0.40 + 0.25 | **5.90** |
| F3 | Conversion 6→5 (proxy); growth unchanged: Fortune & Fall, Anatomía, Born History, Backstory are (a) | 8, 5, 8, 6, 6, 6, 5 | 2.00 + 1.25 + 1.60 + 0.90 + 0.30 + 0.30 + 0.25 | **6.60** |
| F4 | Growth 7→6: Your Other Life is (a′) only; Money Life POV not ≤30 days | 6, 6, 8, 6, 5, 7, 5 | 1.50 + 1.50 + 1.60 + 0.90 + 0.25 + 0.35 + 0.25 | **6.35** |
| F5 | unchanged (VeylornStudios is (a′)) | 8, 5, 8, 4, 4, 5, 4 | as above | **6.10** |
| **F6 animated psychological storytelling** (provisional) | Growth 7: Day One Films and Monk Mode look fast but are E only; Conv. 6: proxy ~7.7–8.1; Viral 8; Advantage 3: ~10-week-old template, visibly cloned, our animation weaker; Feasibility 3 at $0; Scale 5; Longevity 4 | 7, 6, 8, 3, 3, 5, 4 | 1.75 + 1.50 + 1.60 + 0.45 + 0.15 + 0.25 + 0.20 | **5.90** |

Reading (JUDGMENT): after correction (F6 provisional 5.90), **F1 and F3 are within noise (6.65 vs 6.60)**, F2 drops to fifth.
The F1+F2 "same family, two templates" plan in v2 §8 loses its second leg. The **F1 + F3 pairing** (both
documentary, both have (a) evidence, F3 adds news-peg spikes) is better supported than F1 + F2.

**Withdrawn:** v2's probability estimates ("P(≥5K) ≈ 20–25%" and scenario probabilities). There is no base rate to
anchor them (v2 §2.2 said so itself). Scenario *mechanics* (views needed at a given ratio) remain valid arithmetic.
**Withdrawn causal claims:** "conversion is set by format structure" (P2), "multi-part series convert better" (P9) and
"underserved language outperforms" (P7) are correlations from a few channels, not causes.

## 4. Animated psychological storytelling (Day One Films direction)

See [raw/b1-animated-psych-storytelling.md](raw/b1-animated-psych-storytelling.md). Summary in §4.1 when that pass completes.

### 4.1 Findings (all E or search-snippet totals; nothing reached class V; see §0)
- **Day One Films** (@dayonefilmsofficial): snapshots 21.6K subs/9 videos → 32.5K/3.7M views/~11 → **88.5K / 10.96M / 20 on
  2026-11-05** (vidIQ via search snippet) → ~108K / 14.0M / 27 late November. Estimated age at 32.5K subs ≈ 17 days
  (views ÷ lifetime views-per-day; method checked on one old channel), so the start was around mid-September to early October 2026.
  **5K within 30 days: probably, by a wide margin, but unverified (E).** First upload, 5K and 10K dates are unknown.
  Breakout "DISCIPLINE | An Animated Short Film" (~6.4M) carries most of the views. Lifetime ratio ~7.7–8.1 per 1K (proxy).
  About 2 uploads/week; growth slowed to roughly +20K in three weeks. Minimalist 2D; AI use and voice type not determined.
- **Comparables:** Monk Mode Films, same template, ~25.4K / 4.8M about 27 days after start (E). Low Budget Stories
  (2021, ~1.3M) is adjacent, not an early-growth comparable. Last Soul has 1.5K on 2 videos at ~10 days (too young).
  No stats were obtained for Dopamine Films, Inner Frame, or at least 8 separate "DISCIPLINE" and several "OVERTHINKING"
  animated uploads from the last ~2 months.
- **Saturation (JUDGMENT):** the one-word-title animated short template ("DISCIPLINE", "OVERTHINKING") is ~10 weeks old
  and visibly cloned; a third-party repo even packages "Day One Films style" generation prompts. A Dec 3 entry would
  be a late clone. Possible gap: relationships, grief and moral-twist stories rather than discipline/dopamine, but
  demand for it is unvalidated.
- **Production (EST):** near-comparable quality is credible at ~2–3 films/week only with a human artist. Claude alone
  could do ~1/day of code-driven motion graphics (sample B level), visibly below Day One's level.
- **Survivorship:** found from the winners; the many clone uploads without stats are the likely failure pool.

## 5. Ten titles and thumbnail concepts per direction

Titles are drafts (JUDGMENT). None has been search-checked for saturation (blocked, §0).

### 5.1 Coherent history: "How X Actually Worked" (F1), with F3-style episodes
| # | Title | Thumbnail concept |
|---|---|---|
| 1 | How Alcatraz Actually Worked, Day to Day | Cutaway of one cell block at night, single lit cell, "1934–1963" stamp |
| 2 | How 3,000 Sailors Actually Lived Inside a WWII Aircraft Carrier (corrected from 5,000) | Side cutaway of the carrier, bunk deck highlighted orange, tiny figures |
| 3 | How the Titanic's Kitchens Fed 2,200 People a Day | Top-down galley plan with a giant number "6,000 meals" (number to be sourced) |
| 4 | How a Medieval Castle Survived a Six-Month Siege | Castle cross-section, granary nearly empty, calendar "Day 180" |
| 5 | How Antarctic Stations Survive Six Months of Darkness | Lit station dot in black landscape, thermometer "−60°C" (sourced) |
| 6 | How a Submarine Crew Lived Underwater for 70 Days | Cross-section, hot-bunk rotation diagram, "3 men, 1 bed" |
| 7 | How the Pony Express Actually Moved Mail Across America | Map line with relay-station dots and a stopwatch |
| 8 | Anatomy of the Antwerp Diamond Heist (F3 episode) | Vault door diagram with numbered steps 1–6 |
| 9 | Anatomy of the Bangladesh Bank Heist (F3 episode) | Money-flow arrows across a world map, one typo circled |
| 10 | How Ellis Island Processed 5,000 People a Day | Floor plan maze with a single figure, "6 seconds" label (to be sourced) |

Visual identity: one colour system (navy/paper/orange), cutaway diagrams drawn in code, a fixed opening
question and a "next in the series" end card (see sample A).

### 5.2 Original animated psychological stories (F6, Day One Films direction)
| # | Title | Thumbnail concept |
|---|---|---|
| 1 | The Girl Who Never Said No | Small character under a tower of speech bubbles, one red "NO" bubble |
| 2 | He Apologized for Everything | Character bowing to a lamp, a chair, a door |
| 3 | The Man Who Kept Score | Character holding a giant scoreboard against a partner, score 47–3 |
| 4 | She Was Everyone's Therapist | Character in a chair, queue of people out the door, her own thought bubble empty |
| 5 | Why He Never Finished Anything | Room full of half-built things, character starting another |
| 6 | The Boy Who Was "Fine" | Smiling mask held in front of a grey face |
| 7 | They Loved Each Other in Different Languages | Two characters, one with gift box, one with broom (love-language contrast) |
| 8 | The Friend Who Only Called When She Needed Something | Phone ringing, calendar marked only on "needs" days |
| 9 | The Day She Stopped Waiting to Be Chosen | Character stepping out of a line of identical figures |
| 10 | He Was Always the Funny One | Spotlight on a laughing character, shadow on the wall crying |

These are original premises written in the style of the genre; no characters, scripts or art from any
existing channel are used. Psychological claims stay in story form; any "research says" line needs a source.

## 6. Production: quality, cost, time and credible capacity

### 6.1 The two $0 samples (made this run)
`production/samples/make_samples.py` builds both from code with Pillow, offline `flite` voice and ffmpeg.
No external assets, so nothing to license. Rendering took ~45 s for ~59 s of video on this container.
- **Sample A** (F1, 32 s): title, timeline, map/barge diagram, escape counter, next-episode card.
  Facts are an unsourced draft from memory (1934–1963; water by barge; 36 men in 14 escape attempts);
  they must be cited before any real use.
- **Sample B** (F6, 27 s): original micro-story with flat 2D characters, speech bubbles and a closing question.

Files: committed under `production/samples/` (MP4 + script).

**Honest quality read (JUDGMENT):**
- Pacing, structure and captions are fine. The **voice is the weak point**: flite is clearly robotic and
  would not hold viewers. v2 already flagged synthetic voice as the likely hidden failure mode.
- Sample A's diagrams are close to what the faceless documentary pool ships, minus archival photos (we
  could not reach the archives from here; they are free and licence-checkable once reachable).
- Sample B is **well below** comparable animated story channels. Expressive character animation is the
  product in that genre, and code-drawn shapes do not reach it. Matching it needs either a skilled
  animator, paid AI image/animation tools, or a deliberately minimalist style that has not been shown
  to work.

### 6.2 Per-video estimates (EST)
| | F1/F3 documentary (10–14 min) | F6 animated story (3–5 min) |
|---|---|---|
| Research + script | 2–3 h agent time; source log required | 1 h (fiction) |
| Visuals | 3–5 h: code diagrams/maps + public-domain archive images (once reachable) | 4–8 h for simple code animation; far more for expressive animation |
| Voice | minutes, but quality depends on a voice decision (premium TTS ≈ $22/mo est., unapproved) | same; character voices make it harder |
| Assembly + QA | 1–2 h | 1–2 h |
| **Credible capacity** | **1 per day, 4–5 per week**, provided an agent session runs each day | **1 per day at sample-B quality; ~2–3 per week at a better minimalist quality**; matching Day One Films–style quality is **not credible at $0** |
| Cash cost, month 1 | $0 at sample quality; ≈ $22–45 with premium voice and a few illustrations | $0 at sample quality; $40–100 if paid image/animation tools are used (unpriced, unapproved) |

Capacity caveat (FACT): nothing in this repository runs on its own. Daily output requires a daily agent run
(the hourly inbox task or an interactive session) plus the owner's upload step until an upload path is authorized.

### 6.3 Calendar runway (FACT, from D-0006)
First upload Dec 3 → 29 days to Dec 31. At 4–5 uploads/week that is ~17–21 uploads, the same shot count v2 assumed.
To launch Dec 3 the following must happen by Dec 2: decision (D-0004), voice decision, channel creation
+ phone verification (owner), 3–5 finished videos in a buffer.

## 7. Blocked validation work (ready to run once the network allows)
1. Re-fetch vidIQ pages for the 12 (a)/(a′) rows and confirm oldest uploads (channel `/videos` sorted oldest).
2. Failure sweep: YouTube search, "This month" filter: `"how * actually worked"`, `"life inside"`, `"how people survived before"`,
   `"what did medieval people"`, `"anatomy of" heist`, `animated story psychology`, `"the girl who"/"the man who" animated`;
   record channels, subs, video counts, upload dates.
3. Saturation counts per template over the last 60 days.
4. Packaging: fetch thumbnails of the top 10 videos per template.
5. Day One Films first-upload date and dated 5K/10K milestones.

## 8. Recommendation (JUDGMENT, for ChatGPT's decision; not launch approval)
1. Replace "F1 + F2 in week 1" with **F1 + F3 in week 1** (same documentary channel, two title templates),
   because F2's speed evidence did not survive the audit.
2. Treat the animated psychological storytelling direction (F6, provisional 5.90) as **not launchable by Dec 3 at
   competitive quality with $0**. Its growth signal is strong but unverified, it is a ~10-week-old template being
   cloned, and our output would be visibly weaker. Revisit only if a human artist or a paid-animation budget line is approved.
3. The single largest quality risk across all directions is the **voice**. A decision on premium TTS (or a
   human voice) is needed before pilots are worth judging.
4. Finish the blocked checks in §7 before D-0004. They need about 2–3 hours once the network allows them.

**Owner action needed (genuine blocker):** allow this worker to reach `vidiq.com` and `www.youtube.com`
(and, for free archival visuals, `commons.wikimedia.org`, `upload.wikimedia.org`, `www.loc.gov`), or run
this validation from the environment the Research 2.0 session used. Claude cannot change the environment itself.

---

## 9. Live verification (network unblocked, observed 2026-11-29 ~03:10–03:30 UTC)

Raw passes: [b3-verification-fast-starts.md](raw/b3-verification-fast-starts.md),
[b3-verification-animated.md](raw/b3-verification-animated.md),
[b3-pilot-competition-and-assets.md](raw/b3-pilot-competition-and-assets.md). This section supersedes §0's "desk audit only"
for the items below. §7 items 1–5 are done, with limits stated in the raw files: logged-out first results pages, likely US region,
vidIQ 404 for most sub-1K channels, Commons rate limit, LoC 503.

### 9.1 Fast starts (FACT unless tagged)
- **Verified (a): 10, of which 7 have no flag** (v3 §1 said 8). Born History is now flagged: 392 subs against 204 views on Nov 7, then +10.5K in one day, then flat.
- **Corrected dates:** Fortune & Fall's first upload was Oct 15 (5K day 18, was 11). Cruise Ship Uncovered's was Oct 6 (5K day 26). Hadalogy's early uploads are no longer public, so it qualifies only on the joined-date bound.
- **Upgraded to FACT:** Your Other Life (first upload Oct 28, 5K day 22, 10K day 28); Exhibit Zero (Oct 24, 5K day 25); FOIA Logs (5K day 13); Anatomía (5K day 19).
- **Unchanged:** Cave & Curious 5K day 51 (c); Lived Inside day 44 (c); Mack, Axen and Ink stay (b).
- **Failure sweep** (first page per query):
  - "how did people survive before": 20 small channels, all <1K subs, 11 joined Sep–Nov.
  - "medieval people": 10 small channels with tiny views.
  - "anatomy of a heist": 7 channels at zero traction; the phrase mostly returns heist-film content.
  - "life inside" / "how X actually worked": new channels still break out (e.g. Coldrange, 230K views), alongside failed clones (Kilroy Inside, 44 subs, copying Lived Inside's T-34 title).

### 9.2 Animated psychological storytelling (FACT)
- **Day One Films:** joined Sep 27; first upload DISCIPLINE on Sep 27; **5K Oct 4 (day 7)**, 10K by day 9; 113K / 14.77M views / 28 videos now. **Class (a).**
- **Monk Mode Films:** 5K day 12, now stalled (+300 in 7 days).
- **Last Soul:** 5K day 12. Its 13.65/1K ratio is flagged only.
- **All three started Sep 27 – Oct 8.** 52 clone channels found by search: median best video 41.5 views, none ≥10K, and no later starter found above ~700 subs.
- Packaging is the same across winners and failures, so it does not explain who wins.
- b1 correction: the "Inner Frame" videos are Day One's; @innerframe-26 returns 404.

### 9.3 Pilot competition and packaging (FACT)
- **P1 title is taken:** "How Alcatraz Actually Worked" (Chain of Command, 782 subs, uploaded 2026-11-23, 997 views) ranks #1 for our exact title.
- **All 10 F1 titles in §5.1 overlap existing uploads**, mostly from 0–20-sub channels in the last 1–30 days with <200 views. P2, P3 and P5 angles each have 1–4 copies from the last 2–8 days.
- **Small-channel outliers exist on our topics:** Inside The Cell (3.55K subs) Alcatraz 342,930 views; Closed Hatch (349 subs) submarine 74,951; Crew Culture (4.78K) Antarctica 432,775.
  - They use **one photoreal scene (often AI-made) with 0–3 words**. None uses a flat diagram.
  - The diagram-style thumbnail closest to our P3 mock had 0 views after 2 weeks.
  - **Our mocks have too much text and no human focal point** (JUDGMENT from this evidence).
- **Assets:** P1 has 14 public-domain/rights-cleared candidates (dining hall, 1949 cellhouse plan, 1934 island photo, HABS photos). P2 has 11 (Intrepid 1944 Navy photos), but the berthing/mess photos are USS Hornet in 1992 and must be captioned so. P3 has 8 public-domain/CC0 maps, none showing the 2003 layout.

### 9.4 Re-scored inputs (JUDGMENT; arithmetic shown)
| Option | Change | Inputs | Arithmetic | Total |
|---|---|---|---|---|
| F1 | Advantage 6→4: every title already cloned; our packaging style underperforms | 7, 6, 7, 4, 7, 8, 7 | 1.75 + 1.50 + 1.40 + 0.60 + 0.35 + 0.40 + 0.35 | **6.35** |
| F3 | Viral 8→7: "anatomy of" has no search demand; Advantage 6→4: copies already up | 8, 5, 7, 4, 6, 6, 5 | 2.00 + 1.25 + 1.40 + 0.60 + 0.30 + 0.30 + 0.25 | **6.10** |
| F6 | Growth 7→5: verified winners were all Sep 27–Oct 8 starters, later clones failed; Adv 3→2; Long 4→3 | 5, 6, 8, 2, 3, 5, 3 | 1.25 + 1.50 + 1.60 + 0.30 + 0.15 + 0.25 + 0.15 | **5.20** |
| F2 | unchanged; the failure sweep confirms saturation | 5, 6, 7, 5, 7, 8, 5 | as §3 | **5.90** |

### 9.5 What this changes (JUDGMENT)
1. The documentary family remains the only direction with **verified autumn fast starts that are still happening** (Your Other Life, FOIA Logs, Exhibit Zero, Cruise Ship Uncovered).
   But "F1 is under-served" is **false**: the title templates are being farmed daily by near-zero channels.
2. The winners' edge visible from outside is **packaging and topic pick**, not the template phrase. Outlier thumbnails are a single photoreal scene with 0–3 words.
   - So the pilots should be retitled away from the exact "How X Actually Worked" phrase.
   - Thumbnails should be tested as archival photo (or licensed illustration) with one focal subject and ≤3 words, against our diagram style.
3. F3 survives as **topic choice** (heists and collapses), not as an "Anatomy of" series name.
4. F6 animation is closed for a December start on current evidence.
5. Still not knowable from outside: CTR and retention. The first real test is the pilots themselves.
