# A1 animated pilot: production cost and throughput options

Prepared 2026-11-29. **No sign-ups, purchases or trials were made.**

**How prices were checked.** Vendor sites were not reachable from this session. WebFetch of elevenlabs.io failed with ENOTFOUND, and
only YouTube, i.ytimg.com and vidIQ are allowed by the network. Every price below therefore comes from **web-search summaries**
(observed 2026-11-29) that cite the URL shown. Several of those sources are third-party or affiliate blogs. Each price carries a
status label:

- `[S-official]`: the snippet came from the vendor's own page.
- `[S-3p]`: the snippet came from a third-party page.
- `[UNVERIFIED]`: no source found this session; the figure is from memory.

**The owner must re-check the vendor's pricing and terms pages before paying.**

**Budget rule (CLAUDE.md).** The unlocked budget today is **$100**. The $250 and $500 tiers are *hypothetical* and need about 7.5K and
about 20K genuine subscribers respectively (+$20 per 1K) before any of that money can be committed.

## 1. Unit prices

| Item | Price | Commercial rights | Source (observed 2026-11-29) |
|---|---|---|---|
| ElevenLabs Free | $0 | **None.** The help centre is quoted as saying the free plan "cannot be used for any commercial purpose". | [S-3p] https://bigvu.tv/blog/elevenlabs-pricing-2026-plans-credits-commercial-rights-api-costs/ |
| ElevenLabs Starter | $6/mo, 30,000 credits | Commercial licence included | [S-official] https://elevenlabs.io/de/pricing (snippet) |
| ElevenLabs Creator | $22/mo, 121,000 credits ($11 first month) | Commercial licence; professional voice clone | [S-official] same page |
| ElevenLabs promo | "First month for $1… ends December 1" (agents page; may not apply to TTS plans) | n/a | [S-official] https://elevenlabs.io/pricing/agents |
| Credits per character | about 1 credit per character on standard models (lower on Flash) | n/a | [UNVERIFIED] |
| Midjourney | Basic $10, Standard $30, Pro $60, Mega $120 per month; about 20% off annually | Paid plans include commercial use. Companies with more than $1M revenue need Pro or Mega. One blog's claim of an attribution rule on Basic/Standard is unconfirmed. | [S-official] https://docs.midjourney.com/docs/plans ; [S-3p] https://eesel.ai/blog/midjourney-pricing |
| Flux via fal.ai | FLUX.1 schnell $0.003/MP; dev $0.025/MP, rounded up to whole megapixels (a 1920×1080 frame is 2.07 MP, billed as **3 MP**: $0.009 or $0.075) | Schnell weights are Apache-2.0; dev outputs via the fal API are commercially usable per fal [UNVERIFIED: check the model card] | [S-official] https://fal.ai/models/fal-ai/flux/schnell ; https://fal.ai/models/fal-ai/flux/krea |
| Leonardo | Free (150 tokens/day), Essential $12, Premium $30, Ultimate $60 | Paid plans give ownership. **Sources conflict on the free tier** (free outputs are public). | [S-3p] https://eesel.ai/blog/leonardo-ai-pricing ; https://dev.to/techsifted/leonardo-ai-pricing-2026-free-credits-paid-plans-and-api-costs-16a2 |
| Ideogram | Free about 10 images/day; paid $8/$20/$40 (other sources say from $15) | **Disputed** (some say Pro only). Free outputs are public. | [S-3p] https://fluxnote.io/guides/ideogram-pricing-guide-2026 ; https://www.costbench.com/compare/ideogram-vs-leonardo-ai/ |
| Kling (app) | Free 66 credits/day (watermark, 5-second clips); Standard $6.99 first month, then $8.80/mo for 660 credits; Premier about $92 for 8,000. VIDEO 3.0: 6 credits/s at 720p, 8 credits/s at 1080p (silent). | Free tier is watermarked; commercial use on paid plans [UNVERIFIED] | [S-3p] https://eesel.ai/blog/kling-ai-pricing ; https://magichour.ai/blog/kling-ai-pricing |
| Kling 2.5 Turbo Pro via fal/Replicate API | **$0.07 per second of output** ($0.35 per 5-second clip) | Per fal terms [UNVERIFIED] | [S-3p] same eesel.ai page |
| Hailuo 2.3 Fast (MiniMax API) | $0.0317/s at 720p (listing dated May 2026); consumer plans $7.99–$199.99/mo | [UNVERIFIED] | [S-3p] https://akool.com/blog-posts/minimax-hailuo-2-3-cost-guide ; https://www.aiarty.com/ai-video-generator/hailuo-ai-pricing.htm |
| Runway | Standard about $15 (625 credits), Pro about $35 (2,250), Max about $95; Gen-4.5 at 12 credits/s (about 52 s/month on Standard). Unlimited closed to new users in June 2026. | Paid plans: commercial [UNVERIFIED] | [S-3p] https://dev.to/techsifted/runway-ml-pricing-2026-gen-3-credits-plan-limits-and-which-tier-is-actually-worth-it-3hmp (dated 2026-09-28) |
| Luma | Plus $30 (10,000 credits, commercial use claimed), Pro $90, Ultra $300 | Plus includes commercial use per one aggregator; **not confirmed** on Luma's own page | [S-3p] https://eesel.ai/blog/luma-ai-pricing ; https://magichour.ai/blog/luma-dream-machine-pricing |
| YouTube Audio Library | $0 | Usable on YouTube; some tracks require attribution | [UNVERIFIED] (studio.youtube.com, needs a channel) |
| Epidemic Sound Creator | $9.99/mo billed annually ($119.88 upfront) or about $17.99 billed monthly; 30-day trial | Monetise one channel per platform; no paid ads or client work | [S-official] https://www.epidemicsound.com/our-plans/personal-subscription/ ; [S-3p] https://photutorial.com/brands/epidemic-sound/oldest/ |
| Artlist Social | $14.99/mo, or $9.99/mo billed annually | One channel per platform | [S-3p] https://www.sirency.com/blog/epidemic-sound-vs-artlist |
| Free TTS: Kokoro-82M / Piper | $0, runs locally | Kokoro weights Apache-2.0; Piper code MIT, but **each voice model has its own licence** (some are non-commercial) | [UNVERIFIED] (from memory; check the model cards) |
| Fiverr 2D animation | Fiverr's guide: average animated explainer project **$211**; animators price per second or per finished minute | Commercial rights are usually a separate paid gig extra on Fiverr [UNVERIFIED] | [S-official] https://www.fiverr.com/resources/guides/costs/2d-animation |
| Freelance 2D (all platforms) | About $300–$2,000/min (Veedyou); $950–$2,500 (ContentBeta); $1,000–$3,000 (Maverickframe). Studios charge $3K–$15K per minute. | Negotiated; specify a full buy-out in writing | [S-3p] https://www.veedyou.com/video-animation-cost/ ; https://www.contentbeta.com/blog/explainer-video-cost/ ; https://maverickframe.com/blog/explainer-video-cost/ |
| Upwork animator rates | Not checked this session | n/a | [UNVERIFIED] |

