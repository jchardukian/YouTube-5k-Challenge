# Hooks and thumbnails: rules for every upload (2026-12-02)

**Goal: every Short and long-form gets a real chance at reaching viewers outside our subscribers.**
- These rules are QC gates. A video that fails one isn't published.
- They're starting rules. Real retention data from P1 replaces guesses after 72 hours.

## Standing rule (owner, 2026-12-02): consistent quality over volume
**Nothing is published just to fill a slot.** Every Short and long-form has to hold up as a viewer's first video. A missed
slot is better than a weaker upload.

Each upload must pass every check:
1. **Visuals match the P1 standard.**
   - Stylised-3D animation, consistent characters and no morphing.
   - No flat or "computer-graphics" inserts. Explainer shots use generated plates plus simulation, as in the P2 inserts.
2. **Motion everywhere:** no still frames held over narration, and no slideshow feel.
3. **Audio:** the same narrator voice; mastered to −14 LUFS and ≤ −1 dBTP; foley and music under every shot.
4. **Accuracy:** every claim checked against a primary source, with disputed claims avoided or flagged.
5. **Hook and thumbnail** pass the rules above.
6. **Side-by-side check:** watched at normal speed next to a P1 video. If it looks or sounds weaker, it doesn't ship.

**Consequences:**
- Weekly targets (4 uploads) are a ceiling, not a quota. A video that fails the check is fixed or dropped, never posted as-is.
- Cut-down Shorts made from existing footage get the same check as new ones. The pacemaker cut is dropped because the topic
  is weak. A penicillin Short is made only if it passes.

## Tone and the one dry line (owner, 2026-12-02)
- **The tone is educational and serious first.** Fact-led, cinematic, and taken seriously, in the spirit of Zack D. Films.
  Viewers come for the story and leave having learned something real.
- **At most one dry, witty line per video, woven into the narration where it fits naturally** (a setup or mechanics beat).
  - It must be understated, delivered in the narrator's normal voice, and under about 12 words.
  - It gives people something to quote or react to in the comments.
  - It must never undercut the story or change the mood.
- **Never** next to deaths, victims or suffering. No slapstick, and no joke that turns the video into a comedy.
- **Pop-culture nods** (e.g. the "Titanic door" meme) only in setup beats, never mixed into factual claims.
- **A closing comment question is optional.** It has to be specific to the topic (e.g. "turn or ram it?").
- **QC check:** remove the line. If the video is better without it, cut it.

## First 2 seconds (Shorts)
1. **Frame 1 is the payoff object, not a setup.**
   - Examples: the melted candy bar, the X-ray hand, the ship already sinking.
   - No logos, no black frames, no title cards, no slow fade-in.
2. **The first spoken line states the surprising claim in under 2 s.** Dates and names come after it.
   - Good: "This melted candy bar is the reason you own a microwave."
   - Weaker: "In 1895, a man took…" (V3 opens this way. It's accepted for launch because the visual carries it. Compare its
     retention against V1 and V4.)
3. **Captions are visible from 0.15 s.** Large, centred, keyword highlighted in gold, and never covering faces or the subject.
4. **Motion begins at once:** the camera is moving, or the subject is.
5. **Curiosity gap:** the opening line raises a question that only the end of the video answers.
6. **The ending loops back to the opening frame or line,** so replays feel seamless.
7. **No statistics, disclaimers or context in the first 3 s.** The fictional-protagonist disclosure appears at 0:06.

## First 30 seconds (long-form)
- Open on the most dramatic image and the central question within 5 s ("Can you survive?").
- Preview the payoffs ("…and one of them is in your kitchen right now").
- First chapter content starts by 0:20. No channel intro.

## Thumbnails (long-form) and Short covers
| Rule | Check |
|---|---|
| **One focal subject:** a face with a strong emotion, or one striking object | Readable at 168×94 (the mobile feed) |
| **Text at 3 words or fewer, in gold or cream Inter Black with a black stroke.** It adds to the title rather than repeating it | Legible at 168×94 |
| High contrast between subject and background; a story-specific palette (cold blue for Titanic, black for the deep sea) | Look at it in greyscale |
| No clutter at the bottom-right corner, where the duration badge sits | — |
| **Two variants for every long-form,** run through Test & Compare | Winner logged in `results/` |
| Honest: the image shows something that actually happens in the video | Matches the content |

