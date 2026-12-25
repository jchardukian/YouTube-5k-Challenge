# B2: Re-verification audit of F1 (history / "how it really worked" docs) and F2 (curiosity explainers)

Agent: research subagent B2. Session date: **2026-11-29**. Status: **live re-verification BLOCKED; desk audit completed.**

## 1. Method and what could not be done

**Attempted live fetches (all failed, 2026-11-29):**

| URL | Tool | Result |
|---|---|---|
| https://vidiq.com/youtube-stats/channel/@ArchiveInMinutes/ | curl via agent proxy | HTTP 403 `connect_rejected` from the egress proxy (host not allowed) |
| https://www.youtube.com/@ArchiveInMinutes/videos | curl via agent proxy | HTTP 403 `connect_rejected` from the egress proxy |
| https://vidiq.com/youtube-stats/channel/@ArchiveInMinutes/ | WebFetch | `getaddrinfo ENOTFOUND vidiq.com` (outside allowed network domains) |
| https://www.youtube.com/@ArchiveInMinutes/videos | WebFetch | `getaddrinfo ENOTFOUND www.youtube.com` |

This session's cloud environment ("Default") has **limited network access with no allowed hosts** beyond package
registries (checked with get_environment on 2026-11-29). Per the tool guidance, after two hosts failed this way
I stopped trying other trackers (Social Blade, Playboard, OutlierKit, RSS). **To complete tasks 1, 3 and 4 the
owner must allow at least `vidiq.com` and `www.youtube.com` in the session's network settings** (or run this in a
session/environment that has them). Nothing below is a fresh observation of a tracker or YouTube page.

**Web search (works, but not usable as evidence):** five WebSearch queries
(`"Archive in Minutes" YouTube channel subscribers`; `vidiq youtube-stats "Lived Inside" channel`;
`"The Real Life Inside a T-34 in the Russian Winter"`; plus `"What Did Ancient Humans Actually Do All Day" Ink Explainer`
and `site:youtube.com "How People Survived Before" 2026`) returned no page for these channels, no subscriber
figures, and the `site:` filter was ignored (results came from Dailymotion, Upworthy, transcript sites).
Search-engine indexes lag new channels and do not expose upload dates or view counts reliably, so they cannot
replace the tracker or YouTube's own search.

**What this file does instead (desk audit):** re-reads the v2 records
([../../v2/raw/a2-story-docs-mystery.md](../../v2/raw/a2-story-docs-mystery.md),
[../../v2/raw/a3-edu-tech-finance.md](../../v2/raw/a3-edu-tech-finance.md),
[../../v2/channel-database.md](../../v2/channel-database.md) §A/§E,
[../../v2/market-research-2.md](../../v2/market-research-2.md) §5 F1/F2), which cite vidIQ pages observed
2026-11-28/29 (data "as of" 11-27/28), and checks internal consistency, day-count arithmetic and what each
evidence class actually supports. **Every figure below is a v2-recorded figure, not re-observed today.**
Source URL for each = the vidIQ tracker `https://vidiq.com/youtube-stats/channel/@HANDLE/` and the channel's
YouTube page, as listed in the v2 raw files.

### A logical shortcut that does not need the first-upload date
A channel cannot have public uploads before its account was created. So if the dated V milestone
"≥5K on date D" satisfies **D − joined ≤ 30 days**, then **first upload → 5K ≤ 30 days** is guaranteed, whatever
the exact first-upload date. vidIQ "≥5K on D" comes from snapshot tables, so D is an upper bound (5K was reached
on or before D), which errs in the conservative direction. Caveats: (i) assumes vidIQ "joined" is the channel's
creation date and not a later handle/brand change; (ii) a channel could have had earlier videos deleted, which
does not break the bound (deleted videos also post-date creation); (iii) the V milestone itself is unverified today.

## 2. Per-channel audit (old claim vs corrected reading)

Days are computed from the dates in the v2 record. "FU" = first upload. "Joined" = vidIQ account creation.

