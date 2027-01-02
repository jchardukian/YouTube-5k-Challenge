# Painted backgrounds test (2026-11-29, $0)

Method:
- Generator: local SDXL 1.0 + Lightning 4-step (OpenRAIL++), no reference image, 1344x768, about 37 s per plate on CPU. Prompts are in [jobs.json](jobs.json).
- The rigged characters are composited on top, unchanged.

[compare.jpg](compare.jpg), left to right: the code-drawn set, then painted seeds A and B. Top row: Dad's room with Jonah. Bottom row: Mari's front door with Mari.

## Verdict: substantially better; adopt for v4, not v3
- **Better:** the painted rooms have depth, light, props and texture that the code sets lack. The best example is Dad's room A (boxes, sunbeam, wooden floor).
- **Styles mostly don't clash:** flat vector characters over painted plates is a common 2D-film look.
- **Not adopted in v3, for three reasons:**
  1. **Continuity.** Every seed invents a different room. A set must look the same across its 8–10 shots, so each set needs one wide master plate, re-cropped and panned per shot, not one generation per shot.
  2. **Perspective and scale.** The plates have a camera height and a vanishing point. Character size, floor contact and shadows have to be matched per plate. Uncorrected, Jonah looks pasted on.
  3. **Accuracy.** Prompts drift from the story: city skyline instead of a terraced street; daylight instead of 4:45 a.m. blue hour; a pitched porch roof. Each set needs a few seeds and a careful pick.
- **Plan for v4:**
  - One approved master plate per set: Dad's room, Mari's door, office, bedroom, bus.
  - A per-plate floor line and scale table.
  - The rig's lighting (key colour and direction) matched to each plate.
  - The film grade applied over both plate and characters.
