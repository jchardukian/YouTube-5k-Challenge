# SUN1 gates: "The Sun Isn't Yellow. It Peaks in Blue-Green"

## Pre-spend gate (exact topic, 1M+ Shorts)
- The Science Fact (NdGT clip), youtube.com/shorts/UJtA_ET6B-w: 52.3M.
- KnowYourUniverse, youtube.com/shorts/pYdoPqsaIWg: 11.6M.
- Thomas Mulligan, youtube.com/shorts/RS-xd_vrdbI: 7.1M; also "Our Sun Is Green?", youtube.com/shorts/xK5FmfQHmIQ: 3.45M
  (the green-peak twist has its own demand).
- **Pass.**

## Freshness (re-checked 2027-01-01, vidIQ YouTube search, Shorts after Dec 18, by views; 10 credits incl. title check)
- Largest recent copy: Nashira "The Real Sun Isn't Yellow" 91K (Dec 22, 2 min 13 s, not a true Short). Next: 8.2K, then
  ~13 copies between 1K and 4K. No copy over 100K, no 1M+ in the last 2 weeks. **Pass.**
- Risk: the white-Sun angle is heavily farmed (many copies stuck near 1K views); demand for that plain angle may be
  saturated. Differentiators: the physically rendered ascent from a sea sunset to 90 km, the spectrum peak and the
  no-green-stars twist.
- Exact-title check: many copies use "The Sun Isn't Yellow… It's White" and similar, so the planned title was changed to
  "The Sun Isn't Yellow. It Peaks in Blue-Green" (no duplicate found).

## Benchmark (at preview, before narration)
- References: NdGT presenter clip with sunset stock; KnowYourUniverse astronaut photo; Mulligan presenter; none shows
  the physics. Thumbnails in `bench/` (local only).
- Ours: frame 0 is a physically based sea sunset, already rising; the camera climbs to 90 km while the sky turns black
  and the Sun's disc goes from warm to white. Then a white beam splitting into colors, blue photons scattering off air
  molecules while the air fills with blue, a physically based sunset reddening, the Sun's spectrum as a glowing rainbow
  ribbon peaking in blue-green, and a green star that turns white.
- Verdict: the hook and sky shots are clearly stronger visually than the references; the beam/scatter shots are simple
  illustrations but explain what the references only state. **Pass.**

## Hook gate
- Frame 0: sea sunset, camera already rising (altitude readout 30 m), Sun on the horizon with its reflection; title
  "THE SUN ISN'T / YELLOW." on screen from 0 s; narration at 0.15 s ("The Sun isn't yellow. Climb above the air, and
  it's white."). By ~2.5 s the camera is in space with a white Sun over Earth's blue limb.
- Ending: the camera descends from 90 km back to the same sea sunset and title (loop into frame 0).

## Assets and cost
- No photos or external textures; sky from Blender's built-in physical model; stars procedural.
- Narration: 532 characters on the existing ElevenLabs plan (claude/sun-audio 078cc72). Rendering local. **$0.**

## Published (2027-01-01)
- YouTube: https://youtu.be/XBswikgEA8Y (sun1-short), scheduled 2027-01-05 20:00 UTC (last-run.log: ok). Jan 5 has one
  other public item (br1-space-long, 23:00); both balloonfest variants are private.
- TikTok: Buffer post 6b3801bf5871fb99d59804d7, same time, isAiGenerated true, title set.
- Media: media-p22 (f6fd4cf, S-SUN1.mp4, CRF 22, 23 MB). Queue: publish-queue c3dfb8f (+manifest, +4 queue lines).
- QC: 35.04 s, 1080x1920 at 24 fps, full-resolution render (16 samples + denoise, no upscaling), -15.3 LUFS, no freezes
  (n=0.002, d=1.5), 2 quiet whooshes (split, stars), frame 0 = sea sunset already rising + title at 0 s, narration at
  0.15 s; the ending descends back to the frame-0 state and title (loop). Labels checked against narration (altitude
  readout, "≈500 nm", "5,772 K", green star turning white on "mix it all to white").
- Weakest points: the beam-splitting shot is thin lines on black and reads as a simple diagram; the scattering shot's
  photons are small streaks and the blue fill is flat; the first half of the sunset shot is bright and washed out; the
  frame-0 Sun is soft in the haze and merges with its reflection into a pill shape.