**P1 check (2026-12-02):** V2 thumbnails A and B both pass at 168×94. A is the default.

## Titles
- Under 60 characters. Concrete and surprising. A second-person or number frame where it fits.
- Never a claim the video doesn't support.

## What gets measured (from P1 onward)
| Format | Metrics |
|---|---|
| Shorts | Viewed vs. swiped away; average % viewed; subscribers per 1,000 views |
| Long-form | Impressions CTR; 30-second retention; average % viewed |

- **Thresholds and windows** are as approved (24 h, 72 h, 7 d, 14 d, 30 d).
- **After each window:** compare hook styles (claim-first vs. date-first) and thumbnail variants, then update these rules.

## Shorts titles (owner, 2026-12-06)
- 25-45 characters. Put the searched noun first (Titanic, Mariana Trench, X-Ray, Microwave).
- Use one simple frame: "Why…", "How… Actually…", "What's at the bottom of…", "The first…", "…by accident".
- No clever phrasing that hides the topic. The title must say what the video is about to someone who has never heard of us.
- The YouTube autocomplete endpoint is blocked from the sandbox. For keyword checks, ask the owner for a quick YouTube search-bar screenshot, or use vidIQ/TubeBuddy if one gets connected.

## Motion rule (owner, 2026-12-06), applies to every Short and long-form
- **The first 10 seconds are always full animation**, with audio and picture both hooking. No still images, title cards,
  freeze-frames or held frames at all in 0-10 s.
- **After 10 s, no still or held image stays on screen more than 5 s** before the next animated shot.
- Enforced in the edit builders: a 5 s clip may be slowed to at most 1.4x (7 s). Any shot that would need a freeze-frame
  hold is capped and the extra time goes to the next shot. The builder fails if a hold remains in 0-10 s, or if any hold
  is longer than 5 s.

## Retention lessons from data (qualitative; raw analytics stay out of git)
**X-ray Short, first day (owner screenshot, 2026-12-06):**
- Most viewers stayed rather than swiping, and the average view covered well over half the Short.
- There was early rewatching.

The one big drop is at about 0:04-0:07. That's exactly where the narration leaves the hook ("a man took an X-ray of his
wife's hand") for background ("Wilhelm Röntgen noticed something impossible…").

Rules from this, a single data point so still to be confirmed:
- **After the hook, escalate; don't rewind.** The 2-10 s line must raise the stakes or show the promised payoff. Put names,
  dates and background after the 10 s mark.
- **Narration starts by 0.3 s.** No silent openings, even with SFX. The flooding Short started at 1.8 s; fixed.
- **Bridge into calm sections with tension:** e.g. Pompeii's town section now opens "This morning, nobody was worried."
- Shorts already uploaded with a name-and-date second line (Microwave Mon, Glue Wed) post as they are, as a comparison.

