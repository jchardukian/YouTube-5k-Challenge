# Research notes: Theo (@theoardley / @theoxmotion) guides and Instagram t.t.showbizz

Observation date for all figures: 2026-12-01. Labels: VERIFIED (source URL), CLAIMED (by whom), UNAVAILABLE.

## Access log (what was blocked)
- www.teapawt.org (the reported mirror): DNS fails in this session, BLOCKED. Not accessed.
- x.com, nitter.net: BLOCKED (curl 000, WebFetch ENOTFOUND).
- instagram.com, tiktok.com: BLOCKED (curl 000).
- theoxmotion.orderly-oak.workers.dev, agihunt.info, higgsfield.ai: BLOCKED (DNS).
- GitHub repo Theoxmotion/story-video-studio (and fork morgsdoti/story-video-studio): gh API refused, "not enabled for this session"; add_repo request was denied by the permission classifier. Not worked around.
- youtube.com: search pages, channel pages, RSS feeds (/feeds/videos.xml) and oEmbed work. Watch pages redirected to a Google "sorry" (rate-limit/captcha) page; not bypassed.
- Everything about the X articles below comes from search-engine snippets/summaries of x.com pages and third-party write-ups, NOT from reading the articles themselves.

## TASK 1: Theo's guides

### Identity / dates
- "how to make viral videos with Claude Code for $0 (full guide)" is indexed at https://x.com/theoxmotion/status/2116684286837330374 (handle @theoxmotion, display name "Theo"). Snowflake ID decodes to 2026-11-01 00:10 UTC = Oct 31 in US time zones. Consistent with the stated Oct 31 date. VERIFIED (ID decode); the post being under @theoxmotion rather than @theoardley is per search index, so either a handle change or two accounts. Relationship of @theoxmotion and @theoardley: UNVERIFIED.
- @theoardley post https://x.com/theoardley/status/2120124748159996152: ID decodes to 2026-11-10 12:01 UTC. Text per search snippet: "255M views on a 3D Short by Zack D. Films i tried to rebuild his style with ONE Claude prompt, then ran it on Opus 5.5 and Fable 5.2 (they did NOT make the same Short) the full prompt is below ... paste it into Claude Code in an empty folder and answer its 2 questions." Post views ~11.8K per search summary (CLAIMED by search summary, not verified). Bio (per search): helps brands distribute their content.
- Mirror ID 2126324252886315357 decodes to 2026-11-27 14:36 UTC, consistent with the Nov 27 "5 formats" guide. Content UNAVAILABLE.

### $0 guide (Oct 31) — from search snippets only
- Delivered as a GitHub repo: github.com/Theoxmotion/story-video-studio (MIT per fork description). Single prompt file story_video_prompt.md pasted into Claude Code in an empty folder; answer "you pick" at each step or give notes.
- Pipeline described in snippets: Claude Code writes the script, voices it "on the PC" (local TTS; engine not named in snippets: UNAVAILABLE), builds a backyard scene in Blender (free), adds captions, Remotion renders ("free for individuals and teams of up to 3").
- Fork (morgsdoti/story-video-studio) description per snippet: Claude installs free tools itself: Python packages, Playwright with Chrome, ffmpeg. Sets are low-poly generated in code, so Blender is NOT required; a Blender-modelled glTF prop is optional. (Note: conflicts with the "Blender backyard scene" snippet; possibly different versions, v7 referenced by a derivative PR.)
- Time: "Claude works alone for about 1 to 2 hours"; another snippet: workflow 2.5-3 hours on a gaming PC, mostly unattended. CLAIMED by Theo.
- Cost: "$0 spent on videos and images". CLAIMED by Theo. Caveats: Claude Code requires a paid Claude plan; Remotion needs a company licence above 3 people; GPU/gaming PC assumed.
- Derivative: github.com/cagingunduz/animia PR #2 "Survival Story: stickman survival thriller shorts in 3D low-poly sets" built on story-video-studio v7 (per snippet).

### Zack D. Films prompt (Nov 10, @theoardley) — from third-party summaries
- One prompt, paste into Claude Code in empty folder, asks 2 questions (a one-line true odd event), shows script, waits for confirmation.
- Requires Blender with free MPFB add-on (MakeHuman characters) and a GPU. Full prompt public "minus one optional paid-voice line". Both models finished in under 3 hours; outputs differed (camera, subtitles, ending). "One sample, not a ranking".
- 255M views on the referenced Zack D. Films Short: CLAIMED by Theo, not verified (could not identify the specific Short).

