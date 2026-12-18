# Competitor playbook: how the leading animated-story Shorts channels operate

Observed 2026-12-10 (UTC). Read-only research. I used public youtube.com pages fetched without login (channel Shorts, Videos, Posts and About tabs, and each Short's public `/shorts/<id>` page), the public first-frame and thumbnail images that YouTube serves for each Short (`i.ytimg.com/vi/<id>/frame0.jpg` and `oardefault.jpg`, which are still images, not video), and web search. Nothing was spent, nothing was logged into, no video files were downloaded, no paid vidIQ calls were made, and none of our own analytics are included.

This builds on `research/2026-12-09-viral-shorts-outliers.md`, which covered topics and 1M+ outliers. This file covers **how** the channels operate: cadence, titles, openings, formats, engagement and growth. Topic evidence from that file is not repeated here.

## What I could and could not measure

- **Measured exactly:** views, likes, comment counts, upload dates and titles for the latest ~48 Shorts per channel (448 Shorts in total), plus subscriber counts (as rounded by YouTube), lifetime views, video counts, join dates, community posts and long-form uploads.
- **Opening lines (partly measured):** each Short's `frame0.jpg` is its literal first frame. Where a channel burns captions in, that frame shows the first spoken words. I read the first frames of 16 Shorts per channel for 6 channels (top and bottom performers). This shows the first 1 to 4 words, not the full first sentence.
- **Not measured: Short duration.** The public Shorts pages served to a logged-out client don't include video length. The only route I tried for it was blocked by this session's permission rules, and the vidIQ tools that report duration cost credits. **Our length recommendation therefore rests on our own retention data, not on competitor evidence.** If the owner approves, about 5 vidIQ credits per 50 videos (one `vidiq_get_videos_by_ids` call per channel) would close this gap.
- **Not measured: upload times of day.** Public pages only show the date, and YouTube appears to render it in US Pacific time.
- **Not reachable:** Social Blade, vidanalyze.com and Substack are blocked by this sandbox's network allowlist (DNS failure). Growth figures below come from (a) public counts at two dates in our own notes and (b) third-party snippets quoted in search results. All of these are marked approximate.
- **Data errors removed:** for 8 of the 448 Shorts, YouTube served a different video than the one requested (5 had no view count on the Shorts tab). I excluded all 8 from every count. One of them is James Films `tSRaYMY9hY4`, which yesterday's file lists as "The Girl Who Survived 33,000 Foot FALL"; today that ID resolves to an unrelated channel's video. The row in yesterday's file should be re-checked.
- **Age bias:** for the daily posters, the newest Shorts have had only hours to days to collect views. Pattern comparisons (top vs bottom) use only Shorts that were at least 3 days old on Dec 10 (uploaded before Dec 7). Monthly medians for Oct to Dec are also depressed by age.
- **Survivorship bias:** every channel here was picked because it succeeded. For each of them there are many channels in the same style with no traction (see yesterday's file: dozens of sub-5K uploads per topic). Even inside successful channels, views are extremely skewed. A pattern seen on top performers might also be common on flops I didn't sample. The small channels (One Wild Story, Deep Cut Explained, Breitson, Remarking History) are included partly as a reality check.

## Channel snapshot (public About/Shorts pages, 2026-12-10)

| Channel | Subscribers | Lifetime views | Videos | Joined | Subs per 1K lifetime views | Shorts per week (latest 48) | Long-form? |
|---|---|---|---|---|---|---|---|
| [Zack D. Films](https://www.youtube.com/@zackdfilms/shorts) | 30M (rounded) | 84,939,329,976 | 4.3K | 2021-06-07 | ~0.35 | **~34** (48 in 10 days, every day) | Rare: compilations, "Unreleased videos I thought would go viral" (11:59, ~2 months ago). Older long-form 3 to 5 years ago |
| [Dr Ben Miles](https://www.youtube.com/@DrBenMiles/shorts) | 2.71M | 1,123,259,088 | 446 | 2014-01-18 | ~2.4 (long-form inflates this) | ~2.1 (Tue, Thu, Sun) | Yes: 14 to 35 min science-news explainers, roughly 2 a month |
| [Atom's Whisper](https://www.youtube.com/@AtomsWhisper/shorts) | 409K | 372,154,021 | 97 | 2024-12-21 | ~1.1 | ~1.0 (irregular gaps of 2 to 14 days) | No |
| [Hoodie Guy](https://www.youtube.com/@HoodieGuyStories/shorts) | 2.39M | 2,015,877,323 | 115 | 2025-05-18 | ~1.2 | ~1.3 to 2 (**Wed and Sat only**: 45 of 47) | No |
| [Low Poly Shorts](https://www.youtube.com/@LowPolyShorts/shorts) | 1.33M | 915,777,744 | 104 | 2025-06-19 | ~1.45 | ~1.0 over the year; ~2 a week since Oct | One (13:39, ~3 months ago) |
| [James Films](https://www.youtube.com/@jamessfilmss/shorts) | 334K | 288,914,915 | 94 | 2021-07-11 | ~1.2 | ~4.5 (daily, sometimes 2 a day) until Nov 22; **then stopped** (see demonetization below) | No |
| [One Wild Story](https://www.youtube.com/@OneWildStory/shorts) | 43.3K | 86,760,791 | 127 | **2026-10-05** | ~0.5 | **~28** (about 4 a day) | No |
| [Deep Cut Explained](https://www.youtube.com/@DeepCut.Explained/shorts) | 10.3K | 11,048,744 | 34 | 2012-04-11 (an older fishing channel, repurposed) | ~0.9 | ~15 (2 to 4 a day since ~Nov 25) | No |
| [Breitson](https://www.youtube.com/@Breitson/shorts) (case study) | 12K | 29,877,727 | 32 | 2012-02-05 | ~0.4 | irregular | No |
| [Remarking History](https://www.youtube.com/@remarking_historyyt/shorts) (case study) | 30K | 62,212,704 | 63 | 2017-05-06 | ~0.5 | daily in Aug; no uploads since Oct 20 | No |

"Subs per 1K lifetime views" divides YouTube's rounded subscriber count by lifetime views, so it is approximate (about ±1% from rounding). It mixes in long-form and old content, and subscriptions don't come only from Shorts. **For our goal, the takeaway is that this genre converts at roughly 0.35 to 1.5 subscribers per 1,000 views.** So 5,000 subscribers needs roughly **3.5M to 14M Shorts views**. The higher-converting channels (Hoodie Guy, Low Poly, Atom's Whisper, James Films, all 1.1 to 1.5) have a recognisable recurring identity: a host, a visual style, or a fixed series noun. The lowest converters (Zack at ~0.35, One Wild Story ~0.5, Remarking History ~0.5, Breitson ~0.4) cover a random mix of topics. This is a correlation across 10 channels, not proof.

### Growth (approximate; Social Blade was not reachable)

| Channel | Evidence | Source | Confidence |
|---|---|---|---|
| Zack D. Films | 29.9M on 2026-12-01 (our v4 notes) → "30M" on 2026-12-10. Third parties: +2.8M in the 6 months to 2026-11-18 (Modash); +800K from 2026-09-24 to 2026-10-21 (vidIQ); +405K in the 30 days to 2026-10-04 (CreatorDB) | `research/v4/history-channels-2026-12-01.md`; search snippets of modash.io, vidiq.com, creatordb.app (pages not opened) | Approximate, unverified. Roughly +0.4M to 0.8M a month |
| One Wild Story | 42.5K (2026-12-09) → 43.3K (2026-12-10). 0 → 43K since joining 2026-10-05 | Yesterday's file; About page | Public counts. ~+800 in one day; ~650 a day averaged since launch |
| Deep Cut Explained | 8.6K (2026-12-09) → 10.3K (2026-12-10), while its Lake Peigneur Short went from 3.0M to 4.32M views | Yesterday's file; Short page | Public counts. One outlier added about 1.7K subscribers in ~1 day (~1.3 per 1K extra views, but other Shorts also gained) |
| Atom's Whisper | 408K → 409K (1 day). Its 100K-subscriber post was about a year ago | Shorts tab; Posts tab | Public counts |
| James Films | ~321K (late Nov, per cut.pro) → 334K (Dec 10) with no new uploads | Search snippet of cut.pro; Shorts tab | Approximate |
| Hoodie Guy, Low Poly | No dated earlier figure. Lifetime averages: Hoodie ~125K a month over ~19 months; Low Poly ~75K a month over ~18 months. Search snippet: Low Poly ~1.3M on 2026-11-03 (vidanalyze) | About pages; search snippet | Lifetime averages only |
| Dr Ben Miles | 2.71M on both 2026-12-09 and 2026-12-10 | Shorts tab | Too short a window |

## Channel-by-channel findings

### Zack D. Films (the volume benchmark)
- **Cadence:** about 5 Shorts a day, every day (48 uploads from 2026-11-30 to 2026-12-09). Median for Shorts at least 3 days old: ~5.4M views; range 2.1M to 12.6M. No Short in the sample fell below ~2M after 3 days.
- **Titles:** 6.1 words on average. **One emoji at the end of every title (48/48)**, chosen to match the emotion (🤔 for "how/why", 😱 for danger, 😢 for sad animal stories, 😨 for horror, 🤨 for scandal). Questions are rare (2/48), no ALL CAPS, no numbers except rare cases, Title Case. 56% start with "How" or "Why". Fiction is labelled in brackets: "(fiction)", "(parable)", "(folktale)", "(murder mystery)".
- **Top vs bottom:** the top quartile is almost indistinguishable in form from the bottom. The difference is the topic: animal medical rescues (dog front legs 10.3M, a hornbill's 3D-printed casque 12.4M, a dog walking upright 12.6M, all Dec 3 to 5) and hygiene or body facts (handshake bacteria 10.4M). Person-first titles ("He…", "She…", "Woman…") had a lower median (4.2M vs 5.7M, n=5).
- **Opening (first frame):** narration starts on frame 0, mid-event. First caption words seen: "The dog was hit", "The cancer spread", "He dipped his", "When he found", "The judge told", "One table sold", "The men burst", "A piece of your skull", "Tie the rope", "You would", "You see". There is never a title card or channel intro. Classification: **outcome or action first** (most), second-person "you" (some).
- **Captions and visuals:** 2 to 3 words at a time, white bold sans-serif, centred in the lower-middle third, no karaoke-style word highlight visible on frame 0. Photoreal-stylised 3D, with the camera already on the subject. The thumbnail frames picked (`oardefault`) are close-ups of a character or object.
- **Engagement tactics:** no calls to action in titles. Descriptions are usually empty. Community posts promote a free Patreon for Shorts "that didn't turn out" ("Animation quality wasn't there… The Patreon is free"), announce a series ("Patent Pending", ~4 months ago), and plug long-form compilations. A long-form "Unreleased Videos I Thought Would Go Viral" (2 months ago) recycles rejects.
- **Like rate** ~3.6%, **comments** ~0.36 per 1K views (medians).
- **Process (public):** no first-hand interview found. Posts say "we" and "our", which implies a team. Third-party tutorials claim Character Creator, iClone and Blender (unverified). A community breakdown claims "How Stitches Work" has ~253M views with an empty description and one emoji (search snippet, unverified).

### Dr Ben Miles (closest to our accuracy brand)
- **Important change:** the "The True Story of…" science-disaster series that yesterday's file highlighted (demon core 48.7M, Byford Dolphin 28.5M) **is not what the channel posts now**. All of the latest 48 Shorts (2026-07-03 to 2026-12-06) are science-news Shorts. The last story-format title in the sample is "The Tragic Story of the Cursed Bread" (2026-07-14, 2.07M). Why the series stopped is not public.
- **Cadence:** ~2 Shorts a week on Tue, Thu and Sun (35 of 46), plus long-form roughly twice a month.
- **Format:** a host talking to camera with credited third-party clips ("credit: NY Times", "credit: Improbable Research" on screen), and UPPERCASE white captions ("SCIENTISTS JUST…"). This is not animation.
- **Titles:** "Scientists [verb] [result]" (24/46, median 2.39M vs 1.74M for the rest). Medical-cure topics do best (frog-bacteria cancer cure 20.5M, Alzheimer's immunity 13.1M, regrown teeth 5.5M; median 2.69M vs 1.74M). There are no emojis and no questions. Numbers in titles had a *lower* share in the top quartile (9%) than the bottom (36%).
- **Descriptions:** every Short has a one-paragraph factual summary **and a source link** (bioRxiv, Nature, BMJ Gut, TechCrunch). Some invite scepticism ("with no published data yet, does the claim stand up?", 4.6M views and 3.9K comments).
- **Engagement:** the highest rates in the set: like rate ~5.3%, ~1.07 comments per 1K views.
- **Trend:** monthly medians fell from ~2.1 to 2.6M (Jul to Oct) to ~0.85M (Nov, with age bias).
- **Process (public):** a community post from about a month ago is hiring a "Science Video Editor & Animator". It says the videos reach "3M+ across YouTube, Instagram and TikTok", so the channel cross-posts.

### Atom's Whisper (animal and psychology experiments; 409K)
- **Cadence:** ~1 a week, irregular (gaps of 2 to 14 days, and one 51-day gap).
- **Bimodal results:** the median is only ~244K, but there are 9 Shorts of 3.2M to 18M. Titles containing "Experiment" or "Test": median **0.88M (n=22) vs 0.12M (n=25)**. Titles naming a monkey, kitten, dog or cat: **1.28M (n=16) vs 0.17M**. Off-format uploads (a candy recipe, "Your Life as a T-Rex", Tic Tac Toe, a wolf-girls story) mostly stayed under 400K.
- **Titles:** 4.3 words. Pattern "The [Animal/Adjective] [Noun] Experiment" plus one animal emoji (46/47 have an emoji). No questions, no numbers, no caps.
- **Opening (first frame):** a date first ("In 1969", "In 1973", "In 1959", "In 1934", "In 1932", "In 1968") or the actor plus action ("They put a monkey", "The scientist put", "The scientists", "The farmer"). The date opener appears on both hits and flops ("In the 1950s" on a 30K flop), so it is not what separates them. Topic does that.
- **Captions and visuals:** white bold words in the lower third, photoreal 3D animals in a lab, with emotional close-ups of animal faces as thumbnail frames.
- **Credibility line:** descriptions name the researcher and year ("This experiment was conducted by Colin Blakemore and Grahame Cooper at the University of Cambridge in 1970"). It once posted a correction in a description ("He was British, not Scottish. Sorry for the confusion!").
- **Process (public):** "Voiceover by Dusty Dubs" (an outsourced voice) and "website fan submission" credits, so topics are crowd-sourced. Likes are hidden on most Shorts.
- **Caution:** yesterday's file already flagged accuracy problems (Skinner never worked with monkeys; vague titles). The low-performing "Conjoined Twins Experiment" (30K) shows a Nazi-armband figure. Distressing human-experiment content may also run into YouTube's July 2026 "inauthentic content" clarification, which lists off-putting or distressing content as one of three non-monetisable types (TechCrunch, Tubefilter, 2026-07).

### Hoodie Guy (recurring host; 2.39M in ~19 months)
- **Cadence:** **strictly Wednesday and Saturday** (45 of 47 dated uploads), with 3- or 4-day gaps.
- **Format:** a real presenter in a grey hoodie, green-screened into scenes with photo-real or 2D-faced animals and people. He interviews animals, plays historical people, and does "Then vs Now". A black rounded title box at the top of the first frame shows the title ("How humans and dogs became friends…", "Cuckoo Birds are Evil…"). So this is a hybrid live-action and animation format, not pure 3D.
- **Titles:** ~5 words. **Every title ends with "…"** (45/47), and there are no emojis. Recurring series: "**Interviewing a [animal]…**" has a median of **20.3M (n=7) vs 13.7M for the rest**: Beaver 29.5M, Pistol Shrimp 28.2M, Greenland Shark 25.8M, Wombat 20.3M. Others are "Evolution of [object]…", "[Thing] Back Then…" and "POV:". The top quartile has shorter titles (4.3 words vs 5.3).
- **True-event topics underperform here:** "The Dyatlov Pass Incident…" got 3.3M (bottom 3 of 47) and "The Dog Who Went to Space…" got 8.4M (below the 13.8M median). His audience follows him for animals and everyday history.
- **Opening:** the presenter talks from frame 0 ("excuse me sir", "people are saying", "THESE", "IMAGINE", "HAVE", "DID"). The three weakest opened with a generic single word ("IMAGINE", "HAVE", "DID"), but so did a 26.7M hit ("THESE"), so this doesn't separate hits from flops.
- **Engagement tactic (strong and repeatable):** **the day before each upload, a community post "Guess tomorrow's video 🤔" with a teaser image and a difficulty rating** (9 of the last 10 posts; 8.8K to 16K likes each). He also asked fans to follow him on Snapchat and posted a behind-the-scenes "How I Voice Act…" Short (4.1M). Per CreatorDB (search snippet, unverified), he uses the same handle on TikTok and Instagram.
- **Trend:** monthly medians fell from ~19 to 22.5M (Jun to Aug) to ~6.6 to 12M (Oct to Nov). The Nov 28 "The Craziest Childhood in Nature…" (barnacle geese) reached 26.0M, so the format can still break out.

### Low Poly Shorts (PS1-style low-poly; 1.33M in ~18 months)
- **Cadence:** ~1 a week for most of 2026, rising to ~2 a week from October (Mon and Thu most common).
- **Titles:** ~4.7 words. Blunt, counter-intuitive claims with no emojis: "You've Never Touched Anything" (54.5M), "Why You Shouldn't Point Lasers At Planes" (25.1M), "Ancient 30,000 Year Old Virus" (24.0M), "She Is Immortal (kinda)" (23.0M), "The Eye Socket Problem" (21.6M). Titles starting with "Why" or "How": median **9.46M (n=14) vs 4.19M**. Having "you" in the title did *not* help (3.87M vs 5.62M).
- **Opening (first frame), the clearest pattern in this research:** **7 of the 11 top Shorts I viewed open with a second-person clause** ("if you touch something", "if you point a laser", "if your eye popped out", "when you're asleep", "if you somehow managed", "if you could stop time", "if you could stop aging"), and an 8th with a hypothetical ("if someone managed"). The other 3 open in the third person ("she died", "as scientists", "an animator"). **None of the 4 bottom Shorts viewed opens with "you"**: "a fisherman was", "they took the dna", "a woman was rushed", "if a man and a woman". So "you" seems to help in the spoken first line even though it doesn't in the title. The sample is small (15 frames).
- **Captions:** small yellow words in the middle of the frame, a deliberate retro look.
- **Trend:** a sharp decline. Monthly medians were ~7 to 14M (Jan to May 2026) and ~1.2 to 2.7M (Oct to Dec) after cadence roughly doubled. Correlation only; Oct uploads are 6+ weeks old, so age explains only part of it.
- **Process (public):** "Music composed by Bert Cole (bitbybitsound.com)" on every Short. Asset credits name Sketchfab models ("Medieval back alley" by Katydid, etc.), so the channel uses credited third-party low-poly models. Community posts are absurdist one-liners ("i am normal"), which builds a personality.

### James Films (true human stories, sensational packaging; 334K)
- **Cadence:** daily, sometimes 2 a day (29 one-day gaps), from late September to 2026-11-22. **It has not uploaded since.** A community post from about 2 weeks ago says: "James Films has been demonetized, and we can't upload any new videos until we get this sorted out." Coverage (cut.pro, talkesport, around 2026-11-28) says the parent studio Onca reports that YouTube removed monetisation from its channels (ONCA, GAGA Global, James Films) under the **related-channels rule**. YouTube had not commented as of 2026-11-28 (unverified).
- **Titles:** 7.2 words. **ALL-CAPS keyword in 45/46**, 1 or 2 emojis in every title (🤯 almost always), mostly person-first ("The Girl Who…", "He…", "Mom…"). Numbers help here: titles with a number had a median of 4.07M vs 3.14M, and 45% of the top quartile have one vs 9% of the bottom ("12,000 TIMES A Day", "300 PATIENTS", "12 YEARS"). "The [Girl/Man/Boy] Who…" titles: 4.07M vs 3.18M.
- **Top:** "The Girl Who Predicted A DEADLY Tsunami 🤯" (19.8M, Nov 1; the 2004 Tilly Smith story), "Mom Forces Evil Son To DESTROY PS5" (13.2M), "She Sneezes 12,000 TIMES A Day" (10.7M), "The Man Who KILLED His Family While SLEEPWALKING" (7.1M; the Kenneth Parks case).
- **First frame:** a motion-blur whip transition on all 4 sampled, so the opening words couldn't be seen.
- **Descriptions:** identical, irrelevant hashtags on every Short ("#shorts #roblox #entertainment #viral #relatable").
- **Engagement:** the lowest in the set, at ~1.3% like rate and ~0.12 comments per 1K views. That is consistent with clicks driven by sensational titles and weak attachment. Lesson: true human stories can reach 5 to 20M, but this packaging is off-brand for us and the channel is a cautionary tale on policy.

### One Wild Story (the new-channel analogue: launched 2026-10-05)
- **Cadence:** ~4 Shorts a day. 0 to 43.3K subscribers and 86.8M views in ~66 days.
- **Distribution:** very bimodal. The median for Shorts at least 3 days old is ~112K, but 7 of the 48 passed 1M ("How to Survive a Zombie Apocalypse" 5.95M, "Your Nails Are Made of Rhino Horn Stuff 🦏" 5.41M, "Why You Can't Sleep at Night 😴" 4.94M, "How to Get Rid of Flies Forever 🪰" 4.72M, "Why Does a Stop-Motion Movie Take Years? 🎬" 3.30M). Most of the rest got 5K to 50K.
- **Titles:** "How/Why/What/Your…" titles had a median of **0.28M (n=18)**. **Person-first story titles ("He…", "She…", "His…") had a median of 0.02M (n=9)**, e.g. "He Was in Prison for 30 Years" 82K and "He Hammered Through a Mountain for 22 Years" 32K. On this new 3D channel, true-person stories under person-first titles were the weakest category.
- **First frame:** **no burned-in caption on any of the 12 first frames viewed.** Every other animated channel in the set shows a caption word on frame 0. Combined with the lower median, this suggests (but does not prove) that a silent or caption-less first second costs holds.
- **Descriptions:** 1 or 2 factual sentences with a date ("In 2011, a drought-stricken Texas reservoir turned red…", "In 1989, an SR-71 broke apart…"). The channel mixes fiction and fables, explainers and true events. Like rate ~1.5%, comments ~0.18 per 1K views.

### Deep Cut Explained (a small niche channel with one true-event outlier)
- **Cadence:** 2 to 4 a day since about Nov 25. The channel is not new: it dates from 2012 and was a fishing channel with Patreon and live streams about 2 years ago, so existing subscribers confound its growth.
- **Titles:** **every title is a question** (23/23), 7.9 words, starting with "How/Why/What Happens If". Fish and water niche.
- **Outlier:** "How Did a Lake Suddenly Swallow 11 Barges?" (Lake Peigneur, 2026-12-06), 3.0M on Dec 9 and **4.32M on Dec 10**. Its first frame: "In 1980,", over a cutaway of the lake and the salt mine. Other hits: "How Do Fish Come Back After a River Dries Up?" 2.32M, "How Do You Build a Fishing Pond From Scratch?" 1.19M.
- **First frames:** "You want to catch a fish.", "A lake is just water", "This is what a fish sees", "This river was bone dry.", "Every winter,", "If you want to build", "This ice looks perfectly solid." These are short declarative setups in large thin white captions. Openers look similar on hits and flops, so topic drives the difference.

### Case studies: one-hit channels (survivorship warning)
- **Breitson** (12K): "The Forbidden Perfect Fit ☢️ (Demon Core)" (26.4M, 2026-06-12) mashed up the "perfect fit" satisfying-animation meme with the demon core. Five follow-ups in the next 10 days on the same idea got 24K to 408K. The creator's community post asked fans to submit ideas ("Drop yours below — I'll mix the best ones into what's coming next"). Tools are stated in descriptions: Blender, DaVinci Resolve, Fusion. **A viral hit did not transfer to follow-ups or build a sustained audience** (subs per 1K views ~0.4).
- **Remarking History** (30K): mostly archive clips with one-line titles. Three hits (28.7M "Oldest cheese", 13.8M "Demon Core", 9.8M "German machine from 1939") among ~45 uploads at 1K to 100K. No uploads since 2026-10-20.

## Cross-channel patterns

**Titles**

| Pattern | Where it is on top performers | Where it isn't |
|---|---|---|
| 4 to 7 words | All channels. Hoodie's and Low Poly's top quartiles are ~4 to 5 words | Deep Cut (questions, ~8 words) is the longest; its hits still did well |
| One emotion-matched emoji at the end | Zack (48/48), Atom's (46/47), One Wild Story (~76%) | Hoodie, Low Poly and Dr Ben use none and do well. **Emojis are a house style, not a performance lever** in this data |
| "How/Why" mechanism framing | Low Poly 9.5M vs 4.2M; One Wild Story 0.28M vs 0.03M; Zack slightly | Atom's and Hoodie don't use it |
| Fixed series noun | Atom's "…Experiment" 0.88M vs 0.12M; Hoodie "Interviewing a…" 20.3M vs 13.7M | — |
| Person-first ("He…", "She…", "The man who…") | James Films (with ALL CAPS, numbers and 🤯) | One Wild Story 0.02M vs 0.23M; Zack 4.2M vs 5.7M |
| Numbers | James Films (45% of top vs 9% of bottom) | Dr Ben (9% of top vs 36% of bottom); rare elsewhere |
| Questions | Deep Cut (all titles) | Almost absent elsewhere (Zack 2/48, Dr Ben 0/46) |
| "The True Story of…" | Dr Ben's older series (in yesterday's file) | No channel in today's sample uses it now |
| ALL CAPS | James Films only | Nobody else, and James Films has the lowest engagement |

**Openings (first spoken words, from first frames)**
- Every animated channel except One Wild Story has narration and a caption on frame 0. None uses a title card, a logo or "Hey guys". Hoodie Guy's title box is part of the scene, not a separate card.
- **Hook types seen:** (a) outcome or action mid-event ("The dog was hit", "The cancer spread", "Tie the rope"); (b) a date first ("In 1969", "In 1980,"); (c) second-person hypothetical ("if you touch something", "if your eye popped out"); (d) a short declarative setup ("This river was bone dry."); (e) a single generic word ("IMAGINE", "DID", "HAVE", "THESE"), which appears on both hits and flops at Hoodie Guy.
- The only within-channel split I could observe is Low Poly's: second-person hypotheticals on hits, third-person setups on flops.

**Captions:** none of the sampled first frames shows multi-colour word-by-word highlighting. Styles are 2 to 3 plain words (Zack, Atom's), small yellow (Low Poly), thin large white (Deep Cut) and UPPERCASE (Dr Ben). Our word-highlighted captions are a point of difference rather than a convention. I found no evidence for or against them.

**Engagement tactics actually observed**
- Day-before teaser or guessing-game community posts (Hoodie Guy), with 9K to 16K likes per post.
- Reusing rejects as content: Zack's free Patreon for "didn't turn out" Shorts and a long-form "Unreleased Videos" compilation.
- Asking for ideas: Breitson's post, and Atom's "fan submission" credit.
- Source links and researcher credits in descriptions (Dr Ben, Atom's), plus a public correction (Atom's).
- Fiction labelled in the title (Zack's "(fiction)", "(parable)").
- No channel uses a spoken "subscribe" line that is visible in titles or descriptions. No Part 1/Part 2 cliffhanger series appeared in any title in the sample.
- Cross-posting: Dr Ben ("YouTube, Instagram and TikTok") and Hoodie Guy (same handle on TikTok, Instagram and Snapchat, per CreatorDB, unverified).
- Comment rates are low across the genre: 0.12 to 0.6 comments per 1K views, except Dr Ben at 1.07. His more debatable "does the claim stand up?" framing gets the most discussion.

**Trends in the last 30 to 60 days (rising recent uploads)**
1. **Animal medical rescues and assistive devices:** Zack's three uploads of Dec 3 to 5 reached 10.3M to 12.6M in under a week, his top three of the sample.
2. **Animal life-cycle hardship:** Hoodie Guy's "The Craziest Childhood in Nature…" (26.0M, Nov 28) and "The Most Horrifying Childhood…" (10.1M, Nov 7).
3. **Everyday life in history and "then vs now":** "Cleaning Your Clothes In Ancient Rome" (16.2M, Nov 14), "Speeding Now Vs. Then" (13.7M, Nov 21), "Never Eat a Pineapple in 1760" (6.2M, Dec 5).
4. **Body and everyday "why":** handshake bacteria (10.4M), stomach growls (5.7M), "Why You Can't Sleep at Night" (4.9M), nails like rhino horn (5.4M).
5. **Psychology "why we do X":** "Why We Stay When We Should Leave" (6.3M), "Why Fewer Choices Sell More" (2.8M), "Why Half-Done Tasks Stay In Your Mind" (5.5M).
6. **True human medical oddities and survival with a hard number:** James Films' tsunami girl (19.8M), "sneezes 12,000 times a day" (10.7M), the sleepwalking killer (7.1M).
7. **Strange-mechanism disasters still break out on tiny channels:** Lake Peigneur on Deep Cut (4.3M, Dec 6).
8. **Fatigue signs:** per-Short medians fell over recent months at Low Poly (~7 to 14M → ~1.2 to 2.7M), Hoodie Guy (~20M → ~7 to 12M) and Dr Ben (~2.1M → ~0.85M). Age bias explains part of this, but the drop is too large to be only that. More 3D-fact Shorts are competing for the same feed (see yesterday's note on crowded topics).

**Production (publicly stated only):** Breitson uses Blender, DaVinci Resolve and Fusion. Low Poly uses credited Sketchfab assets and a commissioned composer. Atom's uses an outsourced voice ("Dusty Dubs") and fan-submitted ideas. Hoodie Guy uses green screen and does his own voices (behind-the-scenes Short). Dr Ben has an in-house team and was hiring a science editor and animator about a month ago. Zack works as a team ("we") with a Patreon, but I found no first-hand account. None of these channels discloses an AI tool. I saw none of them use YouTube's altered or synthetic content label, but that label isn't visible to me on these pages, so this is unverified.

**Policy risk to note:** YouTube's July 2026 clarification of "inauthentic content" names three non-monetisable types: generic or repetitive content, off-putting or distressing content, and AI personas discussing sensitive topics (TechCrunch 2026-07-20; Tubefilter 2026-07-13). It terminated 16 channels with 35M subscribers under this policy in January 2026 (per search summaries). James Films was demonetised under the related-channels rule (Onca's claim). For us this means: run one channel, not a network of clones; vary formats deliberately; imply graphic events rather than show them.

## Recent titles and numbers per channel

These are the 20 most recent valid Shorts per channel, as shown on the public Shorts tab and each Short's page on 2026-12-10. "(young)" means uploaded on Dec 7 or later, so its views are still climbing fast. "hidden" means the channel hides likes. Rows the page mis-served were removed (see the caveats). The full 448-row dataset was used for the medians and quartiles quoted above.

**Title-pattern summary** (Shorts at least 3 days old; share of titles with each feature, top quartile vs bottom quartile by views)

| Channel | Avg words (top / bottom) | Emoji | Question | Number (top / bottom) | ALL CAPS | Starts How/Why/What (top / bottom) | Person-first (top / bottom) |
|---|---|---|---|---|---|---|---|
| Zack D. Films | 5.9 / 6.4 | 100% / 100% | 0 / 0 | 12% / 0% | 0 | 50% / 62% | 12% / 25% |
| Dr Ben Miles | 6.4 / 6.7 | 0 | 0 | 9% / 36% | 0 | 0% / 9% | "Scientists…" is most titles |
| Atom's Whisper | 4.2 / 4.4 | 100% / 91% | 0 / 9% | 0 | 0 | 0% / 18% | ("Experiment" 82% / 18%) |
| Hoodie Guy | 4.3 / 5.3 | 0 | 0 | 9% / 18% | 0 / 9% | 9% / 18% | ("Interviewing" 27% / 9%; "…" 100% / 100%) |
| Low Poly Shorts | 5.5 / 3.9 | 0 | 0 | 18% / 0% | 9% / 0 | 64% / 9% | 9% / 9% |
| James Films | 6.7 / 6.6 | 100% / 100% | 0 / 9% | 45% / 9% | 100% / 91% | 0% / 9% | 73% / 64% |
| One Wild Story | 7.0 / 6.3 | 88% / 88% | 12% / 0 | 0 / 0 | 0 | 75% / 25% | 0% / 62% |
| Deep Cut Explained | 8.2 / 8.4 | 0 | 100% / 100% | 20% / 0 | 0 | 100% / 100% | 0 / 0 |

Quartiles have 5 to 11 Shorts each, so a single title moves a percentage by 9 to 20 points. Treat these as directional.

#### Zack D. Films: 20 most recent Shorts on the public Shorts tab

| Uploaded | Title (as shown) | Views | Likes | Comments | Link |
|---|---|---|---|---|---|
| 2026-12-09 (young) | Who Would Be Liable For The Orangutan’s Throw? 🤔 | 316,005 | 27K | 536 | [qmDCsiQ7lns](https://youtube.com/shorts/qmDCsiQ7lns) |
| 2026-12-09 (young) | How A Vibrating Machine Helps You Talk 😮 | 360,911 | 19K | 523 | [-rjDxaPASqQ](https://youtube.com/shorts/-rjDxaPASqQ) |
| 2026-12-09 (young) | Why This Hiccup Trick Might Work 🤔 | 783,321 | 46K | 876 | [hcahsvfK6W4](https://youtube.com/shorts/hcahsvfK6W4) |
| 2026-12-09 (young) | The Plate With No Fish 😮 (parable) | 1,711,599 | 83K | 1.1K | [a2tpRF1IKq8](https://youtube.com/shorts/a2tpRF1IKq8) |
| 2026-12-09 (young) | How This Machine Made Tiny Portraits 🤔 | 2,347,237 | 89K | 956 | [hXOcVdngiDQ](https://youtube.com/shorts/hXOcVdngiDQ) |
| 2026-12-08 (young) | The Murderer With A Fake YouTube Alibi 🤨 | 2,331,572 | 103K | 1.1K | [BOQ7bYmEjIw](https://youtube.com/shorts/BOQ7bYmEjIw) |
| 2026-12-08 (young) | How Squirrels Were Trained For A Movie 😮 | 3,481,312 | 95K | 994 | [55s4jBuVNFA](https://youtube.com/shorts/55s4jBuVNFA) |
| 2026-12-08 (young) | He Fell With A Collapsing Skyscraper 😱 | 5,422,104 | 185K | 2.8K | [ePPFoLQn_wo](https://youtube.com/shorts/ePPFoLQn_wo) |
| 2026-12-08 (young) | How To Make Chalk From Eggshells 😮 | 5,426,614 | 181K | 6.5K | [yFg_CkJnUAU](https://youtube.com/shorts/yFg_CkJnUAU) |
| 2026-12-07 (young) | How Ancient China Verified Military Orders 🤔 | 1,704,336 | 84K | 712 | [y5AxNh-KsiE](https://youtube.com/shorts/y5AxNh-KsiE) |
| 2026-12-07 (young) | He Was Wrongly Declared Brain Dead 😱 | 2,253,497 | 101K | 1.5K | [j4-TjOXh9mU](https://youtube.com/shorts/j4-TjOXh9mU) |
| 2026-12-07 (young) | Why We Stay When We Should Leave 😢 | 6,258,954 | 304K | 4K | [v0iSrGWmJ3M](https://youtube.com/shorts/v0iSrGWmJ3M) |
| 2026-12-07 (young) | The Voice On The Line 😨 (murder mystery) | 3,231,100 | 140K | 1K | [7MJxHk4iv5E](https://youtube.com/shorts/7MJxHk4iv5E) |
| 2026-12-07 (young) | How The CIA Used Dead Rats 🤨 | 2,209,733 | 74K | 800 | [hwpWAk6MxqU](https://youtube.com/shorts/hwpWAk6MxqU) |
| 2026-12-06 | How Blocks Balance Past A Table’s Edge 🤔 | 6,006,383 | 174K | 1.1K | [vHE_9gQSU1U](https://youtube.com/shorts/vHE_9gQSU1U) |
| 2026-12-06 | Scientists Made Food With Plastic Waste 😬 | 4,098,675 | 150K | 2.7K | [UBJl2_Q1Ek0](https://youtube.com/shorts/UBJl2_Q1Ek0) |
| 2026-12-06 | Why People Wait Until Problems Get Worse 🤔 | 2,838,356 | 125K | 1.3K | [hJ-i8C3OSO8](https://youtube.com/shorts/hJ-i8C3OSO8) |
| 2026-12-06 | Woman Donates A Kidney And Gets Fired 😣 | 3,209,138 | 157K | 1.5K | [QjFtFGmUUDI](https://youtube.com/shorts/QjFtFGmUUDI) |
| 2026-12-06 | How An Elephant Trunk Works 🤔 | 4,708,327 | 133K | 1.3K | [oiU8ZD-gs-o](https://youtube.com/shorts/oiU8ZD-gs-o) |
| 2026-12-05 | How To Free A Tractor Stuck In Mud 🤔 | 2,082,749 | 57K | 705 | [RBvYNSXb3-Y](https://youtube.com/shorts/RBvYNSXb3-Y) |

#### Dr Ben Miles: 20 most recent Shorts on the public Shorts tab

| Uploaded | Title (as shown) | Views | Likes | Comments | Link |
|---|---|---|---|---|---|
| 2026-12-06 | Scientists Create Insulin Replacement Using AI | 1,136,862 | 53K | 1.5K | [v-hj263M0m8](https://youtube.com/shorts/v-hj263M0m8) |
| 2026-12-03 | NASA Just Proved We Can Defend Earth | 1,608,238 | 72K | 1.4K | [GNroFCDkspY](https://youtube.com/shorts/GNroFCDkspY) |
| 2026-12-01 | Scientists Create Device For Deep Sleep 42 Minutes Faster | 742,700 | 41K | 1K | [PafDNFrfGyk](https://youtube.com/shorts/PafDNFrfGyk) |
| 2026-11-29 | Scientists Discover Way to Shrink Deadliest Cancer | 1,227,765 | 86K | 1.1K | [-sR5MR938jU](https://youtube.com/shorts/-sR5MR938jU) |
| 2026-11-24 | Google Bets on Fusion Tech to 10X Geothermal | 1,763,378 | 102K | 3.2K | [Shrbwx4116I](https://youtube.com/shorts/Shrbwx4116I) |
| 2026-11-20 | Scientists Cure Epilepsy With Virus | 451,896 | 37K | 771 | [urvnD0un2z4](https://youtube.com/shorts/urvnD0un2z4) |
| 2026-11-17 | Norway Deploys 2,000 AI Laser Robots to Protect Salmon | 3,972,513 | 251K | 5.5K | [4tZxbfxT3w8](https://youtube.com/shorts/4tZxbfxT3w8) |
| 2026-11-15 | Scientists Discover Life's Ingredients on Asteroid | 437,882 | 26K | 700 | [FPqp8da-MvQ](https://youtube.com/shorts/FPqp8da-MvQ) |
| 2026-11-12 | Russia Claims World’s First Spinal Cord Transplant | 4,580,620 | 195K | 3.9K | [I-SH-mG1BDg](https://youtube.com/shorts/I-SH-mG1BDg) |
| 2026-11-05 | Scientists Detect Cancer 475 Days Early | 846,314 | 39K | 925 | [97nWnwSgB5Q](https://youtube.com/shorts/97nWnwSgB5Q) |
| 2026-11-03 | Scientists Just Cured Paranoia with Ultrasound | 724,155 | 39K | 1.4K | [GlGcn97XPMM](https://youtube.com/shorts/GlGcn97XPMM) |
| 2026-11-01 | This Startup Just Raised $200M to Build Military Super-Dogs | 304,333 | 14K | 886 | [O1Rb6R9z6gk](https://youtube.com/shorts/O1Rb6R9z6gk) |
| 2026-10-29 | This Fusion Company Just Ordered 10,000km of Magnetic Tape | 2,097,943 | 107K | 2.2K | [uMO1gTcwBKM](https://youtube.com/shorts/uMO1gTcwBKM) |
| 2026-10-27 | Scientists Discover Gut Bacteria Stops Heart Disease | 2,177,549 | 124K | 2.4K | [rMr-Y67ybh4](https://youtube.com/shorts/rMr-Y67ybh4) |
| 2026-10-26 | This Fusion Startup Is Building an “Impossible” Reactor | 632,518 | 21K | 780 | [AoAwJFKGfvE](https://youtube.com/shorts/AoAwJFKGfvE) |
| 2026-10-22 | Scientists Discover Brain-Eating Fungi Infecting Humans | 6,844,224 | 327K | 12K | [a7vCTM8KHag](https://youtube.com/shorts/a7vCTM8KHag) |
| 2026-10-20 | Why This Volcano Keeps Erupting | 332,025 | 16K | 357 | [u40VUiBOdGM](https://youtube.com/shorts/u40VUiBOdGM) |
| 2026-10-16 | Scientists Just Created Superfast Healing Gel | 5,205,410 | 274K | 4.1K | [kha4ip6NuYY](https://youtube.com/shorts/kha4ip6NuYY) |
| 2026-10-08 | Physicist Wins Nobel Prize For Detecting Ghost Particles | 2,598,593 | 119K | 2.4K | [IXM50SbyxTg](https://youtube.com/shorts/IXM50SbyxTg) |
| 2026-10-04 | Engineers Build World's Tallest Wind Turbine | 1,707,139 | 95K | 3.5K | [EfN96nUH8Mg](https://youtube.com/shorts/EfN96nUH8Mg) |

#### Atom's Whisper: 20 most recent Shorts on the public Shorts tab

| Uploaded | Title (as shown) | Views | Likes | Comments | Link |
|---|---|---|---|---|---|
| 2026-12-08 (young) | The Tail Suspension Experiment 🐭 | 24,786 | hidden | 4 | [u36-gNW_dag](https://youtube.com/shorts/u36-gNW_dag) |
| 2026-12-02 | The Steroid Hamster Experiment 🐹 | 244,162 | hidden | 41 | [60fhiJ2dZJw](https://youtube.com/shorts/60fhiJ2dZJw) |
| 2026-11-26 | The Baby Monkey Experiment 🐵 | 146,132 | hidden | 61 | [Una-WZ9e7LY](https://youtube.com/shorts/Una-WZ9e7LY) |
| 2026-11-20 | The Skinner's Pigeon Experiment 🕊️ | 397,476 | hidden | 23 | [DblzrfrONjk](https://youtube.com/shorts/DblzrfrONjk) |
| 2026-11-16 | The Morphine Effect 💉 | 41,825 | hidden | 47 | [a5xqavTxN5U](https://youtube.com/shorts/a5xqavTxN5U) |
| 2026-11-12 | The Predator Rat 🐀 | 35,335 | hidden | 9 | [OTmfNvSOA7c](https://youtube.com/shorts/OTmfNvSOA7c) |
| 2026-11-08 | The Spinal Frog Experiment 🐸 | 466,494 | hidden | 189 | [vWvTZKSwHqk](https://youtube.com/shorts/vWvTZKSwHqk) |
| 2026-11-05 | The Cigarette Chamber Experiment 🐰 | 577,869 | 12K | 445 | [2omLdoEsAtA](https://youtube.com/shorts/2omLdoEsAtA) |
| 2026-10-30 | The Monkey Economy Experiment 🐵 | 121,762 | hidden | 15 | [wJLUS1uabeo](https://youtube.com/shorts/wJLUS1uabeo) |
| 2026-10-23 | Zero Waste Watermelon Candy 🍉 | 354,494 | hidden | 50 | [CY0xf3_R3xk](https://youtube.com/shorts/CY0xf3_R3xk) |
| 2026-10-14 | The One Eyed Kitten Experiment 😺 | 3,583,155 | hidden | 2.5K | [9mduU8KUvcU](https://youtube.com/shorts/9mduU8KUvcU) |
| 2026-10-03 | The Masked Man and Crow Experiment 👺 | 72,688 | hidden | 16 | [_0b2NbUX_tg](https://youtube.com/shorts/_0b2NbUX_tg) |
| 2026-09-26 | The Executive Monkey Experiment 🐵 | 1,178,145 | hidden | 538 | [z-oHuziGUTE](https://youtube.com/shorts/z-oHuziGUTE) |
| 2026-09-21 | The Cyborg Beetle 🪲 | 373,320 | hidden | 48 | [W1jNxeDKT_A](https://youtube.com/shorts/W1jNxeDKT_A) |
| 2026-09-14 | The Monkey Lobotomy Test🐵 | 1,372,923 | 29K | 193 | [8uQr_bOqgww](https://youtube.com/shorts/8uQr_bOqgww) |
| 2026-09-06 | Lion Raised by Humans 🦁 | 76,917 | hidden | 15 | [eddvebnkK5Q](https://youtube.com/shorts/eddvebnkK5Q) |
| 2026-08-31 | The Empty Spoon 🥄 | 174,758 | hidden | 18 | [-0zAy11jk3Y](https://youtube.com/shorts/-0zAy11jk3Y) |
| 2026-08-19 | The Monkey Addiction Experiment 🐵 | 17,996,162 | 374K | 2.7K | [oHcft81c0cY](https://youtube.com/shorts/oHcft81c0cY) |
| 2026-08-13 | How to Bury a Stylish Monkey 🐵 | 64,986 | hidden | 46 | [IYwTmTarrNk](https://youtube.com/shorts/IYwTmTarrNk) |
| 2026-08-03 | The Blind Kitten Experiment 🐱 | 11,904,073 | 266K | 11K | [692cuVAbFQ8](https://youtube.com/shorts/692cuVAbFQ8) |

#### Hoodie Guy: 20 most recent Shorts on the public Shorts tab

| Uploaded | Title (as shown) | Views | Likes | Comments | Link |
|---|---|---|---|---|---|
| 2026-12-05 | Never Eat a Pineapple in 1760... | 6,166,224 | 227K | 2.6K | [7NtAPwoKCCs](https://youtube.com/shorts/7NtAPwoKCCs) |
| 2026-12-02 | A Horrifying Parasite For Amber Snails... | 1,722,369 | 73K | 1.3K | [pMmFWTj9tg0](https://youtube.com/shorts/pMmFWTj9tg0) |
| 2026-11-28 | The Craziest Childhood in Nature... | 26,017,102 | 553K | 4.8K | [vrSkxUK5PCQ](https://youtube.com/shorts/vrSkxUK5PCQ) |
| 2026-11-21 | Speeding Now Vs. Then... | 13,717,365 | 310K | 4.4K | [SLz1bK4CHUQ](https://youtube.com/shorts/SLz1bK4CHUQ) |
| 2026-11-18 | Why American Woodcocks Wiggle... | 2,974,283 | 105K | 2.3K | [qa1SVXo4jso](https://youtube.com/shorts/qa1SVXo4jso) |
| 2026-11-14 | "Cleaning" Your Clothes In Ancient Rome... | 16,191,361 | 399K | 5.6K | [GWO4hhueGBE](https://youtube.com/shorts/GWO4hhueGBE) |
| 2026-11-11 | The Dyatlov Pass Incident... | 3,279,105 | 124K | 2.1K | [1d6KcNAp56Q](https://youtube.com/shorts/1d6KcNAp56Q) |
| 2026-11-07 | The Most Horrifying Childhood... | 10,141,799 | 344K | 4.4K | [L3a2VLivPps](https://youtube.com/shorts/L3a2VLivPps) |
| 2026-10-31 | A Boobies Mating Ritual... | 11,480,467 | 325K | 6K | [SJNYDJMwlp0](https://youtube.com/shorts/SJNYDJMwlp0) |
| 2026-10-28 | You're Drinking Dinosaur Pee… | 4,993,592 | 146K | 4.1K | [C8hgv0opB2Q](https://youtube.com/shorts/C8hgv0opB2Q) |
| 2026-10-17 | Fish That Lives Inside a Sea Cucumber... | 6,774,493 | 212K | 4.4K | [92SOZ0zNQWQ](https://youtube.com/shorts/92SOZ0zNQWQ) |
| 2026-10-14 | Weirdest Ships In WW1... | 5,542,730 | 148K | 1.6K | [PMskPKO1yeA](https://youtube.com/shorts/PMskPKO1yeA) |
| 2026-10-11 | How I Voice Act... | 4,140,080 | 109K | 2K | [HG2Scf5c654](https://youtube.com/shorts/HG2Scf5c654) |
| 2026-10-10 | Dating Life of a White-spotted Pufferfish... | 10,502,385 | 238K | 3.2K | [GQwZAY-U82A](https://youtube.com/shorts/GQwZAY-U82A) |
| 2026-10-07 | Evolution of Your Alarm Clock… | 6,353,938 | 195K | 2.1K | [w6SXpD8e7ac](https://youtube.com/shorts/w6SXpD8e7ac) |
| 2026-10-03 | Mourning Cuttlefish Disguise Themselves as Females to Get Past Male Competition to Mate... | 19,069,034 | 380K | 2.9K | [9i_i94HQdoo](https://youtube.com/shorts/9i_i94HQdoo) |
| 2026-09-30 | When Salmon Turn Into a Zombies... | 14,126,524 | 300K | 2.5K | [gMMIJXAMVhI](https://youtube.com/shorts/gMMIJXAMVhI) |
| 2026-09-26 | Getting Canceled in 1692... | 13,045,597 | 370K | 4.3K | [Lwcpx5LnqLs](https://youtube.com/shorts/Lwcpx5LnqLs) |
| 2026-09-19 | POV: You're Learning How to Speak Prairie Dog... | 5,962,141 | 232K | 3.2K | [jLWfp37RFlQ](https://youtube.com/shorts/jLWfp37RFlQ) |
| 2026-09-12 | Interviewing a 1600s Plague Doctor... | 9,545,215 | 395K | 5.2K | [Nad--7B6bCU](https://youtube.com/shorts/Nad--7B6bCU) |

#### Low Poly Shorts: 20 most recent Shorts on the public Shorts tab

| Uploaded | Title (as shown) | Views | Likes | Comments | Link |
|---|---|---|---|---|---|
| 2026-12-07 (young) | Thick Water Is Bad | 1,129,706 | 52K | 978 | [M650Nn2sCi8](https://youtube.com/shorts/M650Nn2sCi8) |
| 2026-12-04 | You've Never Seen This Color | 1,844,699 | 66K | 1.1K | [OYgt26pJMZE](https://youtube.com/shorts/OYgt26pJMZE) |
| 2026-12-01 | Birds Don't Like Girls | 1,185,715 | 62K | 1.1K | [mBFfatxJIXg](https://youtube.com/shorts/mBFfatxJIXg) |
| 2026-11-27 | Cockroach Milk Is Good | 1,369,744 | 63K | 1.1K | [Z6NX7buY8J8](https://youtube.com/shorts/Z6NX7buY8J8) |
| 2026-11-23 | You Are Not You | 1,399,091 | 74K | 1.5K | [XCY8GPNPJho](https://youtube.com/shorts/XCY8GPNPJho) |
| 2026-11-20 | Jetpacks Are Real | 6,970,546 | 425K | 4.7K | [9Wj47d-AoSk](https://youtube.com/shorts/9Wj47d-AoSk) |
| 2026-11-16 | Don't Close The Toilet Lid | 1,364,692 | 40K | 570 | [uzY0XDOOSXw](https://youtube.com/shorts/uzY0XDOOSXw) |
| 2026-11-12 | Why You Shouldn't Mess With Eels | 1,111,869 | 41K | 469 | [TjPImA9JO8Y](https://youtube.com/shorts/TjPImA9JO8Y) |
| 2026-11-09 | Never Wash Your Jeans | 3,871,195 | 118K | 637 | [HmgANPX1f4w](https://youtube.com/shorts/HmgANPX1f4w) |
| 2026-11-05 | Why Solar-Powered Humans Are Bad | 3,216,171 | 112K | 1.3K | [BGCrrl0IKaw](https://youtube.com/shorts/BGCrrl0IKaw) |
| 2026-10-31 | Zombie Dogs | 1,547,861 | 78K | 739 | [VQy99DWWjHk](https://youtube.com/shorts/VQy99DWWjHk) |
| 2026-10-26 | Why Making The Ocean Soda Is Bad | 5,319,589 | 218K | 1.1K | [iAhdUlUxlrw](https://youtube.com/shorts/iAhdUlUxlrw) |
| 2026-10-23 | You May Have An Evil Twin | 3,212,932 | 111K | 1.4K | [P3NUrytj9Zg](https://youtube.com/shorts/P3NUrytj9Zg) |
| 2026-10-18 | Mammoth Meat Is Real | 1,005,198 | 43K | 340 | [zWizciy6EnQ](https://youtube.com/shorts/zWizciy6EnQ) |
| 2026-10-14 | Why You Don't Want X-Ray Vision | 2,710,830 | 113K | 754 | [ldkrQIK1LtQ](https://youtube.com/shorts/ldkrQIK1LtQ) |
| 2026-10-11 | She Was Toxic | 776,982 | 53K | 445 | [729ysofrb3I](https://youtube.com/shorts/729ysofrb3I) |
| 2026-10-08 | You Are Radioactive | 1,971,188 | 118K | 1.2K | [pTLebh7B9Kk](https://youtube.com/shorts/pTLebh7B9Kk) |
| 2026-10-05 | Why Cows Are Small | 5,262,958 | 280K | 1.8K | [BuRSmkdY9os](https://youtube.com/shorts/BuRSmkdY9os) |
| 2026-10-01 | Why We Don't Have Wheels | 4,488,335 | 159K | 1.9K | [g4JkzPFzdck](https://youtube.com/shorts/g4JkzPFzdck) |
| 2026-09-22 | Infinite Liver Glitch | 7,671,400 | 309K | 1.2K | [3xMyTBP4IWo](https://youtube.com/shorts/3xMyTBP4IWo) |

#### James Films: 20 most recent Shorts on the public Shorts tab

| Uploaded | Title (as shown) | Views | Likes | Comments | Link |
|---|---|---|---|---|---|
| 2026-11-22 | He Raised A POLAR BEAR That Protected Him 🥺❤️ | 514,225 | 8.4K | 94 | [ux07AJOmKP8](https://youtube.com/shorts/ux07AJOmKP8) |
| 2026-11-19 | Homeless Man Gets The BEST Karma EVER 🥺❤️ | 5,007,961 | 73K | 373 | [Ie61pOv4oLU](https://youtube.com/shorts/Ie61pOv4oLU) |
| 2026-11-19 | The Man Who MAILED Himself 🤯📬 | 2,438,418 | 33K | 146 | [7loF4E5pDYs](https://youtube.com/shorts/7loF4E5pDYs) |
| 2026-11-19 | The Ugliest Woman In The WORLD 🥺❤️‍🩹 | 5,049,503 | 75K | 2.8K | [A-3ppp48q4A](https://youtube.com/shorts/A-3ppp48q4A) |
| 2026-11-18 | The Girl Who Survived Being Frozen For 6 HOURS 🥶🤯 | 4,071,337 | 48K | 463 | [0NDjXog0nY8](https://youtube.com/shorts/0NDjXog0nY8) |
| 2026-11-17 | The Baby Who Was SAVED By Her DEAD MOM 🤯❤️‍🩹 | 4,433,644 | 57K | 1.2K | [hvNSjAqV-1c](https://youtube.com/shorts/hvNSjAqV-1c) |
| 2026-11-16 | He Hired Hitmen On His OWN WIFE 🤯 | 1,797,718 | 24K | 206 | [99AliOvW82o](https://youtube.com/shorts/99AliOvW82o) |
| 2026-11-16 | Her HAIRCUT Saved Her From A Serial K*LLER 🤯 | 4,589,341 | 52K | 334 | [xZMhERK5rjk](https://youtube.com/shorts/xZMhERK5rjk) |
| 2026-11-15 | He Got FIRED For Helping An Old LADY 🥺❤️ | 3,957,552 | 72K | 458 | [Ij4Jj3jEXLU](https://youtube.com/shorts/Ij4Jj3jEXLU) |
| 2026-11-15 | Teacher K*LLED A Student For Being LATE 🤯 | 3,983,969 | 41K | 1K | [Z4TEtpMcBE0](https://youtube.com/shorts/Z4TEtpMcBE0) |
| 2026-11-14 | Her Own HAND Tried To K*LL HER 🤯 | 4,963,744 | 52K | 510 | [bBTsunK1v4A](https://youtube.com/shorts/bBTsunK1v4A) |
| 2026-11-14 | The Most RADIOACTIVE Man In HISTORY 🤯💀 | 2,813,576 | 37K | 610 | [XLZNzr75lLY](https://youtube.com/shorts/XLZNzr75lLY) |
| 2026-11-13 | Mom Forces Evil Son To DESTROY PS5 🤯💥 | 13,249,082 | 153K | 11K | [WHh9QS510es](https://youtube.com/shorts/WHh9QS510es) |
| 2026-11-11 | Bro Took The WRONG Shortcut 😂💀 | 6,374,590 | 62K | 387 | [-0jnBbY6syE](https://youtube.com/shorts/-0jnBbY6syE) |
| 2026-11-10 | The Man Who KILLED His Family While SLEEPWALKING 🤯 | 7,128,811 | 80K | 459 | [xGwMQrKV1wY](https://youtube.com/shorts/xGwMQrKV1wY) |
| 2026-11-09 | Everyone Thought He Was In A COMA For 12 YEARS 🤯❤️‍🩹 | 3,175,246 | 46K | 641 | [BBYx0H9CLEs](https://youtube.com/shorts/BBYx0H9CLEs) |
| 2026-11-08 | One Second Saved His LIFE 🤯❤️‍🩹 | 1,087,932 | 17K | 160 | [1smMgtlWQfQ](https://youtube.com/shorts/1smMgtlWQfQ) |
| 2026-11-07 | Karen SUED Kids For Playing BASKETBALL 🤯🏀 | 1,510,709 | 26K | 197 | [f4Wn_FXzMQA](https://youtube.com/shorts/f4Wn_FXzMQA) |
| 2026-11-03 | Woman SUED Her 8-Year-Old Nephew Over A HUG 🤯 | 1,907,562 | 30K | 215 | [B0c9WfXfkKs](https://youtube.com/shorts/B0c9WfXfkKs) |
| 2026-11-02 | The Player Who Was Killed For Scoring An OWN GOAL 🤯 | 4,755,434 | 46K | 523 | [DvpGrGbcyjY](https://youtube.com/shorts/DvpGrGbcyjY) |

#### One Wild Story: 20 most recent Shorts on the public Shorts tab

| Uploaded | Title (as shown) | Views | Likes | Comments | Link |
|---|---|---|---|---|---|
| 2026-12-09 (young) | How to Win Hide and Seek 🙈 | 24,069 | 561 likes | 7 | [00oUABgYf_E](https://youtube.com/shorts/00oUABgYf_E) |
| 2026-12-09 (young) | This Lake Turned Blood Red 😱 | 5,335 | 127 likes | 2 | [MmxExseIa_Y](https://youtube.com/shorts/MmxExseIa_Y) |
| 2026-12-09 (young) | Your Friends Keep Peeking at Your Bed 👀 | 12,690 | 307 likes | 4 | [Yb3jDJj9c1U](https://youtube.com/shorts/Yb3jDJj9c1U) |
| 2026-12-09 (young) | He Gave His School Bully a Job 💼 | 8,906 | 221 likes | 5 | [YS2ASwPLyn4](https://youtube.com/shorts/YS2ASwPLyn4) |
| 2026-12-09 (young) | How This Magic Box Trick Really Works 🎩 | 19,180 | 397 likes | 1 | [YDhGaOpSmFE](https://youtube.com/shorts/YDhGaOpSmFE) |
| 2026-12-08 (young) | He Became a Tree 🌳 | 16,981 | 274 likes | 9 | [j_kvotYysy4](https://youtube.com/shorts/j_kvotYysy4) |
| 2026-12-08 (young) | This Is a Viking Funeral 🔥 | 8,234 | 113 likes | 2 | [nlZ11BTfkSw](https://youtube.com/shorts/nlZ11BTfkSw) |
| 2026-12-08 (young) | How Superman Used to Fly 🦸 | 48,583 | 659 likes | 6 | [hdej06C-8AY](https://youtube.com/shorts/hdej06C-8AY) |
| 2026-12-08 (young) | How Pigeons Carried Secret Messages 🕊️ | 7,921 | 194 likes |  | [ONhsLFEyBY4](https://youtube.com/shorts/ONhsLFEyBY4) |
| 2026-12-08 (young) | This Is the Butterfly Effect 🦋 | 6,027 | 157 likes | 1 | [9VGS3q6jYsc](https://youtube.com/shorts/9VGS3q6jYsc) |
| 2026-12-07 (young) | This Tomb Is Guarded 24/7 for 89 Years 🪖 | 42,716 | 892 likes | 13 | [kvb5eWTLD9g](https://youtube.com/shorts/kvb5eWTLD9g) |
| 2026-12-07 (young) | He Learned to Control His Dreams 😳 | 15,642 | 437 likes | 11 | [0AinCRYIPSA](https://youtube.com/shorts/0AinCRYIPSA) |
| 2026-12-07 (young) | They Buried a Plane in the Mariana Trench ✈️ | 105,388 | 1K | 39 | [hFtplxf89Vw](https://youtube.com/shorts/hFtplxf89Vw) |
| 2026-12-07 (young) | Could You Breathe Fire Like a Dragon? 🔥 | 26,972 | 257 likes | 4 | [24teO9gkWYU](https://youtube.com/shorts/24teO9gkWYU) |
| 2026-12-06 | He Jumped Off Cliffs Like a Goat 🐐 | 22,043 | 418 likes | 5 | [4V1ELWSouSA](https://youtube.com/shorts/4V1ELWSouSA) |
| 2026-12-06 | He Got a Brand New Knee 😳 | 19,746 | 325 likes | 5 | [0IYmu-8XF0s](https://youtube.com/shorts/0IYmu-8XF0s) |
| 2026-12-06 | This Is the Fastest Way to Board a Plane? ✈️ | 27,172 | 276 likes | 2 | [6SQrm89_s90](https://youtube.com/shorts/6SQrm89_s90) |
| 2026-12-06 | She Found Ice Hair Growing on a Dead Tree 😳 | 13,760 | 357 likes | 11 | [qvLWvYHVSWw](https://youtube.com/shorts/qvLWvYHVSWw) |
| 2026-12-06 | How Your Fridge Works 🧊 | 11,881 | 211 likes |  | [rgrX3iIAeKs](https://youtube.com/shorts/rgrX3iIAeKs) |
| 2026-12-05 | How Skyscrapers Are Cleaned | 12,702 | 246 likes | 1 | [krxYzEde5IE](https://youtube.com/shorts/krxYzEde5IE) |

#### Deep Cut Explained: 20 most recent Shorts on the public Shorts tab

| Uploaded | Title (as shown) | Views | Likes | Comments | Link |
|---|---|---|---|---|---|
| 2026-12-09 (young) | How Long Can a Fish Survive Out of Water? | 4,676 | 217 likes | 5 | [TMsqjU-XOBA](https://youtube.com/shorts/TMsqjU-XOBA) |
| 2026-12-09 (young) | Can Fish Survive Going Over Niagara Falls? | 8,219 | 256 likes | 4 | [YL6aNYCoLkw](https://youtube.com/shorts/YL6aNYCoLkw) |
| 2026-12-08 (young) | What Happens If Lightning Strikes the Ocean While You're Swimming? | 75,518 | 558 likes | 12 | [OocmYXpRkkk](https://youtube.com/shorts/OocmYXpRkkk) |
| 2026-12-08 (young) | The Invisible Killer at Freshwater Marinas | 37,403 | 791 likes | 10 | [pKo9sjY49K4](https://youtube.com/shorts/pKo9sjY49K4) |
| 2026-12-08 (young) | How Do Fish Climb Waterfalls? | 34,147 | 954 likes | 19 | [ol4DshKtYM8](https://youtube.com/shorts/ol4DshKtYM8) |
| 2026-12-07 (young) | Why Are Fish Covered in Slime? | 13,175 | 276 likes | 6 | [hGQ9p1KPhoI](https://youtube.com/shorts/hGQ9p1KPhoI) |
| 2026-12-07 (young) | Why Do Dead Fish Float Upside Down? | 33,941 | 945 likes | 12 | [J1PSsdgTTsA](https://youtube.com/shorts/J1PSsdgTTsA) |
| 2026-12-07 (young) | How Did We Invent the Submarine? | 40,614 | 1.5K | 19 | [B5iQiTCs_ms](https://youtube.com/shorts/B5iQiTCs_ms) |
| 2026-12-06 | How Do You Build a Fishing Pond From Scratch? | 1,186,715 | 13K | 67 | [RXUo95oMj7Y](https://youtube.com/shorts/RXUo95oMj7Y) |
| 2026-12-06 | How Did a Lake Suddenly Swallow 11 Barges? | 4,321,820 | 64K | 1K | [CyX2iJW3Xkc](https://youtube.com/shorts/CyX2iJW3Xkc) |
| 2026-12-06 | Has Fishing Technology Gone Too Far? | 17,878 | 426 likes | 12 | [P-wFqp0ssx4](https://youtube.com/shorts/P-wFqp0ssx4) |
| 2026-12-05 | What Does a Fish See When It Looks Up? | 167,393 | 3K | 44 | [9orVogy--mY](https://youtube.com/shorts/9orVogy--mY) |
| 2026-12-05 | Why Don't Deep-Sea Fish Get Crushed? | 40,780 | 890 likes | 11 | [DOYq6xn_2xc](https://youtube.com/shorts/DOYq6xn_2xc) |
| 2026-12-04 | What Happens If a Whale Swallows You? | 35,265 | 807 likes | 12 | [Q-AcL4CPhoA](https://youtube.com/shorts/Q-AcL4CPhoA) |
| 2026-12-04 | Can Turtles Really Breathe Through Their Butts? | 33,839 | 1K | 18 | [tD7bxfdLckk](https://youtube.com/shorts/tD7bxfdLckk) |
| 2026-12-04 | How Do Fish Come Back After a River Dries Up? | 2,316,499 | 44K | 160 | [pGujLCfYGIQ](https://youtube.com/shorts/pGujLCfYGIQ) |
| 2026-12-03 | How Did We Invent the Fishing Rod? | 1,134,296 | 11K | 74 | [rTsOkc5LPHU](https://youtube.com/shorts/rTsOkc5LPHU) |
| 2026-12-03 | Why Do Some Lakes Suddenly Explode? | 7,371 | 182 likes | 5 | [g3UGz2tuWm0](https://youtube.com/shorts/g3UGz2tuWm0) |
| 2026-12-03 | How Do Alligators Survive Frozen Lakes? | 6,138 | 159 likes | 2 | [eDhhP8RRiIw](https://youtube.com/shorts/eDhhP8RRiIw) |
| 2026-12-02 | Why Do These Fish Have No Eyes? | 86,474 | 2.1K | 28 | [_m9nnVFZebA](https://youtube.com/shorts/_m9nnVFZebA) |

## Ranked changes for our channel to test

These are patterns to test, not formats to copy. We should not reuse any creator's scripts, wording, characters, series names or visuals. All the evidence is correlational and comes from successful channels (survivorship bias), so each change is framed as a test. "Median" below means views at a fixed age (48 h and 7 days) for our own Shorts, read in YouTube Studio outside git. One Short says almost nothing because Shorts views are extremely skewed. Compare groups of at least 4 to 6 Shorts and use medians, not means.

| # | Change to test | Evidence | How we'd measure it |
|---|---|---|---|
| 1 | **Start the narration and a caption on frame 0, mid-event.** Our first words should be the strange outcome or the physical action, not a set-up. No title card, logo, "This is the story of" or establishing shot. | Every animated channel with consistent million-view Shorts (Zack, Atom's, Low Poly, Deep Cut) shows a spoken caption on the literal first frame. Zack opens on the action ("The dog was hit", "Tie the rope"). One Wild Story shows no caption on frame 0 in 12/12 sampled and has the lowest median (~112K). | Studio "viewed vs swiped away" % and average % viewed. Run 4 Shorts with outcome-first openings vs our current openings, at matched topics. Target: +5 points viewed-vs-swiped. |
| 2 | **Use a second-person stake in the first spoken line where it's honest.** For example, put the viewer in the situation ("If you had been standing on that lakeshore…") or name what they'd feel or see. Keep the story true; "you" frames the stakes, not the facts. | Low Poly: 7 of its 11 top Shorts sampled open with "if you…" or "when you…", and 0 of its 4 bottom ones do. Zack also uses "You would…" and "You see…". | A/B across 6 Shorts (3 "you" openers vs 3 third-person openers). Compare swipe-away % and 48 h views. |
| 3 | **Retitle away from person-first and "The True Story of…" toward a 4 to 7 word mechanism or outcome title.** Lead with the strange thing (the object, place or animal plus what happened), e.g. "[Lake] That Swallowed [N] Barges" rather than "The True Story of [Person]". Avoid ALL CAPS. | Person-first titles were weakest at One Wild Story (0.02M vs 0.23M) and below median at Zack (4.2M vs 5.7M). "How/Why" mechanism titles beat the rest at Low Poly (9.5M vs 4.2M) and One Wild Story (0.28M vs 0.03M). No sampled channel currently uses "The True Story of…". Top-quartile titles are short (~4 to 6 words). | Alternate title styles across consecutive uploads with similar topics. Compare 7-day medians after 8 uploads (4 vs 4). |
| 4 | **Put a hard, verified number in the title when the story has one** (a duration, a count, a distance), only if the source supports it exactly. | James Films: 45% of top-quartile titles have a number vs 9% of the bottom ("12,000 times a day", "12 years"). The rule failed for Dr Ben's news titles (9% vs 36%), so test it on story titles only. | Number vs no-number titles over 6 to 8 Shorts. Compare 7-day medians. Check that every number traces to a cited source (our accuracy guard). |
| 5 | **Create one recurring series with a fixed noun in the title**, our own and not borrowed. For example, every Short in a strand ends "…Experiment", or every one is "[Thing] That [Did X]". Keep the narrator, caption style and end line constant so the channel is recognisable. | Atom's "Experiment" titles: 0.88M vs 0.12M. Hoodie Guy's "Interviewing a…" series: 20.3M vs 13.7M. The channels with a recognisable identity convert ~1.1 to 1.5 subscribers per 1K views, against ~0.35 to 0.5 for random-topic channels (Zack, One Wild Story, Remarking History, Breitson). | Subscribers gained per 1K views (Studio, per Short) for series vs non-series Shorts, plus 7-day medians. Target: at least 1.0 subscriber per 1K views on series Shorts. |
| 6 | **Shift the topic mix toward the categories rising now**: animals in true events or in lab history; animal medical rescues and devices; strange physical mechanisms (lakes, explosions, materials); everyday life in history ("what X was like in 17XX"). Deprioritise human-protagonist mass-casualty disasters. | Trends: Zack's animal-rescue Shorts reached 10.3M to 12.6M in a week. Hoodie's animal-childhood Short got 26M and his Ancient Rome laundry Short 16.2M. Atom's animal experiments get 0.88M vs 0.12M for other topics. The Lake Peigneur mechanism hit 4.3M on a 10K channel. Hoodie's Dyatlov Pass Short was among his worst (3.3M). Yesterday's file found mass-casualty disasters with no 1M+ results. | Tag each upload by topic class. After 12 uploads, compare medians and subscribers per 1K views by class. Reallocate the next week's slots to the best class. |
| 7 | **Raise the number of Shorts published per week as far as the $25 budget allows**, even if each one is simpler. Prioritise Shorts over long-form until the first outlier lands. | Small channels grow through rare outliers. One Wild Story had 7 of 48 Shorts over 1M (at 4 a day), Deep Cut 4 of 31, Atom's 13 of 48, Remarking History 5 of 48. At ~0.5 to 1.5 subscribers per 1K views, 5K subscribers needs ~3.5M to 14M views, which in these distributions arrives through 1 or 2 outliers. More attempts mean more chances. Caveat: Low Poly's per-Short median fell sharply after it doubled cadence, so volume must not drop quality below our bar. | Weekly totals: Shorts published, total views, subscribers gained, cost per Short. Decide at the end of week 2 whether the extra volume paid off (subscribers per $). |
| 8 | **Publish on a fixed, announced schedule** (the same days each week) and, once the Posts tab is available to us, **post a teaser or guessing prompt the day before each upload** (our own format, e.g. one striking still plus "What do you think happened here?"). | Hoodie Guy publishes only on Wed and Sat (45/47) and posts a guess-the-next-video teaser before nearly every upload, getting 8.8K to 16K likes per post. Dr Ben keeps a Tue/Thu/Sun rhythm. | Post likes and comments; the share of next-day views from "Subscriptions" and notifications (Studio traffic sources). Compare launches with and without a teaser. |
| 9 | **Make the closing question genuinely debatable or a moral choice**, not a quiz with an obvious answer ("Would you have…?", "Was it worth it?", "Who was really to blame?"). Pin our own answer or the source as the first comment. | Comment rates are low across the genre (0.12 to 0.6 per 1K views). Dr Ben gets the most (1.07 per 1K), and his questions are open ("does the claim stand up?"). James Films' sensational packaging gets the fewest (0.12). | Comments per 1K views. Target ≥0.5. Compare 4 Shorts with a moral or choice question against 4 with a factual quiz question. |
| 10 | **Put a short credibility line plus a source link in every description** (who, when, source), and correct errors publicly in the description when found. | Dr Ben links a primary source on every Short and has the highest like rate (~5.3%) and comment rate. Atom's names the researcher and year and posted a correction. This fits our "serious, accurate" brand and is cheap. | Like rate (Studio) and the share of comments disputing facts. Low cost, so adopt unless it hurts. |
| 11 | **Have a deliberate follow-up plan after any outlier**: within 7 days, publish 2 Shorts in the same strand (same mechanism or category, a different real event), not remakes of the same event. | Atom's repeated "monkey experiment" hits (9 to 18M, several times) by staying in the category with new events. Breitson's 5 near-remakes of the same demon-core gag got only 24K to 408K after its 26.4M hit. | Views of the follow-ups relative to the channel median at that point. Subscribers per 1K views during the follow-up week. |
| 12 | **Pick an expressive close-up as the Short's thumbnail frame** (a face or animal reacting, or the key object), and keep the first frame visually busy (subject in motion, camera already on it). | Zack's and Atom's chosen thumbnail frames are tight emotional close-ups (animal faces, a dog with a prosthetic). Every first frame sampled from the large animated channels is mid-action, never an empty establishing shot. | Shorts-shelf and search impressions click-through (Studio, where shown). Swipe-away % for busy vs establishing first frames. |
| 13 | **Test a shorter cut (~25 to 30 s) against our 35 to 45 s version on the same story** before settling on length. | No competitor duration data could be collected (see the caveats). This is a gap, not evidence. Shorts loop, so shorter cuts can show higher % viewed, but YouTube doesn't publish how it ranks. | Average % viewed, viewed-vs-swiped, and subscribers per 1K views for 2 matched pairs. If the owner approves ~5 vidIQ credits per channel, durations of the 48 latest Shorts from 3 or 4 of these channels would give a benchmark. |
| 14 | **Policy hygiene: one channel only (no clone network), label any dramatisation or fiction, imply rather than show graphic harm, and keep the altered or synthetic content label on.** | James Films and its sister channels were demonetised under the related-channels rule (Onca's account, unverified by YouTube). YouTube's July 2026 clarification makes generic or repetitive content and distressing content non-monetisable. Zack labels fiction in titles. | Not a growth test. Check it in each upload QA. Track any Studio policy notices. |
| 15 | **Cross-post every Short to Instagram Reels as well as TikTok** with the same title logic, but measure YouTube separately. | Dr Ben reports an audience of "3M+ across YouTube, Instagram and TikTok". Hoodie Guy uses the same handle on TikTok, Instagram and Snapchat (CreatorDB, unverified). We already post to TikTok via Buffer. | Reels views and follows per post. Note any YouTube subscriber lift the day after a cross-platform hit (weak attribution). |

**What I would not change based on this data:** emojis in titles (the best channels split evenly on them), our word-highlighted captions (no evidence either way), and the male narrator (no comparison possible).

## Sources

Observation date for all YouTube data: 2026-12-10 (UTC), from public pages without login.

**Channel pages** (Shorts tab for titles, views and order; Posts tab for community posts; About for subscribers, lifetime views and join date; Videos for long-form)
- https://www.youtube.com/@zackdfilms/shorts , /posts , /about , /videos
- https://www.youtube.com/@DrBenMiles/shorts , /posts , /about , /videos
- https://www.youtube.com/@AtomsWhisper/shorts , /posts , /about
- https://www.youtube.com/@HoodieGuyStories/shorts , /posts , /about
- https://www.youtube.com/@LowPolyShorts/shorts , /posts , /about , /videos
- https://www.youtube.com/@jamessfilmss/shorts , /posts , /about
- https://www.youtube.com/@OneWildStory/shorts , /about
- https://www.youtube.com/@DeepCut.Explained/shorts , /posts , /about
- https://www.youtube.com/@Breitson/shorts , /posts , /about
- https://www.youtube.com/@remarking_historyyt/shorts , /about
- Per-Short data: `https://www.youtube.com/shorts/<id>` (dates, exact views, likes, comment counts, descriptions). First frames: `https://i.ytimg.com/vi/<id>/frame0.jpg`; chosen thumbnail frames: `https://i.ytimg.com/vi/<id>/oardefault.jpg`. Every ID is in the tables above.

**Web sources** (found through search; the snippets were read, the pages were not opened unless noted)
- Onca / James Films demonetisation: https://cut.pro/en/blog/onca-says-youtube-demonetized-all-channels-2026 ; https://www.talkesport.com/streaming/onca-youtube-demonetised-every-channel-1-million-subscribers/
- YouTube inauthentic-content clarification (July 2026): https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/ ; https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/
- Metricool 2026 YouTube study (61% of organic views from the Shorts feed; long-form lift for channels posting ~5 Shorts a month, gone at 35+): https://www.tubefilter.com/2026/08/03/youtube-shorts-long-form-study-metricool/ ; https://metricool.com/press-release-youtube-study-2026/
- Zack D. Films growth estimates (third-party): https://www.modash.io/find-influencers/youtube/zackdfilms ; https://vidiq.com/youtube-stats/channel/@zackdfilms/ ; https://creatordb.app/creatorstats/zackdfilms/
- Zack D. Films title and description breakdown (community commentary, unverified): https://danielrusnok.substack.com/p/how-a-faceless-channel-engineered (blocked here; snippet only) ; "anti-hook" note: https://saturaai.com/blog/anti-hooks-youtube-shorts-opener-strategy
- Zack-style production tutorials (third-party, not the creator): https://recapio.com/digest/how-to-make-a-zack-d-films-video-by-gapa-vision
- Hoodie Guy cross-platform profile (aggregator, unverified): https://creatordb.app/creatorstats/hoodieguyofficial1/
- Low Poly Shorts tracker snapshot (blocked here; snippet only): https://vidanalyze.com/channel/lowpolyshorts/statistics
- Shorts algorithm commentary (vendor blogs; no official weights): https://vidiq.com/blog/post/youtube-shorts-algorithm/ ; https://www.searchenginejournal.com/youtube-shorts-algorithm-may-now-favor-fresh-over-evergreen/562661/

**Blocked in this sandbox** (DNS refused by the network allowlist): socialblade.com, vidanalyze.com, danielrusnok.substack.com. Allowing socialblade.com would give dated subscriber histories for every channel above.

## Uncertainty summary
- Views, likes, comments and dates are exact as shown on 2026-12-10. Subscriber counts are YouTube's rounded figures. All growth rates are approximate; third-party ones are marked unverified.
- Opening lines are inferred from the first frame's burned-in caption (1 to 4 words), not full transcripts. I watched no videos.
- Every top-vs-bottom comparison is within one channel, on small samples (n = 5 to 22 per group), and correlational. Topic and packaging are confounded.
- Survivorship: all 10 channels were chosen for success, and failed channels in the same style are not represented.
- I didn't check any competitor's facts beyond what yesterday's file already flagged.
