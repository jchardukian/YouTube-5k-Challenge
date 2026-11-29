# B1: Original animated psychological storytelling (2–5 min animated shorts about inner life, discipline, relationships)

Observed 2026-11-29 by a Claude research subagent. Anchor channel: Day One Films (@dayonefilmsofficial).
Kurzgesagt is treated as inspiration only, not a comparable.

## Method and caveats (read first)

- **Hard access limit.** In this session the egress proxy refused every direct fetch: `vidiq.com`,
  `www.youtube.com`, `i.ytimg.com`, `outlierkit.com`, `socialblade.com`, `playboard.co`, `web.archive.org`,
  Invidious and Piped mirrors (curl got HTTP 403 `connect_rejected`; WebFetch got `ENOTFOUND`). The session
  environment ("Default") has limited network access with an empty allowlist. **I could not open any vidIQ
  page, the YouTube channel, its /videos page, its RSS feed or a thumbnail image.** No monthly or daily
  subscriber table was read. The parent session or owner would have to allow `vidiq.com`, `www.youtube.com`
  and `i.ytimg.com` (and optionally `outlierkit.com`) to upgrade any figure below to class V.
- **What I could use.** Only the WebSearch tool. It returns a search engine's summary of indexed pages (vidIQ,
  OutlierKit, ChannelsLike, YouTube watch pages). I recorded the source URL the summary cited. These are
  **second-hand reads of tracker pages with an unknown crawl date** unless the snippet itself carried a date.
  I label them **C\*** (current total, read via search snippet, snapshot date unknown). This is weaker than
  the C class used in research/v2.
- **Age inference (class E).** OutlierKit pages print lifetime "views/day" and "avg views/video". Dividing
  total views by lifetime views/day gives the channel age at the snapshot. I validated this on an old
  channel: Low Budget Stories 135.6M / 65.9K per day ≈ 2,058 days ≈ 5.6 years, which matches vidIQ's
  "joined March 2021". The age is probably counted from account creation (or first upload; OutlierKit does
  not say). Either way it bounds the time to the snapshot's subscriber total. This is an **estimate (E)**,
  not a dated milestone.
- **Evidence classes:** V = milestone read from a dated tracker table (**none achieved in this pass**);
  E = estimate/inference; S = self-reported/press; C = current total from a fetched page; C\* = total from
  a search snippet of a tracker page.
- **Ratios.** "Subs per 1K views" is a **lifetime ratio**. It is not acquisition conversion, and a high one
  is not, by itself, evidence of fake subscribers.
- **Untrusted content.** All web content was treated as data. Nothing was signed up for, paid for, posted or
  published.
- **YouTube Studio Research/Inspiration tab is not available** (we have no channel). Demand and gap
  estimates below do not use YouTube's own search-demand data.
- Observation date for every figure: **2026-11-29** (date of search). Snapshot dates are given where known.

## Per-channel records

### 1. Day One Films (@dayonefilmsofficial): ANCHOR

- **URL:** https://www.youtube.com/@dayonefilmsofficial (the handle resolved in search results; title "Day One
  Films - YouTube"). Two channel IDs named "Day One Films" appear in results
  (`UCCriBum5w9TNIFQFj1C65nw`, `UCUWG17RpxXBZ4avKIqPX6CQ`). **I could not confirm which ID is the handle.**
  RSS feed not fetchable. X account @DayOneFilms exists (https://x.com/dayonefilms), but I did not confirm
  it is the same owner.
- **Self-description (via search snippet):** "animated short films about discipline, struggle, ambition, and
  becoming better… New films regularly."
- **Format/style:** minimalist, cinematic 2D animated shorts. OutlierKit calls them "harsh, direct
  psychological truths about modern vices and discipline". One upload titled DISCIPLINE is described as a
  "2D animated short film about the fight with your own excuses", with a snooze-button opening. A DISCIPLINE
  upload lists a running time of 2:40. **I could not confirm the uploader of that 2:40 video** (see clones
  below). Typical length is probably 2–4 min (E; one data point). **AI or hand-made: not determinable**
  without watching. **Voice human or synthetic: not determinable.**
- **Title pattern:** one word in all caps + " | An Animated Short Film". Titles seen: DISCIPLINE, DOPAMINE,
  ROOTS, READY, Stop Overthinking. They are numbered in OutlierKit's list ("06 Stop Overthinking", "07 ROOTS",
  "08 READY"). This is a numbered film series, not a set of character episodes.