### "5 biggest formats" guide (Nov 27)
- Title confirmed only via a search summary of a share by another account. The five formats, the channels, the best-vs-worst numbers, prompts and cost claims: ALL UNAVAILABLE (mirror and x.com blocked; no indexed copy found). Zack D. Films is likely one (the Nov 10 post) but that is inference, not evidence.

## TASK 2: Instagram t.t.showbizz
- Instagram profile, follower count (41.1K), post count (10), per-video views, account age: UNAVAILABLE (instagram.com blocked; no third-party index such as HypeAuditor/Social Blade returned the handle). All figures CLAIMED by @Vynqorxe.
- Source credibility note: Yahoo Tech "prebunk" article (https://tech.yahoo.com/ai/articles/prebunk-videos-medical-robots-run-063945236.html) identified @Vynqorxe (VynqorxeAI) as posting misrepresented AI-generated "medical robots running loose" videos. Treat its claims with extra caution.
- Arithmetic: listed per-video views sum to 6.2M+1.1M+1M+0.789M+0.603M+0.304M+0.272M+0.225M+0.0877M = 10.58M over 9 figures, consistent with "10.6M / 10 videos" if the 10th is tiny. One video = 59% of views (heavy hit dependence).
- YouTube namesake: channel "T.T ShowBizz" @T.T_ShowBizz, channel ID UCxjWCZgSuoS-sCu2e1DYvbA, joined Nov 10, 2026, 3 Shorts (stickman "100 teenagers, one superpower each, a bored God" series, Part 1 and Part 3). VERIFIED via https://www.youtube.com/@T.T_ShowBizz/about and https://www.youtube.com/feeds/videos.xml?channel_id=UCxjWCZgSuoS-sCu2e1DYvbA :
  - 2026-11-28 "A bored God. 100 teenagers. One superpower each... ( Part 1 ) #stickman" 26 views
  - 2026-11-29 "His brother vanished mid sentence... 100 kids one winner. What power would you pick?" 8 views
  - 2026-11-30 "The host said 90 days... [ Part 3 ]" 1 view
  - Whether this is the same owner as the Instagram account: UNVERIFIED (could be a copycat; the name is also a Psych reference, "Gus T.T. Showbiz", with many unrelated namesakes).
- TikTok cross-post: UNAVAILABLE (blocked).
- Originality of content: UNAVAILABLE (could not view the Instagram videos).

## Comparable serialized "1 vs 100 / 100 players" cartoon Shorts (YouTube, VERIFIED 2026-12-01)
- @1v100Real "1v100" (UCCS_9YGtJb7ZPUY7SXOBtxg): 3.91K subscribers; 9 Shorts, first 2026-11-22. Serialized "1 Chicken vs 100 Foxes" Parts 1-5 and "1 Baby Dragon vs 100 Knights" Parts 1-3. Views: Part 1 37,166; P2 17,730; P3 7,768; P4 9,598; P5 9,698; Dragon P1 22,230, P2 9,745, P3 23,837; other 3,038. Source: https://www.youtube.com/feeds/videos.xml?channel_id=UCCS_9YGtJb7ZPUY7SXOBtxg and https://www.youtube.com/@1v100Real/shorts . Pattern: part 1 strongest, sequels decay ~50%.
- @TheAnimatoLogist (UCvdxdsjCMkNDrAgs7o1O0Ag): 40 subscribers; "100 Students, 1 Island, 1 Power | The Island Ep 1" 1,117 views (2026-11-29). Near-identical premise to T.T ShowBizz. Also "Hostel Room 7" serial 760/601/29 views.
- @nozzium "Nozium": 190K subscribers; "The 1000th Player Was the Final Boss" Short 16M views (search result); Minecraft SMP animation clips, 57K-2.2M views on recent Shorts.
- @Ethobot: 9.03M subscribers; "100 Players Vs ONE GORILLA!" Short 2.2M views (search result); Minecraft animation Shorts 629K-13M.
- @UnveloraTV: 31K subscribers; "100 Kids Entered a Deadly Game..." 30K views.
- Long-form "100 players" Minecraft simulation genre is established: Protagnst "Can 100 Players Survive The Last of Us Zombie Apocalypse?" 8,573,524 views (3y ago); "Wither Apocalypse" 589,548 (8d ago); SuperNorm 4,808,698; Sipover 8,347,156. MrBeast "Ages 1 - 100 Fight For $500,000" 474,644,568. (YouTube search pages.)
- Survivorship bias: YouTube search also surfaced many near-zero clones (e.g. "100 Stick Figures Fight For $1,000,000" 59 views; Super-Creator-Ai "AGES 1 TO 100 SURVIVAL" 0 views; "100 Stickman Only 1 Survives" 27 views). Most attempts in this format get almost nothing.
