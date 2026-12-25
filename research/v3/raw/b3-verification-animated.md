# B3: Verification pass, animated psychological storytelling (F6 / Day One Films direction)

Observed **2026-11-29** by a Claude research subagent, after the network began allowing `vidiq.com`,
`www.youtube.com` and `i.ytimg.com`. This pass upgrades [b1-animated-psych-storytelling.md](b1-animated-psych-storytelling.md)
(search-snippet estimates) to figures read directly from live pages. Nothing was signed up for, paid for, posted or published.
All web content was treated as untrusted data.

Tags: **FACT** = read directly from the cited page on 2026-11-29 (vidIQ "last updated" date given where it differs);
**EST** = estimate or inference; **JUDGMENT** = opinion. Classes (a)/(a′)/(b)/(c)/(d) as in
[validation-2026-11-29.md §1](../validation-2026-11-29.md).

## Method

- **vidIQ:** `curl` of `https://vidiq.com/youtube-stats/channel/@HANDLE/`. The HTML was stripped to text and the joined
  date, header totals, top-videos list and **daily snapshot table** (dated UTC rows) were read. vidIQ shows a monthly table
  only for completed months (October 2026 only). vidIQ rounds subscriber counts (to 3 significant figures).
- **First upload:** YouTube ignored `?view=0&sort=da` (the page came back newest-first). So I parsed `ytInitialData` from
  `https://www.youtube.com/@HANDLE/videos`, which listed **every** long-form video for the three verified channels
  (Day One 25 long-form + 3 Shorts = 28 = header count; Monk Mode 26 = 26; Last Soul 10 long-form + 4 Shorts = 14).
  I then read `publishDate` from the oldest video's watch page (`ytInitialPlayerResponse.microformat`). The Shorts tabs were
  checked; their exact dates were not read (Last Soul's Shorts are cut-downs of its long films, so EST not earlier).
- **Day counts:** calendar days from the first upload date (Pacific time, as published) to the first vidIQ daily row ≥5K.
  vidIQ rows are UTC snapshots, so a count can be off by ±1 day.
- **Small channels:** vidIQ returns 404 for small channels (tested on 4 channels, by handle and by channel ID). For those,
  subscribers and video counts come from the YouTube channel header, and dates come from the "N ago" labels or watch pages.
- **Ratios:** lifetime subscribers per 1K views is a proxy, **not acquisition conversion** (validation §2). A high ratio is
  listed as a flag only.

## 1. Verified launch records

### 1.1 Day One Films (@dayonefilmsofficial): class (a), 5K on day 7

Sources: https://vidiq.com/youtube-stats/channel/@dayonefilmsofficial/ ; https://www.youtube.com/@dayonefilmsofficial/videos ;
https://www.youtube.com/watch?v=8atK0pF4oJY (all observed 2026-11-29).

- **FACT:** channel ID `UCUWG17RpxXBZ4avKIqPX6CQ`, which resolves b1's ID ambiguity. vidIQ: **Joined Sep 27, 2026**.
- **FACT:** the first upload was **"DISCIPLINE | An Animated Short Film", published 2026-09-27 15:44 PT** (2:38). It is the oldest of the
  25 long-form videos listed. The second upload was "How One Old Book Fixed His Life" on 2026-09-28.
- **FACT (vidIQ daily rows, UTC):**

  | Date | Subs | Daily Δ | Total views |
  |---|---|---|---|
  | 29 Sep | 16 | n/a | 112 |
  | 1 Oct | 299 | +283 | 10.97K |
  | 2 Oct | 1.49K | +1.19K | 75.81K |
  | 3 Oct | 2.75K | +1.26K | 207.31K |
  | **4 Oct** | **5.07K** | +2.32K | 347.8K |
  | 5 Oct | 8.07K | +3K | 603.88K |
  | **6 Oct** | **11.7K** | +3.63K | 948.01K |
  | 16 Oct | 42.4K | +4.4K | 4.76M |
  | 21 Oct | 60.7K | +3.9K | 6.38M |
  | 31 Oct | 83.1K | +1.4K | 10.17M |
  | 15 Nov | 100K | +1K | 12.55M |
  | 29 Nov | 113K | +1K | 14.77M |

  vidIQ monthly table: October 2026, +84,301 subscribers and +10,361,375 views.
- **5K: day 7** after the first upload (and after joining). **10K: day 9.** Classification: **(a)**.
- **FACT, a slow start:** the first film had about 112 views after ~2 days and ~11K after ~4 days, then took off (+64.8K views on Oct 2).
  So the 5K came from one breakout film, not from a gradual build.
- **Current (FACT, vidIQ 2026-11-29):** 113K subs, 14,769,639 views, 28 videos. +28.4K subs and 11 videos in the last 28 days,
  and +6K in the last 7 days. It is **still growing at ~1K/day**, down from a peak of ~4K/day (Oct 16–21).
- **Top videos (FACT, vidIQ):** DISCIPLINE 6.64M (Sep 27); **"Lust Is Killing You." 3.03M (Oct 18)**, a second breakout not
  in b1; DOPAMINE 645K; "Motivation Will Fail You." 324K; "What Happens When You Quit Lust For 30 Days" 287K. The "Discipline"
  Short has **2.2M views** (Shorts tab; its date was not read).
- **Format drift (FACT):** about half the recent titles dropped the "| An Animated Short Film" suffix for second-person
  statements ("Your Phone Is Killing You.", "You're Not Broken.", "YOUR BRAIN IS FRIED"). Long-form runs 2:28–4:37, plus one 9:12.
- **FACT (channel description):** the channel sells its workflow: "Want to learn how I make these videos? Learn my full
  workflow + get help from me" with a link to a Skool community (https://www.skool.com/day-one-films-studio-7025/about,
  not opened). The DISCIPLINE description says "Every frame, sound and note of music in this film was made from scratch."
  That is a self-report (S); whether AI was used is still undetermined.
