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
