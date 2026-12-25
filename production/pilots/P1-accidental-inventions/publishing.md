# P1 launch package: publishing assets (approved 2026-12-02; uploaded by the owner via YouTube Studio)

**Launch schedule (approved; Central Time; moved one day later on 2026-12-02 because the channel is created Dec 3). Shift it if channel setup or playback approval runs late, keeping the gaps.**
| # | When (CT) | UTC | Video |
|---|---|---|---|
| 1 | **Thu Dec 3, 12:00 pm** | 18:00 Dec 3 | V2 long-form |
| 2 | **Thu Dec 3, 6:00 pm** | 00:00 Dec 4 | V3 X-ray Short |
| 3 | **Sat Dec 5, 12:00 pm** | 18:00 Dec 5 | V1 microwave Short |
| 4 | **Mon Dec 7, 12:00 pm** | 18:00 Dec 7 | V4 super-glue Short |

**Owner upload checklist (per video, ~5 min):**
1. **Upload the file:** V2 is `out/V2-long-form-MASTER.mp4`. It is gitignored because it is too big for GitHub; Claude sends it directly.
2. **Text:** paste the title and description from this file.
3. **Long-form only:**
   - Thumbnail A. Add B under "Test & compare" if offered.
   - Subtitles: upload `out/V2-long-form-MASTER.srt` as English.
4. **Settings:**
   - "Altered or synthetic content": **Yes**.
   - Audience: not made for kids.
5. **Visibility:** **Schedule** for the time above. All four can be uploaded and scheduled in one sitting.
6. **Shorts:** set the related video to V2. If Studio only offers it once V2 is public, set it right after 12:00 pm on
   Dec 3. V3 can be edited after it is scheduled.

All three Shorts link V2 as their **related video** (if the feature is available).

No paid promotion. **Long-form thumbnail A is the default**; test A vs. B if the channel has "Test & compare".

**Title fact checks:**
- **V3:** the image was Anna Bertha's *hand*. The narration's opening line was re-recorded to match: "took an X-ray of his
  wife's hand".
- **V4:** sources support "rejected / set aside as too sticky" (Lemelson-MIT, Popular Science, Hobart and William Smith
  Colleges), not literal disposal. Fixes:
  - V4's opening line is re-recorded to "This glue was rejected for being too sticky."
  - The wastebasket shot is replaced with existing footage of Coover's frustrated tug at the stuck pieces.
  - V2's "So he throws it out" is re-recorded as "So he sets it aside."

## AI disclosure (all four videos)
- Turn on YouTube's **"Altered or synthetic content"** setting at upload. The videos show realistic-looking AI depictions of
  real historical people (Spencer, Coover, Joyner, Röntgen, Anna Bertha Röntgen, Greatbatch, Chardack, Fleming) doing things
  that were not filmed.
- Description line: *"Animated with AI-assisted tools. Dramatised recreation of real events; sources below."*

## Commercial usage rights (status)
| Asset | Source | Status |
|---|---|---|
| Images (nano-banana-2), video (Kling 2.5 Turbo Std/Pro, Veo 3.1 Fast, Hailuo 02), foley (MMAudio v2) | fal.ai | fal lists each model with `licenseType: commercial` (model pages read 2026-12-01). Subject to fal's terms of service |
| Narration | ElevenLabs, owner's paid Creator plan | Paid plans include commercial use (per ElevenLabs' published plan terms; the owner should confirm in their account) |
| Music bed and designed SFX | Generated locally by our own code (`score.py`, procedural accents) | Original; no third-party licence |
| Fonts | Inter (SIL Open Font License) | Free for commercial use |
| Scripts, storyboards, edits | Original | — |

