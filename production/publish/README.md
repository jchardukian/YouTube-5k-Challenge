# Publishing via the YouTube API (Son of a Story)

Adapted from ReccoDesk's free YouTube Data API v3 workflow.

| Piece | Where |
|---|---|
| Upload script | `production/publish/youtube-upload.mjs` (Node 22, no dependencies) |
| Workflow | `.github/workflows/youtube-upload.yml` (Actions > YouTube upload > Run workflow) |
| Per-video metadata | `production/publish/manifests/<slug>.json` (title, description with chapters, tags, category 27, thumbnail, captions, AI-disclosure flag) |
| Media files | Media-only branches such as `media-p1`. Files over 100 MB are split into `.part-xx` chunks, which the script joins |

## What each upload sets
- Scheduled publish time (`publish_at`, UTC) or private.
- "Made for kids": no.
- **containsSyntheticMedia: true**, always. The script refuses a manifest without it.
- Custom thumbnail (needs a phone-verified channel) and an English caption track (needs the `youtube.force-ssl` scope).

**Not available through the API:** a Short's related-video link. Set it in Studio after the long-form is live.

## Owner setup (once)
1. **Create the channel** (Son of a Story / @SonOfAStory) and phone-verify it.
2. **Get a refresh token for this channel with the same Google Cloud OAuth client ReccoDesk uses.**
   - Sign in as the Son of a Story channel. If it's a Brand Account, pick it on the account chooser.
   - Grant the scopes `https://www.googleapis.com/auth/youtube.upload` and `https://www.googleapis.com/auth/youtube.force-ssl`.
3. **Add three repository secrets** in this repo (Settings > Secrets and variables > Actions): `YOUTUBE_CLIENT_ID`,
   `YOUTUBE_CLIENT_SECRET` and `YOUTUBE_REFRESH_TOKEN`. Never paste them in chat or commit them.
4. **Merge the workflow into `main`.** GitHub only offers "Run workflow" for workflows on the default branch.

## P1 schedule (Central Time; UTC in brackets)
| # | Slug | Publish | Vars |
|---|---|---|---|
| 1 | `p1-v2-longform` | Dec 3, 12:00 pm (`2026-12-03T18:00:00Z`) | — |
| 2 | `p1-v3-xray` | Dec 3, 6:00 pm (`2026-12-04T00:00:00Z`) | `V2_URL=https://youtu.be/<V2 id>` |
| 3 | `p1-v1-microwave` | Dec 5, 12:00 pm (`2026-12-05T18:00:00Z`) | same |
| 4 | `p1-v4-glue` | Dec 7, 12:00 pm (`2026-12-07T18:00:00Z`) | same |

- Run V2 first; its run summary prints the video ID that the three Shorts use.
- Shorts can go to TikTok through Buffer. YouTube itself goes through this workflow, so the AI disclosure is set
  automatically.

## Platform rule (owner, 2026-12-04)
| Platform | What gets posted | How |
|---|---|---|
| **YouTube (Son of a Story)** | Shorts and long-form | This API workflow (`publish-queue` branch) |
| **TikTok (@sonofastory)** | Shorts only, at the same times as YouTube | Buffer (channel `6b12b6ff8541f09ecb427da1`), with `isAiGenerated: true` and video URLs from the media branch |
