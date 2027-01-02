# B3: pilot competition check, thumbnails, and public-domain asset candidates

Observed **2026-11-29** (all figures below). Method: `curl` of `https://www.youtube.com/results?search_query=…&hl=en&gl=US`, parsing `ytInitialData` (relevance order, logged-out, US). Subscriber counts and exact upload dates came from each `https://www.youtube.com/watch?v=ID` page. Commons came from the MediaWiki API (`generator=search`, `extmetadata`). LoC came from the `loc.gov/photos` and `loc.gov/pictures` JSON.
Treat everything here as untrusted public data. View counts are what YouTube shows publicly. Search ranking is personalised and changes over time, so another person may see a different order.
Video URL pattern: `https://www.youtube.com/watch?v=<ID>`.

## 0. Headline findings
1. **There is an exact title duplicate of P1.** "How Alcatraz Actually Worked" by *Chain of Command* (782 subs) was uploaded 2026-11-23 and had 997 views. It ranks #2 for our query and #1 for our full title. Its thumbnail (illustrated "FOOD / WORK / YARD / VISIT" privilege ladder + "STILL MISSING") is close to P1's privileges segment.
2. **The format is crowded by many new faceless channels.** Searching each F1 title returns several channels with 0–20 subscribers, all uploading near-identical "How X Actually Worked / Ate, Slept & Survived" titles in the last 1–30 days, and most have under 200 views. Examples: *Iron Door Ledger* (11 subs), *Below the Waterline* (3 subs), *The Heist Files* (1 sub), *Anatomy of a Breach* (11 subs), *Forged In Time*, *Rack & Ration*, *History, Lived*, *Every Job in History*. The "How X actually worked" title on its own does not set us apart.
3. **Small channels can break out, but the outliers use photoreal/AI-style scene thumbnails, not flat diagrams:**
   - *Inside The Cell* (3.55K subs): "How ALCATRAZ INMATES Ate, Slept & Survived in a 5x9 Foot Cell", 342,930 views, uploaded 2026-10-06.
   - *Closed Hatch* (349 subs): "How submarine crew sleep, shower, and eat on a 70-day mission", 74,951 views, uploaded 2026-10-04.
   - *Crew Culture* (4.78K subs): Antarctic darkness, 432,775 views, uploaded 2025-10-05.
   - *Coldman Survival* (3.15K subs): 28,804 views, uploaded 2026-09-20.
   - *GlimmerGlimpses* (5.92K subs): "Brutal Reality of Living on a WW2 Aircraft Carrier", 90,691 views, uploaded 2026-03-20.
   - *History Reconstruction* (43.4K subs): "AI Reconstruction" Ellis Island, 107,758 views, uploaded 2026-06-30.

   Survivorship bias: these are the visible winners. The dozens of zero-view clones are the base rate.
4. **The P3 thumbnail concept is already in use.** *Blueprint Casebook* (4.06K subs) posted "The Antwerp Diamond Heist, Drawn on the Blueprint" on 2026-11-12. Its thumbnail is a navy blueprint with a safe-box grid and "123 OR 109?", much like our P3 mock and planned visual identity. It showed **0 views** at observation. That is weak evidence that the blueprint style alone does not win clicks.
5. **"Anatomy of a heist" search intent is fiction/screenwriting** (Sanderson, Kowal, Italian Job structure). The "Anatomy of" phrase carries no search demand for true crime. P5 Bangladesh has a near-duplicate posted 5 days ago ("The Bangladesh Bank Heist Wasn't Stopped by a Typo", *Anatomy of a Breach*, 11 views).

## 1. Search results (top 15–16 per query)
Format: rank | ID | title | channel | views | age | length.

### Q1 "how alcatraz actually worked"
1 | _YC-YyFGg8E | The Genius Design of Alcatraz | Deconstructed (445K subs) | 711,914 | 8mo (2026-03-14) | 23:37
2 | u7AJ7HO-t3Q | **How Alcatraz Actually Worked** | Chain of Command (782 subs) | 997 | 5d (2026-11-23) | 8:48
3 | mkB4RGcF-NQ | How Alcatraz Has Changed Throughout History | Smithsonian Channel | 66,066 | 8y | 1:46
4 | 4s0FBfDlYa0 | The Entire History of Alcatraz in 17 Minutes | Thomas Relives History | 13,842 | 3mo | 16:49
5 | za34HuD8ca4 | The Genius Escape of Alcatraz Prison | Atrium | 1,211,915 | 9mo | 26:25
6 | s4iRCanCf4k | How Three Inmates Escaped Alcatraz | HISTORY | 5,100,191 | 2y | 10:17
7 | kDb-cEUOl6o | What It Was Like To Be A Prison Guard at Alcatraz | Weird History | 350,652 | 4y | 10:54
8 | GLXj3Mm-C-k | What It Was Like To Be An Inmate At Alcatraz | Weird History | 7,151,956 | 7y | 13:03
9 | GYY7RaehgGw | How Alcatraz Became America's Most Feared Prison / History For Sleep | History For Lunatics | 4,284 | 4mo | 3:08:26
10 | aDvtziub3No | 25 SHOCKING Meals ACTUALLY Served to Prisoners on Alcatraz | America Off the Menu | 333,607 | 7mo | 26:31
11 | JlWKlv58Dnc | How Alcatraz's Engineering Flaws Made Escape Possible | Pure Engine | 68,648 | 6mo | 51:08
12 | QOksV9scX-I | Could Anyone Really Escape Alcatraz Alive? / MythBusters | MythBusters | 124,632 | 3w | 49:29
13 | fW7cG0apZwU | Drain Alcatraz (Full Episode) | National Geographic | 8,477,389 | 3y | 47:23
14 | xvIZQV70RHM | Alcatraz Island Complete Guide | California Through My Lens | 419,358 | 4y | 10:58
15 | qr4MSVxfYBE | The Incredible Alcatraz Prison Break | BuzzFeed Unsolved Network | 17,249,184 | 8y | 23:18