## V1: Short
- **Title:** How a Melted Candy Bar Led to the Microwave
- **Description:**
  > In 1945, a self-taught radar engineer noticed the candy bar in his pocket had melted. What he did next is why you own a
  > microwave. (And it probably wasn't even chocolate.)
  >
  > Full story of 5 world-changing accidents: [link to V2]
  >
  > Sources: US Patent 2,495,429 (filed Oct 8, 1945) · Smithsonian Magazine · Lemelson-MIT · Library of Congress "Inside
  > Adams" blog · Business Insider interview with Rod Spencer.
  > Animated with AI-assisted tools. Dramatised recreation of real events.
  > #shorts #history #inventions
- **Cover:** `out/V1-thumbnail.jpg`. Subtitles: `out/V1-microwave-short.srt` (captions are also burned in).

## V2: long-form
- **Title:** 5 Accidental Discoveries That Changed the World
- **Thumbnails (A/B; both composited at $0 from existing assets):**
  - **A** `out/V2-thumbnail-A.jpg`: Percy holding the melting bar, with a glowing X-ray hand behind. Text "ALL ACCIDENTS".
  - **B** `out/V2-thumbnail-B.jpg`: three panels (bursting popcorn, X-ray hand, stuck refractometer). Text "5 ACCIDENTS".
  - Use YouTube's "Test & compare" for thumbnails if the channel has it; otherwise start with A.
- **Chapters (from the final cut):**
  - 0:00 Five accidents
  - 0:19 The melted candy bar
  - 0:54 Too sticky to use
  - 1:42 A screen glowing in the dark
  - 2:29 The wrong resistor
  - 3:14 A dirty dish
  - 4:09 None of them were the plan
- **Description:**
  > The microwave, super glue, X-rays, the pacemaker and penicillin: five inventions that changed your life, and every one
  > started with something going wrong. Plus the myths most people still believe about them.
  >
  > Sources:
  > Microwave: US Patent 2,495,429; Smithsonian; Lemelson-MIT; Library of Congress; IEEE Spectrum.
  > Super glue: Lemelson-MIT; Popular Science.
  > X-rays: NobelPrize.org; Britannica; PBS NewsHour; German Patent and Trade Mark Office.
  > Pacemaker: Heart Rhythm Society; ETHW; National MagLab.
  > Penicillin: Fleming 1929 (Br J Exp Pathol); Science History Institute; University of Oxford; Medical Journal of Australia
  > (2002).
  > Animated with AI-assisted tools. Dramatised recreation of real events.
- **Upload file:** `out/V2-long-form-MASTER.mp4` (full quality; kept out of git because of size). `out/V2-long-form.mp4` is a smaller preview copy.
- **Subtitles:** upload `out/V2-long-form.srt` (English) as a subtitle track.

## V3: adapted Short
- **Title:** He Saw His Wife's Bones for the First Time
  - Supported: the narration shows her hand X-ray, "her bones, and her wedding ring". Earlier accurate fallback: "He Took an X-Ray of His Wife's Hand".
- **Description:**
  > In 1895, Wilhelm Röntgen discovered a ray that could see through skin, and his wife's hand became one of the first
  > X-ray images ever made.
  >
  > Full episode: [link to V2]
  >
  > Sources: NobelPrize.org · Britannica · PBS NewsHour · DPMA.
  > Animated with AI-assisted tools. Dramatised recreation of real events.
  > #shorts #history #science
- **Cover:** `out/V3-cover.jpg`. Subtitles: `out/V3-xray-short.srt` (captions are also burned in).

## V4: adapted Short
- **Title:** This Glue Was Rejected for Being Too Sticky
- **Description:**
  > In 1942, Harry Coover rejected a chemical because it stuck to everything. Nine years later, it ruined an expensive lab
  > instrument, and became super glue.
  >
  > Full episode: [link to V2]
  >
  > Sources: Lemelson-MIT · Popular Science · National Inventors Hall of Fame.
  > Animated with AI-assisted tools. Dramatised recreation of real events.
  > #shorts #inventions #science
- **Cover:** `out/V4-cover.jpg`. Subtitles: `out/V4-glue-short.srt` (captions are also burned in).
