# ONION1 gates: "Onions Make Tear Gas Only When You Cut Them"

## Pre-spend gate (exact topic, 1M+ Shorts)
- Zack D. Films, "Why Onions Make You Cry", youtube.com/shorts/nvQeEAUCREY: about 7.0M (Aug 2023).
- Smart Nonsense, youtube.com/shorts/05eXuhoMvP0: about 4.9M (Jan 2024).
- Tiny Tots Playhouse, youtube.com/shorts/93ecvqZ7xD4: about 3.9M (Nov 29, 2026; a kids' cartoon, older than 2 weeks).
- **Pass.**

## Freshness (re-checked 2026-12-30, vidIQ YouTube search, Shorts published after Dec 16, sorted by views; 5 credits)
- Top results: 69K (Telugu kids' channel, Dec 27), 43K (Tamil, Dec 28), 39K (comedy, Dec 23), 31K, 28K, 30K, and about 10 more between 7K and 19K.
- None over 100K and no 1M+ in the last 14 days. **Pass.**
- Risk: the topic is crowded with small copies; no new copy has broken out, which may mean demand for it is near a ceiling.

## Benchmark (at preview, before narration)
- Sheet: `bench/onion_vs_refs.jpg` (local only, because it holds other channels' thumbnails).
- The references show a cartoon onion with a purple puff (Zack), a presenter on green screen, and a kids' cartoon. None shows the chemistry.
- Ours:
  - Frame 0 is a 3D macro of a knife mid-slice through an onion's ring face, with a vapor plume rising.
  - It's followed by a fluorescence-micrograph-style look at onion skin cells (gold layer of cytoplasm, teal interior), the knife edge bursting the cells so the colors mix, gas bubbles forming, and corneal nerve fibers lighting up before a tear film washes over them.
- Verdict: the micro shots are clearly stronger than all three references. The frame-0 macro is clean and readable but plainly 3D (the onion reads slightly clay-like), so **not weaker overall: pass, with that weakness noted.**

## Hook gate
- Frame 0: knife mid-slice (edge at about 60% of the onion's height, moving), with the vapor plume rising from the cut.
- Caption "THERE'S NO TEAR GAS / IN AN ONION" on screen from 0 s. Narration starts at 0.15 s.
- The ending (2.6 s) approaches the same mid-slice moment, so the video loops.

## Photo rule
- No real photos used (Wikimedia was rate-limiting this sandbox). The micro shots are labelled "Illustration".

## Cost
- $0: Blender locally, 532 narration characters on the existing ElevenLabs plan, and an original score.

## Published (2026-12-30)
- YouTube: https://youtu.be/qX6AuVk2ToY, scheduled 2027-01-03 20:00 UTC (last-run.log: ok). Jan 3 has one other public upload (beer flood, 18:00).
- TikTok: Buffer post 6b358aa2897ea29066c1793a, same time, isAiGenerated true, title set.
- Media: media-p19 (620df17, S-ONION1.mp4, CRF 22, 54 MB). Queue: publish-queue b98e3ec (+manifest, +4 queue lines).
- QC: 36.29 s, 1080x1920 at 24 fps, -15.3 LUFS, no freezes (n=0.002, d=1.5), 2 quiet whooshes plus 2 knife thunks, frame 0 = knife mid-slice + vapor + title at 0 s, narration at 0.15 s, last 2.6 s approach the frame-0 moment (loop).
- Weakest shots: the macro onion reads as clean 3D, slightly clay-like (hook, calm, lab); the 7.2 s lab orbit is the weakest. The micro shots (cells, cut, gas, eye) are the strongest.

## ONION1b replacement (2026-12-31)
- The coordinator's review found the macro 3D onion (about 60% of screen time, including frame 0) read as a clay/plastic model. I rebuilt the material twice (closed SSS layer solids, translucent membranes, papery skin, wet coat, wood board). It still read as plaster, not a real onion, so per the fallback I cut every macro-onion shot.
- New cut: all scenes in the fluorescence-micrograph illustration style. Frame 0 is the knife edge mid-sweep through onion skin cells, the cut cells' contents mixing and gas bubbles rising behind the blade, with the title from 0 s. The 2002 beat shows glowing "second enzyme" specks giving off bubbles. The gene-off beat shows a knife sweep with mixing but almost no bubbles. The ending approaches the frame-0 sweep (loop).
- QC: 36.29 s, 1080x1920 at 24 fps, -15.2 LUFS, no freezes, 2 quiet whooshes, frame 0 in motion with caption at 0 s, narration at 0.15 s.
- Published: YouTube https://youtu.be/u55TfiFBjm8 (onion1b-short, 2027-01-03 20:00 UTC). onion1-short (qX6AuVk2ToY) set private with no schedule (op onion1-v1-unschedule, ok). Media: media-p20 (c46af99). Queue: publish-queue 72e2f4e. TikTok: Buffer post 6b358aa2897ea29066c1793a now uses the new video, same time.
- Weakest point: one visual style for the whole Short, with four knife-sweep beats (hook, cut, gene-off, ending), so it is less varied. The mixed-juice frames are a fairly flat green texture.