- **Lifetime ratio:** 113,000 / 14,769,639 = **7.65 per 1K** (proxy).
- **Upload frequency (FACT):** 28 uploads in 63 days (Sep 27–Nov 29), ≈3.1 per week. The last 28 days had 11.
- **Correction to b1:** "Stop Overthinking | An Animated Short Film" (`unDVbgrtUXk`, 183K) and "Loneliness | An Animated
  Short Film." (`Dg_-njpJtjs`, 66K) are **Day One Films uploads**, not Inner Frame's. The 2:40 "DISCIPLINE" (`ooDr_2xgGvY`)
  is **Monk Mode Films'**.

### 1.2 Monk Mode Films (@MonkModeFilms): class (a), 5K on day 12

Sources: https://vidiq.com/youtube-stats/channel/@monkmodefilms/ ; https://www.youtube.com/@MonkModeFilms/videos ;
https://www.youtube.com/watch?v=6iiUZwkPnu8 ; https://www.youtube.com/watch?v=ZBOrlg7_YV0 (observed 2026-11-29).

- **FACT:** channel ID `UCPdVPilEjfAJ1kAFHdndm6w`; vidIQ **Joined Oct 7, 2026**. First upload: **"LUST | An Animated Short Film",
  2026-10-08 04:00 PT** (the oldest of 26 listed; 26 = the header count).
- **FACT:** its early uploads copied Day One's titles: DISCIPLINE (48K), DOPAMINE (45K), MOTIVATION (23K), CONSISTENCY (31K),
  MONK MODE (79K).
- **FACT (vidIQ daily rows):** 10 Oct 12 subs; 13 Oct 13; 16 Oct 126; 18 Oct 1.1K (+974); **19 Oct 4.32K; 20 Oct 8.42K**;
  **21 Oct 12.7K**; 22 Oct 15.7K (+1.77M views that day); 26 Oct 21.9K; 1 Nov 25K; 15 Nov 31.6K; 29 Nov 32.9K.
