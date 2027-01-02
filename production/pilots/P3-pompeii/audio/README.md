# P3 Pompeii audio (ElevenLabs)

Generated from `requests_p3.json`. TTS: model eleven_multilingual_v2, voice nPczCjzI2devNBz1zQrb, with-timestamps (mp3_44100_128). SFX: sound-generation, prompt_influence 0.5.

## Files
- TTS (mp3 + `_alignment.json`): P3_01_cold, P3_02_town, P3_03_quake, P3_04_cloud, P3_05_night, P3_06_morning, P3_07_after, P3_08_close
- SFX (mp3): sfx_eruption_boom (5s), sfx_pumice_rain (8s), sfx_surge_roar (6s), sfx_roman_street (8s)

## Characters sent
- TTS `text`: 2818
- SFX `text`: 410
- Total: 3228 (excludes `previous_text` context, which is sent but not synthesized)

12 requests, all succeeded on first attempt; no failures.

- Re-recorded P3_02_town (requests_p3b.json): 304 TTS characters sent, 1 request, succeeded first attempt.

## Shorts narration (requests_sp.json, ElevenLabs eleven_multilingual_v2)
Voice nPczCjzI2devNBz1zQrb; settings stability 0.5, similarity 0.8, style 0.3, speaker boost on.

| File | Alignment | Characters sent |
|---|---|---|
| SP1_01.mp3 | SP1_01_alignment.json | 493 |
| SP2_01.mp3 | SP2_01_alignment.json | 584 |
| SP3_01.mp3 | SP3_01_alignment.json | 642 |

Total characters: 1,719.
- SP2_01 re-recorded (requests_sp2b.json, eleven_multilingual_v2); 634 characters sent.