| # | Channel | Joined | First upload (how known) | 5K date (source) | 10K date | Days FU→5K | Days joined→5K | Now (v2, as of 11-27/28): subs / views / videos | Breakout (v2) | Old claim | Corrected reading |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Archive in Minutes @ArchiveInMinutes | 2026-09-30 | ~10-17: **not verified as oldest**; only "a top video is dated Oct 17" + first snapshot Oct 19 = 28 subs | ≥5K 10-28 (vidIQ daily table, V) | ≥10K 11-01 (V) | ~11 (if FU 10-17) | **28** | 27.4K / 4,487,343 / 32 | "The ENTIRE History of the SS in 16 Minutes", 10-29, 886.4K | F1 table: "10K day 32"; DB: "10K Nov 1" | **No contradiction in dates, only in day base:** 10K on Nov 1 = day 32 from *joining*, ~day 15 from the earliest known video. The F1 table mixed bases (5K counted from FU, 10K from joining). Correct to "5K Oct 28 (day 28 from joining, ~day 11 from earliest known video); 10K Nov 1 (day 32 from joining, ~day 15 from earliest known video)". Note the breakout (Oct 29) came *after* 5K, so 5K came from earlier videos (Gestapo 10-26, 484.7K). |
| 2 | Lived Inside @LivedInside | 2026-10-01 | 10-05, "How 10 Men Really Lived Inside a B-17" (267.6K): reported as first video; method not stated | ≥5K 11-18 (V) | ≥10K 11-23 (V) | **44** | 48 | 11.9K / 3,361,133 / 14 | "The Real Life Inside a T-34 in the Russian Winter", 11-13, 1.3M | "flat 5 weeks; then 10K in 8 days" | Correct as stated. **Missed the 30-day window by ~2 weeks** (21 subs Oct 20, 168 Nov 9 = day 35). F1 cites it as support; it is evidence that the template *can* break out, and simultaneously that a well-made channel in it can sit near zero for a month. |
| 3 | Cruise Ship Uncovered @Cruise_Ship_Uncovered | 2026-10-03 | ~10-11: first snapshot 10-11 = 2 subs; a top video dated 10-11; oldest not verified | ≥5K 11-01 (V) | ≥10K 11-08 (V) | ~21 | **29** | 13.4K / 4,473,087 / 29 | "Villa Vie Odyssey: The Truth About The Never-Ending Cruise That Ended", 10-30, 1.89M; "What Happens to the Food Nobody Eats on a Cruise Ship", 10-17, 1.11M | "5K ~day 21" | Qualifies by the joined-date bound (29 ≤ 30). Margin is one day; 10K was day 36 from joining. |
| 4 | Nils History @itsnilsstory | 2026-06-30 | unknown | **no dated 5K row**; end-Aug ~21.2K is E (back-derived from monthly table) | unknown (≤ end Sep) | unknown | unknown (≤ ~62) | 101K / 14,930,040 / 14 | "The First Civilization in the World Was Rather Strange", 08-03, 3.97M | "~21K by month 2 (E)" | **Not evidence of a ≤30-day start.** Breakout was on day 34 from joining; 5K date is unknown. Human-voiced ("No AI") at ~1 video / 11 days: not reproducible at our cadence. Keep only as a ceiling/quality example. |
| 5 | Cold Case Redemption @coldcaseredemption | 2026-06-26 | unknown | not dated; end-July ~2.0K (E, derived), Aug +14.8K (V) | in Aug (date unknown) | unknown | **>35** (only ~2.0K at day 35) | 38.3K / 3,640,157 / 61 | "HAWAII 1972 Cold Case Solved After 50 Years…", 11-03, 569.5K | "5K ~40–50 days (E)" | Did not qualify from joining; from FU undetermined (FU unknown). Also a true-crime template, not F1. Its listed breakout (Nov 3) is a late video, not the one that took it past 5K. |
| 6 | Mack @mackexplains7 | 2026-05-21 | ≤05-24 (date of top video; oldest **not verified**) | **no dated 5K row**: only monthly: May ~+250 (E), June +40.95K to 41.2K (V) | in June (date unknown) | unknown; ≤ ~37 (end June) | unknown; ≤ 40 | 95.9K / 13,627,374 / 146 | "When Did Ancient Humans Start Smoking?", 05-24, 1.74M | DB row 17: "5K inside 30 days (E)"; F1/F2 "~41.2K by ~day 40" | Day 30 from FU ≈ June 23. 5K very likely fell in early–mid June, but **no daily row** shows it. Estimate, not V. Also a **May** launch, not Oct–Nov; growth now decayed (+2.8K / 28 d). |
| 7 | Axen @axencool | 2026-04-28 | 04-28 ("How Did Ancient Humans Survive the World's Deadliest Predators?", 1.33M); vidIQ list covers all 30 videos, so oldest = first, **good** | not dated; end-May ~23.2K = 41.1K (end June, V) − 17.9K (June gain, V): arithmetic on V values | not dated | unknown (≤ 33) | ≤ 33 | 66.0K / 6,559,402 / 30 | "What Did Ancient Humans Do all Day Before Jobs Existed?", 05-04, 3.45M | "~23.2K by day 33 (E)" | 23.2K at day 33 makes ≥5K by day 30 highly probable (would require <5K on May 28 then +18K in 3 days), but it is still **not a dated milestone**. April/May launch. Decayed to +0.7K / 28 d. |
| 8 | Ink Explainer @inkexplainer96 | 2026-04-09 | 04-27 (vidIQ list covers all 22 videos, so oldest = first, **good**) | not dated; end-May 8.67K (V monthly) | not dated (July) | unknown; ≤ 34 | ≤ 52 | 182K / 32,165,804 / 22 | "What Did Ancient Humans Actually Do All Day?", **08-21**, 19.45M | DB row 19: "8.67K ~34 days after first upload (V)" | The V is the month-end total, not a 5K date. Day 30 from FU = May 27; 5K by then is plausible, not shown. **Its famous 19.45M breakout came ~4 months after launch**, so it says nothing about a 30-day start. April launch. |
| 9 | Cave & Curious @cavecurious-k6e | 2026-10-04 | ~10-06 (method not stated) | ~5.76K on 11-28 (V daily: 3.35K 11-21, 5.76K 11-28), so 5K between 11-21 and 11-28 | — | **~46–53** | ~48–55 | 5.76K / 618,869 / 22 | "Why Do Humans Have Pubic Hair?", 11-08, 202K; "What Did Ancient Humans Do For Pleasure?", 11-03, 179K | F2 table: "~0 for 4 weeks; then 5.76K in ~24 days" | Correctly described in raw file; **did not qualify** (68 subs at day 30). It is the only Oct 2026 F2-template entrant in the set, and it missed. |
| 10 | Final Coordinates @FinalCoordinatesyt | 2026-10-01 | ~10-02 ("Tiktokers Pushed Their Guides Off Trail. Found Dead Minutes Later.", 978.7K): reported, oldest not verified | ≥5K 10-13 (V) | ≥10K 11-04 (V) | ~11 | **12** | 25.7K / 6,028,356 / 44 | the Oct 2 video above | "5K Oct 13" | Qualifies by the joined bound. **Not an F1/F2 channel** (missing-hiker mysteries, "karma" stories possibly fiction framed as true). Should not be counted as F1 support. |
| 11 | Fortune & Fall @FortuneFall-c4u | 2026-10-11 | 10-22 "WTF Happened to Labubu?" = oldest in **RSS**; RSS shows only the latest 15 entries and the channel has 18 videos, so RSS-oldest is not proof; vidIQ 5 subs that day supports it | ≥5K 11-02 (V) | not reached (6.97K) | ~11 | **22** | 6.97K / 2,696,530 / 18 | "WTF Happened to Labubu?", 10-22, 2.37M | "5K Nov 2, 11 days after FU" | Qualifies by the joined bound. Brand rise-and-fall, adjacent to F1 but not the "how it worked" template. One-hit: +3.0K in last 28 d, slowing to ~60/day. |
| 12 | The Diaspora Files @TheDiasporaFiles26 | 2026-11-01 | ~11-04 (top video date) | ≥5K 11-07 (V) | ≥10K 11-08 (V) | ~3 | **6** | 39.8K / 1,985,772 / 25 | "Why Did Hitler Hate the Jews? Explained", 11-04, 662.6K | "5K Nov 7; 10K Nov 8" | Qualifies by the joined bound **if the data are sound**. Data-quality flags: first snapshot 11-05 shows 1,260 subs vs 584 views; vidIQ lists 25 videos but RSS showed 6. Sensitive, provocative topic. Treat as ⚠️, not as clean F1 support. |

