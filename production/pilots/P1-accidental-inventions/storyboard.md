# Package P1: "Accidental inventions" (1 long-form + 3 Shorts), plan before generation (2026-12-01)

Fact-check with sources: [`fact-check.md`](fact-check.md). Every narration line below follows its "safe wording".

## The four videos
| # | Video | Format | Runtime | Built from |
|---|---|---|---|---|
| V1 | **Short: "This candy bar is why you own a microwave"** | 9:16 | ~50 s | The microwave segment's 16:9 masters, reframed, plus 1 vertical-only hook shot |
| V2 | **Long-form: "5 Inventions That Were Complete Accidents"** | 16:9 | ~4:30 | 5 segments + cold open + outro |
| V3 | **Adapted Short: "He photographed his wife's skeleton"** (X-rays) | 9:16 | ~45 s | X-ray segment masters, reframed, plus its own hook, narration cut and ending |
| V4 | **Adapted Short: "The wrong part that saved millions of hearts"** (pacemaker) | 9:16 | ~45 s | Pacemaker segment masters, reframed, plus its own hook, narration cut and ending |

**Why X-rays and the pacemaker are the adapted Shorts:**
- Each has a strong visual hook that works on its own: a skeleton hand with a ring; a circuit pulsing like a heartbeat.
- Each surprises: few people know either story.
- Penicillin is better known, so it is kept as the long-form's finale.
- Super glue is the weakest standalone visual.

## Production rules (from the benchmark)
- **Art:** stylised 3D, our own design, warm practical lighting. Each inventor gets a reference sheet before any shot.
- **One master per shot, 16:9.** Composition is vertical-safe: action and faces stay inside the central third, so the same clip
  can be reframed for a Short at $0 (`production/engine/reframe.py`).
- **Default model: Kling 2.5 Turbo Standard ($0.042/s, 720p) + free upscale.** A lanczos + unsharp upscale to 1080p was as crisp
  as Kling Pro's native 1080p on our 3D art (`H1-microwave/bench/upscale/`).
- **Model choice per shot:**
  - Kling Pro ($0.07/s) only where the shot will be cropped hard to vertical, since a 1080p source upscales less.
  - Veo 3.1 Fast ($0.10/s) for difficult physics.
  - Hailuo 02 ($0.045/s) for reaction close-ups.
  - **No shot is generated twice on different tiers.**
- **Foley:** MMAudio v2 generates synchronized sound from each finished clip ($0.001/s, about $0.005 per clip; tested). It is
  layered under designed hits and music.
- **Captions:**
  - Shorts: burned-in, word-highlighted ASS/libass captions (`production/engine/captions_ass.py`). They render in real time
    instead of ~25x real time.
  - Long-form: no running burned-in captions. A standard SRT subtitle track is uploaded instead, plus selective on-screen text
    (years, names, numbers). This is the usual convention for polished long-form; burned-in captions there read as "Shorts
    compilation".
- **Narration:** one narrator for the whole channel, ElevenLabs "Brian" (pending owner sign-off after hearing the Short).
  Word timings come from the ElevenLabs timestamps endpoint.

## Microwave segment: shot list (masters serve both V1 and V2)
| # | Shot (16:9 master, vertical-safe) | Action | Model | V1 Short | V2 long-form |
|---|---|---|---|---|---|
| M0 | **Vertical-only hook**: macro of a lumpy chocolate-and-peanut candy bar sagging and dripping out of a shirt pocket | melt, drip | Kling Std 9:16 | ✔ (0–3 s) | — |
| M1 | Wide: 1945 Raytheon lab, Percy at the magnetron test bench | works controls, tubes brighten | Kling Std | ✔ | ✔ |
| M2 | Insert: magnetron glows, needles jump | machine detail | Kling Std | ✔ | ✔ |
| M3 | Medium: Percy pauses and looks down at his pocket | look-down | Kling Std | ✔ | ✔ |
| M4 | Insert: hand pulls the soft candy bar from the pocket; it bends and drips | pull-out, melt | Kling Pro | ✔ | ✔ |
| M5 | Percy calls out; an assistant hurries in with a bag of popcorn kernels | gesture, walk-in | Kling Std | ✔ | ✔ |
| M6 | **Hero**: kernels by the magnetron pop and burst into the air | popping | Veo 3.1 Fast | ✔ | ✔ (also cold open) |
| M7 | **Hero**: colleague leans in over an egg; it bursts and splatters his face | burst, splatter | Veo 3.1 Fast | ✔ | ✔ (also cold open) |
| M8 | Percy grins at the camera, wiping egg off his glasses | reaction | Hailuo 02 | ✔ | ✔ |
| M9 | Scale gag: Percy beside a 6-ft Radarange cabinet, looks up at it | look-up | Kling Std | ✔ | ✔ |
| M10 | Payoff: Percy unwraps a peanut cluster bar, shrugs, takes a bite | bite, shrug | Kling Std | ✔ (ending) | — (long-form moves on) |

**V1 narration (~120 words, ~48 s):**
> "This melted candy bar is the reason you own a microwave. 1945. Percy Spencer left school at twelve, and taught himself
> to become one of the top radar engineers in the world. He's testing a magnetron, the tube that powers radar, when he
> notices the candy bar in his pocket has melted. Most people would shrug. Spencer sends out for popcorn. It pops. Next, an
> egg. It explodes, right in a colleague's face. Radio waves were cooking food. Raytheon patented the idea that year. The
> first microwave oven stood almost six feet tall and weighed about seven hundred and fifty pounds. And that famous
> chocolate bar? His grandson says it was probably a peanut cluster."