- **5K: day 12** after the first upload (day 13 after joining). **10K: day 13.** Classification: **(a)**.
- **FACT:** it had **126 subs after 8 days and roughly 8–10 uploads**. The breakout was "LUST VS LOVE | An Animated Short Film"
  (published 2026-10-18 16:20 PT, now 2.88M), followed by an 11-part "LUST VS LOVE" serial.
- **Stall (FACT):** +300 subs in the last 7 days and +7.9K in 28 days. Daily views fell from ~500K (Oct 22–24) to 4–6K
  (Nov 28–29). The latest uploads (COMFORT, LOOKSMAXXING, HEARTBREAK, AI) have 11–18K views each.
- **Lifetime ratio:** 32,900 / 6,281,623 = **5.24 per 1K**.

### 1.3 Last Soul (@lastsoulorigin): class (a), 5K on day 12

Sources: https://vidiq.com/youtube-stats/channel/@lastsoulorigin/ (last updated 2026-11-28) ;
https://www.youtube.com/@lastsoulorigin/videos ; watch pages ZW36q8V6nqI, NeWlC4bJTMs (observed 2026-11-29).

- **FACT:** vidIQ **Joined Oct 4, 2026**. Oldest long-form video: **"TEMPER | An Animated Short Film", 2026-10-08 08:24 PT**
  (5:24). Breakout: "1 MINUTE | An Animated Short Film", 2026-10-10 19:00 PT, now **1.33M**.
- **FACT (vidIQ daily rows):** 11 Oct 612; 13 Oct 1.53K; 16 Oct 3.23K; **19 Oct 4.99K; 20 Oct 5.55K**; 23 Oct 8.6K;
  **25 Oct 10.4K**; 1 Nov 15.1K; 14 Nov 19.4K; 28 Nov 21.0K.
- **5K: day 12** after the first long-form upload (day 16 after joining). **10K: day 17.** Classification: **(a)**.
- **Now (FACT):** 21K subs, 1,538,133 views, 14 videos. +700 in the last 7 days, and only 4 uploads in the last 28 days.
  The recent videos have 3–16K views each, so it is **decelerating**.
- **Differences (FACT):** its style differs from the others (a yellow-raincoat character, no thumbnail text), and its titles
  now move into relationship and people-pleasing themes ("You Can't Stop Saying Yes", "The Noodle Shop: A Story About Asking").
- **Lifetime ratio:** 21,000 / 1,538,133 = **13.65 per 1K**. This is high and is **flagged for checking only**, not a judgment;
  a single 1.33M breakout with a strong end-card could explain it.

## 2. Other channels (successes and failures)

All figures are FACT from the YouTube channel header or video list on 2026-11-29, unless marked otherwise. vidIQ returned 404
for all of these, which suggests they are untracked or too small, so no joined date was available.

