# Animation benchmark: can we animate actions, not just illustrate them? (2026-12-01)

**Owner's test:** characters must visibly do things (operate the radar, reach into the pocket, discover the melted chocolate, react), and a viewer with the sound off should still follow the story.

## Result: yes, with AI image-to-video animated from our own consistent keyframes
**File:** `production/renders/h2-microwave-i2v-benchmark.mp4`, 12.6 s, 1080x1920.

| Shot | What actually moves |
|---|---|
| 1. Radar room | Percy leans in, works the dials with both hands, glances at the gauge |
| 2. Pocket | He feels it, looks down, reaches into his breast pocket, pulls out the chocolate bar; it is melting and drips over his fingers and vest |
| 3. Reaction | Eyes widen, brows shoot up, he stares, then turns his head toward the machine |

**Sound:** timed effects (clicks on the dial turns, squelch on the pull, drips, a sting on the reaction), narration, and captions with the spoken word highlighted.

**Weakness:** at the end of clip 3 he turns away from camera and his face simplifies a little. It is trimmed in the edit. Choosing a better take is a normal retake decision.

## Measured economics
| Item | Value |
|---|---|
| Model | Kling 2.5 Turbo Pro image-to-video on fal: 5 s per clip, native 1080x1920 |
| Assets | 1 new keyframe (nano-banana-2 edit, about $0.08) + 3 clips (about $0.35 each at the listed $0.07/s) |
| **Incremental cost** | **about $1.13** for 12.6 s of animated story. Check exact charges on the fal dashboard |
| Generation time | 139–164 s per clip, sequential; under fal's 5-minute direct-call limit |
| Edit and render | about 1 min (concat, captions, audio mix) |
| Manual steps | None in production. Per-shot choice of the best take is a judgement call Claude can make |
| Character consistency | Strong: the keyframes come from one reference image and the motion model preserves the drawing style |
| Hardware | None locally: generation is in the cloud, assembly runs on this CPU |

## Methods compared (all with the same story and art)
| Method | Real character action? | Cost per 45 s Short | Verdict |
|---|---|---|---|
| Code-drawn 2D (`h1-microwave-code.mp4`) | Limited (bob, simple poses) | $0 | Not competitive: reads as a kids' explainer |
| Hybrid stills + 2.5D parallax (`h1-microwave-hybrid.mp4`) | No: slideshow with camera movement | about $0.60–1.10 | Not competitive (owner's own assessment: 6.3/10) |
| Cut-out puppet from AI art (earlier Big Willy test) | Mouth and pose swaps only | about $0 after the kit | Not competitive for action stories |
| **AI image-to-video from consistent keyframes (this benchmark)** | **Yes: reaching, grabbing, melting, reacting** | **about $3–5** | **Only method that passes the sound-off test** |
| Programmatic 3D (Blender or three.js rigs) | Yes, in principle | about $0 per video | Weeks of rigging per cast. Stories have new casts every episode, so it doesn't scale for this format |
| Local open-source video models (LTX, Wan) | Possibly | $0 | Not runnable here: 15 GB RAM, no GPU (LTX's text encoder alone needs about 19 GB) |

The ingredients of Theo's and Trey's prompts are known only from search snippets (the originals are blocked here): Remotion, Blender or three.js, and Python inking. All are coded rendering, so they share the coded-method limits above.

**Reference channels:** I could not play Zelva or Zack D. Films videos from this environment, so I did not count their cuts or motion. The owner's viewing notes are the basis for the "actions, not slideshow" bar. How Zelva is produced remains unverified.

## What a budget buys (45 s Short; about 9 shots of about 5 s)
| Budget per Short | What it buys | 30 Shorts/mo | 60 Shorts/mo |
|---|---|---|---|
| $0.50 | Stills with parallax only: a slideshow | $15 | $30 |
| $1 | About 2 animated action shots, the rest stills | $30 | $60 |
| $2 | About 5 animated shots (every key action), stills for establishing shots | $60 | $120 |
| **$3** | **About 7–8 animated shots: essentially fully animated, few retakes** | **$90** | **$180** |
| $5 | Fully animated plus retakes and alternate angles: the polish tier | $150 | $300 |

- **Diminishing returns:** the big jump in quality is from $1 to $3 (slideshow to animated). From $3 to $5 buys retakes and polish, not a new tier.
- **Owner's plan of 3–5 Shorts a week** (about 13–22 a month) at about $3–4 each: **about $40–90 a month**.
- **Long-form:** a 5-minute fully animated video is about 60 clips, so about $21+. Use animated clips for the key actions and animated stills elsewhere: about $8–12.

## Implications
- The true-story concept is viable at competitive quality, at about $3 per Short, not $0.50.
- The quality-first, low-volume plan (3–5 a week) fits this cost well.
- **One remaining environment limit:** fal's queue route (`queue.fal.run`) is still not reachable from this session. Clips over about 5 minutes of generation time (for example 10 s clips, or the Pro tier) will time out, and a timed-out call may still be billed. To fix it, add a second network secret for `queue.fal.run` in this environment (Default).
