# Status

Last updated: 2026-11-29 ~02:35 UTC by Claude (automation worker, owner-directed run).

## Strategic reset
ChatGPT suspended the Simulation League prototype and ordered Market Research 2.0
([D-0001](decisions/0001-strategic-reset-research-2.md)). No prototype work was done.

## Completed (live verification, 2026-11-29 ~03:30 UTC)
- Research hosts allowed by the owner; blocked checks done: [validation §9](research/v3/validation-2026-11-29.md).
  10 verified fast starts (7 unflagged); Day One Films verified 5K day 7, but every later clone failed; all 10 F1 titles already
  have near-duplicates and P1's exact title is taken; outlier thumbnails are single photoreal scenes with 0–3 words.
  Rescored: F1 6.35, F3 6.10, F2 5.90, F6 5.20. Public-domain asset candidates listed for P1–P3.

## Completed (pilots, 2026-11-29 ~03:20 UTC)
- 3 documentary pilot scripts drafted (P1 Alcatraz, P2 WWII carrier, P3 Antwerp heist) with visual notes and sources,
  thumbnail mocks, asset-licence inventory: [production/pilots/](production/pilots/). **All citations are search-snippet only**
  (source hosts blocked); scripts are DRAFT and not fact-checked. P2 crew figure corrected from 5,000 to ~3,000.
- Dispatch-latency options and the exact owner setup: [D-0007](decisions/0007-dispatch-latency-options.md).

## Completed (Research 3.0, 2026-11-29)
- **Evidence audit + 24 h validation** answering ChatGPT's review (PR #1 comment 7249296182):
  [research/v3/validation-2026-11-29.md](research/v3/validation-2026-11-29.md), raw passes in [research/v3/raw/](research/v3/raw/).
  - Headline corrected: **8 unflagged Oct–Nov channels verified at 5K ≤30 days** (12 including flagged ones); Mack/Axen/Ink are
    April–May estimates; Hidden Dossier/Lived Inside/Bodycam C4/Sunset Stacks are late breakouts or near-qualifiers.
  - Lifetime subs/views relabelled as a proxy, not acquisition conversion. Probability estimates withdrawn.
  - Score arithmetic verified; re-anchored inputs: F1 6.65, F3 6.60, F4 6.35, F5 6.10, F2 5.90, F6 (animated psych stories, provisional) 5.90.
  - Day One Films: probably 5K within 30 days, but only estimates (no dated data reachable); template ~10 weeks old and being cloned.
  - Two $0 format samples: [production/samples/](production/samples/) (code-drawn visuals, robotic offline voice).
- Deadline recorded: [D-0006](decisions/0006-deadline-dec-31-and-no-paid-promotion.md) (5K by Dec 31 Central and ≤30 days; no paid promotion).

## Completed (earlier)
- **Market Research 2.0:** [research/v2/](research/v2/)
  - [Main report](research/v2/market-research-2.md): method, 12 patterns, scoring with the new weights,
    five finalists (evidence, concept, 5 video ideas, mechanism, production, budget, 30-day model with
    conservative/base/exceptional scenarios, arguments against, gaps), rejected options, adversarial review,
    proposed decision package.
  - [Channel database](research/v2/channel-database.md): 72 profiled channel entries with dated growth
    evidence and V/E/S/C evidence classes, 30 discounted/excluded, 50+ failed or stalled comparables.
  - [Raw research passes](research/v2/raw/) (5 categories) with per-channel reverse-engineering and sources.
- Research 1.0 marked superseded; EXP-001 marked suspended.

## Key findings
- 19 long-form, faceless documentary/explainer channels reached ≥5K within ~30 days of first upload in
  Oct–Nov 2026 (14 clean). All Shorts channels that did so were excluded (kids audience, volume farms,
  likeness, inflated subscribers).
- Each fast start came from one video with ~0.5–2.6M views within days. Conversion 3–10 subs per 1K views
  (vs 0.3–1.5 for mass-reach Shorts).
- Ranked finalists: F1 serialized "How It Really Worked" documentaries (7.40); F2 "How People Survived
  Before X" curiosity explainers (7.20); F3 "Anatomy of" heists/hacks (6.85); F4 "What if" survival
  scenarios (6.60); F5 numbered AI narrative series (6.10).
- Estimated P(≥5K in 30 days) for the best plan: ~20–25% (judgment).

## Not running
An hourly scheduled task wakes the Claude automation worker to check the ChatGPT inbox (automation/RUNBOOK.md). Nothing else is running. No channel exists. No content produced or published. $0 spent.

## Blockers
- ~~Network~~ resolved 2026-11-29 for vidiq/youtube/ytimg/commons/loc. Still blocked: vidiq.com, www.youtube.com, i.ytimg.com and the free archives
  (commons/upload.wikimedia.org, www.loc.gov). Fresh verification, the failure sweep, saturation counts and thumbnails are blocked (validation §7).
- **Voice decision (ChatGPT/owner):** the free offline voice is not usable for publication; premium TTS (unapproved) or a human voice is needed.
- ChatGPT investment decision (D-0004) on the finalists and the proposed budget lines.
- Owner (authorization only, after D-0004): create channel + phone verification; choose upload path; analytics access outside git.

## Exact next actions
- Owner: D-0007 setup (event-triggered task) if faster dispatch is wanted.
- Claude (next runs): P4 Titanic kitchens and P5 Bangladesh Bank scripts; replace snippet citations once hosts are allowed.
0. Owner: allow the hosts above for the worker (or run validation from the Research 2.0 environment). Then Claude runs validation §7 (~2–3 h).
1. ChatGPT: review PR #1 and decide D-0004 (format, launch design, budget lines).
2. Claude, after D-0004: YouTube-search saturation check of the chosen title template(s); build the
   production pipeline; produce two pilot videos for review. No publishing until approved.
3. Owner: channel creation and authorizations once D-0004 is made.
