# S1 frames v1: "Why You Keep Breaking Promises to Yourself" (2026-11-29)
Free local route: SDXL 1.0 + Lightning (OpenRAIL++) + IP-Adapter Plus Face (Apache-2.0), CPU, ~31–37 s per frame, $0.
- `jonah_reference.png`: the chosen character reference (seed 7 of 3 candidates).
- `o01`–`o07`: the 7 opening shots from `../shotlist.csv` (IP-Adapter scale 0.42, seed 5, no cherry-picking). `thumbnail-a.jpg`: concept A, "STARTING MONDAY".

## Honest read
- **Identity holds.** Jonah is the same young man in every frame, and the sticky-note motif reads instantly. The thumbnail has a strong single focal subject.
- **Staging fails.** o03, o04, o05 and o07 all collapsed into the same front-facing medium portrait: no over-the-shoulder shot, no wide reveal, no lamp switch.
  The amber/blue lighting is weak. o01 and o06 (no character) follow their prompts.
- **Fix before any paid motion test:** pose and layout control (SDXL ControlNet openpose or depth; licence to check), a lower IP scale for wide shots, and shot-specific seeds.
  The start frames matter: image-to-video animates what it is given.
