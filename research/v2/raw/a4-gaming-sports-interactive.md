# A4 — Gaming, sports, competitions, challenges, interactive, chess/puzzles

Researcher: Claude (sub-agent A4). Observation date: 2026-11-29 (tracker snapshots dated 2026-11-22 to 2026-11-28).
Method: WebSearch to find candidates. WebFetch of vidIQ channel pages (`vidiq.com/youtube-stats/channel/...`) for joined date, totals and the monthly history table. ChannelCrawler monthly gaming rankings, the vidIQ "fastest-growing" top-100 (2026-11-28 snapshot), Tubefilter weekly charts and vidIQ research pages for context. Social Blade returned HTTP 403, so it was not used. No accounts were created and no money was spent.

**How to read the vidIQ monthly tables (my inference, labelled ESTIMATE):** each row such as "October 2026 | 743K | +727.7K" is an end-of-month snapshot. The gain is the change since the previous row. Figures are rounded to 3 significant figures, so small channels show ±10 noise. The first row after a channel's join date can include more than one calendar month.

**Evidence classes:** V = dated tracker history; E = estimate or inference; S = self-reported or article without data; C = current total only.

**Important caveat on the November 2026 rows.** Several Roblox and kids-Shorts channels show subscriber gains in November 2026 that are inconsistent with their view gains (between 17 and 98 subscribers per 1,000 views, against a normal 0.5 to 5). Examples are AdminNoobxy, BloxNudge, Pizza Blockz and Quizy Melon. These could be inorganic subscriptions, a YouTube counting change, or tracker error. I cannot tell which. I treat those gains as **unreliable** and do not use them as evidence of what a new channel can achieve.

---

## Context: base rates and launch windows (read first)

- **vidIQ "Minecraft/Roblox small creators" study** (published 2026-09-15, updated 2026-09-22) [FACT, from the source]. It tracked 36,163 newer gaming channels that had 0 to 999 subscribers on 2025-09-20, for 360 days. Share reaching 10K or more: Roblox 5.22%, Minecraft 2.73%, other gaming 1.30%. Median subscriber gain: Roblox +268, Minecraft +78, other gaming +23. Share reaching 1K or more: Roblox 42.3%, Minecraft 26.1%, other gaming 16.2%. **Roblox is the best-odds gaming sub-niche, but even there the median channel gains a few hundred subscribers in a year.** The study does not cover Shorts versus long-form or new game launches.
- **vidIQ "first 10 videos" study** (2026-07-28; 448K channels created January to June 2025) [FACT]. The best of a channel's first 10 Shorts reached a median 8,832 views in 30 days; for long-form the figure was 1,948. 48% of Shorts channels had at least one upload above 10K views in their first 10, against 30.8% of long-form channels. The study measures views only, not subscribers.
- **GTA VI launched 2026-11-19** [FACT, from news reports]. Estimated $1.84B in sales by release day (Fox5/Sensor Tower). That makes the next 2 to 8 weeks the biggest new-game search window in a decade. vidIQ's GTA 6 post (updated 2026-11-24) lists several small channels with launch-week outliers [S/V mix]: Pixden (4,210 subscribers) had a 502K-view "mistakes" guide; LORE (679 subscribers) had a 987K-view "5 endings" Short; S1mac had 681K views. Sunset Stacks is profiled below.
- **Roblox "trend-game" cycles** drive most new-channel breakouts in gaming [FACT, from the channel data below]. Recent cycles were 99 Nights in the Forest (KF Blox, April 2026), Escape Tsunami for Brainrots (Cosmoo and MineGioco, February to May 2026), Prison Run obbies (BloxNudge, AdminNoobxy and FroxBlox, autumn 2026) and "Nesta cidade…/En este pueblo…" Roblox animated stories (Custerk Blox and Custki, October to November 2026). RoLearn (a vendor) claims about 60% of YouTube search volume for a trending Roblox game falls in its first 48 hours [S].
- **YouTube "Shorts Series" (episodes and seasons)** was announced at Made on YouTube in September 2026 [FACT]. It is limited to Partner Program creators, so a brand-new channel cannot use it in its first 30 days [ESTIMATE].
- **The Roblox/Minecraft Shorts audience skews very young** [JUDGMENT]. Many of these channels are probably made-for-kids, or close to it. That means comments are limited, there is no notification bell, and there is policy risk. The charter's exclusion of kids content applies to most of the fastest examples below.

---

## Qualifying and near-qualifying channels