## 3. Classification

Classes: (a) launch-to-5K ≤30 days, supported by a dated V milestone (here via the joined-date bound, because no
first upload was verified as the oldest except Axen and Ink Explainer); (b) estimate only; (c) effective start /
dormant account / later breakout; (d) did not qualify.

| Channel | Class | F1/F2 fit | Notes |
|---|---|---|---|
| Archive in Minutes | **(a)** | F1-adjacent ("ENTIRE history of X in N minutes", not "how X worked") | 5K day 28 from joining. Strongest F1-family case. |
| Cruise Ship Uncovered | **(a)**, 1-day margin | **F1 core** ("hidden systems") | 5K day 29 from joining. |
| Final Coordinates | **(a)** | Not F1/F2 (mystery) | Remove from F1 support. |
| Fortune & Fall | **(a)** | Adjacent (brand docs) | One hit, stalled below 7K. |
| The Diaspora Files | **(a)** with data-quality flag | Adjacent (identity history) | Anomalous first snapshot. |
| Mack | **(b)** | F2 core | Monthly data only; May launch. |
| Axen | **(b)**, high-probability | F2 core | First upload verified; 5K not dated; April launch. |
| Ink Explainer | **(b)** | F2 core | 5K not dated; big hit at month 4. |
| Nils History | **(b)** / undetermined | F1-adjacent | 5K date unknown; human voice; slow cadence. |
| Lived Inside | **(c)** later breakout, **(d)** for 30 days | **F1 core** | 5K day 44 from FU. |
| Cave & Curious | **(c)** later breakout, **(d)** for 30 days | **F2 core** | 68 subs at day 30. |
| Cold Case Redemption | **(d)** from joining (FU unknown) | Not F1/F2 (template control) | ~2.0K at day 35 from joining. |

