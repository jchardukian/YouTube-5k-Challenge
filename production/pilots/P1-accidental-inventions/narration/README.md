# P1 narration — V1 microwave Short (take v1_brian)

- Voice: Brian (`nPczCjzI2devNBz1zQrb`)
- Model: `eleven_multilingual_v2`
- Settings: stability 0.5, similarity_boost 0.8, style 0.3, use_speaker_boost true
- Endpoint: `/v1/text-to-speech/{voice}/with-timestamps`, output `mp3_44100_128`
- Text length: 673 characters
- Requests: exactly one generation request
- Files: `v1_brian.mp3`, `v1_brian_alignment.json`

## Subscription (tier / character_count / character_limit / next_character_count_reset_unix)

| | tier | character_count | character_limit | next_character_count_reset_unix |
|---|---|---|---|---|
| Before | creator | 90572 | 147826 | 1796305346 |
| After | creator | 90572 | 147826 | 1796305346 |

Note: the "after" reading (also re-checked ~5 s later) showed no change in character_count despite 673 characters generated; the usage counter may lag. Re-check later before relying on the remaining balance.