### Q2 "alcatraz daily life"
1 | r1DtX48TKuI | A Day in the Life of Alcatraz Prisoner | The Infographics Show | 219,841 | 5y | 8:01
2 | GLXj3Mm-C-k | What It Was Like To Be An Inmate At Alcatraz | Weird History | 7,151,956 | 7y | 13:03
3 | pwI8xPaPe5s | Alcatraz Escape Mystery FINALLY Solved in 2025! | mindgap | 724,657 | 1y | 26:25
4 | KMc1KM6TIFE | This Is What Life In Alcatraz Was Really Like | Grunge | 271,703 | 6y | 11:02
5 | cykbRmczbbI | Alcatraz (1940): How Was The Daily Routine Of The Worst Criminals… | Prisoners Inside | 660 | 9mo | 21:15
6 | xvIZQV70RHM | Alcatraz Island Complete Guide | California Through My Lens | 419,358 | 4y | 10:58
7 | 6O-5K-0hDmU | Inside Alcatraz The Future Mega Prison of America | Nick Shirley | 594,264 | 1y | 20:50
8 | 62KnXKNbvc4 | How ALCATRAZ INMATES Ate, Slept & Survived in a 5x9 Foot Cell | Inside The Cell (3.55K subs) | 342,930 | 1mo (2026-10-06) | 17:24
9 | i2lcDQjoOkg | Alcatraz Prison Inmates: Life Behind Bars | The Infographics Show | 707,822 | 4y | 27:18
10 | LFgua8cWJQo | How ALCATRAZ INMATES Ate, Slept & Survived in a 5x9 Foot Cell (same title) | Lockdown Hours (87 subs) | 650 | 3w (2026-11-02) | 14:02
11 | E8fNLARcWjg | What Daily Life Was Really Like Inside Alcatraz Prison | Wealore | 18 | 3mo | 4:21
12 | gDotyFXrVWc | Daily Life as an Alcatraz Inmate | Open Roading | 2,844 | 4y | 10:26
13 | kDb-cEUOl6o | What It Was Like To Be A Prison Guard at Alcatraz | Weird History | 350,652 | 4y | 10:54
14 | vr9YJy-00hk | AL CAPONE - Facts from Alcatraz | RARE History | 398,348 | 3y | 6:59
15 | wx_nSAZLz_M | A Day In The Life Of A Prisoner In Alcatraz | A Day In History | 25,380 | 4y | 8:22

Lockdown Hours copied the Inside The Cell title word-for-word within four weeks and got 650 views. Copying the title did not copy the result.

### Q3 "life on a wwii aircraft carrier"
1 | 3d16hby1nUw | The Brutal Reality of Living on a WW2 Aircraft Carrier | GlimmerGlimpses (5.92K) | 90,691 | 8mo (2026-03-20) | 28:47
2 | VBrABpbKfVo | Life on an Aircraft Carrier in WW2 was Miserable | Hidden History (101K) | 62,502 | 7mo (2026-04-05) | 11:44
3 | M5F29yEqkd0 | **How 3,400 Men Survived Hell on a WWII Aircraft Carrier** | Sail&Steel | 8,502 | 7mo | 14:32
4 | VSv2HLkHEN0 | USS Yorktown: What Life Was Like Onboard An Aircraft Carrier During WW2? | Timeline | 497,724 | 1y | 1:01:27
5 | VIB9-WyAQyo | I Spent the Night on a WWII Aircraft Carrier | Cassie's Compass | 280 | 4mo | 3:52
6 | mYLFJBHYzx4 | The Terrifying Reality of Living Inside a WW2 Japanese Aircraft Carrier | Xtreme War Engineering | 28,937 | 4mo | 11:22
7 | wlMBRcUQjMM | Exploring the USS Lexington | The Daytripper | 53,725 | 1y | 4:20
8 | chmn0ereLLs | Life on a Japanese Aircraft Carrier During WW2 Sucked | GlimmerGlimpses | 10,749 | 4mo | 43:32
9 | LcJyPf4hdQ0 | Everyday Life Aboard An Aircraft Carrier In The Pacific Theater | War Stories | 68,232 | 1y | 1:01:27
10 | n1hNb5Faf7w | What Life on a WW2 Aircraft Carrier Was Really Like | Rack & Ration | 36 | 10d | 14:52
11 | _Hf3zQGYPRE | How the US Navy Built Carriers Faster Than Japan Could Sink Them | Logistics of Victory | 8,507 | 6h | 19:04
12 | j0gc2OLfap0 | What if a Single Modern Aircraft Carrier Travelled to 1941 Pearl Harbor | The Infographics Show | 1,307,009 | 1y | 11:15
13 | hAb9lTgVolY | The Brutal Reality of Life on a WWII Aircraft Carrier | WW2 Frontlines & Stories | 13 | 7mo | 39:08
14 | lq9HmS69j1Q | Life on the Hornet was Worse than Hell | GlimmerGlimpses | 52,081 | 3mo | 41:44
15 | cRhl4f3AL9o | Every WW2 Aircraft Carrier EXPLAINED in 16 Minutes | Legion Lab | 101,722 | 9mo | 16:12