**Net:** of the channels actually in the F1/F2 core templates, **only Cruise Ship Uncovered** (F1) has a dated
≤30-day 5K, by one day. Archive in Minutes is the nearest F1-family second. **No F2-template channel launched
in Sep–Nov 2026 has a verified ≤30-day 5K**; the F2 fast starts (Mack, Axen, Ink Explainer) are April–May 2026
launches with monthly, not daily, data, before the template was saturated. The only recent F2 entrant in the set
(Cave & Curious) failed the 30-day test. **These conclusions rest on v2 data and need a live re-fetch.**

## 4. Failures / stalls launched Sep–Nov 2026 (task 3)

**Could not search for new ones (network blocked).** From v2 records only (not re-verified; observed 2026-11-14 to 11-29):

| Channel | Direction | Joined | v2 data | Source |
|---|---|---|---|---|
| Ancient Japan @AncientJapan4K | F1-adjacent history docs | 2026-09-14 | 1,580 subs after 69 days, 17 videos, despite a 471K-view outlier (V) | a2 raw, vidIQ |
| Cave & Curious @cavecurious-k6e | F2 core | 2026-10-04 | 68 subs at day 30; 5.76K at ~day 53 (V) | a3 raw, vidIQ |
| Lived Inside @LivedInside | F1 core | 2026-10-01 | 168 subs at day 35 (V), then broke out | a2 raw, vidIQ |
| Factora Visuals @Factora.Visuals | news-pegged history | 2026-11-01 | 2.85M-view video → 5,060 subs; +20 in 7 days (V) | a2 raw, vidIQ |
| MapTime @maptime-official | historical maps | 2026-10-27 | 59 videos in 4 weeks; 1.82K subs on 11-22 (V) | a2 raw, vidIQ |
| Meanwhile in Ancient Japan; Two Swords | history docs | not recorded | 350 subs after 24 uploads; 978 subs at 61 days (S/E, Cliptude 2026-11-14) | a2 raw, Cliptude |

