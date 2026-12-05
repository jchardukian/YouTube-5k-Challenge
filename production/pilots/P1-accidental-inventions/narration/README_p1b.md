# P1b narration takes (V2-V4)

- Voice: ElevenLabs Brian (voice_id nPczCjzI2devNBz1zQrb)
- Model: eleven_multilingual_v2, endpoint /with-timestamps, output mp3_44100_128
- Settings: stability 0.5, similarity_boost 0.8, style 0.3, use_speaker_boost true

| name | characters | success |
|---|---|---|
| v2_01_cold | 306 | yes |
| v2_02_microwave | 524 | yes |
| v2_03_glue | 702 | yes |
| v2_04_xray | 728 | yes |
| v2_05_pacemaker | 690 | yes |
| v2_06_penicillin | 847 | yes |
| v2_07_outro | 161 | yes |
| v3_xray_short | 571 | yes |
| v4_glue_short | 542 | yes |

Total characters sent: 5071 (9 requests, no retries).

## Subscription (tier creator)
| | before | after |
|---|---|---|
| character_count | 90868 | 90868 |
| character_limit | 147826 | 147826 |
| next_character_count_reset_unix | 1796305346 | 1796305346 |

Note: character_count was unchanged after the run despite 5071 characters sent; the usage endpoint may lag, so the "after" reading may not reflect these requests.
