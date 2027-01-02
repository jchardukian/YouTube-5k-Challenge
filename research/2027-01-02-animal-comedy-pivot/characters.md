# Recurring dog-character sitcom: follow-up research

Observation date: **2027-01-02 (UTC)**. This follows on from `market.md` and `tools.md` in this folder and does not repeat them.

**Tools used:**
- vidIQ: 3 calls. `vidiq_balance` is free. `tiktok_profile` and `tiktok_profile_videos` cost 5 credits each, so **10 credits spent** (balance 15 → 5).
- About 20 WebSearch queries (standard mode).
- WebFetch was blocked for every host I tried: tiktok.com, webull.com, socialpruf.com, substack.com and higgsfield.ai. Claims from articles below therefore come from **search-result summaries, not the primary pages**.
- Nothing was posted, bought or logged into. The owner's identity was not included in any request.

**Labels:**
- **V:** vidIQ data seen today.
- **R:** reported by press or a vendor; not audited.
- **E:** my own estimate or inference.

---

## 1. @montethegiant (TikTok)

| Field | Value |
|---|---|
| URL | https://www.tiktok.com/@montethegiant |
| Followers | **10.1K (V)** |
| Total likes | **713.1K (V)** |
| Videos | **4 (V)**. Only 2 came back from the public feed. |
| Verified | No (V) |
| Bio | "**Made by @Quick Ad Video**" (V). No bio link. |
| Following | 6 (V) |
| Profile picture | Studio-lit portrait of a black giant schnauzer on a plain grey background, with a blue collar. |