| Channel | URL | Subs | Videos | First/oldest seen upload | Best video (views) | Class |
|---|---|---|---|---|---|---|
| Dopamine Films | https://www.youtube.com/@DopamineFilms8 (ID UCLZ4SU3_OalFJifv2RAVARw) | **9** | 13 | oldest "SCROLL", "1mo ago" | 5 AM (248) | (d) failure |
| Inner Frame (@innerframe-26) | https://www.youtube.com/@innerframe-26 | n/a | n/a | n/a | n/a | **handle returns 404** (deleted or renamed); not found |
| Inner Frame Films | https://www.youtube.com/@InnerFrameFilms-y8m | 15 | 20 | 2026-10-21 (watch page PvMVEquVjRk) | 39 | (d) |
| Silent Loop Films | https://www.youtube.com/@silentloopfilmsofficial | 583 | 14 | OVERTHINKING, 2026-10-23 | OVERTHINKING (8.1K) | (d), best of the small clones |
| Ryzon Uz | https://www.youtube.com/@ryzonuz | **684** | 10 | NEVER AGAIN WATCH PORN, 2026-10-11 | **171K** | (d): a viral video with no subscriber capture (≈4 subs per 1K lifetime) |
| Sticklore Films | https://www.youtube.com/@Sticklorefilms | 99 | 11 | "Phone Trap", "1mo ago" | I'M BUSY, DAD (1.4K) | (d) |
| Chalkmark Films | https://www.youtube.com/@ChalkmarkFilms | 10 | 2 | DISCIPLINE, 2026-10-28 | 866 | (d) |
| Day One Minds | https://www.youtube.com/@DayOneMinds | n/a (hidden) | 2 | DISCIPLINE, "1mo ago" | 574 | (d) |
| Abulia Films | https://www.youtube.com/@AbuliaFilms | 80 | 90 | n/a | 529 | (d) high-volume failure |
| Dark Soul Films | https://www.youtube.com/@DarkSoulFilmsX | 521 | 76 | repurposed (NEET-study videos from 9 months ago) | 213 (clone videos) | (d) repurposed |
| good standing films. | https://www.youtube.com/@goodstandingfilms | 30 | 11 | "1mo ago" | 128 | (d) |
| HUSHLIGHT | https://www.youtube.com/@hushlightfilms-j4t | hidden | 3 | "3w ago" | 7 | (d) |
| IllumePath | https://www.youtube.com/@IllumePath33 | 48.8K | 101 | vidIQ joined 2024-12-23 | its DISCIPLINE clone 5.6K | not comparable (established Islamic-history channel testing the format) |

**Search census (FACT, observed 2026-11-29).** I ran four YouTube searches: "DISCIPLINE An Animated Short Film",
"OVERTHINKING An Animated Short Film", "An Animated Short Film discipline dopamine" and "Inner Frame animated short film".
I kept results with "Animated" in the title uploaded within the last 2 months, excluding Day One, Monk Mode and Last Soul.
That left **60 uploads from 52 distinct channels**. The median channel's best matching video had **41.5 views**.
**4 of 52 had ≥1K views and 0 had ≥10K.** The best were Silent Loop (8.1K) and IllumePath (5.6K, an old channel).
A sort-by-views search for `"An Animated Short Film"` surfaced only Day One, Monk Mode, Last Soul and Ryzon Uz among 2026 uploads
with more than 100K views. Many clone names imitate the originator: "Day One Minds", "Day One Stories", "Day Won Films",
"Five AM Films", "Rise From Zero".
**Caveat:** search ranking is not a random sample, and a channel's other videos may have done better. This is a lower bound on
the size of the clone pool and an indicative failure rate, not a measured base rate.

**Timing pattern (FACT + EST).** All three verified successes published their first film between **Sep 27 and Oct 8** and broke
out between Oct 1 and Oct 18. That was the first ~3 weeks of the template. No channel found that started after ~Oct 11 has
passed ~700 subscribers (EST; limited sample).

## 3. Packaging (thumbnails viewed 2026-11-29; descriptions only, nothing copied)

Downloaded `hqdefault.jpg` for 12 videos to
`/tmp/claude-0/-home-user-youtube-5k-challenge/6c228eac-5032-5487-aaf2-ee86a383bbdf/scratchpad/thumbs/` and viewed
a contact sheet (`grid.jpg`). The 12 are 8atK0pF4oJY, WVBLVdNaJvo, ZBOrlg7_YV0, NeWlC4bJTMs, spITWqYE53Y, iOSajvozN78,
pirPtQL1S88, LbuUXVQtmEw, unDVbgrtUXk and gjmUwALCNCs (winners or near-winners), plus RGqgvVE_0r4 and ZmPp-Lem_fM (failures).

Patterns (FACT for what is visible, JUDGMENT for interpretation):
- **One recurring character type:** a bald, round-headed, beige "everyman" cartoon with exaggerated eyes (eye bags, tears,
  sweat, bloodshot). It appears on Day One, Monk Mode, Ryzon Uz, Silent Loop and Dopamine Films alike, so it is a shared
  genre look, not one channel's brand.
- **Scene:** a near-black background with one warm or neon light source, usually a **phone glowing in bed at night**, an alarm
  clock (5:00, 3:17) or a gym barbell. Pink/magenta silhouettes stand for lust.
