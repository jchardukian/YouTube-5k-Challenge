# P2 design plan: protagonist, environments, cutaways (no paid generation yet)

## 1. Reusable protagonist ("the viewer")
**Purpose:** the face of every second-person or hypothetical story. Unnamed. Represents "you". No continuous storyline. Each
video stands alone.

**Design brief (original; must not resemble any existing franchise character):**
- **Age and build:** late 20s. Average height, slightly lanky, and expressive. Proportions match our stylised-3D cast
  (slightly larger head and hands for readable acting).
- **Face (the recognisable constants):**
  - Big expressive brown eyes.
  - Strong dark eyebrows that do most of the acting.
  - A small notch scar through the left eyebrow (the signature detail that reads at thumbnail size).
  - Short messy dark-brown hair with one stubborn cowlick at the crown.
  - Light freckles, warm medium skin tone.
  - Gender-ambiguous enough to feel like "you", but consistent.
- **Signature colour accent:** a **mustard-yellow** element in every outfit: scarf, life-vest strap, helmet stripe, jersey
  trim. It ties the character to the channel's warm palette and makes them findable in wide shots.
- **Expressions sheet (one reference image, 8 panels):** neutral, curious, alarmed, terrified, determined, exhausted,
  relieved, awed.
- **Wardrobe per story:** the face and hair stay fixed and the clothes change.
  - P2: 1912 second-class passenger (tweed coat, flat cap, mustard scarf).
  - Mariana: deep-sea pilot jumpsuit (mustard stripe).
- **Reference set to generate when approved:** a turnaround (front, ¾, side) plus the expressions sheet. About 2–3 images,
  ~$0.24.
- **Consistency method (proven in P1):** every keyframe passes the protagonist reference plus the scene's establishing frame
  to the image-edit model.

**Historical figures keep their own designs.** P2 needs Captain Smith, First Officer Murdoch, lookout Fleet and wireless
operators Phillips and Bride. Each gets a reference only if they appear in more than one shot.

## 2. Environment library for P2 (reusable for future maritime and disaster stories)
| Environment | Used for | Reuse value |
|---|---|---|
| Boat deck at night (funnels, davits, starlight, flat calm) | The hook, lifeboats, final minutes | High: any ship story |
| Crow's nest and forecastle in the dark | Lookout sighting | Medium |
| Bridge (wheel, telegraphs, officers) | Hard-a-starboard order | High: ships, ferries |
| Boiler room (stokers, furnaces, watertight door) | Water bursting in | High: industrial and engineering stories |
| Second-class corridor and cabin | Protagonist wakes, the ship tilts | Medium |
| Grand staircase | Crowds, the tilt becoming visible | Medium |
| Open ocean: iceberg, calm black water, stars | Reveal, wide shots | High |
| Lifeboat on the water and the Carpathia at dawn | Ending | High |
| Mariana Trench: depth layers, submersible interior, trench floor | Standalone Short | High: future ocean and space-like stories |

## 3. Programmatic and hybrid cutaways ($0 generation; coded like P1's oscilloscope)
| Cutaway | What it shows | Technique |
|---|---|---|
| **Turn-in-time diagram** | Top-down ship silhouette at ~22 knots, iceberg ahead, slow swing to port, contact scraping the starboard side. Seconds counter from sighting to impact | Coded 2D/2.5D animation in our palette, tilted perspective, depth shading |
| **Compartment flooding cross-section** | Side view of 16 compartments. The first 5–6 fill. Water tops each bulkhead and spills into the next while the bow sinks | Coded animated cross-section with physically ordered spill-over. The most valuable explainer shot |
| **Clock and timeline bar** | Ship's time from 11:40 pm to 2:20 am, recurring between scenes | Coded overlay (also the long-form's structure device) |
| **Lifeboat seats vs. people** | Seats as icons filling; empty seats in early boats | Coded infographic, brief |
| **Depth gauge** (Mariana) | Descent with depth, pressure and temperature readouts; the Everest comparison | Coded |
| **Pressure on an air pocket** (Mariana) | A balloon or air space shrinking with depth (Boyle's law), not gore | Coded |

These replace expensive generative shots exactly where generation is weakest (precise mechanics), and they give the
channel a recognisable "explainer layer".

## 4. Cost model (projected from P1 actuals; final numbers in the proposal)
| Item | Unit |
|---|---|
| Image keyframe or reference | $0.08 |
| Kling Standard 5 s clip | $0.21 |
| Kling Pro 5 s | $0.35 |
| Veo 3.1 Fast 4 s | $0.40 |
| Hailuo 6 s | $0.27, but 2 of 3 timed out in P1. Use only when a reaction shot is critical, and prefer Kling first |
| Foley | ~$0.001/s |
| Measured P1 rates | Reject rate ~7% of clips; keyframe rework ~8% |

## 5. Flooding cutaway: draft status (2026-12-02)
- **Draft:** `prog/flooding-draft.mp4`, 15 s, made with `production/engine/prog_flooding.py` ($0).
- **Working:** shaded hull, 16 compartments, bulkheads stopping short of the deck, damage glints, progressive flooding, bow
  tilt and settling, spill-over streams, underwater tint, bubbles, slow push-in, captions in the brand palette.
- **Must fix before use (accuracy):**
  - Water inside flooded compartments must level with the outside sea, not rise above it.
  - The spill-over must be shown happening *because* the sinking bow brings each bulkhead top below the waterline.
- **Polish still to do:**
  - Hull plating and rivet texture to match our stylised-3D look.
  - A caustic shimmer on the water.
  - Cut-ins: a close-up of the water crossing one bulkhead top.
  - Vertical (9:16) version for Short B: same script, `--vertical`.
