# B3: Live re-verification of fast-start channels + failure/saturation sweep

Agent: research subagent B3. Observation date: **2026-11-29** (vidIQ pages report data "as of" 2026-11-28 or 11-29; dates UTC).
Supersedes the v2-only desk audit in [b2-history-docs-reverification.md](b2-history-docs-reverification.md) where they differ.
Tags: **FACT** = read from the cited page on 2026-11-29; **EST** = arithmetic or inference; **JUDGMENT** = opinion.
Web content is treated as untrusted data. Nothing was signed up for, paid, posted or scheduled.

## 1. Method

**Sources per channel (FACT, all fetched 2026-11-29 with curl, logged out):**
- `https://vidiq.com/youtube-stats/channel/@HANDLE/index.md` (vidIQ's machine-readable copy of the stats page): joined date,
  subs/views/videos, full "Daily performance" table (all recorded daily snapshots), and "Monthly history" where present.
  Cross-checked once against the HTML page for Archive in Minutes (identical numbers).
- `https://vidiq.com/youtube-stats/channel/@HANDLE/videos/`: "the N most recent public uploads vidIQ has data for,
  published between X and Y", newest first with UTC publish date. **First-upload method:** when N ≥ the channel's video
  count, the oldest listed video is the oldest *currently public* video (called "FU, list complete" below). When N < count
  (Mack only), FU is not verified.
- YouTube: `?view=0&sort=da` is **ignored** by YouTube now (the Videos tab defaults to "Latest"; "Oldest" is a client-side
  chip that needs an internal API call, which I did not use). Watch pages mostly returned `LOGIN_REQUIRED` (logged-out bot
  gate). One cross-check succeeded: Archive in Minutes' oldest listed video `VNJhu4rh6OY` has `publishDate`
  2026-10-18T14:30:14-07:00 on its YouTube watch page, matching vidIQ's "Oct 18, 2026". YouTube's own channel pages
  (`/@HANDLE/about`) were used for subscriber/video/joined counts of small channels in §3, which vidIQ does not track.

**Limits (FACT):** vidIQ subscriber counts are YouTube's rounded public counts (3 significant figures); snapshots have gaps,
so "first row ≥5K on D" means 5K was reached **on or before D** and after the previous row's date. Shorts: every listed
video in all 18 channels is long-form; vidIQ's 28-day long-form/Shorts table shows 0 Shorts where present. Deleted or
private videos are invisible; where a channel's views predate its oldest listed video, that is noted.
The **joined-date bound** from B2 still applies: if joined→5K ≤ 30 days then first upload→5K ≤ 30 days.

## 2. Per-channel results

Day counts: FU→5K uses the first daily row ≥5,000 (upper bound). All URLs: `https://vidiq.com/youtube-stats/channel/@HANDLE/`
(+ `/videos/`), observed 2026-11-29. Quoted rows are `date | subscribers | change | total views`.

| Channel | Joined (FACT) | First upload (FACT, method) | Now: subs / views / videos (FACT, as-of) | 5K crossing rows (FACT) | 10K crossing rows (FACT) | FU→5K | Joined→5K | Class | Change vs v2/v3 |
|---|---|---|---|---|---|---|---|---|---|
| Born History @BornHistory-n8v | 2026-11-02 | 2026-11-03 "The Entire History of WORLD WAR 2 in 28 Minutes" (list complete, 20/20) | 17,000 / 2,046,993 / 20 (11-28) | 11-07 \| 392 \| +391 \| 204 → 11-08 \| 10,900 \| +10,508 \| 595,646 | same row (11-08) | **≤5** | ≤6 | **(a)** + data flag | FU now verified. Flag: 392 subs on 204 views (11-07), +10.5K subs in one day, then flat at 16,400 from 11-11 to 11-17; +500 in last 7 d. Likely view-count lag on a viral video, not proof of anything. |
| The Backstory @the-backstory-01 | 2026-10-16 | 2026-10-17 "Relaxing After a Long Day" (3:36, 564 views; list complete, 25 listed vs 24 count) | 17,500 / 4,220,480 / 24 (11-28) | 11-10 \| 4,090 \| +2,100 \| 332,010 → 11-11 \| 6,140 \| +2,050 \| 754,499 | 11-12 \| 8,450 → 11-13 \| 10,500 | **25** | 26 | **(a)** | Unchanged. New: the oldest upload is an unrelated 3-minute clip, so the documentary format effectively started later (first snapshot 11-09 already 1,990). |
| Gloam @Gloamdocs | **2025-11-12** | 2026-10-30 "How Binance Lost $6,300,000,000 in One Night" (list complete, 6/6) | 8,550 / 2,662,661 / 6 (11-28) | 11-02 \| 4,360 \| +2,390 \| 996,886 → 11-03 \| 5,900 \| +1,540 \| 1,285,714 | not reached | **4** | 356 | **(a′)** | Unchanged. One video = 2,584,815 of 2.66M views (97%). +60 subs in 7 d: one-hit, stalled. |
| Fortune & Fall @FortuneFall-c4u | 2026-10-11 | **2026-10-15** "How Tencent Secretly Built a Global Gaming Empire" (1,332 views; list complete, 18/18) | 7,030 / 2,718,150 / 18 (11-28) | 11-01 \| 4,830 \| +490 \| 1,668,525 → 11-02 \| 5,160 \| +330 \| 1,891,838 | not reached | **18** | 22 | **(a)** | **Changed:** v2 said FU 10-22 (RSS-based) and "5K 11 days after FU"; correct is **18 days**. Still qualifies. |
| Final Coordinates @FinalCoordinatesyt | 2026-10-01 | 2026-10-02 "Tiktokers Pushed Their Guides Off Trail. Found Dead Minutes Later." (978,975 views; list complete, 45 listed vs 44 count) | 25,700 / 6,028,356 / 44 (11-28) | 10-12 \| 3,290 \| +860 \| 338,978 → 10-13 \| 5,180 \| +1,890 \| 572,548 | 11-03 \| 9,830 → 11-04 \| 10,100 | **11** | 12 | **(a)**, content flag | FU now verified (was "reported"). Content-truth flag from v2 stands (not re-checked). |
| Anatomía de un Hackeo @anatomiadeunhackeo | 2026-10-17 | 2026-10-17 "Stuxnet: el virus que saboteó el programa nuclear de Irán" (list complete, 5/5) | 24,600 / 3,572,875 / 5 (11-28) | 11-04 \| 4,050 \| +410 \| 320,236 → 11-05 \| 5,250 \| +1,200 \| 387,551 | 11-07 \| 8,990 → 11-08 \| 10,500 | **19** | 19 | **(a)** | Unchanged; FU verified. Only 5 videos; +2,400 in last 7 d (still growing). |
| Archive in Minutes @ArchiveInMinutes | 2026-09-30 | Oldest public now 2026-10-18 "The ENTIRE History of the KGB in 13 Minutes" (list complete, 33/33; YouTube publishDate cross-check matches). vidIQ's *top videos* table also shows "The ENTIRE History of the Soviet Union in 16 Minutes", **2026-10-17**, 285,175 views, which is **not** in the 33 public uploads (its watch page returned LOGIN_REQUIRED logged out): FU ≤ 10-17 | 27,600 / 4,525,455 / 33 (11-29) | 10-27 \| 4,340 \| +600 \| 402,663 → 10-28 \| 5,190 \| +850 \| 491,827 | 10-31 \| 8,640 → 11-01 \| 10,200 | **11** (from 10-17) | 28 | **(a)** | Confirms the B2 resolution (5K day 28 from joined, ~11 from FU; 10K day 32 from joined, ~15 from FU). New: earliest video apparently removed or restricted. |
| Cruise Ship Uncovered @Cruise_Ship_Uncovered | 2026-10-03 | **2026-10-06** "Inside the Crew-Only Side of Icon of the Seas" (10,503 views; list complete, 29/29) | 13,500 / 4,514,957 / 29 (11-28) | 10-31 \| 4,100 \| +2,440 \| 1,102,989 → 11-01 \| 5,340 \| +1,240 \| 1,428,333 | 11-07 \| 9,480 → 11-08 \| 10,000 | **26** | 29 | **(a)** | **Changed:** v2 "5K ~day 21" assumed FU ~10-11; FU is 10-06, so **day 26**. Still qualifies (4-day margin from FU, 1 day from joined). |
| Exhibit Zero @ExhibitZeroo-z2i | 2026-09-29 | **2026-10-24** "He Murdered His Wife, After stalking her for Months" (list complete, 9/9) | 5,880 / 1,717,520 / 9 (11-28) | 11-17 \| 4,970 \| +570 \| 1,279,673 → 11-18 \| 5,390 \| +420 \| 1,364,673 | not reached | **25** | 50 | **(a′)** | FU now dated (v2 "active ~Nov"). +100 in 7 d: stalled just above 5K. |
| Hadalogy @Hadalogy | 2026-10-31 | Oldest listed 2026-11-15 "Challenger Disaster: What Navy Divers Found Inside the Crew Cabin" (2,162,836 views; 6 listed vs 5 count). But the 11-04 snapshot already shows 557 views, so **earlier videos existed and are no longer public**: FU between 10-31 and 11-04 | 5,540 / 2,903,623 / 5 (11-28) | 11-22 \| 4,700 \| +930 \| 2,243,049 → 11-23 \| 5,040 \| +340 \| 2,516,906 | not reached | **≤23** (≥19); 8 from the hit video | 23 | **(a)** via joined bound | New: early uploads removed; growth is one video (74% of views); +1,770 in 7 d but daily gain fell from +1,558 (11-19) to +30 (11-28). |
| FOIA Logs @FOIALogs | 2026-11-04 | 2026-11-09 "Welfare Check Exposes a Family's House Of Horrors \| Full Bodycam" (list complete, 13 listed vs 12 count) | 8,380 / 1,746,464 / 12 (11-28) | 11-21 \| 4,360 \| +830 \| 635,556 → 11-22 \| 5,070 \| +710 \| 875,932 | not reached | **13** | 18 | **(a)** | FU now verified. Format = re-published bodycam footage (rights/reuse risk; JUDGMENT: not a template we can copy). |
| Your Other Life @alex-pmr1 | **2026-09-19** | **2026-10-28** "30 Days Trapped on the 40th Floor During a Zombie Apocalypse" (list complete, 10/10) | 11,900 / 3,397,927 / 10 (11-28) | 11-18 \| 3,730 \| +1,000 \| 1,050,746 → 11-19 \| 5,280 \| +1,550 \| 1,270,920 | 11-24 \| 9,670 → 11-25 \| 10,100 | **22** | 61 | **(a′)** | FU ~10-28 **upgraded from estimate to FACT**. Also reached **10K on day 28 from FU**. |
| The Diaspora Files @TheDiasporaFiles26 | 2026-11-01 | 2026-11-01 "They Killed Him for Being a Jew — The Leo Frank Story" (4,568 views; list complete, 26 listed vs 25 count) | 40,500 / 2,013,045 / 25 (11-28) | 11-06 \| 4,120 \| +2,860 \| 143,019 → 11-07 \| 6,730 \| +2,610 \| 310,227 | 11-07 \| 6,730 → 11-08 \| 10,600 | **6** | 6 | **(a)** + data flag | v2's "RSS showed 6 videos" no longer applies (26 listed). Flags persist: first row 11-05 \| 1,260 subs \| 584 views; lifetime 20.1 subs per 1K views; still +8,800 in 7 d. Ratio is a flag, not proof. |
| Lived Inside @LivedInside | 2026-10-01 | 2026-10-05 "How 10 Men Really Lived Inside a B-17" (269,389 views; list complete, 15/15) | 12,300 / 3,472,815 / 15 (11-28) | 11-17 \| 4,200 \| +1,220 \| 891,416 → 11-18 \| 5,490 \| +1,290 \| 1,041,202 | 11-22 \| 9,780 → 11-23 \| 10,500 | **44** | 48 | **(c)** | Unchanged. At day 30 from FU: 11-03 \| 86 \| 11-04 \| 90. |
| Cave & Curious @cavecurious-k6e | 2026-10-04 | 2026-10-06 "How Did Humans Cook Before Pots?" (457 views; list complete, 22/22) | 5,760 / 618,869 / 22 (11-28) | 11-25 \| 4,870 \| +390 \| 543,198 → 11-26 \| 5,200 \| +330 \| 568,127 | not reached | **51** | 53 | **(c)** | Narrowed from "~46–53" to **51**. Day 30 from FU: 11-05 \| 68 \| +55 \| 9,451. |
| Axen @axencool | 2026-04-28 | 2026-04-28 "How Did Ancient Humans Survive the World's Deadliest Predators?" (list complete, 30/30) | 66,000 / 6,560,043 / 30 (11-29) | no daily rows before 10-31 (65,300). Monthly: June 2026 \| +17,900 \| end 41,100 | undated | ≤33 (EST: end-May ≈ 41,100 − 17,900 = 23,200) | ≤33 | **(b)** | Unchanged. Monthly table now starts June, so the May figure is arithmetic. +600 in 28 d. |
| Mack @mackexplains7 | 2026-05-21 | **not verified**: vidIQ lists only 48 of 146 videos (oldest listed 2026-10-07) | 95,900 / 13,627,374 / 146 (11-28) | no daily rows before 10-30. Monthly: June 2026 \| +40,947 \| end 41,200 ⇒ end May ≈ 253 (EST) | undated (June) | unknown (5K fell in June, ≤ day 40 from joined) | ≤40 | **(b)** | Unchanged. +2,800 in 28 d. |
| Ink Explainer @inkexplainer96 | 2026-04-09 | 2026-04-27 "The Real Reason Humans Started Wearing Clothes" (list complete, 22/22) | 182,000 / 32,165,804 / 22 (11-28) | Monthly: May 2026 \| +8,639 \| end 8,670 | undated (July) | ≤34 (5K date unknown) | ≤52 | **(b)** | Unchanged. Now growing again: +26,000 in 28 d, Oct +50,000 (V monthly). |

### 2.1 Net classification (FACT, with the caveats above)

- **(a) verified ≤30 days from first upload, joined-date bound also ≤30:** Born History (flag), The Backstory, Fortune & Fall,
  Final Coordinates (content flag), Anatomía de un Hackeo, Archive in Minutes, Cruise Ship Uncovered, Hadalogy, FOIA Logs,
  The Diaspora Files (flag) = **10**. Without a data/content flag: **7** (Backstory, Fortune & Fall, Anatomía, Archive in
  Minutes, Cruise Ship Uncovered, Hadalogy, FOIA Logs). v3 §1 had 8 unflagged; Born History moves to flagged because of
  the 392-subs/204-views row and +10.5K in a day (JUDGMENT: likely view lag; flag only).
- **(a′) ≤30 days from verified first upload, older account:** Gloam (4), Exhibit Zero (25), Your Other Life (22) = **3**.
  Your Other Life's FU is now FACT, not estimate.
- **(b) estimate:** Axen, Mack, Ink Explainer (April–May launches, monthly data only). Unchanged.
- **(c) late:** Lived Inside (44), Cave & Curious (51). Unchanged.
- **Margins:** Cruise Ship Uncovered is the only F1-core "(a)" case, at **day 26 from FU** (not 21). Fortune & Fall is day 18 (not 11).
- **Pattern (JUDGMENT):** in at least 5 of the 13 (a)/(a′) channels (Born History, Gloam, Fortune & Fall, Exhibit Zero,
  Hadalogy), growth came from one or two videos and daily gains fell to double digits or zero within ~2 weeks of the hit.

## 3. Failure / saturation sweep (YouTube search, "This month" filter)

**Method (FACT):** `https://www.youtube.com/results?search_query=QUERY&sp=EgIIBA%253D%253D`, fetched 2026-11-29 logged out,
`Accept-Language: en-US`, from a US-egress cloud IP (region unknown/likely US). Parsed `ytInitialData` first page only
(≈10–20 results; YouTube returns more only via continuation calls, which I did not make). Subscriber/video/joined counts
for small channels come from each channel's YouTube `/@HANDLE/about` page (FACT, 2026-11-29) because vidIQ returned
"Not found" (HTTP 404) for all of them: **vidIQ does not track most sub-1K channels**, so a vidIQ-only sweep cannot see failures.
Limitations: first page only, relevance-ranked and personalised by IP/region/language; not a census; "this month" is
YouTube's rolling window; relative upload ages ("3w ago") only; subscriber counts are rounded and some hidden.

`"how people survived before"` (exact query) returned 0 results in the filtered page (search estimated 5.4M results
overall); the variant `"how did people survive before"` was used instead.

### 3.1 Template: "How did people / humans survive before X" (F2 family)
20 of 20 results were small channels. All videos 1–453 views except where noted. (subs / videos / joined, YouTube, 2026-11-29)

| Channel | Subs | Videos | Joined | Example title (age, views) |
|---|---|---|---|---|
| Side Worlds @SideWorlds | 44 | 34 | 2026-11-09 | How Did Humans Survive Before Modern Medicine ? (10d, 177) |
| Ijaad Nama @IjaadNama | 33 | 14 | 2026-09-29 | How Did People Survive Before Refrigerators? (1d, 256) |
| The Nature Made Us @thenaturemadeus | 3 | 25 | 2026-08-25 | …Survive Before Added Salt? (3w, 95) |
| MV @mv3409 | 319 | 46 | 2019 | …Before Electricity? (A Day in 1850) (2w, 105) |
| Medic History @Medichistoryy | 11 | 9 | 2017 | …Before Modern Medicine? (3w, 81) |
| Atlas Of Before @AtlasOfBefore | 139 | 10 | 2026-04-23 | How Did Anyone Survive Without Heating? (9d, 87) |
| Zona Invisible @ZonaInvisibleTV | 3 | 7 | 2026-05-23 | …Survive the Ice Age Before Clothes Existed (9d, 99) |
| Zenvorix Doodlivo @ZenvorixDoodlivo | 1 | 8 | 2026-11-16 | …Survive Sickness Without Medicine? (1d, 1) |
| Ancient Humans Journal @AncientHumansJournal | 1 | 19 | 2026-09-19 | …Survive for Millions of Years? (4d, 13) |
| Ally Through Time @AllyThroughTime | 2 | 37 | 2026-10-07 | …the Dark 300 Years Ago? (2w, 20) |
| BEFORE US ERA @before-us-era | 127 | 4 | 2020 | …Without Medicine? (11d, 137) |
| History Brain @HistorySimplified-l9w | 15 | 22 | 2026-10-30 | …Freezing Winters Without Modern Heating? (7h, 6) |
| Ashfall @OfficialAshfall | 30 | 10 | 2025-10-31 | …Without Glasses? (6d, 453) |
| Oddora @oddora_sefi | 1 | 11 | 2026-09-24 | …Deadly Winters? (4d, 5) |
| REAL ZONE @RealZoneMysteries | hidden | 2 | 2026-11-13 | …Before the Internet? (10d, 11) |
| Patients of the Past @PatientsofthePast | 1 | 8 | 2026-10-23 | …a Burn Before Modern Medicine? (8d, 122) |
| Inked Epoch @InkedEpoch | 2 | 7 | 2026-11-01 | …-40°C? (Before Electricity Existed) (2w, 7) |
| Once Upon Humanity @OnceUponHumanity_9 | 1 | 3 | 2026-11-08 | No Electricity, No Phones… How Did Humans Survive? (2w, 36) |
| Before Modern Things @BeforeModernThings | hidden | n/a | 2026-04-21 | …Survive the Ice Age? (3w, 100) |
| TimeTales @TimeTales-g8s | hidden | 1 | 2026-10-31 | …Before Electricity? (9d, 34) |

**Saturation: 20 distinct channels on one results page, 0 with >1K subs; 11 joined Sep–Nov 2026.**
Control query `"what did ancient humans"` (this month): 17 results from 16 channels incl. Cave & Curious (101K views); many
"What Did Ancient Humans Do For Pleasure?" near-duplicates (5 channels, same title, 3w–1d old, 4.6K–22K views).

### 3.2 Template: "What did medieval people …" (F2 family)
14 results: 3 established channels (Medieval Mindset @MDVL_mindset 285K subs; Modern History TV; Gone Medieval) and
**11 small channels**, 10 of them with ≤709 subs: InkMotion (47 subs/81 videos), The Unrecorded Age (1/9, joined 2026-10-29),
Otto Explains (2/70, joined 2026-10-31), Everyday Past @SirToadExplains (709/22), Hum Fig (11/32, joined 2026-10-19),
Pvexplains (2/1, 2026-11-01), Life Back Then (8/20, 2026-10-12), Medieval Life Uncovered (3/11, 2026-09-23),
Oops, Explained (hidden/3, 2026-11-02), Medieval, Badly (29/52, 2026-07-25). Their template videos had 11–680 views.
Exception: Medieval Sisters @MedievalSisters 15,400 subs / 130 videos, joined 2026-04-29, +5,100 in 28 d (vidIQ, 11-28).
**Four channels used the identical title "What Did Medieval People Actually Do All Day?"** within ~3 weeks.

### 3.3 Template: "Anatomy of a heist" (F3-style)
11 results, **all tiny**: Anatomy of a Breach (11 subs/13 videos, joined 2026-11-04; video 11 views), The Heist Anatomy
(14/70, 2026-10-26; 5–8 views), Fortune Anatomy (hidden/3; 33 views), THE ANATOMY OF HACKS (1/2, 2026-10-24; 5 views),
Heistonomy (189/36; 4 views), Crypto Phrenik (56/225; 11 views), Mob Files @ThoughtExperiment3B (11/15, 2026-05-15; 43 views),
plus off-template hits. **Bangladesh Bank heist covered by 2 new channels in 3–5 days, 5 and 11 views.** No breakout visible.

### 3.4 Template: "Life inside X" (F1 core)
20 results, mixed. Winners: Lived Inside (1.31M and 509K views), Otherside Narrations @OthersideNarrations (54,000 subs,
joined **2026-10-21**, +50,320 in 28 d, vidIQ 11-28; sci-fi "megastructure" fiction, not history), How They Lived
@HowTheyLived.History (6,010 subs, joined 2026-09-28, +4,100 in 28 d), Colossal Feats (2.53M-view video).
Small/failed: **Kilroy Inside @KilroyInside, 44 subs / 15 videos, joined 2026-08-28**, uploaded "The Real Life Inside a T 34
Tank in the Russian Winter" 12d ago (645 views), a near-verbatim copy of Lived Inside's 1.3M-view title; Megacity Diaries
(490 subs/2 videos, joined 2026-11-21, one 69K-view video); WHW Stories "Life Inside a Medieval Castle" (120 views; channel 71.5K subs);
Hearth And Helm collab (201 views). **≈8 distinct small channels (<5K) in the template on page 1.**

### 3.5 Template: "How X actually worked" (F1 core)
Phrase is generic (tech, AI, fitness results dominate); history-specific small channels: Keystone TV @KeystoneTVx (434 subs/8
videos, joined 2026-10-22; Constantinople walls in 3D, 8,896 views in 1d; channel 234K views), Coldrange @Coldrange (1.46K
subs/6 videos, joined **2026-11-10**; "How the Katana Actually Worked" 230K views), Eli Morrow (190/11, joined 2026-11-03;
75K-view video), Garold @RealGarold (847/8; 106K), The Deep Clock (20/66, 2026-08-20; 11 views), Terrain & Tactics (1,470/24).
Exploded Works @explodedworks (14,100 subs, joined 2026-09-28, +11,440 in 28 d; 3D tech explainers). **≈6 small channels;
this template still shows new channels getting 75K–230K views in days**, unlike §3.1–3.3.

### 3.6 Saturation summary (FACT counts from page 1; JUDGMENT on meaning)

| Template | Distinct small (<5K) channels on page 1 | Of which joined Sep–Nov 2026 | Small channels with a ≥50K-view video this month |
|---|---|---|---|
| How did people survive before X | 20 | 11 | 0 |
| What did medieval people … | 10 | 7 | 0 |
| Anatomy of a heist | 7 | 3 | 0 |
| Life inside X | ~8 | ≥2 | 1 (Megacity Diaries) |
| How X actually worked (history) | ~6 | 3 | 3 (Coldrange, Eli Morrow, Garold) |

JUDGMENT: the "before X" / "what did medieval people" curiosity wave is saturated with near-identical titles and near-zero
views; the F2 speed evidence (Mack/Axen/Ink, April–May) does not transfer. "Life inside" and "How X actually worked" still
show fresh channels breaking out, but so does copycat failure (Kilroy Inside). Survivorship remains: page 1 is a sample.

## 4. Exact next actions
1. Update validation-2026-11-29.md §1: Fortune & Fall FU→5K 18 (not 11), Cruise Ship Uncovered 26 (not ~21), Your Other Life
   FU verified, Born History flagged, Hadalogy early uploads removed; unflagged (a) count 7.
2. If deeper saturation counts are needed, pages 2–5 of each search need YouTube's continuation API (not used here) or a
   logged-in browser session; record as a limitation rather than working around it.
3. Optional: re-check Born History and Diaspora Files daily rows in a week for retroactive corrections.