**Visible posts (V):**
- 2026-12-31, 30 s: "Bro got a part-time job and the customers keep coming back…" (#streetfood). 4.0K views, 246 likes, 63 shares.
- 2026-12-28, 16 s: "Bro woke up and chose violence over breakfast". 10.4K views, 341 likes, 42 saves.

### What this suggests (E unless marked)
- **The account is very new and very small.** The oldest visible post is dated 2026-12-28, so it is probably days to weeks old.
- **The airport video was not in the feed vidIQ returned.** The 2 visible posts have 587 likes between them. The other **~712K likes therefore sit on the 2 posts I could not see**, almost certainly led by the airport luggage video.
  - At a typical 5–10% like-to-view ratio, that video probably has roughly **7–14M views (E)**.
  - The follow-on posts got 4–10K views. That is a textbook one-hit spike: roughly 70 likes per follower, and followers did not carry over into views.
- **Real pet or not: unconfirmed, and I lean towards not.**
  - The bio credits an ad-video maker ("Made by @Quick Ad Video"), which reads like a showcase or demo account for an AI ad service rather than a pet owner's account. It is also possible that an owner simply credits the tool they used.
  - The studio-style profile picture is consistent with either a generated image or a professional photo.
  - I could not watch the videos, and nothing I found proves there is real footage.
- **No YouTube or Instagram presence found.** Web search found nothing for "montethegiant" on YouTube or Instagram; results point to "Monty", the 2025 Westminster-winning giant schnauzer, which is a different dog with no connection. I did not spend vidIQ credits on an Instagram lookup. **This is weak evidence**, since search indexes lag behind new accounts.
- **Takeaway: it shows that one premise can go viral. It does not show that a character brand works.** It belongs with the "hit-driven" accounts in market.md §3.

### How the airport video was likely made (E; I did not watch it)
The caption is a meme setup ("Airport employees with your luggage:"), so the joke is visual. **No lip-sync is needed.**

- **The chihuahua carrying and throwing bags is almost certainly text-to-video or image-to-video** from a joint audio-video model (Veo 3.1, Kling 3.x, Seedance 2 or Hailuo class), with sound effects.
  - Motion transfer (Wan-Animate, Viggle) is built around human bodies and fits a quadruped throwing suitcases badly.
- **The schnauzer's "reaction" shot (backwards cap, headphones) is most likely image-to-video** from a single character still: either a generated image, or a real photo edited to add the cap and headphones, then animated into a short reaction.
- **Cheapest reproduction:** 2–3 clips of 6–8 s each plus a caption.
  - About 6–9 generations in total, roughly **$0 on Flow's free tier, or $3–5 through an API** (tools.md §2c).

---

## 2. Do recurring AI animal characters build followings? Examples

| # | Character / account | Type | Growth evidence | Ratios / notes | Outcome |
|---|---|---|---|---|---|
| 1 | **Goldie & Frenchie**, DogPack "dogcast" (Instagram/TikTok) | AI-only, recurring duo, about 8 s Veo 3 clips stitched together | **1M+ followers on Instagram and TikTok within "a few months" (R, The Hustle)**. **1.5B cumulative views (R, DogPack press release, Nov 2026).** Signed with **WME**. One analysis reports +600K followers in 2 weeks (R, SocialPruf via search). | Roughly 1 follower per 1,500 views (E: 1M ÷ 1.5B). The account exists to sell an app: 2M app users (R). | **Strongest proof that the model works.** Deals with Warner Bros. and Simon & Schuster (R). It drew backlash over AI being used in a WB promotion. |
| 2 | **De Patas pelo Mundo** (Fofoquildo the parrot), YouTube PT-BR | AI-only, named cast | 168K subs since 2025-09, +9% subs in 30 days (V, market.md) | Lifetime average 252K views per video (V) | Growing |
| 3 | **Comunidad Viral** (loro Pancho), YouTube ES | AI-only, named character | 300K subs since 2025-12 (V) | 30-day views −58% (V). 486 Shorts made vs 110 public (V) | Growing subs but cooling; signs of mass deletion |
| 4 | **Talk with Taco** (parrot), YouTube | AI-only, recurring | 45.1K subs. Hits of 1.6M and 1.5M (V) | About 1 sub per 300–600 views (E) | **Failure: stopped April 2026** after decaying |
| 5 | **Bandar Apna Dost** (realistic AI monkey plus a Hulk-like character), YouTube IN | AI-only, recurring duo | Reported 2.76M subs and 2.07B views; about $4.25M/yr estimated (R, Kapwing/SocialBlade, late 2025). Later 3.95M subs (R). | — | **Failure under policy:** 619 → 93 videos and 2.23B views lost in one month, linked to YouTube's AI monetisation enforcement (R, BuzzInContent) |
| 6 | **Gangsta Cat & Dawg**, TikTok | AI-only, recurring duo | 39K followers, 234 videos (V, market.md) | Median 11.5K views | Modest: recurring characters alone did not lift it |
| 7 | **CatGPT** (Cat Goetze), Instagram/TikTok | Human creator and brand, AI-themed | 400K followers (early 2025) → **1.4M+ (R, Axios, 2026-09-08)** | — | Took an equity stake in her management company (Smooth Media) |
| 8 | **Hammy & Olivia** (real corgis, human-voiced skits) | Real pets, pre-AI "dog sitcom" benchmark | **6.92M YouTube subs, 3.9B views, 1,678 videos (R, vidIQ stats page)**. Launched 2020-06-13. 14M+ followers across platforms (R). | About 1 sub per 565 views (E) | Full-time creator. Book (*Barkcuterie*), brand deals, talent agency (mn2s). **This is the real ceiling for a recurring dog cast.** |
| 9 | **@montethegiant** | Probably AI (see §1) | 10.1K followers from one hit (V) | Follow-up posts got 4–10K views | Too early to judge; looks like a one-hit spike |
| 10 | **@chewy.thechihuahua** (real dog plus AI lip-sync) | Real pet + AI hybrid | 122.5K followers, median 16K views (V, market.md) | Hits are about 23× the median | Copies a template; does not work as a character brand |

**Reading the table:**
- Recurring characters **can** convert viewers into followers, but only when the characters have a specific format and voice (Goldie & Frenchie, Hammy & Olivia).
- Both of those leaders post **dialogue-driven** comedy with a fixed voice per character.
- Character accounts that simply repeat one bit decay in 3–6 months (Taco, Comunidad Viral).
- Mass-produced character content gets hit by enforcement (Bandar Apna Dost).
- **Survivorship bias:** every growth figure above comes from press coverage or outlier tools. I found no base rate for character accounts that failed quietly.
- **Subscriber-to-view ratio:** I could not measure it cleanly for AI-only YouTube character channels with today's credits. The E ratios above are crude.

---

## 3. Keeping the character consistent across hundreds of videos

| Tool | Character reference mechanism | Native dialogue in the same pass? | Cost (3P unless noted) | Evidence |
|---|---|---|---|---|
| **Veo 3.1 "Ingredients to Video"** (Flow, Gemini API, Vertex, fal) | Up to **3 reference images** (R, Hedra and Atlas docs); `reference_images` in the API; 9:16 supported | **Yes** (R, Atlas) | fal: about $3.20 per 8 s at 1080p (full Veo 3.1). vidIQ: Veo 3.1 Fast or full with up to 3 ingredients at **8 s only** (V, tool schema). **Lite has no reference images** (tools.md). | Google blog: https://blog.google/innovation-and-ai/technology/ai/veo-3-1-ingredients-to-video/ |
| **Kling 3.x Elements / Omni** | Up to 4 reference images bound as an "Element"; **can also bind a ≥3 s voice sample** for audio consistency (R, Kling guide) | Yes | About 12 credits/s at 1080p or 9/s at 720p with audio; Elements via API about $0.01–0.015 per element (R) | https://kling.ai/quickstart/klingai-video-3-model-user-guide |
| **Seedance 2.0 / 2.x** | **Up to 9 images, 3 video clips and 3 audio clips** (V, ByteDance launch page); audio references drive voice and lip-sync | Yes, with multi-shot cuts up to 15 s | About $0.18–0.19/s at 720p (tools.md) | https://seed.bytedance.com/en/blog/official-launch-of-seedance-2-0 |
| **MiniMax H3** (vidIQ default) | Up to 9 ingredient images (V, vidIQ schema) | Yes | 48 credits per 8 s at 768p on vidIQ; about $0.08/s via API (tools.md) | — |
| **Higgsfield Soul ID** | Trains an identity on **images only**. To use it in video you export a "Reference Element" into Seedance or Kling. Each Soul model needs its own training. | Only through the downstream model | Subscription (tools.md: $15–59/mo, conflicting) | Vendor pages; media.io notes drift in profile views, motion blur and occlusion |
| **Wan 2.2 LoRA** (open) | Train a LoRA on 20–40 stills of the dog | **No native audio** | GPU time only (tools.md: this container has no GPU; Modal's free credits untested) | No dog-specific drift evidence found |
| **Runway references** | Reference images in Gen-4 | Audio unclear | About $1.15 per 8 s (tools.md) | — |

**Evidence of drift (R and E):**
- Vendor guides themselves say identity drifts with profile angles, motion blur, expression changes and occlusion (media.io on Soul ID).
- Reference tools keep **coat colour and silhouette** better than fine details: beard shape, eye colour, exact markings, and accessory logos.

**Breed choice matters for consistency (E):**
- **Dark or solid coats with a strong silhouette are easy to keep consistent:** black schnauzer, pug, Frenchie, golden retriever.
- **Irregular markings drift visibly:** merles, brindles, piebald spots.

**Practical answer:**
- Hundreds of consistent episodes is feasible if the setup is controlled:
  - One locked "character sheet" of 3–9 stills: front, three-quarter and side views, plus 2 expressions.
  - Fixed wardrobe, such as a signature cap or collar. Accessories help recognition and hide drift.
  - Image-to-video from an approved start frame for every shot, rather than pure text-to-video.
- **With free or near-free tools this is harder.** Flow's free tier gives Veo 3.1 Lite, which has **no reference images**, so consistency there depends on generating a start frame from the character sheet each time (Nano Banana or a similar image editor) and then image-to-video. That works, but adds a step.

---

## 4. Keeping the voice consistent, and lip-sync on dogs

**Native model audio changes the voice from clip to clip.** One practitioner report says Veo 3.1 has "no voice consistency across generations, even with a fixed seed" (R, ndurner substack, via search).
- **Kling Elements voice binding** and **Seedance audio references** are the current in-model fixes. Both accept an audio sample, so an ElevenLabs line can be fed in as the reference.

**The usual workflow for recurring characters (R: invideo, ElevenLabs, a Higgsfield creator blog):**
1. Generate the clip with native audio. The model animates the mouth, and its audio serves only as a guide track.
2. Produce each line in ElevenLabs from the character's saved voice. Voice Design or a fixed voice ID gives the same voice every time.
3. **Mute the native voice** and lay the ElevenLabs line over it, nudging the timing.
4. Keep talking shots at 6–7 s or less, with one speaker per clip (R, invideo).
- Alternatively, use an audio-conditioned model (Seedance reference audio, Kling bound voice, LTX audio-to-video) so the mouth is generated to match the fixed voice.

**Lip-sync on dogs:**
- **Post-hoc lip-sync tools mostly fail on snouts.**
  - Kling's own guide says its Lip Sync is for human faces and not animals (R).
  - A Higgsfield creator reports that face-detection lip-sync fails on "a snout or a beak" and that generative lip-sync was needed instead (R).
  - A D-ID user and a developer report that Wav2Lip and D-ID do not detect animal faces (R).
  - Hedra: reports conflict. One tester calls its animal mouth movement "minimal"; a mascot guide calls it "significantly less reliable with non-human characters" (R).
  - Sync Labs' lipsync-2-pro and sync-3 claim to work on "any video". **I found no independent dog test.**
- **Conclusion: generate the dog's mouth movement in the video model (native audio or audio-conditioned), and treat separate lip-sync as a fallback that needs its own test.**
- For a real-pet hybrid, the common cheap trick is a face filter or AI mouth overlay on real footage (the traffic-stop accounts in market.md).

---

## 5. Revenue beyond ads for character brands

| Revenue line | Evidence |
|---|---|
| **Talent agency, licensing and TV** | Goldie & Frenchie signed with WME, which plans to expand into television, brands, licensing, merchandise and philanthropy (R, The Hustle). |
| **Brand integrations** | Goldie & Frenchie: Warner Bros. film tie-in episode and Simon & Schuster (R). Hammy & Olivia: 8 listed brand partners (R). |
| **Tool-vendor sponsorship** | @zoroquest posts with #higgsfieldpartner; Oraku and Viggle credits appear in captions (V, market.md). **This is the most realistic early deal for an AI character account.** |
| **Books and merch** | Hammy & Olivia's *Barkcuterie* book (Quarto) (R). Real-pet brands (Doug the Pug, etc.) sell merch, but **I found no reported merch revenue for an AI-only animal character.** |
| **Owning the app or business the character promotes** | DogPack's characters drove about 2M app users (R). The character is marketing for a product. |
| **Management equity** | CatGPT received an equity stake from Smooth Media (R, Axios). |
| **Compilations and long-form** | Compilation farms exist (@dogsvideo25, 7-minute compilations, market.md), and Hammy & Olivia upload long-form. Long-form compilations count toward YPP's 8,000 watch-hour path, which **may be easier than 20M Shorts views in 90 days** (E). |
| **Ad revenue (caution)** | Bandar Apna Dost was estimated at about $4.25M/yr, then cut from 619 to 93 videos under enforcement (R). Ads on AI-only animal content carry platform risk. |

**Verdict on revenue (E):**
- A distinctive, original character with a fixed voice and some human authorship has licensing and sponsorship routes that random-animal accounts lack.
- Realistic early revenue is tool-vendor and pet-brand sponsorships once an account has roughly 50–100K+ followers. Merch and licensing come only at the Goldie & Frenchie scale (1M+ followers).

---

## 6. What this means for the sitcom plan (E)

1. **Evidence that a character approach works exists, but it is concentrated.** One AI duo (Goldie & Frenchie) and one real-pet duo (Hammy & Olivia) show the ceiling. Most recurring-character accounts sit at 10–50K followers, or decay.
2. **The reference video (@montethegiant) is a one-hit spike**, not a brand: 10.1K followers and 4–10K views on follow-up posts. It may be an ad-studio demo account.
3. **The technical plan:**
   - A character sheet of 3–9 stills.
   - Image-to-video with a reference-capable model (Kling Elements, Seedance or H3 via ingredients; Veo 3.1 Fast or full ingredients for hero shots).
   - Native audio only for the mouth, then replaced with fixed ElevenLabs voices.
   - No post-hoc dog lip-sync unless a test passes.
4. **Cheap test to run next:** once the owner approves spend, 3 clips of the same character in 3 scenes with the same voice.
   - Measure identity drift (beard, eyes, coat) and voice match.
   - The vidIQ balance is **5 credits**, not enough; 150 credits renew on 2027-01-06.
   - The manual alternative: Flow free tier (Lite, start-frame route), at $0.

## Sources (all seen 2027-01-02 through search or vidIQ)
- vidIQ tiktok_profile and tiktok_profile_videos for @montethegiant (V)
- The Hustle: https://thehustle.co/news/how-mans-best-friend-became-mans-favorite-podcaster
- DogPack press release: https://www.webull.com/news/15866099234413568 and https://prnewswire.com/news-releases/goldie--frenchie-ubertreffen-1-5-milliarden-aufrufe-und-avancieren-zu-zwei-der-weltweit-beliebtesten-ki-charaktere-302927551.html
- GovTech on WME: https://www.govtech.com/question-of-the-day/how-much-do-people-love-this-podcast-hosted-by-ai-dogs
- SocialPruf on DogPack: https://socialpruf.com/blog/dogpack
- Axios on CatGPT: https://axios.com/2026/09/08/catgpt-cat-goetze-smooth-media
- Hammy & Olivia: https://vidiq.com/youtube-stats/channel/@hammyandolivia/ , https://tubefilter.com/2022/05/18/creators-on-the-rise-hammy-olivia/ , https://www.quarto.com/books/9781631069284/Barkcuterie
- Bandar Apna Dost: https://www.ibtimes.com/indian-ai-monkey-channel-bandar-apna-dost-pulls-425m-ai-slop-floods-youtube-3793922 , https://www.buzzincontent.com/news/bandar-apna-dost-youtube-videos-removed-ai-monetisation-rules-appeal-12961968
- Kapwing on Bigfoot: https://www.kapwing.com/resources/what-it-takes-to-make-viral-ai-video-content-we-asked-bigfoot/
- Veo 3.1: https://blog.google/innovation-and-ai/technology/ai/veo-3-1-ingredients-to-video/ , https://developers.googleblog.com/en/introducing-veo-3-1-and-new-creative-capabilities-in-the-gemini-api/ , https://fal.ai/models/fal-ai/veo3.1/reference-to-video , https://www.atlascloud.ai/models/google/veo3.1/reference-to-video
- Kling: https://kling.ai/quickstart/klingai-video-3-model-user-guide , https://www.datacamp.com/tutorial/kling-3-0 , https://www.atlascloud.ai/blog/guides/kling-ai-lip-sync , https://kling.ai/topics/make-pet-talk-ai
- Seedance: https://seed.bytedance.com/en/blog/official-launch-of-seedance-2-0 , https://help.scenario.com/articles/7140699840-seedance-2-0-the-complete-guide , https://lumalabs.ai/learning-center/articles/seedance-2.0-complete-guide
- Higgsfield Soul ID and drift: https://higgsfield.ai/@curtisgray/blogs/how-to-keep-a-character-consistent-across-ai-video-higgsfield-guide-2026 , https://www.media.io/video-tips/soul-id-character-consistency.html
- Voice and lip-sync: https://ndurner.substack.com/p/google-veo-31 , https://invideo.io/faq/elevenlabs-vs-built-in-ai-video-voices-which-is-better/ , https://higgsfield.ai/@onceuponahighshow/blogs/lip-sync-for-cartoon-animals-what-worked-and-what-didn-t , https://labmarcel.substack.com/p/the-complete-guide-to-mascot-lipsync , https://sync.so/docs/tutorials/text-to-speech-lipsync , https://dev.to/ammar_288/eye-blinking-and-lip-sync-for-animal-images-using-ai-in-python-55ch , https://www.tomsguide.com/ai/ai-image-video/lip-sync-battle-i-put-3-leading-ai-video-tools-to-the-test