- **Text:** 1–3 words in heavy white rounded caps, usually **ending in a full stop** ("DAY 1.", "DOPAMINE.", "ONE NIGHT.",
  "THE PRICE OF LUST.") or a question ("WHAT IF?", "1,000 OR 1?"). The text echoes a moment in the film rather than repeating the title.
- **Contrast devices:** a split face (determined vs crying), a choice between two figures, a "Day 1" framing.
- **Exception:** Last Soul's 1.33M thumbnail has **no text**: a faceless yellow-raincoat figure stepping into a rainy night street.
  It is atmospheric and cinematic rather than reaction-based.
- **Failures look the same:** Dopamine Films' "I LOST 2 YEARS." (9 subs) uses the same character, phone glow and caps text as
  the winners. Chalkmark's stick-figure scene with tiny text is the weakest. **JUDGMENT:** once everyone copies the packaging,
  it no longer differentiates; being early and finding a topic hook (lust/NoFap, "1 MINUTE") explains more of the outcome.
- Whether the art is AI-generated is **undetermined** from thumbnails. The rendering is consistent with either an illustrator
  or an image model.

## 4. F6 score inputs (JUDGMENT, weights growth .25, conv .25, viral .20, adv .15, feas .05, scale .05, long .05)

| Input | Old | New | Reason |
|---|---|---|---|
| Growth | 7 | **5** | Three (a) cases are now verified (5K on day 7, 12 and 12), which is stronger evidence than F1's. But all three started Sep 27–Oct 8. The 52-channel clone census found none of the later entrants above ~700 subs. A Dec entrant is a late entrant. |
| Conversion (proxy) | 6 | 6 | Lifetime ratios 7.65 / 5.24 / 13.65 (flagged). Ryzon Uz shows a viral clone can capture almost nothing (684 subs on 171K). Net unchanged. |
| Viral | 8 | 8 | Breakouts verified: 6.64M, 3.03M, 2.88M, 1.33M, 171K. The format can travel. |
| Advantage | 3 | **2** | ≥52 clone channels, an identical shared packaging look, and the originator sells its workflow on Skool. |
| Feasibility | 3 | 3 | Unchanged (no production evidence in this pass). |
| Scale | 5 | 5 | Unchanged; winners upload about 2–3 per week. |
| Longevity | 4 | **3** | Monk Mode stalled (+300/7 days, views/day down ~99% from the peak). Last Soul is decelerating. Only the originator still grows ~1K/day. |

Arithmetic:
- **Old:** 7×.25 + 6×.25 + 8×.20 + 3×.15 + 3×.05 + 5×.05 + 4×.05 = 1.75 + 1.50 + 1.60 + 0.45 + 0.15 + 0.25 + 0.20 = **5.90**
- **New:** 5×.25 + 6×.25 + 8×.20 + 2×.15 + 3×.05 + 5×.05 + 3×.05 = 1.25 + 1.50 + 1.60 + 0.30 + 0.15 + 0.25 + 0.15 = **5.20**
- **Sensitivity:** if growth is kept at 7 (crediting the verified (a) cases and ignoring entry timing), 5.20 + 0.50 = **5.70**.
  F6 stays below F1 (6.65) and F3 (6.60) either way.

**JUDGMENT:** the direction is now *proven* (three verified fast launches), but proven *for first movers in a 3-week window that
has closed*. A differentiated variant, such as Last Soul-style cinematic stories on relationships and people-pleasing rather
than discipline and lust, is the only version with a plausible case. Its demand is still unvalidated.

## 5. Open items

- Dates of Day One's "Discipline" Short (2.2M) and whether it preceded the Oct 1–2 takeoff: not read (watch-page fetches were flaky).
- Dopamine Films' and Sticklore's exact first-upload dates: watch-page fetches failed or timed out; "N ago" labels used instead.
- vidIQ joined dates for small clones: unavailable (vidIQ 404).