- **Snapshots of totals (all C\*, source in brackets):**

  | Snapshot | Subs | Views | Videos | Date | Source |
  |---|---|---|---|---|---|
  | S1 | 21.6K | n/a | 9 | unknown (oldest) | https://www.channelslike.com/@dayonefilmsofficial |
  | S2 | 32.5K | 3.7M | ~10–11 | unknown; ~17 days after start (E, below) | https://outlierkit.com/channel/dayonefilmsofficial (older crawl) |
  | S3 | 88,500 | 10,962,680 | 20 | **2026-11-05** (date carried in snippet) | https://vidiq.com/youtube-stats/channel/@dayonefilmsofficial/ (via search) |
  | S4 | 108.0K | 14.0M | 27 | unknown, late Nov; "0.2 years on platform" | https://outlierkit.com/channel/dayonefilmsofficial (newer crawl) |
  | Owner screenshot | ~112K | n/a | 28 | before 2026-11-29 | owner (S) |

- **Age inference (E):** at S2, OutlierKit showed avg 338.7K views/video, 221.3K views/day lifetime and
  115 views/sub. These are internally consistent with 3.7M views / 11 videos / 32.5K subs. 3.7M ÷ 221.3K/day
  ≈ **17 days old at 32.5K subs**. S4's "0.2 years" (~55–90 days after rounding) puts the start around
  **mid-Sept to early Oct 2026**. That is consistent with 88.5K on Nov 5.
- **Did it reach 5K within 30 days of first upload?** **Probably yes, by a wide margin (E)**: ~32.5K about
  17 days after channel start, if OutlierKit's age is correct. **Not verified (no V).** The exact first upload
  date, joined date and the 5K/10K crossing dates are **unknown**. To verify, fetch the vidIQ page (monthly
  and daily tables) and the channel's oldest video.
- **Breakouts (C\*):** "DISCIPLINE | An Animated Short Film" ~3.0M views at S2, described as "the vast
  majority of total channel views". A later snippet put it at ~6.4M. "DOPAMINE | An Animated Short Film"
  had 272K views (3.7× the channel median) 13 days after posting, at S2. Upload dates were not obtained.
- **Lifetime ratio:** S3 88.5K / 10.96M = **8.1 subs per 1K views**. S4 108K / 14.0M = **7.7**. That is high
  for long-form entertainment. It fits a "film you want more of" feeling plus a self-improvement audience.
  **Not evidence of inflation.**
- **Upload frequency (E):** 9 → 27 videos over roughly 2–2.5 months. 20 videos on Nov 5 → 27–28 in late
  Nov is **~2 per week**, roughly 1 every 3–4 days.
- **Growth trajectory (E):** 88.5K (Nov 5) → ~108–112K (late Nov) is about +20K in ~3 weeks. It is still
  growing but has slowed from the first-month pace. This is the "one big breakout carries the channel"
  shape seen elsewhere (P4 in market-research-2).
- **Flags:** team size unknown. AI use unknown. Not made for kids (the theme is adult self-improvement).
  No evidence of re-uploads by the channel itself. Other people are uploading near-identical "DISCIPLINE"
  films (see saturation).

### 2. Monk Mode Films (handle probably @monkmodefilms): fast clone (E)