**Fact notes:**
- "1945" matches the patent filing date (8 Oct 1945).
- The anecdote is family and company lore. The narration attributes the peanut-cluster detail to his grandson and never claims
  it was chocolate.
- "Left school at twelve": "about 12" per Wikipedia and Lemelson-MIT.

## Long-form V2 storyboard (~270 s)
| Part | Time | Content | Visual technique |
|---|---|---|---|
| Cold open | 0:00–0:20 | Five accidents in five seconds each: popcorn bursts, a glowing screen, a pulsing circuit, a mould-ringed dish, two glued prisms. "Every one of these changed the world. Every one was a mistake." | **Reused** hero shots from the segments |
| 1. Microwave | 0:20–1:05 | Shots M1–M9 with a long-form narration cut, plus a 6 s explainer of microwaves shaking water molecules | Reused (from V1) + programmatic diagram |
| 2. Super glue | 1:05–1:45 | 1942 gunsight work, "too sticky", rejected → 1951 Joyner glues a costly refractometer's prisms shut → Coover's realisation → 1958 Eastman 910 | New: 7 shots |
| 3. X-rays | 1:45–2:35 | Röntgen's dark lab, covered tube, screen across the room glows, his hand shows bones; Anna Bertha's hand with ring; "legend says…"; Nobel, refused to patent | New: 8 shots + vertical hook for V3 |
| 4. Pacemaker | 2:35–3:20 | Greatbatch building a heart-sound recorder, grabs the wrong resistor, the circuit pulses like a heartbeat, 1960 first long-lasting implant (with Chardack). The Swedish 1958 first is stated | New: 7 shots + programmatic pulse waveform; vertical hook for V4 |
| 5. Penicillin | 3:20–4:15 | Fleming back from holiday, the contaminated dish, the clear ring; "probably from a lab downstairs"; the 12-year gap; the Oxford team; first patient 1941; Nobel 1945 | New: 8 shots + programmatic microscope view of bacteria |
| Outro | 4:15–4:30 | "Which accident changed your life most?" Next-episode tease | Reused shot + end card |

**Narration:** about 650 words (~4,000 characters).

## What the long-form is made of (~270 s)
| Source | Seconds | Share | Projected cost | Notes |
|---|---|---|---|---|
| New animation, lower-cost tier (Kling Std + upscale) | ~150 s | 56% | ~$11.3 at the measured $0.075/usable s (keyframes, 25% rejects and retakes included) | Characters moving and handling objects, not stills |
| New animation, premium (Veo Fast, Kling Pro, Hailuo) | ~20 s | 7% | ~$4 (Veo Fast $0.10/s at an assumed 50% usable rate, plus keyframes) | Glowing screen, pulsing circuit, glue snap, mould reveal |
| Reused animation from V1 (microwave masters) | ~45 s | 17% | $0 extra (paid by V1) | — |
| Reused segment shots in the cold open and outro | ~25 s | 9% | $0 | — |
| Programmatic demonstrations (molecule shake, heartbeat waveform, bacteria under a microscope, timeline years) | ~20 s | 7% | $0 (Claude-coded) | Each under 7 s and cut between animated shots, never a run of diagrams |
| Titles and end card over motion | ~10 s | 4% | $0 | — |
| **Total** | **~270 s** | | **~$15–16 + foley ~$0.30 + 20% contingency ≈ $19** | |

**Reconciling with the $0.14/s concern:**
- $0.14 per usable second was version D: Kling **Pro** with one of four clips rejected, on a 4-clip sample.
- The plan uses **Kling Standard + free upscale** ($0.075 measured, version E) for most shots, and Pro only where a hard vertical
  crop needs it.
- At $0.075/s, 4 minutes of *all-new* animation is about $18 and 5 minutes about $22.5. At $0.14/s it would be $34–42, as you
  calculated.
- The package gets below that through **reuse (26%) and short programmatic inserts (7%)**, not through stills or pans.
  **About 63% of the long-form is newly generated character animation; 90% of the runtime is animated footage of some kind.**

## Adapted Shorts V3 and V4 (planned before their scenes are generated)
- **V3, X-rays.**
  - Hook shot, vertical-only: an X-ray hand with a ring slides into frame. "In 1895 a man took a photo of his wife's skeleton."
  - Then: the reframed X-ray segment masters, a tighter narration cut, and its own ending: the legend line, then "He refused to
    patent it."
  - End screen: related-video link to V2.
- **V4, pacemaker.**
  - Hook shot, vertical-only: an oscilloscope trace that starts beating. "This was the wrong part."
  - Then: the reframed pacemaker masters, its own ending ("Today, over a million pacemakers are implanted every year" —
    **to verify before final**), and a link to V2.
- **New spend per adapted Short:** 1 vertical hook keyframe + clip (~$0.30–0.60), its own narration (~700 characters), and
  captions. Everything else is reused.

## Cost plan for the package (projected; actuals will replace these)
| Video | Projected | Cap |
|---|---|---|
| V1 microwave Short (generates the microwave segment) | $5–7 | $10 |
| V2 long-form (excluding the reused microwave segment) | $15–19 | — |
| V3 + V4 adapted Shorts | $0.6–1.2 | — |
| **V2–V4 together** | **$16–20** | **$25** |
| **Package** | **$21–27** | **$35** |
