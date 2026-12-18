# Episode 1 continuity bible: Direction 1, "Lamplight Gouache"

Written 2026-11-29 by Claude, after ChatGPT chose Direction 1 ([../concept/chatgpt-visual-decision.md](../concept/chatgpt-visual-decision.md)). It extends [../concept/characters.md](../concept/characters.md) and [../concept/shot-briefs.md](../concept/shot-briefs.md); where they differ, **this file wins**. Every `still_prompt` in [shotlist.csv](shotlist.csv) is built from the blocks below, word for word.

**Status:** text only. No image has been generated against these blocks. ChatGPT's comparison still is not in the repository and is **not motion validation**. The first test is the character sheets plus five hero stills ([cost-plan.md](cost-plan.md)).

## 0. How to use the blocks
1. Build every prompt in this order: **STYLE** + the framing sentence + **LOCATION** + **LIGHT** + one **CHARACTER** block per person in frame + the action and expression + **NEG**.
2. Paste the blocks verbatim. Do not paraphrase, shorten or reorder words inside a block. Models treat a changed word as a changed design.
3. Once a front-view sheet is approved, attach it as the image reference on every shot with that character. The text block stays in the prompt as well.
4. Only expression, pose, framing and light may change between shots. Never change hair, glasses, garments, colours or proportions.
5. Handwriting is always generated as illegible texture and lettered in the edit. Mara's hand is rounded, slanted and red `#C8443A`. Theo's is tiny, cramped and blue-black `#1F2633`.

## 1. Locked text blocks

**STYLE** (starts every prompt)
```
16:9 animated short film still, hand-painted gouache storybook style, clean dark-umber character linework (#2B1E1A), flat cel colour with one soft shadow tone, painterly gouache background with visible brush texture and fine paper grain, darkness is deep blue never pure black, cinematic composition, polished professional animation frame, original characters.
```

**THEO**
```
Theo, a tall lanky man of 36 with a messy dark-brown mop of hair falling over his brows, thin rectangular dark glasses, light stubble, large expressive brown eyes and heavy eyebrows, light olive skin, an open oversized moss-green cardigan over a plain white T-shirt, grey jeans, barefoot
```

**MARA**
```
Mara, a short round-faced woman of 34 with a big cloud of curly auburn hair piled up with a red pencil through the bun, freckles, large hazel eyes, warm light-brown skin, an oversized mustard-yellow knit jumper with sleeves over her hands, a thin red thread around her left wrist, dark-teal leggings, thick cream socks
```

**OTTO**
```
Otto, a small hunched man of 78 with enormous white eyebrows, a drooping white moustache that hides his mouth, big ears, small kind pale-blue eyes, pale pink skin, a brown flat cap, a brown corduroy jacket with elbow patches over a mustard knitted waistcoat and pale-blue shirt, felt slippers
```

**NOTEBOOK** (whenever it is open)
```
a cream cloth-covered A5 notebook with a red ribbon bookmark, pages of illegible red-ink handwriting and tiny red sketches
```

**NEG** (ends every prompt)
```
No readable text or letters, no phone screen glow, no neon, no 3D or CGI look, no photorealism, five fingers on every hand, intact glasses, no watermark.
```

**I2V suffix** (ends every motion prompt)
```
Keep the painted background static, no texture flicker, no change to faces, hair or clothing.
```