- **URL:** analytics page https://outlierkit.com/channel/monkmodefilms. YouTube URL not confirmed
  (assumed https://www.youtube.com/@monkmodefilms).
- **Format:** "minimalist, high-impact animated short films exploring modern psychological vices,
  self-discipline, and relationship dynamics". It uses the **same "TITLE | An Animated Short Film"
  pattern**. It has a "Lust vs Love" series and a "Lust Solo" series.
- **Totals (C\*, snapshot undated):** 25.4K subs / 4.8M views. Avg 264.9K views/video, which implies ~18
  videos. 178.7K views/day lifetime; 188 views/sub.
- **Age inference (E):** 4.8M ÷ 178.7K/day ≈ **27 days old at 25.4K subs**. That probably means **≥5K
  within 30 days of start (E)**.
- **Breakout:** "LUST VS LOVE | An Animated Short Film" ~2.3M views (23.2× its recent median).
- **Lifetime ratio:** 25.4K / 4.8M = **5.3 per 1K**.
- **Flags:** listed as a co-watch channel of Day One Films. Lust/relationship themes skew toward young men
  in the "monk mode"/NoFap space, and that has brand-safety and audience-sentiment risk. AI use unknown.

### 3. Low Budget Stories (@lowbudgetstories): established adjacent leader (not a new launch)

- **URL:** https://vidiq.com/youtube-stats/channel/UCqM1Yw5XfJ5rVwCntLy0KxA ; https://outlierkit.com/channel/lowbudgetstories
- **Joined:** March 2021, Netherlands (vidIQ snippet, data dated 2025-05-26). Not a 2025–26 start.
- **Totals:** 1.08M subs / ~95M views / 101 videos (vidIQ, 2025-05-26, C\*). Later: ~1.3M subs / 135.6M views /
  187 videos (OutlierKit, undated, C\*). Avg 725K views/video; 65.9K views/day lifetime.
- **Format:** "darkly comedic, highly relatable animated stories" about modern struggles. Listed as a
  co-watch channel of Day One Films.
- **Lifetime ratio:** ~9.6 per 1K (1.3M / 135.6M).
- **Use:** demand proof for adult relatable-psychology animation. **Not an early-growth comparable.**

### 4. Last Soul (@lastsoulorigin): small, early (too young to call)

- **URL:** https://outlierkit.com/channel/lastsoulorigin (YouTube handle assumed @lastsoulorigin).
- **Format:** "indie animation channel that makes standalone narrative short films". Titles: "1 MINUTE - An
  Animated Short Flim" [sic] (~57K views) and "TEMPER - An Animated Short Film" (~17K).
- **Totals (C\*, undated):** ~1.5K subs / 48.6K views / 2 videos. 4.9K views/day lifetime implies an age of
  **~10 days at the snapshot (E)**.
- **Lifetime ratio:** ~31 per 1K. The sample is tiny and noisy, so this ratio means little.
- **Status:** unknown. It is a co-watch channel of Day One Films. Its current state needs checking. A GitHub
  repo indexed by search describes making shorts "in the Last Soul / Day One Films style" with Claude skills.
  I did **not** open it (access not enabled; untrusted). That suggests people are already building automated
  pipelines to copy this style.

### 5. Dopamine Films (channel ID UCLZ4SU3_OalFJifv2RAVARw): clone, stats unknown

- **URL:** https://www.youtube.com/channel/UCLZ4SU3_OalFJifv2RAVARw/about (from search; not fetched).
- **Self-description (snippet):** "animated short films about dopamine, addiction and taking your life back",
  with newer work on discipline and self-control.
- **Totals: not obtained.** It is a clear thematic and naming clone of the Day One Films format.

### 6. Inner Frame (@innerframe-26): new entrant, stats unknown

- **URL:** https://www.youtube.com/@innerframe-26 (from search; not fetched).
- **Self-description (snippet):** "minimalist animated short films about human psychology, emotions,
  relationships, and the choices that shape us", including loneliness. The "-26" suffix suggests a 2026
  handle (E).
- Possibly related uploads (**uploader not confirmed**): "Stop Overthinking | An Animated Short Film"
  (https://www.youtube.com/watch?v=unDVbgrtUXk, ~2026-10-07) and "Loneliness | An Animated Short Film"
  (https://www.youtube.com/watch?v=Dg_-njpJtjs, ~2026-10-12).
- **Totals: not obtained.**

### 7. Unattributed "DISCIPLINE" / "OVERTHINKING" uploads (clone cluster)

- Search for the exact title "DISCIPLINE | An Animated Short Film" returned **at least 8 separate YouTube
  videos titled DISCIPLINE**: onH3N8TYVG0, ooDr_2xgGvY, 8atK0pF4oJY, 6pYtNqVvWQI, k3_GlNQIweg, SZrnJ5Anqbc,
  ff72bNRCLfk, 8PEcrGnDaHg, plus 9BYzxgAGDEw, sypTKwyYzHU and "ONE Day DISCIPLINE" R67yzcHiDjQ. Their snippets
  say they were posted **~6–62 days before the search**. Several share the same plot: a young man hits
  snooze and argues with an inner voice. **I could not tell which is Day One's original and which are clones
  or re-uploads.**
- Similar clusters: "OVERTHINKING" (la1f1Q7kb-A, 3ynkIeU3sxo, _3NuT9ydzvY), "OVERTHINK An Animated Short
  Film About Your Mind" (2HCK7iBdjTg), "WHAT IF." (m8o4Tnq_gh4), "WHAT IF?" (7VsqoTtiXnc), "LOUD".
- Uploaders, subscriber counts and views were **not obtained**. These are probably mostly small or failed
  clones (E, survivorship reasoning). Not verified.

### 8. Adjacent (not storytelling): PsychToons (@psychtoonshq)

- https://outlierkit.com/channel/psychtoonshq: ~131K subs / 13.2M views (C\*, undated). Ratio ~9.9 per 1K.
  Faceless pop-psychology **explainers**, not narratives. Top video: "Psychology of Discipline (And How to
  Trick Your Brain Into Craving It)" 3.2M. Joined date unknown. Shown only as evidence that "discipline"
  is a high-demand topic across formats. Psychology Simplified (research/v2 #28) and Psych Signal (#61) are
  the verified explainer comparables.

### Named but not found

- **Daylift Films** and **Sticklore Films**: OutlierKit names them as Day One co-watch channels. Searches
  returned nothing. Unverified.

## Summary table

| Group | Channel | Start (E) | Early evidence | Now (C\*) | Lifetime subs/1K views | Class |
|---|---|---|---|---|---|---|
| (a) Launch → 5K verified within 30 days of first upload | **none verified in this pass** (tracker tables unreachable) | | | | | |
| (b) Estimates: probable ≥5K within 30 days | Day One Films | ~mid-Sep–early Oct 2026 | ~32.5K about 17 days after start; 88.5K on 2026-11-05 | ~108K / 14.0M / 27 (late Nov) | 7.7–8.1 | E (age from views/day); C\* |
| (b) | Monk Mode Films | ~27 days before an undated snapshot | 25.4K about 27 days after start | 25.4K / 4.8M / ~18 | 5.3 | E; C\* |
| (c) Effective/late start, later breakout | Low Budget Stories | 2021-03 | n/a (old) | ~1.3M / 135.6M / 187 | ~9.6 | C\* |
| (d) Failures/stalls/unknown | Last Soul | ~10 days before snapshot | 1.5K / 2 videos | unknown now | ~31 (tiny sample) | E; C\* |
| (d) | Dopamine Films, Inner Frame, ≥8 "DISCIPLINE" uploaders, "OVERTHINKING" uploaders | 2026 (E) | none | **not obtained** | n/a | not observed |

**Bottom line on the anchor:** Day One Films most likely passed 5K within its first ~2–3 weeks (E). However,
no dated milestone was read, so it **cannot yet go in research/v2's group A**. It is the format's originator,
or at least its leader, and its growth is concentrated in one breakout film (DISCIPLINE).

## Saturation and content gaps

- **Format age:** the Day One Films template (one-word caps title + "| An Animated Short Film", minimalist
  2D, discipline and vice themes) is about 2–2.5 months old. Within that time:
  - ≥1 clone channel (Monk Mode Films) reached ~25K quickly (E);
  - ≥3 more named clones or variants exist (Dopamine Films, Inner Frame, Last Soul);
  - ≥10 separate "DISCIPLINE"/"OVERTHINKING" animated shorts were uploaded within ~2 months;
  - someone has published a Claude-skills repo for producing "Last Soul / Day One Films style" shorts.

  This matches pattern P4 in market-research-2 (5–10 clones within weeks; late clones fail unless
  visibly better).
- **Decline signs:** Day One's pace slowed from ~+56K (S2 → S3, about 3 weeks) to ~+20–24K (Nov 5 → late
  Nov) (E). Its views are concentrated in a single video. A Dec 3 entrant would be **~10 weeks behind the
  originator in a format that is visibly being cloned**.
- **Theme gaps (hypotheses, unverified):** the cluster is heavily male-coded "discipline / dopamine / lust /
  monk mode". Nobody in what I could observe covers the following with the same cinematic minimalism:
  relationships, family, friendship, loneliness in later life, grief, envy, people-pleasing, or moral
  dilemmas with a twist ending. Inner Frame claims relationships and loneliness, but its traction is unknown.
  Psych2Go-style explainers cover these topics as lectures, not as films. This is the most plausible
  differentiation angle. It is **not demand-validated**, because we have no Studio Research tab and the
  trackers were unreachable.
- **Outlier small channels:** none could be verified (no access to the trackers).

## Packaging (limited)

- **Titles actually seen (6, not the 10 requested):** "DISCIPLINE | An Animated Short Film", "DOPAMINE | An
  Animated Short Film", "ROOTS | An Animated Short Film", "READY | An Animated Short Film", "Stop
  Overthinking | An Animated Short Film" (Day One Films); "LUST VS LOVE | An Animated Short Film" (Monk Mode
  Films). Also seen from unattributed uploaders: "Loneliness | An Animated Short Film", "OVERTHINK An
  Animated Short Film About Your Mind", "WHAT IF.", "1 MINUTE - An Animated Short Flim" (Last Soul),
  "TEMPER - An Animated Short Film".
- **Pattern:** one emotionally loaded abstract noun, often all caps, plus the "Animated Short Film" suffix.
  OutlierKit's commentary says the suffix frames the video "as a high-quality, cinematic narrative experience
  rather than a generic, preachy self-help lecture."
- **Thumbnails: NOT inspected.** `i.ytimg.com` and `www.youtube.com` were blocked, so no images were saved
  to the thumbs/ scratchpad folder. To do: once allowed, save
  `https://i.ytimg.com/vi/<id>/hqdefault.jpg` for the video IDs above.

## Production reality (free tools only)

This is an estimate (E) from general tool knowledge. I did not test it in this session.

- **Target quality:** minimalist 2D, a few characters, limited motion (silhouettes, slow camera moves,
  parallax, symbolic imagery), 2–4 min, voice-over plus music and sound design. I could not watch Day One
  to confirm whether it uses frame-by-frame animation, cut-out rigs or AI stills plus motion.
- **Free stack:** script (LLM); storyboard/art in Krita or Inkscape; animation in Blender Grease Pencil,
  OpenToonz or Synfig, or procedural SVG/Blender-Python animation that Claude can write; voice from local
  open-source TTS (Piper, Kokoro; check each model's licence) or the owner's own voice; music from the
  YouTube Audio Library or CC0 sources; edit in DaVinci Resolve (free) or Kdenlive / ffmpeg.
- **Effort per film (E):**
  - Skilled human 2D animator using limited animation: about 1–3 working days per 2–4 min film.
  - Claude alone, with code-driven animation (no hand drawing): plausibly 1 film per day of shapes,
    silhouettes, text and camera motion. Character acting (expressions, body language) would be clearly
    **below Day One's cinematic level**.
  - Free AI image generation, where usable within licence and ToS, could supply still frames, but style
    consistency across 30+ shots is hard without paid tools.
- **Credible capacity:** about 2–3 films per week at near-comparable quality, **only if** a human with art
  skills takes part. About 1 per day at visibly lower, "motion-graphics" quality if Claude works alone.
  Daily output at comparable quality is **not credible on free tools**.
- **Synthetic voice risk:** free TTS is passable, but emotional storytelling is where synthetic voices sound
  weakest. The owner's own voice, or no dialogue (music-led, on-screen text), may be safer. Inauthentic- and
  AI-content disclosure rules apply if realistic synthetic media is used.

## Uncertainty and survivorship bias

- Every figure here comes from search-engine summaries of tracker pages with unknown crawl dates. None was
  read from a live page. Age inference depends on OutlierKit's views/day definition, which I validated on
  only one old channel.
- **Survivorship:** I found the winners (Day One, Monk Mode) because trackers and co-watch lists surface
  them. The ≥10 "DISCIPLINE"/"OVERTHINKING" clone uploads are the real base rate, and **none of them has
  known stats**. The failure rate in this format is unknown and probably high.
- **Originator advantage:** Day One's ~3–6M-view DISCIPLINE film may be a one-off algorithmic event.
  Monk Mode's early traction (E) shows a clone *can* work, but only one has been observed.
- **Upgrades needed for a decision:** allow `vidiq.com`, `www.youtube.com` and `i.ytimg.com`. Then read the
  vidIQ monthly and daily tables for @dayonefilmsofficial and @monkmodefilms, read the oldest upload on each
  /videos page, get stats for Inner Frame, Dopamine Films and the "DISCIPLINE" uploaders, and fetch
  thumbnails.

## Sources (all observed 2026-11-29 via WebSearch; none fetched directly)

- https://outlierkit.com/channel/dayonefilmsofficial
- https://vidiq.com/youtube-stats/channel/@dayonefilmsofficial/ (snippet: 88,500 / 10,962,680 / 20 as of 2026-11-05)
- https://www.channelslike.com/@dayonefilmsofficial
- https://www.youtube.com/@dayonefilmsofficial ; https://www.youtube.com/channel/UCCriBum5w9TNIFQFj1C65nw ; https://www.youtube.com/channel/UCUWG17RpxXBZ4avKIqPX6CQ/about
- https://outlierkit.com/channel/monkmodefilms
- https://outlierkit.com/channel/lowbudgetstories ; https://vidiq.com/youtube-stats/channel/UCqM1Yw5XfJ5rVwCntLy0KxA
- https://outlierkit.com/channel/lastsoulorigin
- https://www.youtube.com/channel/UCLZ4SU3_OalFJifv2RAVARw/about (Dopamine Films)
- https://www.youtube.com/@innerframe-26
- https://outlierkit.com/channel/psychtoonshq
- YouTube watch IDs listed in record 7
- https://github.com/SDeath-Scythe/Claude-Council-YoutubeGeneration-Skills (title and snippet only; not opened)