### Q4 "aircraft carrier crew life ww2"
1 | VBrABpbKfVo | Life on an Aircraft Carrier in WW2 was Miserable | Hidden History | 62,502 | 7mo | 11:44
2 | k-uhNtAvGcY | Every Job on a WW2 Aircraft Carrier (Only 1 of 30 Survived) | Every Job in History | 8 | 5d | 9:43
3 | 3d16hby1nUw | The Brutal Reality of Living on a WW2 Aircraft Carrier | GlimmerGlimpses | 90,691 | 8mo | 28:47
4 | 5s51FfplhjQ | What's It Like Aboard a WW2 Aircraft Carrier? Let's Visit the USS Hornet | Invicta | 152,202 | 7y | 19:15
5 | M5F29yEqkd0 | How 3,400 Men Survived Hell on a WWII Aircraft Carrier | Sail&Steel | 8,502 | 7mo | 14:32
6 | QeJHsHff-A0 | How WW2 Aircraft Carrier Crews Ate, Slept & Survived… at Midway | yupeng li / Military Insider | 715 | 3mo | 15:02
7 | -wj0_mYXkzk | What Life Was Really Like on a WWII Aircraft Carrier | WW2 Battle Tales | 12 | 8mo | 23:10
8 | UbTzBrPmr-o | How Aircraft Carrier Crew Eat, Sleep & Survive for Months on Sea (modern) | The Daily Navy | 3,524,229 | 1y | 18:28
9 | p0JBCriPfpU | How Aircraft Carrier Crews EAT, SHOWER & SLEEP (modern) | The Daily Navy | 15,439,396 | 8mo | 19:51
10 | YEWnexvyQIU | Your Life as Every Rank on a WW2 Aircraft Carrier | History, Lived | 49 | 12d | 7:05
11 | mYLFJBHYzx4 | The Terrifying Reality of Living Inside a WW2 Japanese Aircraft Carrier | Xtreme War Engineering | 28,937 | 4mo | 11:22
12 | YOnmXY9JmsA | Inside a WWII American Aircraft Carrier: How Sailors Ate, Slept and Worked Below Deck | American Navy Rewind | 2,076 | 2w | 27:24
13 | qcK1DFzqMxA | Being on a Japanese Aircraft Carrier in WW2 Sucked | GlimmerGlimpses | 24,810 | 6mo | 29:08
14 | chmn0ereLLs | Life on a Japanese Aircraft Carrier During WW2 Sucked | GlimmerGlimpses | 10,749 | 4mo | 43:32
15 | 9ZRCNR_6TqQ | The Deadliest Jobs on a WWII Carrier Flight Deck, Ranked | General Quarters | 196 | 1mo | 10:11

The modern-carrier "eat, shower & sleep" videos (*The Daily Navy*, 3.5M and 15.4M views) show where the demand is. The WWII versions sit one to two orders of magnitude lower.

