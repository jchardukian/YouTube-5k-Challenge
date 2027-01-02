# P2 Short A demo audio (ElevenLabs)

TTS: model `eleven_multilingual_v2`, `mp3_44100_128`, `/with-timestamps` (alignment saved as `*_alignment.json`). No voice fallback was needed (all voices returned 200).

| File | Voice ID | Settings | Chars |
|---|---|---|---|
| sA_narr.mp3 | nPczCjzI2devNBz1zQrb | stability 0.5, similarity 0.8, style 0.3, speaker boost | 564 |
| sA_lookout.mp3 | JBFqnCBsd6RMkjVDRZzb | stability 0.3, similarity 0.8, style 0.7, speaker boost | 21 |
| sA_officer.mp3 | onwK4e9ZLuTAKqWW03F9 | same as lookout | 17 |

Sound effects (`/v1/sound-generation`, prompt_influence 0.5):

| File | Duration | Chars |
|---|---|---|
| sfx_bell.mp3 | 3.0 s | 83 |
| sfx_telegraph.mp3 | 2.5 s | 80 |
| sfx_cries.mp3 | 7.0 s | 114 |

Total characters sent: 879 (TTS 602, SFX 277). 6 generation requests.

## Production audio (requests_p2.json)

TTS: `eleven_multilingual_v2`, `mp3_44100_128`, `/with-timestamps`, voice nPczCjzI2devNBz1zQrb, stability 0.5, similarity 0.8, style 0.3, speaker boost; `previous_text` passed within L1_ and SA_ groups. Alignment saved as `*_alignment.json`.

Files: L1_01_cold, L1_02_dry, L1_03_iceberg_a, L1_04_iceberg_b, L1_05_flooding, L1_06_boats, L1_07_final, L1_08_dawn, SA_01, SA_02, SB_01, SM_01 (each `.mp3` + `_alignment.json`).
SFX (`/v1/sound-generation`, prompt_influence 0.5): sfx_groan_rush.mp3 (3.5 s), sfx_boatdeck_steam.mp3 (8 s), sfx_ship_break.mp3 (6 s), sfx_deep_ambience.mp3 (8 s).

Total characters sent: 5,305 (TTS 4,908, SFX 397). 16 generation requests, no failures.

## Spin-off Shorts narration (ElevenLabs, requests_s2.json)

- `SL_01.mp3` + `SL_01_alignment.json` (548 characters)
- `SR_01.mp3` + `SR_01_alignment.json` (603 characters)

Model `eleven_multilingual_v2`, voice `nPczCjzI2devNBz1zQrb`. Total characters sent: 1,151.
