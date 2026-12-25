# A1 character-consistency test v1: SDXL + Lightning + IP-Adapter Plus Face (2026-11-29)

- **Models:** `h94/IP-Adapter` sdxl_models/ip-adapter-plus-face_sdxl_vit-h (Apache-2.0) with its ViT-H image encoder, on top of SDXL 1.0 + SDXL-Lightning (OpenRAIL++). CPU only.
- **Speed:** ~31–34 s per frame. Cost $0.
- **Method:** one reference face per character (`keyframes-local-v1/k2_theo_closeup`, `k3_mara_doorway`), IP-Adapter scale 0.6, seed 21, no cherry-picking.
- **Script:** `production/engine/sdxl_ipadapter_test.py`.

## Result (JUDGMENT)
- **Faces: much better.** Theo is recognisably the same man across t1–t3, and Mara is the same woman across m1–m2. Compare with `keyframes-local-v1`, where Theo changed every frame.
- **Composition: worse.** At 0.6 the reference pose and framing dominate. The hallway profile and the "on the kitchen floor" low point both came out as table close-ups, and m1 shows the woman twice.
- **Clothes drift:** the grey cardigan renders as blue or green.
- **Next settings to try:**
  - IP-Adapter scale 0.35–0.45, with a full-body reference sheet rather than a close-up;
  - clothing colour in a short prompt;
  - for staging, a pose or layout guide via ControlNet (openpose or depth, SDXL; check licences).
- **Still no motion.** Motion is the main open question; see `motion-options.md`.