### Q5 "antwerp diamond heist"
1 | FDIhoG4-P6E | $100 MILLION DIAMOND HEIST / History's Greatest Heists with Pierce Brosnan | HISTORY | 488,700 | 3y | 12:12
2 | WYykC5_o6dU | The Biggest Diamond Heist in History | Lume (370K) | 617,514 | 1y (2025-09-02) | 18:18
3 | UrAgsQRFNdk | Diamantroof Antwerpen: hoe het plan kon slagen / 2008 | VRT Heimwee | 145,262 | 1y | 52:23
4 | 45el4Qlaj-E | The $100 Million Belgian Diamond Heist Explained | RealLifeLore | 2,514,178 | 7y | 9:50
5 | sj_bK_janbY | The 2003 Antwerp Diamond Heist: How $100M Vanished Without a Trace | GlobalGANG | 7,815 | 1y | 1:15:39
6 | YwS3sy45qlc | How a Sandwich Ruined an Incredible $100 Million Robbery | Shortary | 603,525 | 1y | 28:34
7 | mV-cSkLPEGA | Inside the $100 Million Diamond Heist / Antwerp's Missing Diamonds | False Profits | 3,427 | 1y | 14:21
8 | U3XH3iU6ig0 | The Untold Story Of The World's Greatest Diamond Robbery | Robbers IQ | 297,027 | 2y | 43:16
9 | CFFMxug8iGY | How It VANISHED Without A Trace! / Antwerp Diamond Heist | view wise | 92 | 1mo | 8:49
10 | grVxYISlF2A | The Perfect Heist: $100 Million Stolen in Complete Silence | Nova Uncovered | 570 | 4mo | 20:45
11 | 4AbF9QmXbJY | The $100 Million Antwerp Diamond Heist Explained | StoriesLL | 245 | 2mo | 2:51
12 | jytANGsrTiE | Pinaka Malaking Diamond Heist sa Kasaysayan (Tagalog) | Moobly TV | 567,111 | 5y | 17:53
13 | r_FD4hZOYZk | The Insane $100 Million Antwerp Diamond Heist That Failed | Dengg | 117,746 | 4y | 8:54
14 | utyw3c1J-Q4 | The Biggest Diamond Heist - How did it happen? | Sanath SB | 11,857 | 1y | 18:23
15 | -thi3Z6blqo | Antwerp Diamond Heist Duniya Ki Sabse Badi Diamond Chori Kaise Hui | Speechless Dopamine | 54 | 3mo | 4:15
16 | s0z0A0V5BGY | The Antwerp Diamond Heist / The Vault That Should Not Have Opened | SnoozeCrime | 794 | 7mo | 1:58:22

Large channels have covered the topic heavily: RealLifeLore (2.5M), HISTORY, Lume, and Shortary all have 0.5M or more. Recent small-channel uploads get under 1K views.

### Q6 "anatomy of a heist"
1 | _5HS08_RAGk | Anatomy of a Heist Trailer | Michael Gomes | 7,160 | 16y | 2:50
2 | O5g3ChAu0ac | The Italian Job Structure: A Superior Framework for Heist Stories | Story Marc | 1,839 | 4y | 4:33
3 | u93zuIbln3c | An Anatomy Lesson / Money Heist | VTM Studios | 53 | 5mo | 2:48
4 | TOMUfql2Smc | CRACK THE CODE to Heist Story Structure! | Mary Robinette Kowal | 10,629 | 3y | 22:04
5 | KbyDNRsrhUo | Breaking down "The Heist" Plot Archetype | Brandon Sanderson | 79,408 | 6y | 15:43
6 | seuIeUKYOeA | The Bangladesh Bank Heist Wasn't Stopped by a Typo | Anatomy of a Breach (11 subs) | 11 | 5d (2026-11-23) | 12:05
7 | 45hLQ0IlC78 | Anatomy of a Heist The True Hero of Ali Baba | known stories | 1 | 4mo | 5:01
8 | w3SMC-t22LU | Anatomy of a Vice Heist… | Taha Ali | 3 | 6d | 8:59
9 | Szwo2YjopGA | APT32 and the Anatomy of a Digital Heist | jemuel | 26 | 7mo | 5:07
10 | JeT2ZyxUYrg | Anatomy of a Modern Heist | Hamza Alsakkal | 90 | 11mo | 8:18
11 | xVCDZWAqBfY | The anatomy of a bank heist | T H A T Chapter | 7 | 1y | 9:44
12 | 49RnkVSVsRQ | The $1 Billion Heist That Failed Because of One Word | Fortune Anatomy | 33 | 3d | 12:59
13 | 7Gd-yA9RFcc | Anatomy of an Art Heist | Brian Lewein | 7 | 11y | 0:31
14 | J85fwcSviZ0 | Anatomy Of A Digital Heist | Nutec Tech Inc | 9 | 11mo | 7:03
15 | xdeAQ0ZD7CA | How To Pull Off The Perfect Heist Film | Fandor | 22,443 | 9y | 3:34