### Lesson: X-ray vs Microwave Shorts (2026-12-08, qualitative)
X-ray Short took off on day 2; Microwave Short (posted two days later) stayed far lower.
Working hypotheses, not yet confirmed (waiting on Microwave's per-video stayed-to-watch %):
- Topic saturation: "microwave invented by accident" is a heavily repeated fun fact; the X-ray story (his wife's hand, her ring) was less known.
- Title gives away the payoff ("invented by accident") instead of opening a question ("The First X-Ray Ever Taken").
- Microwave cover is a cartoon/comic character; X-ray's is realistic and serious, which matches the channel.
- Distribution on a new channel is uneven, so one Short is a weak signal. Judge at 72 h, not day 1.
Rule going forward: prefer less-known angles of known events, curiosity titles that hold back the answer, and realistic covers.

### From the competitor study (2026-12-10; see experiments/E-competitor-learnings.md)
- Frame 0: narration and caption start immediately, mid-event, leading with the strange outcome or action.
- Titles: 4–7 words, mechanism or outcome first; include one verified number where it fits. Avoid "The True Story of…" (the channel that made it famous has dropped it) and ALL CAPS.
- Topics that are rising now: animals in history, lab history, strange physical mechanisms, everyday life in the past. Avoid mass-casualty disasters and anything "distressing" (non-monetisable since YouTube's July 2026 update). Imply harm, never show it.
- Closing question: a real choice or moral debate, not a yes/no fact check.

### Hook rule (owner, 2026-12-10)
- Frame 0 must be the most visceral, curiosity-provoking image in the story: extreme close-up, motion toward camera, something unusual mid-action (e.g. a torrent of sperm racing through a tissue tunnel). Never open on a person at a desk, a lab bench, a building exterior or an establishing shot.
- Body topics stay internal and clinical: cell- and organ-level views are fine; no external genitals or nudity, even in medical style. Age-restricted Shorts lose logged-out and under-18 reach, which kills distribution.

## Owner rule (2026-12-12): get it right the first time, no paid remakes
- No re-spending on videos already produced. Lessons apply to new videos only.
- Pre-spend gate for every new Short (all at $0, before any image/video/voice generation):
  1. Topic proven (competitor or outlier evidence) and fact sheet sourced.
  2. Script passes research/2026-12-12-why-shorts-hold.md: frame-0 hook shows the subject + why it matters; chronological escalation with a loop line per act; 3+ on-screen numbers; one mechanism beat; closing punchline/loop + "follow for more"; length set by the story (60-120 s for two-act stories).
  3. Shot list: a new shot every 2-3 s, no reused shots, key object visually accurate (reference image checked), style matched to tone.
  4. $0 animatic (stills + temp voice) reviewed against the checklist; only then paid generation.
- Post-render QC before scheduling: same checklist, plus no frozen tail, captions on frame 0.

## Owner rule (2026-12-13): hook gate before posting (blocking)
- The first 1-2 seconds must pass the hook gate, or the video is re-edited before it is scheduled. No exceptions for "the audio carries it".
- Gate, checked on the finished render (frames at 0, 0.5, 1, 1.5, 2 s, with captions):
  1. Frame 0 shows the most dramatic thing in the story in motion (eruption, flash, encirclement, glowing paint on lips), not a calm or establishing shot of the subject.
  2. Picture and the first spoken line hit together: the line states the outcome, the picture shows it happening.
  3. Captions are up from the first frames; no dead air.
  4. Would a stranger scrolling with the sound off stop? If not, fail.
- Fixing a failed hook: first re-cut with clips already made (move the strongest shot to frame 0, move the calm shot to where the narration describes calm). This costs $0 and is not a "paid remake". Only if no existing shot passes, plan one new hook shot, priced and logged.
- Shot lists must name a frame-0 shot that already passes this gate, so the problem is caught before paid generation.
- Example: Lake Nyos (X6 N2) first opened on a calm misty lake. Re-cut to open on the 100 m water eruption over "This lake killed 1,746 people in a single night", then mist pouring into the village on "Not with water. With air." Owner: a huge upgrade for swipe rate.

## Owner rule (2026-12-13): same date on every platform
- Every video posts on the same date and time on YouTube and TikTok (TikTok gets Shorts only). No need to ask per video.

## Proven-demand gate for new topics (2026-12-13)
Before an idea reaches the owner, it must carry topic-level evidence. That means at least two Shorts on the same topic or angle with 1M+ public views on other channels, preferably at least one an outlier against its channel's median, with URLs. Check recent saturation too: many copies under 2K in the last month means pick a different angle or skip it. "Fits a proven category" alone is not enough.

### Additions from the 2026-12-14 weekly review
- **Freshness check (extends the proven-demand gate):** a topic must have been proven earlier and must not have been flooded recently. A hit from this week or last is excluded: its copies within 2 days nearly all stay under 30K. Count copies in the last 14 days, and if there are more than about 10, skip the topic or take a different angle.
  - **Changed 2026-12-23 (owner agreed): count only copies with traction.** Shorts are now flooded with mass-produced copies that sit at 0–5K views, so the raw count failed every proven topic (Dec 23 run: 9–46 copies on all 20 topics checked). New rule: count only same-topic Shorts from the last 14 days with more than ~100K views. Skip the topic if there are more than ~3 of those, or if any reached 1M+ in the last 2 weeks. Copies with almost no views don't count.
- **Preferred strand:** "How [a historical trick or mechanism] worked". It is proven on 3 channels and fits our accuracy brand.
- **"You" openers are a preference, not a rule.** A third-person action on frame 0 ("He sawed…") works as well. What matters is narration plus a caption on frame 0, mid-action.
- **Judge Shorts at 72 h and 7 d, never at 24 h.** Shorts often break out on day 3-5.
- **3D comparisons:** generic ocean or depth comparisons are saturated. Build each one around a story ("Every famous shipwreck, explained") rather than a bare scale.
- **First frame = the payoff image (from the 2026-12-14 Studio data).** Shorts that open on a strange, instantly readable image of the payoff, such as the X-ray hand, held far better than ones that open on a reaction face or an unidentifiable object; the Titanic lookout face was the worst. A face only works if what it is reacting to is visible in the same frame. Caption on screen by 0.5 s at the latest.

## Owner rule (2026-12-16): no whoosh on every cut
The repeated transition whoosh is annoying. At most 2 whooshes per Short (the first cut after the hook and one near the payoff), kept quiet. `engine/short_assemble.py` enforces this whatever the EDL asks. Builders must not add a sound to every cut.

## Additions from the 2026-12-21 weekly review
- **Benchmark at preview (blocking):** before any narration, put a low-res preview side by side with 2–3 of the topic's 1M+ references at 0 s, 25%, 50% and 75%. If ours is weaker on hook, visuals or scale contrast and can't be fixed at $0, don't make it. (On Dec 21 this stopped the body-parts Short, whose references show real people.)
- **Explain the payoff before any set-up:** the "why/how" of the frame-0 payoff starts by about 5 s. No geography or background detour first. Both X8 Shorts lost most TikTok viewers in the first quarter, right where they cut to set-up (the zeer pot's build steps, Socotra's island maps).
- **The 3D engine needs an angle, not just a topic:** plain "X to scale" lists are saturated. Use a viewer-centered open loop ("wait until you see where you are"), a physical test, or a paradox question on frame 0.
- **Keep pull-back finales short:** at most about 6 s on a static wide shot. Use the remaining time for a moving reveal or the loop line.
- **Seasonal tie-in:** in the week before a holiday, a holiday frame on a science fact is a $0 option (Hoodie Guy, Dec 19).

## Additions from the 2026-12-28 weekly review
Evidence (qualitative): the brachistochrone Short and the Apollo "couldn't just turn around" Short far outran their siblings, while the plain mountains to-scale Short is our weakest science Short. Frame sheets of MTN1, BRACH1, GYM1 and JELLY1 were checked (reviews/2026-12-28-weekly.md).
- **Paradox claim first (blocking for new Shorts):** the title and the frame-0 caption state an outcome that sounds wrong or impossible ("The straight line loses", "It just aged backwards"). A topic name alone ("Tallest mountains, to scale") fails. For physics, prefer a "what would it take" escalation with honest labels ("this is a could").
- **No dead frames (blocking):** every shot shows a recognisable subject at phone size. Flag any near-empty, near-black or abstract-only shot over about 1.5 s. Check by eye on a brightened frame strip, since freezedetect doesn't catch it. **The punchline and the last 3 s must show the subject.** An implied action (e.g., a predator) must read clearly in at least 3 frames at phone size.
- **Quality bar for the Blender engine (owner: "high quality and credible, not computer-generated cheap-looking"):**
  - no untextured grey boxes, flat 2D line diagrams on empty backgrounds, or abstract squiggles standing in for real objects;
  - build diagrams into the scene (e.g., a 3D wheel rolling along the actual track to trace the cycloid);
  - show molecules as recognisable structures, or leave them out;
  - **retire the pillar-and-photo look** (MTN1) for new Shorts.
- **Context beats keep new motion on screen:** a history or name beat after the payoff (e.g., "In 1696…") gets new footage or a new variable, not a replay of the shot just seen, and stays under about 5 s.
- **One sim per concept:** after a physics sim works, the next one is a different concept, not a variant (CL_Animationz collapsed on variants and recovered only with a new variable). No second brachistochrone.
- **Scheduling:** at most 2 uploads a day. A flagship science Short gets its day's prime slot with no other upload within about 3 h. (The owner decides any queue change; this applies to new scheduling.)
