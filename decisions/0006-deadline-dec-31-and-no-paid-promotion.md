# D-0006: Hard deadline Dec 31, 2026 (Central); paid promotion excluded

- Date: 2026-11-29
- Decided by: owner (deadline), relayed by ChatGPT; ChatGPT (no paid promotion)
- Recorded by: Claude (automation worker, owner-directed run)
- Sources: [PR #1 comment 7249270387](https://github.com/jchardukian/YouTube-5k-Challenge/pull/1#issuecomment-7249270387) (deadline),
  [PR #1 comment 7249296182](https://github.com/jchardukian/YouTube-5k-Challenge/pull/1#issuecomment-7249296182) ("No paid promotion for this challenge")

## Decision
1. **Target:** 5,000 genuine subscribers by **2026-12-31 23:59 America/Chicago**, regardless of launch date.
2. **Original constraint kept:** also ≤ 30 days from the first public upload. Both must hold.
3. **Target launch:** 2026-12-03 or earlier, subject to a quality gate. **No launch approval yet.**
4. **Paid promotion is excluded** for this challenge. This resolves open item D-0005 in the direction Claude recommended.
5. Evidence audit and launch readiness run in parallel with automation testing; no unnecessary setup delays.
6. Day One Films (@dayonefilmsofficial) and comparable original animated psychological storytelling join finalist validation. Kurzgesagt is creative inspiration, not a comparable new channel.

## Calendar runway (computed 2026-11-29)
Both constraints bind together: the window is `min(first upload + 30 days, Dec 31)`.

| First public upload | Days to Dec 31 (inclusive of Dec 31) | Binding constraint |
|---|---|---|
| Dec 1 | 31 → capped at 30 | 30-day rule |
| **Dec 3 (target)** | **29** | Dec 31 |
| Dec 7 | 25 | Dec 31 |
| Dec 10 | 22 | Dec 31 |

Every day of delay after Dec 1 removes one day of a window that is already at or below the 30 days the
comparables needed. In the Research 2.0 database (section A) the clean fast starters reached 5K between day 4 (Gloam) and
day ~22 (Your Other Life) after first upload, so a launch after ~Dec 10 leaves little room for a second attempt.

## Implications for work in flight
- The validation assignment (PR #1 comment 7249296182) is timeboxed to 24 h, ending about 2026-11-30 02:30 UTC.
- The holiday window (Dec 20 – Jan 1) is part of the run and its effect on views is unknown; it is not assumed favourable.