### Locked character facts (for checking, not for pasting)
| | Theo | Mara | Otto |
|---|---|---|---|
| Height | 1.25 × Mara; about 4.5 heads | Top of her hair reaches Theo's shoulder | Reaches Theo's chest; hunched |
| Hair | Dark-brown mop `#3B2A20`; fringe over the brows, which stay visible | Auburn curl cloud `#8C3B22`, wider than her shoulders; a red pencil through the bun at about 45° | Hidden under the cap; white eyebrows `#F2F0EA` |
| Face | Long oval; brown eyes; stubble; glasses `#2B1E1A` with a lamp highlight bar in every lit shot | Round; freckles; hazel eyes `#8A6E3B`; a gap between the front teeth when she smiles | Long; moustache covers the mouth (so no lip-sync is needed); pale-blue eyes `#7FA3B8` |
| Garments | Cardigan `#5E6B3A`, **always open**; T-shirt `#EDEBE6`; jeans `#5A5D66`; barefoot everywhere, including the stairwell | Jumper `#D9A43A`, sleeves over at least half of each hand; thread `#C8443A` on the **left** wrist; leggings `#2F5458`. She wears the jumper in bed too (deliberate, for continuity). | Jacket `#6B4A2E`; waistcoat mustard; shirt `#BCD0DD`; **the cap never comes off** |
| Skin | `#D9B48F` | `#C68E62` | `#E8C1AE`, age spots on the hands |
| Expressions used | Guilty curiosity, stung, shrinking, caught, breaking, open | Quiet hope, hurt withdrawal, brave front, squinting effort, seen | Tender talking (shot 31) |

**Liesl** (a photograph only, shots 31–32): a laughing woman in her sixties with a grey bob and a green cardigan, in a small wooden frame. She is painted, not photoreal. Never shown alive.

## 2. Props (fixed)
| Prop | Locked description | Rules |
|---|---|---|
| Notebook | Cream cloth cover `#EFE6D2`, A5, cloth spine, red ribbon | Always the sharpest object in frame. Closed position: corner **exactly on the table edge**, ribbon hanging out on the left (shots 05 and 07). In shot 17 the corner sits a finger's width off the edge. |
| Brass desk lamp | Brass with a dome shade, on the table at **screen-left of Theo** | The only warm source in kitchen night shots. Its pool grows in act 2C and shrinks in act 3. |
| Mugs | Two mismatched mugs: Theo's is chipped white, Mara's is sage | Breakfast and morning shots only |
| Fix kit | Cold blue-white work torch, screwdriver, small wrench | Act 2A only. The torch is the only light in those shots. |
| Relapse kit | Large magnifying glass, bare bright bulb, a row of thick black markers | Act 3 (shot 28). Left untouched on the table in shot 34. |
| Fridge papers | Receipts and shopping lists with red doodles (cat, mug, cartoon Theo) | Far left of the kitchen; shot 03 |
| Liesl's photo | See above | Otto holds it in both hands |

## 3. Locations (fixed layouts)

**Kitchen, flat 3B** (block used in prompts)
```
the small kitchen of flat 3B: a square honey-oak table with two mismatched wooden chairs, a brass desk lamp with a dome shade on the table at screen-left, a window on the right wall with distant city lights, a white-painted bedroom door with a brass handle on the back wall behind the table, a fridge covered in receipts and shopping lists with red doodles at far left
```
- Floor plan: the table is centred, the window on the right wall, the bedroom door on the back wall directly behind Theo's chair, the fridge and counter (with the sink and tap) along the left wall, and the flat's front door off-screen left into the hallway.
- **180° rule:** the camera stays on the window side of the table. The bedroom door is always behind Theo. Mara sits screen-right at breakfast.
- Table `#B07A47`. Walls are painted a muted blue-grey, reading ink-blue at night and sage in the morning.

**Hallway, flat 3B** (off-screen in v2; for pick-ups and later episodes)
- A short, narrow hall from the kitchen's left side to the front door: three coat hooks with Theo's grey parka and Mara's red scarf, a small framed red-ink drawing, a mat. The front door is dark-green with a brass "3B" and opens onto the stairwell landing.

**Bedroom, flat 3B**
- Seen from inside, looking at the door: the bed on the **right** (wooden headboard, cream quilt), the nightstand with a bedside lamp between the bed and the camera, the white door on the left wall opening to the kitchen. A small window above the bed with a curtain.
- In shot 18 it is dark except for a line of light through the door crack. From shot 35 on, the bedside lamp is on.

**Stairwell**
```
a narrow shared apartment stairwell at night: worn green linoleum steps with brass nosings, a dark-green painted iron banister, chipped cream walls, a door marked 3B below and one flight up a landing lit by a single warm yellow timer bulb (#E8B04A), the lower stairs in cool blue
```
- One flight separates 3B from 4B. The banister is on Theo's right as he climbs.