### 1. Cosmoo — Roblox trend-game Shorts (strongest clean early-growth case)
- URL: https://www.youtube.com/@cosmo-o2e ; tracker: https://vidiq.com/youtube-stats/channel/UCHJvqXrGIH-c2GIIMYDxmNA/ ; observed 2026-11-28
- Category: gaming (Roblox: "I got admin powers in [trending game]"), Shorts plus compilations. US, English, faceless (gameplay with voiceover or text).
- Joined: 2025-10-13. First upload: unknown.
- Current: 1.86M subscribers, 686.6M views, 372 videos.
- Growth: **V**. The first table row (December 2025) shows 515K subscribers (+492.4K), i.e. about 515K within roughly 11 weeks of joining. Monthly gains after that: January 2026 +231K, February +334K, March +410K, April +120K, May +90K, June +30K, July and August 0, September +110K, October 0. Last 28 days: +20K on 14.6M views.
- Breakouts: "I Got Admin Commands In Escape Tsunami For Brainrots #3" (2026-05-02, 3.92M views); "I Became A Tsunami…#1" (2026-04-14, 3.09M views); "I Got ADMIN Powers In Steal An Egg! (Compilation)" (2026-10-30, 2.34M views).
- Subscribers per 1,000 views: lifetime 2.71; first row 4.6 (492.4K / 106.9M); last 28 days 1.37.
- Flags: probably a kids audience; ChannelCrawler calls it a "new channel". Ownership and studio status unknown.
- Reverse-engineering (JUDGMENT):
  1. Hook: a power fantasy ("admin powers") applied to the game kids are playing this week.
  2. Keep watching: escalating chaos and a numbered series (#1, #2, #3).
  3. Share: kids send it to the friends they play that game with.
  4. Subscribe: the next part of the series.
  5. Return: the next trending game.
  6. Advantage: speed onto each new Roblox trend.
  7. Reproducible? Partly. It needs a Roblox account, screen capture, editing skill and admin or private-server access. No face is needed. The audience is kids, which conflicts with the charter.
  8. Cost and time: about $0, 2 to 4 hours per Short.
  9. Still viable: yes, but with lumpy gains (+110K in September, 0 in October).
  10. Risks for us: made-for-kids status, trend timing, saturation (thousands of copycats), and subscriber gains that stall between trends.

### 2. KF Blox — 99 Nights in the Forest Shorts (dormant channel revived)
- URL: https://www.youtube.com/@kfbloxxx ; tracker: https://vidiq.com/youtube-stats/channel/UC8L6Yy1uBSI1g2F8cu4QZyg/ ; observed 2026-11-27
- Gaming (Roblox 99 Nights in the Forest, "Admin vs Noob" skits), Shorts. US, faceless.
- Joined: 2020-11-12. It sat flat at about 1.7K subscribers with near-zero views from 2023 to January 2026, then switched content in February or March 2026.
- Current: 481K subscribers, 51.07M views, 41 videos.
- Growth: **V**. February 2026 +230; March +18.52K; **April +455.6K**, from 20.4K to 476K on 37.5M views. Since then it is flat or slightly negative; the last 7 days show +1K.
- Breakouts: "Secret Admin Helps Noob Bacon In 99 Nights" (2026-04-26, 15.77M views); "Admin Was Secretly A Bacon!" (2026-04-22, 12.83M); "Closing Waves vs Admin With A Canon" (2026-03-25, 12.33M).
- Subscribers per 1,000 views: lifetime 9.42; March 1.89; April 12.2 (high, consistent with a kids audience).
- Flags: an old channel with 1.7K existing subscribers (possibly repurposed or acquired); kids audience.
- Reverse-engineering (JUDGMENT): this is the clearest "one trend wave = one breakout month" pattern. Point 9: after April 2026 the channel almost stopped gaining. **One month of a trend can deliver 400K+ subscribers, but the channel does not keep them growing.** Reproducing it needs perfect trend timing. Point 10: same risks as Cosmoo.

### 3. Custki / Custerk Blox — Roblox animated stories (multi-language pair)
- URLs: https://www.youtube.com/@custki (Portuguese) and https://www.youtube.com/@custerkbloxy (Spanish). Trackers: https://vidiq.com/youtube-stats/channel/@custki/ and https://vidiq.com/youtube-stats/channel/@custerkbloxy/ ; observed 2026-11-28
- Gaming/animation: Roblox-avatar animated drama stories ("Nesta cidade, os PETS se transformam em HUMANOS", "Mi CRUSH es mi FAN"), Shorts plus compilations. Faceless, voiced.
- Custki: joined 2026-04-10. 1.13M subscribers, 576.7M views, 147 videos. **V**: July +1.54K, August +100, September +10, **October +54.79K**, last 28 days (November) **+1,112,100 on 582.3M views**.
- Custerk Blox: joined 2025-10-07 (Mexico). 2.22M subscribers, 1.63B views, 225 videos. **V**: it grew slowly from November 2025 to September 2026 (+1K to +2.8K a month, about 15K in total). Then October +727.7K and last 28 days +1.541M on 1.43B views, with 173 uploads in those 28 days.
- Subscribers per 1,000 views: Custki 1.96 lifetime, 1.91 recent; Custerk 1.36 lifetime, 1.08 recent. These ratios look organic.
- Flags: matching titles in two languages strongly suggest **one operator or studio running a localized network** [ESTIMATE]. Very high upload volume (173 in 28 days, which implies AI-assisted or team production). The audience is probably young.
- Reverse-engineering (JUDGMENT):
  1. Hook: an "In this town…" premise with a twist.
  2. Keep watching: a story with a reveal.
  3. Share: relatable romance or school drama for preteens.
  4. Subscribe: the series format.
  5. Return: daily episodes.
  6. Advantage: one script localized into several languages, at huge volume.
  7. Reproducible? Technically yes, with AI voices and Roblox animation tools (Moon Animator). It needs animation skill or a pipeline. Kids audience.
  8. Cost and time: high labor per minute unless templated.
  9. Still viable: yes, it is exploding now.
  10. Risks: we cannot match the volume; made-for-kids; Custerk needed about 12 months before breaking out. **It shows that a channel can be flat for a year and then explode. It does not show 5K in 30 days.**

### 4. Pizza Blockz — "___ THE SOUND" Minecraft-style Shorts (few uploads)
- URL: https://www.youtube.com/@pizzablockz ; tracker: https://vidiq.com/youtube-stats/channel/@pizzablockz/ (plus /videos/) ; observed 2026-11-28
- Gaming/interactive-ish: Minecraft-themed "BLOCK THE SOUND", "COLOUR THE SOUND", "REVERSE THE SOUND" Shorts (sound/visual meme puzzles), plus engagement bait ("COMMENT FOR A COOKIE"). US, faceless.
- Joined: 2026-04-30.
- Current: 1.1M subscribers, 40.2M views. The header says 15 videos, but the /videos page lists 48 Shorts, so some uploads have probably been deleted or privated.
- Growth: **V**. **May 2026 (first month) +11.42K on 3.56M views**; June +43.5K; July +47.8K; August +76K; September +49K; October +29K. Last 28 days: +844K on only 8.6M views (anomalous; see the caveat at the top).
- Breakouts: "BLOCK THE SOUND 🧊" (2026-08-27, 7.69M views); "#noads" (2026-11-12, 13.53M views).
- Subscribers per 1,000 views: May 3.2; June 10.4; August 6.6; November 98 (not credible as organic).
- Flags: the November spike is unreliable; kids audience. **May to October, about 257K subscribers in 6 months, is the defensible figure** (V).
- Reverse-engineering (JUDGMENT):
  1. Hook: an absurd sound or visual pairing in a recurring template.
  2. Keep watching: short, loopable clips of 15 to 60 seconds.
  3. Share: meme value.
  4. Subscribe: a recurring "THE SOUND" series.
  5. Return: daily posts.
  6. Advantage: an ultra-cheap template.
  7. Reproducible with AI and Minecraft capture plus original sounds; no face needed.
  8. Cost and time: under 1 hour per Short.
  9. Still viable: yes.
  10. Risks: kids audience; unclear originality (Minecraft footage is permitted under Mojang's guidelines, but meme sounds may be copyrighted).

### 5. Guessly — Hindi "guess the voice" interactive quiz Shorts (high conversion)
- URL: https://www.youtube.com/@guessly10 ; tracker: https://vidiq.com/youtube-stats/channel/@guessly10/ ; observed 2026-11-28
- Interactive/quiz: "सिर्फ आवाज़ सुनकर नाम बताओ!" (name them from the voice alone), "Ye YouTuber Kaun Hai?" (which YouTuber is this?). Shorts plus some long-form. Nepal/India, Hindi, faceless.
- Joined: **2026-08-03**.
- Current: 46.9K subscribers, 3.63M views, **672 videos** (about 5 a day).
- Growth: **V**. Approximately +2.5K in August (14.1K end-September minus the 11.56K gain); September +11.56K; October +23.6K; last 28 days +9.2K. **It probably passed 5K about 6 to 8 weeks after joining (E); 10K by about September (V).**
- Breakouts: guess-the-voice Shorts at 33K to 51K views each, so no single viral hit; the views are spread thinly.
- Subscribers per 1,000 views: **lifetime 12.9**; September 17.1; October 13.7; recent 9.0. That is unusually high and plausible for an Indian quiz audience, but it is also a possible bot signal. I cannot verify it.
- Flags: uses voices and clips of celebrities and YouTubers (rights and likeness risk); extreme upload volume.
- Reverse-engineering (JUDGMENT):
  1. Hook: "99% can't tell who this is".
  2. Keep watching: the answer reveal at the end.
  3. Share: challenging friends.
  4. Subscribe: daily quiz habit, plus a tiny view-to-subscriber gap.
  5. Return: new quizzes every day.
  6. Advantage: volume, plus culturally specific celebrity knowledge.
  7. Reproducible in English? The format is, but voice clips of real people are a rights problem. An original-asset version (guess the sound, flag or chess move) would be clean.
  8. Cost and time: about 15 minutes per Short (templated).
  9. Still viable: yes.
  10. Risks: an English-language market is far more saturated and converts worse; likeness and copyright issues.

### 6. AIBallerX — AI footballer prank/ranking Shorts (sports)
- URL: https://www.youtube.com/@aiballerx ; tracker: https://vidiq.com/youtube-stats/channel/@aiballerx/ ; observed 2026-11-28
- Sports (football): AI-generated clips of Mbappé, Yamal and others ("Mbappe Trolling Other Players", "Ranking Footballers Unexpected"). Shorts. Azerbaijan, faceless and AI-generated.
- Joined: **2026-07-30**.
- Current: 51K subscribers, 48.85M views, 43 videos.
- Growth: **V**. Approximately +1.5K in August (E); September +4.26K (5.8K at end of month); October +10.7K; last 28 days +34.6K (21.3K of it in the last 7 days). **About 5.8K about 9 weeks after joining; 16.5K at about 3 months.**
- Breakouts: "Diomande Shows Kylian Mbappe Fun Oreo Magic" (2026-11-10, 12.15M views); "Ranking Footballers Unexpected New Version 8" (2026-09-15, 9.46M views).
- Subscribers per 1,000 views: lifetime 1.04; September 0.44; November 1.29.
- Flags: **uses the likeness of real athletes in AI-generated content**. That conflicts with the charter (deceptive or unlicensed), and YouTube's altered-content disclosure rules apply. It also carries a demonetization risk.
- Reverse-engineering (JUDGMENT):
  1. Hook: a famous player in an absurd situation.
  2. Keep watching: a short gag.
  3. Share: football-fan meme culture.
  4. Subscribe: weak, around 1 per 1,000 views.
  5. Return: weak.
  6. Advantage: AI video tools plus World Cup-era demand.
  7. We could build the technique, but we should not use real-person likeness.
  8. Cost: $20 to $60 a month in AI video credits.
  9. Viable: yes, it is accelerating.
  10. Risks: policy, ethics, low conversion.

### 7. Haaland – KPOP (@rumi-kpopstory) — AI footballer "respect/kindness" story Shorts (sports)
- URL: https://www.youtube.com/@rumi-kpopstory ; tracker: https://vidiq.com/youtube-stats/channel/@rumi-kpopstory/ ; observed 2026-11-28
- Sports (football) emotional micro-stories ("Respeito por Neymar", "Please be kind. #haaland #mbappe"), Shorts. The country is set to US; the titles are multi-language; faceless and AI-assisted (E).
- Joined: 2026-01-02. The channel name suggests an earlier pivot from K-pop stories.
- Current: 1.25M subscribers, 1.33B views, 117 videos.
- Growth: **V**. **February 2026 +8.59K (18.1K at end of month, about 8 weeks after joining)**; March +6.7K; April to September +200 to +5.9K a month; **October +510.6K on 425M views**; last 28 days +787K on 971M views.
- Breakouts: "Respeito por Neymar" (2026-10-21, 155.7M views); "Please be kind." (2026-10-16, 106.1M); "Respect" (2026-10-08, 95M).
- Subscribers per 1,000 views: lifetime 0.94; February 0.51; October 1.2.
- Flags: real-athlete likeness, probably AI; it pivoted niche.
- Reverse-engineering (JUDGMENT): the emotional "respect" arc is a universal, language-light format, which drives global reach. Conversion is about 1 per 1,000 views, so reaching 5K subscribers takes about 5M views. Same likeness concerns as AIBallerX. **It shows that 5K+ in 2 months is possible in this format (V), but the explosion came 9 months later.**

### 8. Peter (@petersgang) — challenge/comedy Shorts
- URL: https://www.youtube.com/@petersgang ; tracker: https://vidiq.com/youtube-stats/channel/@petersgang/ ; observed 2026-11-28
- Challenges/comedy: "BLUE vs PINK", "Don't Splash", "Bite = SUPER POWER". Shorts. Country unknown; probably on-camera (E, from titles only; not verified).
- Joined: **2026-07-30**.
- Current: 945K subscribers, 654.9M views, 158 videos.
- Growth: **V**. Approximately +16K in August (E); **September +33.3K (49.4K at end of month, about 2 months after joining)**; October +21.3K; last 28 days +879.1K on 613.9M views.
- Breakouts: "Bite = SUPER POWER ⚡" (2026-11-06, 21.13M views); "BLUE vs PINK" (2026-11-16, 17.46M).
- Subscribers per 1,000 views: lifetime 1.44; September 1.36; November 1.43. Consistent, so it looks organic.
- Flags: the "Remix" label suggests reuse of trending audio or clips (unknown); a family audience is possible.
- Reverse-engineering (JUDGMENT): a color-versus-color or "don't do X" challenge gives an instant visual premise and a binary outcome. **It reached about 50K in its first ~2 months (V), comfortably above our target.** Reproducing it probably needs on-camera performers and props. Cost is low ($10 to $30 in props per video). Risk: the format depends on charisma.

### 9. Sunset Stacks — GTA 6 money guides, long-form (new-game launch timing)
- URL: https://www.youtube.com/@sunsetstacks ; tracker: https://vidiq.com/youtube-stats/channel/@sunsetstacks/ ; observed 2026-11-22
- Gaming (GTA VI money-making guides), long-form. Germany, faceless (E).
- Joined: 2026-07-13, but it had only 15 subscribers on 2026-11-10, so it effectively launched on the game cycle.
- Current (2026-11-22): 3.89K subscribers, 1.006M views, 14 videos.
- Growth: **V (daily snapshots)**. **From 15 subscribers on 2026-11-10 to 3,890 on 2026-11-22: about +3.9K in 12 days; +2,820 in the last 7 days.** It is on pace for 5K or more within 30 days of its first real upload (E).
- Breakouts: "How to Get Rich in Your First 24 Hours of GTA 6" (2026-11-14, five days before launch, 715.6K views); "6 Fastest Ways to Make Money EARLY in GTA 6" (2026-11-19, 98.8K).
- Subscribers per 1,000 views: 3.87, which is good for long-form gaming.
- Flags: none found. This looks like a genuine new channel.
- Reverse-engineering (JUDGMENT):
  1. Hook: a search-intent question that every new player has.
  2. Keep watching: concrete payouts.
  3. Share: low.
  4. Subscribe: "more guides as the game unfolds".
  5. Return: game updates and Chapter 2.
  6. Advantage: it was early, publishing before launch.
  7. Reproducible: **yes, if we own the game ($70) and can play it on day one.** It needs gameplay capture and a script; an AI voice is possible. Rockstar allows gameplay videos.
  8. Cost and time: 6 to 10 hours per video.
  9. Still viable: the window is open now but is closing; most search demand comes in the first weeks.
  10. Risks: we are already 10 days past launch; we need a console or PC plus capture; competition is intense; demand decays.

### 10. Guessify — "Save or crash?" prediction Shorts (interactive, low conversion)
- URL: https://www.youtube.com/@guessify123 ; tracker: https://vidiq.com/youtube-stats/channel/@guessify123/ ; observed 2026-11-28
- Interactive prediction: "3 Seconds to Guess… Save or Crash?", "Can They Save It?". Shorts, probably dashcam or driving footage (E). Moldova, faceless.
- Joined: 2025-08-06.
- Current: 23.6K subscribers, 69.9M views, 107 videos.
- Growth: **V** (3 months shown). August 2026 +7.66K on 28.65M views; September +4.5K; October +4.3K. Earlier months: unknown.
- Breakouts: "3 Seconds to Guess… Save or Crash?" (2026-07-26, 17.99M views); "He Had ONE Chance to Save It…" (2026-08-11, 13.51M).
- Subscribers per 1,000 views: **0.34 lifetime, 0.27 in August**.
- Flags: footage is probably third-party (licensing risk).
- Reverse-engineering (JUDGMENT): a prediction prompt plus pause-and-reveal gives huge reach but very poor subscriber conversion. Viewers play once and do not subscribe. **Warning for us: interactive "guess" hooks do not guarantee subscribers.** We would need original footage or simulations.

### 11. Indie Game Joe — indie-game showcase Shorts (face, revived 2026)
- URL: https://www.youtube.com/@indiegamejoe ; tracker: https://vidiq.com/youtube-stats/channel/@indiegamejoe/ ; article: Insider Gaming, 2026-10-26 ; observed 2026-11-28
- Gaming (indie discovery, "you should play this"), mostly Shorts. UK/US unknown; on camera.
- Joined: 2022-07-04. About 5.5K subscribers before April 2026 (E). The article dates the breakout to "since March 2026".
- Current: 83.1K subscribers, 223.9M views, 617 videos.
- Growth: **V**. April 2026 +10.9K; May +12.6K; June +15.5K; July +7.7K; August +7.8K; September +8.5K; October +10.9K; last 28 days +4.1K.
- Subscribers per 1,000 views: 0.37 lifetime; 0.42 in June; 0.32 recently.
- Flags: a cross-platform brand; the article cites 500M+ views across social platforms, so some of the audience probably came from TikTok or Instagram [flag, unverified].
- JUDGMENT: indie-game discovery is a sustainable and well-liked niche, but conversion is low. Hitting 5K in 30 days would need about 13M Shorts views. It needs an on-camera personality. Developers pitch games for free, so content costs nothing.

### 12. Sportalystics — football highlights (dormant channel revived October 2026)
- URL: https://www.youtube.com/@sportalystics ; tracker: https://vidiq.com/youtube-stats/channel/@sportalystics/ ; observed 2026-11-28
- Sports: Champions League and Nations League match highlights, long-form plus Shorts. Azerbaijan, faceless.
- Joined: 2014-12-30. Dormant at about 407 subscribers until September 2026.
- Current: 21.6K subscribers, 19.18M views, 218 videos.
- Growth: **V**. **October 2026 +8.12K on 7.46M views; last 28 days +13.53K on 12.2M views, with 67 uploads.**
- Breakout: "Real Madrid 5-1 PSV: Incredible Comeback!" (2026-11-24, 447K views).
- Subscribers per 1,000 views: 1.09 to 1.13.
- Flags: **almost certainly unlicensed match footage** (UEFA rights), so a Content ID or strike risk; an old channel.
- JUDGMENT: it shows real demand. A highlights channel can reach 8K in its first active month (V). **We cannot copy it: unlicensed assets are prohibited by the charter.**

### 13. MineGioco / Falix — older channels repurposed into Shorts trend formats (context)
- MineGioco https://www.youtube.com/@minegioco (joined 2017-02-04; tracker https://vidiq.com/youtube-stats/channel/@minegioco/). Flat at about 1.9K subscribers until August 2025, then **V**: September 2025 +2.42K, October +14.25K, November +8.8K, December +6.7K, January 2026 +217.9K, February +401K. Now 1.7M subscribers / 412.9M views; the top video "Minecraft Freezing Ping 💀" has 119.1M views. Subscribers per 1,000 views: 4.12. Minecraft "brainrot" Shorts.
- Falix https://www.youtube.com/@falixpro (joined 2021-05-09). At 57K subscribers, then **V** February 2026 +359.4K and March +188K, then flat or negative from April to September and +82K in October. Now 707K / 71.7M views (9.86 per 1,000 views). Roblox Shorts.
- Flags: both have existing audiences and old channels. They are included only to show the pattern that **dormant channels can be re-ignited by a trend format**, so a channel's age is no barrier.

### 14. BloxNudge / AdminNoobxy / FroxBlox — Roblox "Prison Run" obby Shorts (anomalous; flagged)
- BloxNudge https://www.youtube.com/@bloxnudge (joined **2026-08-29**). 4.8K at end of October (+3.05K on 2.08M views, 1.47 per 1,000 views, V). Then +1,135,880 in November on 67M views (16.96 per 1,000).
- AdminNoobxy https://www.youtube.com/@adminnoobxy (joined **2026-08-22**, India). Daily snapshots, V: 195 subscribers on 2026-10-02; 3K on 2026-11-01; 459K on 2026-11-07; 973K on 2026-11-11. From November 1 to 7 that was +456K on about 5.9M views (**about 77 per 1,000 views**). Its top videos have only 3.9K views.
- FroxBlox https://www.youtube.com/@frox_blox (joined 2025-04-25, India). Grew +3K to +7K a month until September 2026, then October +140.8K and November +833.8K.
- Trackers: the vidIQ pages for each handle. Observed 2026-11-28.
- Flags: **subscriber gains decoupled from views**; the same "Prison Run obby" titles appear across channels, which suggests a coordinated network; kids audience. **Treat as unreliable or possibly inorganic. Do not use as evidence.** BloxNudge's pre-spike numbers (about 5K in about 2 months) are the only usable data.

---

## Failed / stalled comparables

| Channel | Format | Data (vidIQ, observed 2026-11-27/28) | Lesson |
|---|---|---|---|
| **ViceReel** @vicereel (joined 2026-02-26) | GTA "evolution 1997–2026" long-form compilations | 3.81K subs, 1.47M views, 42 videos. Monthly gains fell from June +760 to July +480, August +220, September +240, October +80, even though one video has 844K views (2026-04-16). 2.6 per 1,000 views. | A viral long-form video in a hot franchise gave a one-off spike with no repeat. Search-intent guides (Sunset Stacks) beat nostalgia compilations at launch. FACT (data) / JUDGMENT (lesson) |
| **Sports But Fast** @sportsbutfast (joined 2024-09-14) | Table-tennis viral clip Shorts | 54.7K subs, 92.8M views. One Short accounts for 82.6M of those views ("IS IT Even POSSIBLE To Lose This Point", 2024-12-19). It has lost 100 to 200 subscribers a month through 2026 and has not uploaded since January 2026. 0.59 per 1,000 views. | A single viral clip of sports footage gives low conversion and no repeatable engine. The channel stalled. |
| **Football Studio** @footballxstudio (joined 2020-05-29) | Football edits/remixes Shorts | 9.13K subs after 919 videos; +0 in the last 28 days; latest upload 698 views. | Generic football edits are saturated. Volume alone does not work. |
| **mortal chess** @mortalchess (joined 2023-07-16) | Long-form chess (openings, brilliant games) | Grew fast in 2024 (V: July 2024 +9.24K, September +15.1K, October +11.1K; **11.1 per 1,000 views lifetime, 18.5 in September 2024**). Since mid-2025 it has been flat at 105K (0 in the last 28 days), with only 97 videos. | Long-form chess converts very well, but growth took about 12 months to build and stopped when uploads slowed. It was never a 30-day result. |
| **ChessGeek** @chessgeek1 (joined 2020-01-13) | Long-form chess opening courses | 34.4K subs, +300 to +500 a month, 7.25 per 1,000 views. | Opening courses are steady but slow. |
| **Timchess** @timchess1 (joined 2020-05-06, Russian) | "Find the only move" chess puzzle long-form | 144K, +2K to +5K a month, 0.59 per 1,000 views. | Puzzle chess has steady demand but no fast-growth example found. |
| **Guessify** (see #10) | Prediction Shorts | 70M views but only 23.6K subs | Reach without conversion. |

**Gap:** I found no brand-new (2026) chess or puzzle channel with verified fast early growth, and no new sports *explainer or analysis* channel (as opposed to AI clips or highlights) with verified fast growth. Absence of evidence is not evidence of absence (my searches may have missed them), but it lowers confidence in a chess-first or sports-analysis-first plan. FACT (search result) / JUDGMENT.

---

## Patterns

1. **FACT:** Every verified case of 5K+ in the first 30 to 60 days that I found in these categories was **Shorts-led**: Cosmoo, KF Blox, Pizza Blockz, Peter, Guessly and AIBallerX. The one exception is Sunset Stacks, which was long-form **timed to a major game launch**: about 3.9K in 12 days around the GTA VI release on 2026-11-19.
2. **FACT:** Gaming breakouts cluster on **Roblox trend-game waves**: 99 Nights, Escape Tsunami for Brainrots, Steal an Egg, Prison Run obbies. A channel can add 100K to 450K subscribers in a single month and then go flat (KF Blox from May 2026; Cosmoo in July, August and October 2026). This matches the vidIQ study, which found Roblox has the best breakout rate of any gaming niche (5.2% reach 10K within 360 days). **JUDGMENT:** most of these audiences are children, which conflicts with our exclusions and limits monetization and comments.
3. **FACT:** **Conversion varies roughly 40-fold.** Prediction Shorts (Guessify 0.3 per 1,000 views), indie Shorts (Indie Game Joe 0.4) and AI football (about 1) convert worst. Long-form chess (mortal chess 11) and the Hindi guess-the-voice quiz (Guessly 13) convert best. **ESTIMATE:** at about 1 subscriber per 1,000 views, our 5K target needs about 5M views in 30 days; at 4 per 1,000 it needs about 1.25M; at 10 per 1,000, about 0.5M.
4. **FACT:** **A "guess/predict" hook gets views but not necessarily subscribers.** Guessify (70M views, 23.6K subscribers) against Guessly (3.6M views, 46.9K subscribers) shows that the *daily-habit, answer-at-the-end, series* framing plus a niche audience converts, while a one-off "save or crash" clip does not. **JUDGMENT:** if we use an interactive format, it needs a reason to come back (a streak, a leaderboard, the next episode), not just a single guess.
5. **FACT:** Several of the fastest sports channels in 2026 rely on **AI-generated likenesses of real footballers** (Mischief Time at about 405M weekly views during the World Cup per Tubefilter; Haaland–KPOP; AIBallerX) or **unlicensed match highlights** (Sportalystics). **JUDGMENT:** both are off-limits under our charter, because they are deceptive or unlicensed and carry policy risk. That removes most of the proven fast paths in sports.
6. **FACT:** **New-game launch timing works for brand-new channels.** In the GTA VI launch week, vidIQ documented sub-5K channels with 50x to 690x outlier videos, and Sunset Stacks went from 15 to 3.9K subscribers in 12 days. Its biggest video was published *5 days before launch*. **JUDGMENT:** the GTA VI window is open now (launched 10 days ago) but decaying. Other scheduled launches in our 30-day window would offer the same mechanism, and should be checked against release calendars before choosing.
7. **ESTIMATE:** **Breakouts often come months after joining.** Custerk Blox took about 12 months; Haaland–KPOP took about 9 months before its +510K month; Indie Game Joe took about 4 years. Many "new channel explodes" headlines are really old channels finding a format. Survivorship bias is strong: for each Cosmoo, vidIQ's data implies about 95% of new Roblox channels stay under 10K after a year.
8. **FACT:** **Some November 2026 subscriber spikes are statistically implausible** (17 to 98 subscribers per 1,000 views on Roblox and kids Shorts channels). **JUDGMENT:** tracker "fastest-growing" lists from this period are contaminated. We should require a sensible subscriber-to-view ratio before treating any channel as proof.
9. **JUDGMENT:** **Volume is a common factor.** Guessly published about 5 Shorts a day, Custerk Blox 173 uploads in 28 days, and AdminNoobxy 158. Lower-volume successes (Pizza Blockz, Sunset Stacks with 14 videos, AIBallerX with 43) had a tight repeatable template or perfect timing instead. A $100 team can manage roughly 1 to 3 good Shorts a day with AI-assisted editing, which is enough for the template approach but not for network-scale volume.

---

## Sources (all accessed 2026-11-29)

Trackers and rankings:
- https://vidiq.com/youtube-stats/top/fastest-growing-youtube-channels/
- https://vidiq.com/youtube-stats/top/trending-youtube-channels/
- https://vidiq.com/youtube-stats/top/category/gaming/
- https://channelcrawler.com/insights/top-growing-gaming-us-youtube-channels
- https://channelcrawler.com/insights/top-growing-gaming-us-youtube-channels-in-february-2026
- https://channelcrawler.com/insights/top-growing-gaming-us-youtube-channels-in-march-2026
- https://channelcrawler.com/insights/top-growing-gaming-us-youtube-channels-in-may-2026

Channel pages (vidIQ):
- https://vidiq.com/youtube-stats/channel/UCHJvqXrGIH-c2GIIMYDxmNA/ (Cosmoo)
- https://vidiq.com/youtube-stats/channel/UC8L6Yy1uBSI1g2F8cu4QZyg/ (KF Blox)
- https://vidiq.com/youtube-stats/channel/UC5BdrQTzmvCAVjPMe4XlJ3A/ (Falix)
- https://vidiq.com/youtube-stats/channel/UCHEwO4XQooMXLhwirlsaAJg/ (MineGioco)
- https://vidiq.com/youtube-stats/channel/@custerkbloxy/
- https://vidiq.com/youtube-stats/channel/@custki/
- https://vidiq.com/youtube-stats/channel/@bloxnudge/
- https://vidiq.com/youtube-stats/channel/@adminnoobxy/
- https://vidiq.com/youtube-stats/channel/@frox_blox/
- https://vidiq.com/youtube-stats/channel/@pizzablockz/ and /videos/
- https://vidiq.com/youtube-stats/channel/@madden4ff/ (checked; religious edits, out of scope)
- https://vidiq.com/youtube-stats/channel/@rankingking27/ (checked; religious Shorts, out of scope)
- https://vidiq.com/youtube-stats/channel/@rumi-kpopstory/
- https://vidiq.com/youtube-stats/channel/@mariotube_68/ (checked; Greek mixed content, old channel)
- https://vidiq.com/youtube-stats/channel/@xenost-j3i/ (checked; family skits, joined 2026-07-07, August +181K; out of category)
- https://vidiq.com/youtube-stats/channel/@petersgang/
- https://vidiq.com/youtube-stats/channel/@dankafun110/ (checked; stunt/family Shorts, old channel)
- https://vidiq.com/youtube-stats/channel/@quizymelon/ (Quizy Melon: joined 2024-12-22, 2.57M subs on 75.2M views = 34 per 1,000 views; anomalous, excluded)
- https://vidiq.com/youtube-stats/channel/@guessify123/
- https://vidiq.com/youtube-stats/channel/@guessly10/
- https://vidiq.com/youtube-stats/channel/@ftblarena/ (Football Arena: joined 2017, dormant until May 2024, then +1.36M in June 2024; old, context only)
- https://vidiq.com/youtube-stats/channel/@sportsbutfast/
- https://vidiq.com/youtube-stats/channel/@sportalystics/
- https://vidiq.com/youtube-stats/channel/@aiballerx/
- https://vidiq.com/youtube-stats/channel/@footballxstudio/
- https://vidiq.com/youtube-stats/channel/@vicereel/
- https://vidiq.com/youtube-stats/channel/@sunsetstacks/
- https://vidiq.com/youtube-stats/channel/@indiegamejoe/
- https://vidiq.com/youtube-stats/channel/@timchess/
- https://vidiq.com/youtube-stats/channel/@chessgeek1/
- https://vidiq.com/youtube-stats/channel/@mortalchess/

Research and articles:
- https://vidiq.com/research/minecraft-roblox-small-creators/
- https://vidiq.com/research/youtube-first-10-videos-study/
- https://www.vidiq.com/blog/post/gta-6-youtube-channel
- https://www.fox5ny.com/news/gta-vi-pulls-estimated-1-84-billion-release-day-more-than-double-gta-vs-launch-record
- https://80.lv/articles/report-gta-6-generated-nearly-usd2b-in-sales-by-launch-day
- https://www.tubefilter.com/2026/06/29/top-50-most-viewed-youtube-channels-week-of-06-28-2026/ (Mischief Time, Futcrunch)
- https://www.tubefilter.com/2026/03/03/youtube-culture-trends-report-football-soccer-creator-content/
- https://insider-gaming.com/who-is-indie-game-joe-meet-the-man-behind-making-indie-games-viral/
- https://www.chess.com/article/view/creator-of-the-month-sabri-can-onay-yontar (S: Chess24.5 "grew really fast", no data)
- https://rolearn.dev/insights/roblox-content-creator-growth-youtube-tiktok (vendor claim; S)
- https://blog.youtube/news-and-events/made-on-youtube-creators-shorts-series-tv-features/
- https://www.pixability.com/insights-reports/youtube-creator-hot-list-sports-edition/ (gated; no data obtained)
- https://vidiq.com/blog/post/fastest-growing-gaming-channels-last-30-days/ (dated 2023; not used for evidence)
- https://socialblade.com/youtube/handle/adminnoobxy (HTTP 403; not used)
- Search-result-only mentions (not fetched): vidanalyze.com/channel/mtime4 (Mischief Time joined 2022-06-07; about 8.8M to 9.7M subscribers; trackers disagree)
