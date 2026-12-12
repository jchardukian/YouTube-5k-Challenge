# A1 concept: three art directions

Written 2026-11-29 for ChatGPT's visual review. These are briefs for concept art, **not** rendered images: no image-generation entitlement is reachable from this environment.
All designs are original. Influences are described in words only. Nothing is copied from Day One Films, Monk Mode, Last Soul or any clone.

**What the cluster looks like (from 12 thumbnails, [reference-analysis.md](../reference-analysis.md)):** a bald beige round-headed everyman with huge eyes, a near-black room, a single phone or neon glow, and heavy white rounded caps ending in "." Any direction below must be readable as a *different genre* at thumbnail size. It still has to match Day One's polish: clean, confident, expressive faces.

Cast tokens (names, hair, clothes, colours) are fixed in [characters.md](characters.md). Every prompt below restates them so it can be pasted on its own.

---

## Direction 1: "Lamplight Gouache" (RECOMMENDED)

**Pitch:** clean-lined, expressive cartoon people in hand-painted gouache rooms, lit like a single lamp at 1 a.m.

| | |
|---|---|
| **Palette** | Night ink-blue `#1E2A44`, deep shadow `#121A2B`, lamp amber `#F2A541`, warm highlight `#FFD99A`, paper cream `#EFE6D2`, Mara's red ink `#C8443A`, muted sage `#7E9C8A` (secondary, for daytime and memory) |
| **Line / shading / texture** | Characters: confident dark-umber line (`#2B1E1A`, not black), medium weight with slight taper, flat cel fill plus **one** soft shadow tone. Backgrounds: opaque gouache with visible brush marks and fine paper grain, no outlines. |
| **Lighting** | One motivated warm source per scene (desk lamp, open fridge, bedroom door crack) against cool blue ambient. Rim light on hair and glasses. Darkness is blue, never pure black. |
| **Proportions** | About 4.5 heads tall. Large heads and **large readable eyes with real pupils, brows and eyelids** (expression is the point), small noses, expressive hands at 1.2× realistic size. Distinct silhouettes per character (tall/stooped, short/round, tiny/hunched). |
| **Backgrounds** | Lived-in small flat: kitchen table, hallway, bedroom door, window with city at night. Painted with soft edges and lost detail at frame edges; objects that matter (notebook, mug, lamp) get the sharpest edges. |
| **Camera language** | Mostly locked-off or very slow push-ins. Low table-height eye level for intimacy; top-down page inserts; one wide "the room is too big" shot per act. Shallow depth of field faked by softer painting. |
| **Influences (words only)** | (1) Mid-century European picture-book illustration: flat gouache colour fields, warm domestic interiors at night. (2) Contemporary hand-painted indie animated shorts with painterly backgrounds and simple cel characters, quiet domestic drama rather than spectacle. |
| **Why it stands out** | Warm amber and painted texture against the cluster's black rooms and vector beige heads. Real human hair, clothes and ages (30s and 70s couples) instead of a generic bald everyman. It reads "short film", not "motivation reel". |
| **Consistency / I2V risk** | Medium. Flat cel characters hold up well in image-to-video. Gouache texture can **boil or shimmer** when animated. Mitigation: animate the character layer and keep backgrounds as near-still plates with only camera moves; keep motion small (blink, breath, hand, page turn). Hair silhouettes must be locked by reference image or the tool drifts. |

**Key art prompt (16:9, paste as-is):**
```
16:9 cinematic key art, hand-painted gouache animated short film style. A small kitchen at 1 a.m. lit only by one warm amber desk lamp (#F2A541) against cool ink-blue darkness (#1E2A44). Theo, a tall lanky man in his mid-30s with a messy dark-brown mop of hair falling over his brows, thin rectangular glasses, an oversized moss-green cardigan over a white T-shirt, sits hunched at a wooden table, both hands flat beside an open cream notebook. His large expressive eyes behind the glasses are wide with guilt, eyebrows pulled up, lips pressed tight. The notebook page shows neat red-ink handwriting (#C8443A) and a tiny red line sketch. Behind him, a bedroom door is slightly ajar with a thin line of darkness. Clean dark-umber character linework, flat cel colour with one soft shadow tone, painterly gouache background with visible brush texture and fine paper grain, warm rim light on his hair and glasses, quiet, intimate, emotionally tense, original character design, high detail, polished professional animation still.
```
**Avoid:** bald head, round beige featureless head, giant cartoon sweat drops, neon glow, phone screen as light source, pure black background, heavy white caption text, chibi proportions, anime sparkle eyes, 3D render, Pixar/CGI look, photorealism, hyper-detailed skin, extra fingers, warped glasses, text gibberish on pages, watermark, logo.

---

## Direction 2: "Paper Theatre"

**Pitch:** every scene is a handmade cut-paper diorama, lit from inside like a lantern; the characters are paper puppets with drawn-on faces.