## 2. Duplicate check of the 10 F1 titles (validation §5.1), top 6 results for each exact title
| # | Our title | Exact or near duplicates found (channel, views, age) | Verdict |
|---|---|---|---|
| 1 | How Alcatraz Actually Worked, Day to Day | "How Alcatraz Actually Worked" (Chain of Command, 997, 5d); "What Life on Alcatraz Was Really Like: Meals, Rules and Silence" (Iron Door Ledger, 11 subs, 204, 2w); "24 Hours Inside Alcatraz: A Day as a Prisoner (1962)" (Anomalies, 36, 1d); "What the First 24 Hours on Alcatraz Did to a New Inmate" (Count Clear, 55, 2w) | **Exact duplicate. Retitle.** |
| 2 | How 3,000 Sailors Actually Lived Inside a WWII Aircraft Carrier | "How 3,000 Sailors Ate, Slept & Survived Below Deck on a WW2 Aircraft Carrier" (Below the Waterline, 3 subs, 120, 2mo); "Life Aboard a WW2 Aircraft Carrier: 3,000 Men on a Floating Airfield" (Forged In Time, 1, 2d); "How 3,400 Men Survived Hell…" (Sail&Steel, 8,502, 7mo) | **Near duplicate, including the number** |
| 3 | How the Titanic's Kitchens Fed 2,200 People a Day | "How Titanic Fed More Than 2,000 People Every Day" (Aboard 1912, 120, 11d) | Near duplicate |
| 4 | How a Medieval Castle Survived a Six-Month Siege | "How a Castle Outlasts a Six-Month Siege" (acMour, 48, 2w); "This CASTLE SURVIVED 6 MONTHS Under SIEGE" (1,201, 2mo); "Life Inside a Castle Under a 6-Month Siege" (201, 8d); "How Did a Castle Feed 1,200 People Through a 6-Month Siege?" (5, 3w) | Near duplicate ×4 |
| 5 | How Antarctic Stations Survive Six Months of Darkness | "How Antarctic Crews Survive Six Months of Total Darkness" (CREW OF ONE, 2,978, 3mo); "How Do Antarctic Research Stations Survive 6 Months of Total Darkness?" (Maritos, 868, 3mo); Crew Culture 432,750 (1y); Coldman Survival 28,803 (2mo) | Near duplicate ×4; one large outlier |
| 6 | How a Submarine Crew Lived Underwater for 70 Days | "How submarine crew sleep, shower, and eat on a 70-day mission" (Closed Hatch, 349 subs, 74,951, 1mo); "70 Days Underwater — …Ohio Class" (Operation Geo, 182, 6mo); Submarine Insider 8.6M; IMD Aviation 4.0M | Near duplicate (same "70 days" hook) |
| 7 | How the Pony Express Actually Moved Mail Across America | "How Did the Pony Express Relay System Actually Work in 1860?" (334, 4w); "Pony Express: How It Worked—and Why It Lasted Only 18 Months" (3, 2w); 4 others posted in the last 5d–1mo | Near duplicate ×6 |
| 8 | Anatomy of the Antwerp Diamond Heist | "How the Antwerp Diamond Heist Actually Worked" (The Heist Files, 1 sub, 2 views, 8d); "…Drawn on the Blueprint" (Blueprint Casebook, 0 views, 2w); "…Undone by the Fine Print" (mrmy, 46, 2d) | Near duplicate in both format and visual style |
| 9 | Anatomy of the Bangladesh Bank Heist | "Bangladesh Bank Heist: One Typo Saved $850 Million" (Narrata, 1, 4d); "Bangladesh Bank Heist Explained: $1 Billion vs. One Typo" (Heistory, 9, 1d); "…Wasn't Stopped by a Typo" (Anatomy of a Breach, 11, 5d); BBC World Service 308K (5y) | Near duplicate ×4 this week; the "one typo" thumbnail concept is taken |
| 10 | How Ellis Island Processed 5,000 People a Day | "Ellis Island The Inspection Line Behind the American Dream" (Awz, 63, 2mo); "How People Lived Inside Ellis Island… AI Reconstruction" (History Reconstruction, 107,758, 4mo) | Partial overlap |

Interpretation (judgement, not verified): the "How X worked / ate, slept & survived" niche appears to be one that **mass-produced AI documentary channels have recently moved into**. Their titles converge on the same phrasing within days, and almost all get under 200 views. A new channel would compete in that pool unless its packaging and quality clearly stand apart. This contradicts the assumption that F1 is under-served, and it should go to ChatGPT before D-0004.

## 3. Thumbnails (hqdefault downloaded to scratchpad `thumbs2/`, not in repo)
Viewed: top 5 for each of Q1–Q6, plus 6 outliers (Inside The Cell, Closed Hatch, Crew Culture, History Reconstruction, Deconstructed, Blueprint Casebook).