**Otto's flat, 4B** (seen only through the door gap)
```
a small warm room lit by an old standard lamp with a fringed shade, warm orange light (#E8913A): a faded green velvet armchair, a side table with an old radio and a doily, patterned wallpaper
```
- A dark-red door marked 4B, open a hand's width. The armchair faces three-quarters to camera, with the side table on its left. There is **no phone anywhere in the room.**

**Exterior** (end card only): a narrow old four-storey building, ink-blue, light snow. The 3B and 4B windows are lit amber, one above the other.

## 4. Lighting rules by act
| Act (shots) | Key source | Ambient | Rule |
|---|---|---|---|
| 1 Hook / Inciting, night (01–06) | Brass lamp `#F2A541`, screen-left and below | Ink-blue `#1E2A44`, shadow `#121A2B` | One warm source only. Rim light on hair and glasses. |
| 1 Morning (07–08) | Window daylight, sage `#7E9C8A` | Flat, cool | Lamp off. This is the coldest emotional moment, not the darkest. |
| 2A Escalation (09–14) | Night shots: lamp pool slightly smaller. Fix montage: **cold blue-white torch only, no amber.** | Bluer each shot | Each fix is lit colder than the last. Shot 14 is the coldest frame of the film. |
| 2B Twist (15–17) | Lamp, plus the thin warm sliver from the bedroom door crack | Ink-blue | The door crack is the only second warm source allowed before act 5. |
| 2B Reveal (18–21) | Bedroom: the line of door-crack light across Mara. Memories (19–20): soft sage daylight with dark-blue edges. | | Memories are always sage, never amber. |
| 2C New hope (22–25) | Lamp pool visibly larger and warmer each shot | Corners stay blue | Warmth grows. Frost on the window in shot 24 marks winter. |
| 3 Low point (26–28) | Lamp dim and small; flickers in 27. Shot 28: a harsh bare white bulb overpowers it. | Ink-blue dominates | The white bulb is "fixing" light: flat and cold. It never appears again. |
| 4 Turn (29–33) | 29: lamp only. 30: stairwell timer bulb `#E8B04A`. 31–33: Otto's orange standard lamp `#E8913A`, seen as a stripe on Theo. | Blue landing | Otto's light is older and more orange than the 3B amber. |
| 5 Payoff (34–38) | 34: kitchen lamp. 35–38: bedside lamp, amber `#F2A541` with highlight `#FFD99A`. | Blue only in the far corners | Shot 37 is the warmest frame of the film. |
| End (39–40) | None, or a faint amber glow at the lower edge | Ink-blue field / exterior | Red lettering in the edit |

## 5. The "never" list
- **Never** a bald, beige, round or featureless head, a faceless figure, or a raincoat figure. Never the reference cluster's look: no phone-glow-in-black-room compositions and no heavy white rounded caps.
- **Never** pure black. Darkness is ink-blue or shadow blue.
- **Never** a phone screen as a light source (the phone on page nine is a sketch only).
- **Never** neon, 3D or CGI, photorealism, hyper-detailed skin, chibi or anime sparkle eyes, cartoon sweat drops or giant comic tears.
- **Never** change hair, glasses shape, garment colour or silhouette. Never close Theo's cardigan, never take off Otto's cap, never move Mara's thread off her left wrist.
- **Never** cross the kitchen 180° line, so the door is always behind Theo, and never move the lamp from screen-left.
- **Never** amber in memories or in the fix montage, and never a second warm source in the kitchen before act 5, except the door crack in act 2B.
- **Never** readable or garbled generated text. All lettering is added in the edit.
- **Never** lip-sync in i2v. Dialogue plays over held looks, inserts or Otto's moustache.
- **Never** head turns or large body moves in i2v. One small motion per clip, camera move ≤10%, and the background stays a still plate. Texture boil is a fail.
- **Never** extra fingers, warped or melted glasses, or merged objects. Reject and regenerate rather than fix in post.
- **Never** a likeness of a real person, studio character or reference-channel design, and never a named medical condition on screen.