| | |
|---|---|
| **Palette** | Indigo card `#27305A`, charcoal card `#1B1D26`, kraft brown `#B98B5E`, cream paper `#F1E9D8`, lantern gold `#F7B548`, Mara's red `#C8443A`, faded teal `#4E7F86` |
| **Line / shading / texture** | No outlines: forms are defined by cut edges, with a thin pale fibre edge where paper is torn. Visible paper fibres, slight card curl, **real cast shadows between layers** (soft, 3–8 px offset). Faces drawn on the paper in fine ink and coloured pencil. |
| **Lighting** | Practical light *inside* the set: the lamp is a glowing paper cutout, light spills through cut window shapes and door gaps. Strong rim glow on layer edges. |
| **Proportions** | About 4 heads tall, slightly flattened as if hinged puppets. Big heads with **drawn, expressive eyes and brows** (changeable "face cards"), simplified hands (mitten plus thumb). |
| **Backgrounds** | 4–6 stacked planes (foreground table edge, character plane, room, window, city). Furniture as folded card. Depth is literal. |
| **Camera language** | Lateral trucking past layers (parallax), slow rack focus between planes, top-down "toy box" shots. Feels like a miniature stage. |
| **Influences (words only)** | (1) Silhouette and shadow-puppet theatre from early 20th-century European animation. (2) Contemporary handmade paper-diorama stop-motion and lantern-lit pop-up books. |
| **Why it stands out** | Nobody in the cluster uses tactile, physical-looking material. Instantly "crafted" at thumbnail size; the warmth of lit paper suits a story about handwriting and notebooks. |
| **Consistency / I2V risk** | **Lowest drift.** Rigid layers suit image-to-video: parallax and small puppet rotations look intentional, and a slight stutter reads as stop-motion. Risk: faces are less fluid, so big emotional beats rely on face swaps (cut between stills) and lighting. Paper tools sometimes invent folds or 3D clay; lock with "flat cut paper" in every prompt. |

**Key art prompt (16:9, paste as-is):**
```
16:9 key art, handmade cut-paper diorama animated short film, layered paper theatre lit from inside like a lantern. A tiny paper kitchen at night built from indigo and charcoal card (#27305A, #1B1D26) with a glowing gold paper desk lamp (#F7B548) casting real soft shadows between layers. Theo, a tall thin paper-puppet man in his mid-30s with a messy dark-brown cut-paper mop of hair over his brows, thin rectangular glasses drawn in fine ink, a moss-green paper cardigan, sits hunched at a kraft-brown folded-card table over an open cream paper notebook with tiny red handwriting (#C8443A). His face is drawn on the paper in ink and coloured pencil: large expressive worried eyes, raised brows, tight mouth. Behind him a paper bedroom door stands ajar. Visible paper fibres, torn pale edges, slight card curl, 5 depth layers with parallax depth, warm intimate quiet mood, miniature stage, original character design, crisp professional craft photography of a set.
```
**Avoid:** clay, plasticine, 3D CGI, glossy surfaces, felt, photographic human skin, bald round beige head, neon, phone glow, pure black void, heavy caption text, origami crane clichés, blurry layers, fingers count errors, watermark, logo.

---

## Direction 3: "Two-Ink Print"

**Pitch:** a living risograph print: two inks on cream paper, plus one red, with bold graphic shapes and halftone shadows.

| | |
|---|---|
| **Palette** | Exactly three inks on paper: blue ink `#2D3E8C`, warm orange-gold ink `#F09A3E`, red ink `#C8443A` (Mara only), on paper cream `#F2EBDD`. Overprint of blue + orange produces dark brown `#4A3A3A` for the deepest shadows. |
| **Line / shading / texture** | Bold brush-ink contour with dry-brush breaks; shading only by halftone dots and overprint; slight **mis-registration** (1–2 px colour offset) and grain. |
| **Lighting** | Graphic, not physical: light is a flat orange shape, darkness is solid blue. Big negative space. |
| **Proportions** | About 5 heads tall, more angular and stylised: long limbs, strong shapes. Faces simple but **eyes and brows carry everything** (graphic eyes with clear pupils and lids). |
| **Backgrounds** | Minimal: a table edge, a door, a window grid, often just a colour field. Strong diagonals. |
| **Camera language** | Graphic-novel composition: extreme close-ups of eyes and hands, split frames, slow zooms into halftone, hard cuts on rhythm. |
| **Influences (words only)** | (1) Mid-century screen-printed jazz and film posters with two-colour overprint. (2) Contemporary indie risograph comics and zines with deliberate mis-registration. |
| **Why it stands out** | The most distinctive at thumbnail size (cream paper and blue/orange in a feed of black rooms). Cheap and fast to produce: few elements per frame. |
| **Consistency / I2V risk** | **Highest texture risk.** Halftone and grain flicker or smear in image-to-video, and limited-palette constraints drift toward full colour. Character faces are simplified, so subtle emotion is harder. Best used as **Direction 1's thumbnail/title-card style** or for memory/flashback sequences, not as the main episode look. |

**Key art prompt (16:9, paste as-is):**
```
16:9 key art, two-colour risograph print style animated short film still, only blue ink (#2D3E8C), warm orange-gold ink (#F09A3E) and one red accent (#C8443A) on cream paper (#F2EBDD), halftone dot shading, slight colour mis-registration, visible grain. A kitchen at night shown as a flat blue field with one orange shape of lamplight on a table. Theo, a tall angular man in his mid-30s with a messy dark mop of hair over his brows and thin rectangular glasses, oversized cardigan, hunched over an open notebook; strong graphic eyes wide with guilt, brows raised, tight mouth. On the notebook page, a line of red handwriting. Bold dry-brush ink contours, big negative space, strong diagonal composition, poster-like, quiet tension, original character design, professional print-illustration quality.
```
**Avoid:** full-colour gradients, 3D, photorealism, glossy digital airbrush, neon, phone glow, bald round beige head, black background, heavy white caption text, more than three ink colours, clean vector with no texture, watermark, logo.

---

## Cross-direction rules
- **Text in images:** image models garble lettering. Generate pages with "illegible handwriting texture" and add the real handwriting and thumbnail words in an editor afterwards.
- **One light source per shot.** It is the series' signature and it keeps image-to-video lighting stable.
- **Mara's red** (`#C8443A`) appears only on things that belong to her (pen, ink, scarf thread). It is the visual thread of the story.