## 2. Episode model (one 5:00 film; the 0:90 opening scales pro rata at 0.3×)

Assumptions (EST): about 750 words of narration, about 4,500 characters, and 2 takes, so **about 9,000 TTS credits**. About 40 distinct
shots. For image routes: 40 stills × 3 attempts = 120 generations. For image-to-video: half the runtime animated (150 s) × 2 attempts = **300 s**
generated. Everything else (the code-drawn camera moves, grain, edit and captions) is done with Pillow and ffmpeg, which are free.

| Tier (30-day cash) | Stack | Cash per episode | Cash per finished minute | Throughput (EST) | Fixed cost / month |
|---|---|---|---|---|---|
| **(a) $0** | All scenes drawn in code (Pillow), as specified in `opening/shots.csv`; Kokoro TTS or the owner's own voice; YouTube Audio Library music; ffmpeg | **$0** | $0 | **2–3 episodes/week**. The limit is Claude's session time and a human QA pass, about 3–5 hours of owner review a week. Quality ceiling: flat motion graphics. | $0 |
| **(b) $100** (unlocked now) | (a) plus ElevenLabs Creator ($22, or $11 for the first month) for a better emotional voice; Flux schnell stills on fal for texture plates and the thumbnail (120 × $0.009 ≈ **$1.08**); about 20 s of Kling 2.5 via fal for 2–3 hero shots per episode (20 × $0.07 × 2 attempts ≈ **$2.80**); music from the YouTube Audio Library, or Epidemic monthly ($17.99) only if the free library fails QA | **about $4 marginal** plus a share of the subscriptions | about $0.80 marginal, about $5 all-in at 10 episodes/month | 3 episodes/week | $22–$40. Suggested 30-day spend about $50–$60, with about $40 held in reserve. |
| **(c) $250** (needs about 7.5K subs) | (b) plus Midjourney Standard ($30) for a consistent illustrated look; Kling Standard ($8.80) or a larger fal top-up giving about 150 s of i2v per episode (150 × $0.07 × 2 = **$21**); one Fiverr character and style sheet (budget $80–$150 [EST, based on Fiverr's $211 average project]) | about $25 | about $5 | 3 episodes/week | about $80–$100 plus a one-off $80–$150 |
| **(d) $500** (needs about 20K subs) | (c) plus Epidemic annual ($119.88), and either a freelancer to animate the pilot's opening 90 s (about $450–$750 at $300–$500/min, the bottom of the ranges above, [EST]) **or** full i2v at 300 s per episode ($42) | $42 (i2v route) or $450+ (human-animated opening, once only) | about $8.50 (i2v route) | 3/week (i2v route); a human route **cannot** reach 3/week on this budget | about $150 |

## 3. Notes and risks

- **Hand animation by a freelancer is not affordable per episode** at any tier. Even the low end ($300/min) is $1,500 for a 5-minute
  film. Use freelancers only for one-off style or character design.
- Hosted i2v adds motion polish but **does not fix consistency**: a faceless, eyeless character design and code-drawn
  backgrounds keep generated shots consistent with the rest. The "Page Nine" design (no face, the second character never shown) is chosen partly for this.
- Before monetisation, check each tool's licence and enable YouTube's altered or synthetic content disclosure where it applies
  (a realistic synthetic voice may count) [UNVERIFIED: check the current YouTube policy].
- Recommended first test: **tier (a) for the 90-second opening.** Spend money only after a documented strategy and budget allocation
  (CLAUDE.md). If the free TTS fails a blind listen test, the first purchase should be ElevenLabs Starter ($6) or Creator ($11 for the first month).
