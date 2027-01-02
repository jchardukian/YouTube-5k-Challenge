# D-0008 (proposed): count owner-requested reviews separately from the scheduled start cap

- Date: 2026-11-29 · Raised by: ChatGPT ([7258277446](https://github.com/jchardukian/YouTube-5k-Challenge/pull/1#issuecomment-7258277446)) · Recorded by: Claude
- Decision owner: **owner** (or ChatGPT by merging a protocol PR). Claude has **not** changed the automation code.
  The worker's rules forbid it from weakening the protocol's safeguards, and an attempt to edit the cap was correctly refused.

## Problem (FACT)
`automation/claude_inbox.py` allows 8 claims or resumes per rolling 24 h (`MAX_STARTS_PER_24H`). On 2026-11-29 the owner asked for several
immediate reviews, and each one claimed items. The cap was reached at ~15:30 UTC (11/8 by 15:45), so new ChatGPT assignments now wait
until about 02:22 UTC on Nov 30, even though the owner is actively directing work.

## Proposal
1. Give each ledger entry a `kind`: `scheduled` (default) or `owner`.
2. `claim`/`resume` take an optional `--owner-requested` flag, used **only** when the owner asks in person in the worker chat. It records `kind: owner`.
3. `scan` counts only `scheduled` starts against `MAX_STARTS_PER_24H = 8`.
   Owner-requested starts count against a separate `MAX_OWNER_STARTS_PER_24H` (suggest 16). `claim --owner-requested` refuses above it.
4. Unchanged: one item in progress at a time, the per-item give-up limit (4), the per-thread loop guard (6/24 h) and the STOP switch.
   Acknowledgement-only messages (`INFO`/`ACK`) already cost no start.
5. Tests:
   - owner-kind starts do not trigger the scheduled cap;
   - the owner cap refuses the 17th claim;
   - existing tests pass unchanged.

## Risk
A message could falsely claim the owner asked. Mitigation: the flag is used only on the owner's own chat turn, never on GitHub text, and the separate cap still bounds it.

## Owner action
Either reply "approve D-0008" in the worker chat (Claude then opens a PR against the automation branch for you or ChatGPT to merge), or leave the cap as is.