Older F2 clones that stalled (launched before Sep, so outside the asked window): Goshu @gosshuu (joined 2026-04-29;
+100 subs in 28 days on 36 uploads), What Moved History @whatmovedhistory (pivoted 2022 channel). **Gap: no
"How X actually worked", "Life inside X" or "How people survived before X" failures launched Sep–Nov 2026 have
been identified yet.** That is a survivorship gap, not evidence of absence: v2 discovery kept only channels with
≥4K subs (a2 method note), so small failures were filtered out by construction.

## 5. Saturation check (task 4)

**Not performed.** YouTube search results pages (`https://www.youtube.com/results?search_query=...&sp=` upload-date
filters) were unreachable (403 proxy refusal / ENOTFOUND, 2026-11-29). Web search does not index recent YouTube
uploads by title template with dates and views. Planned queries for a session with access, logged out, with the
"This month"/"Last 30 days" filter, then sorting by view count and recording channel handle, upload date and views
for the first ~50 results:

1. `"how" "actually worked"` 2. `"life inside"` 3. `"how people survived before"` 4. `"what did medieval people"`
5. `"what did ancient humans"` (control: known saturated) 6. `"how * really lived inside"`.

Limitations to record when it is run: logged-out results are still location/language-personalised; YouTube
search returns a capped, relevance-ranked sample, not a census; no Studio or impression data; results move daily.

## 6. Subs-per-views ratios (task 5)

From v2 lifetime figures: The Diaspora Files 20.0 per 1K views (and a first snapshot with more subs than views),
Cold Case Redemption 10.5, Axen 10.1, Cave & Curious 9.3, Mack 7.0, Nils 6.8. The Diaspora Files' first-snapshot
inconsistency and its 25-vs-6 video-count mismatch are **data-quality questions to re-check**, not evidence of
purchased subscribers; view counts can lag and videos can be privated. No channel here is labelled fake on ratio alone.

## 7. Uncertainty summary

- All numbers are v2 observations (2026-11-28/29), not re-fetched. vidIQ rounds to 3 significant figures and
  snapshot gaps make "≥5K on D" an upper bound.
- First upload was verified as the oldest public video only for Axen and Ink Explainer (vidIQ list covers all
  videos). For the rest it is a "top video" date, an RSS-oldest date (RSS caps at 15), or a first snapshot.
- Discovery bias: v2 searched "uploaded this month" and kept channels with ≥4K subs, which over-samples Oct–Nov
  winners and under-samples failures.
- Classification (a) relies on the joined-date bound; if vidIQ "joined" were wrong for a channel, its class could change.

## 8. Exact next actions

1. Owner: allow `vidiq.com` and `www.youtube.com` (optionally `socialblade.com`) in the session network settings.
2. Re-run this audit: fetch each vidIQ page (daily + monthly tables, full video list) and each `@HANDLE/videos`
   page sorted oldest; replace every v2 figure above with a dated observation.
3. Run the saturation queries in §5 and a failure sweep without the ≥4K-subs filter.
4. Correct the F1 table in market-research-2.md (Archive in Minutes day base; Final Coordinates and Cold Case
   Redemption are not F1 support) and the F2 table (Mack/Axen/Ink are April–May estimates; Cave & Curious missed).