Patterns:
- **Outliers and winners use a single photoreal scene with one human focal point** (a man in orange on a cell bunk, sailors in curtained bunks, a selfie in an Antarctic mess). Many are clearly AI-generated "reconstructions". Text is short (0–3 words: "70 DAYS", "THIS CONTROLLED EVERY CELL") and large, in yellow/white/red.
- **Archival photos colourised or with high contrast** (WWII berthing and washroom, the Alcatraz dining hall) are common on carrier and Alcatraz videos. Mugshots plus a red arrow and "BREAKING NEWS" appear on escape videos.
- **Heist videos use faces** (Pierce Brosnan, the real suspect), vault-door photography, "$100,000,000" speech bubbles, and pink/orange label bars (Lume, RealLifeLore).
- **Flat illustrated styles** appear (Infographics Show cartoons; Chain of Command's stick-figure privilege ladder), but none of the recent small-channel winners used one. Blueprint Casebook's diagram style, the closest match to ours, had 0 views.

Compared with our mocks (`production/pilots/P*/thumbnail-mock.png`):
- P1 (grid of dark cells, one lit, big two-line title, "1934–1963" tag) has **too much text** (title repeated in the thumbnail) and **no human or object focal point**. It reads as a title card. The lit-cell idea is good but is too small at mobile size.
- P2 (flat grey hull with orange bunk rows, "3,000 SAILORS. ONE SHIP.") is clear, but it competes against real 1940s berthing photos that look more vivid. Real PD photos of berthing exist (see §4), so a hybrid of photo plus orange cutaway overlay is an option.
- P3 (vault ring with numbers 1–4, "ANATOMY OF THE ANTWERP DIAMOND HEIST", "10 LAYERS OF SECURITY?") closely resembles Blueprint Casebook's live thumbnail, which had 0 views. Every competitor shows the vault door or a face. The question tag is the strongest element.
- Suggested test (for ChatGPT to decide): for one pilot, make A/B thumbnails, one in our diagram style and one archival-photo-plus-diagram-overlay with at most 3 words. Use YouTube's Test & Compare once the channel exists (no cost).

## 4. Public-domain and licensed asset candidates
Licence text is **as stated on the Commons file page metadata (`LicenseShortName`) or LoC rights advisory on 2026-11-29**. Each one must be re-checked on the file page before use, and Commons "Public domain" tags are claims by uploaders. Nothing was downloaded except YouTube thumbnails to scratchpad. Commons rate-limited (HTTP 429) repeatedly, and LoC returned 503 or timed out on several queries, so the lists are shorter than intended in places.

### P1 Alcatraz (14)
| # | URL | Title / content | Author | Licence as stated | Note |
|---|---|---|---|---|---|
| 1 | https://commons.wikimedia.org/wiki/File:Alcatraz_Dining_Hall_prisoners.jpg | Prisoners in the dining hall (period photo) | Carl Sundstrom, Alcatraz records clerk | Public domain (Commons); credit links to an NPS GOGA page | Best period image. Confirm PD-USGov reasoning, since federal employee status is claimed |
| 2 | https://commons.wikimedia.org/wiki/File:Plan_of_Alcatraz.jpg | Cellhouse plan, 1949 | U.S. National Park Service; cleanup by npmaps.com | Public domain | Good base for our cutaway |
| 3 | https://commons.wikimedia.org/wiki/File:Plan_of_Alcatraz_Prison_Towers_at_the_Dock_and_Power_House_1940.jpg | 1940 plan of towers/dock/power house | GSA Public Buildings Service (NARA) | Public domain | Supply-boat/dock segment |
| 4 | https://commons.wikimedia.org/wiki/File:California_-_Alcatraz_Island_-_NARA_-_23935533.jpg | Alcatraz Island, 6 June 1934 | Unknown (NARA) | Public domain | Opening-year aerial or overview |
| 5 | https://commons.wikimedia.org/wiki/File:Map_of_Alcatraz_Island_-_DPLA_-_2c01ab127a8f022892d0e6b1b5ce69a5.jpg | Map of Alcatraz Island | War Dept., Office of Chief of Engineers (NARA via DPLA) | Public domain | Older military-era map. Check the date |
| 6 | https://commons.wikimedia.org/wiki/File:NORTH_END_OF_CELL_BLOCK_%27A%27_-_Alcatraz,_Cell_House,_Alcatraz_Island,_San_Francisco_Bay,_San_Francisco,_San_Francisco_County,_CA_HABS_CAL,38-ALCA,1-A-18.tif | HABS: north end of Cell Block A | HABS (Jet Lowe photographer on sibling records) | Public domain | HABS/HAER are US government documentation |
| 7 | https://commons.wikimedia.org/wiki/File:GENERAL_VIEW_-_Alcatraz,_Laundry_Building,_Alcatraz_Island,_San_Francisco_Bay,_San_Francisco,_San_Francisco_County,_CA_HABS_CAL,38-ALCA,1-D-3.tif | HABS: laundry building | HABS, Jet Lowe | Public domain | Work/industries segment |
| 8 | https://commons.wikimedia.org/wiki/File:INTERIOR_VIEW,_SECOND_FLOOR_-_Alcatraz,_Warehouse-Bakery,_Alcatraz_Island,_San_Francisco_Bay,_San_Francisco,_San_Francisco_County,_CA_HABS_CAL,38-ALCA,1-F-2.tif | HABS: warehouse–bakery interior | HABS | Public domain | Food segment |
| 9 | https://commons.wikimedia.org/wiki/File:Alcatraz_Dining_Hall_-_July_2025_-_Sarah_Stierch_01.jpg (also _02 to _05) | Dining hall today | Missvain (Sarah Stierch) | CC0 | Modern, no attribution needed |
| 10 | https://commons.wikimedia.org/wiki/File:Alcatraz_recreation_yard,_NW_view.jpg | Recreation yard, 2019 | Radomianin | Public domain (own work) | Yard/privileges segment |
| 11 | https://commons.wikimedia.org/wiki/File:Alcatraz_-_Inside_the_Main_Cellhouse_(4409974990).jpg | Cellhouse interior, 2010 | Daniel Ramirez | CC BY 2.0 | Attribution required |
| 12 | https://commons.wikimedia.org/wiki/File:Alcatraz_Main_cellhouse_stairway.jpg | Cellhouse stairway, 2014 | NicholasDewar | CC BY-SA 4.0 | Share-alike. Prefer CC0/CC BY |
| 13 | https://www.loc.gov/item/2011630955/ | Aerial view of Alcatraz Island | Carol M. Highsmith | LoC: "No known restrictions on publication." | Highsmith archive; dated 1980 in LoC data |
| 14 | https://www.loc.gov/item/2017652017/ | Alcatraz Island, U.S. military prison (stereograph, 1907) | Underwood & Underwood | LoC: "No known restrictions on publication." | Pre-federal-prison era only |

Avoid: LoC items 2004670167 / 2004670168 / 2004670169 (NY World-Telegram, "Publication may be restricted"), and 2019675659/60 (Horydczak, "may be restricted").

### P2 WWII carrier (11)
| # | URL | Title / content | Author | Licence as stated | Note |
|---|---|---|---|---|---|
| 1 | https://commons.wikimedia.org/wiki/File:USS_Intrepid_(CV-11)_in_June_1944.jpeg | Intrepid, 9 June 1944 | U.S. Navy (NMNA 1996.488.244.011) | Public domain | Hero ship shot |
| 2 | https://commons.wikimedia.org/wiki/File:Island_of_USS_Intrepid_(CV-11)_in_late_1944.jpg | Intrepid island, late 1944 | Gallagher, U.S. Navy (80-G-K-15627) | Public domain | Colour |
| 3 | https://commons.wikimedia.org/wiki/File:USS_Intrepid_(CV-11)_operating_in_the_Philippine_Sea_in_November_1944_(NH_97468).jpg | Philippine Sea, Nov 1944 | U.S. Navy NH 97468 | Public domain | |
| 4 | https://commons.wikimedia.org/wiki/File:USS_Intrepid_(CV-11)_burning_after_kamikaze_hits,_25_November_1944_(520885).jpg | Burning after kamikaze hits, 25 Nov 1944 | U.S. Navy 80-G-470268 | Public domain | Use with care (deaths) |
| 5 | https://commons.wikimedia.org/wiki/File:Torpedo_damage_of_USS_Intrepid_(CV-11),_in_February_1944.jpg | Torpedo damage, Feb 1944 | U.S. Navy (1943–45 cruise book) | Public domain | Matches the script's jury-rig sail segment |
| 6 | https://commons.wikimedia.org/wiki/File:Lt._Alexander_Vraciu,_USN,_aboard_USS_Intrepid_(CV-11),_in_February_1944.jpg | Pilot aboard Intrepid, Feb 1944 | U.S. Navy (cruise book) | Public domain | Named person. Factual use |
| 7 | https://commons.wikimedia.org/wiki/File:USS_Enterprise_(CV-6)_and_USS_Intrepid_(CV-11)_in_port_1944.jpeg | Enterprise and Intrepid in port, 1944 | U.S. Navy (NMNA) | Public domain | |
| 8 | https://commons.wikimedia.org/wiki/File:CREWS%27_BERTHING_-_AFT_LOOKING_FORWARD._-_U.S.S._HORNET,_Puget_Sound_Naval_Shipyard,_Sinclair_Inlet,_Bremerton,_Kitsap_County,_WA_HAER_WASH,18-BREM,3-52.tif | HAER: crew berthing, USS Hornet (Essex-class) | HAER | Public domain | **Photographed 1992 per metadata, with post-war fit-out.** Caption must say so |
| 9 | https://commons.wikimedia.org/wiki/File:AFT_CREWS%27_MESS_DECK_-_STARBOARD_LOOKING_TO_PORT_SHOWING_COFFEE_MAKER,_ICE_CREAM_FREEZER,_TABLES_AND_SCUTTLEBUTTS._-_U.S.S._HORNET,_Puget_Sound_Naval_Shipyard,_Sinclair_Inlet,_HAER_WASH,18-BREM,3-88.tif | HAER: aft crew's mess deck, Hornet | HAER | Public domain | Same 1992 caveat |
| 10 | https://commons.wikimedia.org/wiki/File:CHIEF_PETTY_OFFICERS%27_BERTHING_-_FORWARD_LOOKING_AFT_ON_PORT_SIDE_-_U.S.S._HORNET,_Puget_Sound_Naval_Shipyard,_Sinclair_Inlet,_Bremerton,_Kitsap_County,_WA_HAER_WASH,18-BREM,3-70.tif | HAER: CPO berthing, Hornet | HAER | Public domain | Same caveat |
| 11 | https://www.loc.gov/pictures/collection/fsa/item/2017693345/ | OWI: "American flag on an aircraft carrier", Dec 1942 | U.S. Office of War Information | FSA/OWI collection. **Per-item rights advisory not retrieved (LoC errors)** | Also https://www.loc.gov/pictures/collection/fsa/item/2017696215/ (USS Saratoga, OWI) |

Gap: no **period (1943–45) berthing, mess or chow-line photo** was confirmed. Commons searches for 80-G crew-life photos and the Fenno Jacobs Lexington series returned nothing or got rate-limited. The 1943 berthing/washroom photos seen in competitor thumbnails are probably 80-G NARA images. Next step: a Commons category browse (`Category:USS Lexington (CV-16)`, `Category:Photographs by Charles Fenno Jacobs`) once rate limits reset, or NARA/NHHC if the host is allowed later.

### P3 Antwerp (maps only, 8)
| # | URL | Title | Author | Licence as stated | Note |
|---|---|---|---|---|---|
| 1 | https://commons.wikimedia.org/wiki/File:Stadsplan_van_Antwerpen,_objectno_PK.OP.20892.jpg | City plan of Antwerp, c. 1606–1650 | Matthäus Merian (engraver), Museum Plantin-Moretus | Public domain | Atmospheric opener |
| 2 | https://commons.wikimedia.org/wiki/File:Stadsplan_van_Antwerpen_met_de_haveninstellingen_reproductie,_asset_HajgAhSkTl3cNbHcSVLzEWTg.tif | City plan with harbour facilities (reproduction) | Unknown; dams.antwerpen.be | Public domain | Check date |
| 3 | https://commons.wikimedia.org/wiki/File:Stadsplan_van_Antwerpen_met_aanduiding_van_de_vlieten_reproductie,_asset_d2HYLHmUFhJveGKUXini0JZz.tif | City plan showing canals | Unknown; dams.antwerpen.be | Public domain | |
| 4 | https://commons.wikimedia.org/wiki/File:Stadsplan,_asset_F2CJDmhEsVbOURcocbjygmaV.jpg | Stadsplan | Unknown; dams.antwerpen.be | CC0 | Check that it shows Antwerp |
| 5 | https://commons.wikimedia.org/wiki/File:Kaart_van_Antwerpen_en_de_omgeving.jpg | Map of Antwerp and surroundings, c. 1780 | Max von Grimm; Univ. Library Antwerp | CC0 | |
| 6 | https://commons.wikimedia.org/wiki/File:Kaart_van_Antwerpen,_met_de_Schelde_en_de_citadel.jpg | Antwerp with the Scheldt and citadel, 1610 | Anonymous; Univ. Library Antwerp | CC0 | |
| 7 | https://commons.wikimedia.org/wiki/File:Kaart_van_Brabant-Antwerpen.jpg | Map of Brabant-Antwerp, 1680–83 | Univ. Library Antwerp | CC0 | Regional context |
| 8 | https://commons.wikimedia.org/wiki/File:Antwerpen_Hoveniersstraat.JPG | Hoveniersstraat (diamond district street), 2009 photo | Thorsten1997 | Public domain (own work) | Street photo, not a map. Optional |

None of these shows the 2003 street layout. For a modern district map, the plan in asset-inventory still stands: draw it in code from OpenStreetMap data with "© OpenStreetMap contributors" on screen. No Commons OSM render of the diamond quarter was found in the time available.

## 5. Can the script citations use Commons/LoC pages?
- **Image captions: yes.** Each visual's caption and `assets.csv` row can cite its Commons file page or LoC item page (e.g. P1 dining hall → Commons `Alcatraz_Dining_Hall_prisoners.jpg`; P2 torpedo damage → Commons `Torpedo_damage_of_USS_Intrepid_(CV-11),_in_February_1944.jpg`; P2 kamikaze → `…(520885).jpg`).
- **Factual claims: mostly no.** Commons/LoC pages back only what the photo shows plus its date and caption. Examples: "Intrepid was torpedoed in February 1944" (P2 src 1/26), "the cellhouse plan as of 1949", and "Alcatraz Island photographed 6 June 1934" (narrows P1's Aug 1934 opening context but does not prove it). They cannot replace the NPS/BOP/FBI/NHHC snippet citations for the numbers (capacity 336, escape tally, crew size, meals). Those still need the primary pages, which are blocked here.
- HABS/HAER item pages on loc.gov carry data pages and written histories. The HABS Alcatraz record (CAL,38-ALCA,1-A) may hold the cellhouse description now cited to Wikipedia (P1 src 13). That was not checked, because LoC returned 503 or timed out.

## 6. Limits of this check
- One logged-out US search snapshot. Ranking depends on personalisation and time.
- Subscriber counts were read for 16 channels only. Two video-page fetches redirected to a consent host that is blocked and were not counted.
- Commons 429s and LoC 503s cut the asset search short. No image licence was checked beyond its metadata.
- Survivorship bias: search shows the videos that rank, and zero-view uploads on other pages are under-sampled.
