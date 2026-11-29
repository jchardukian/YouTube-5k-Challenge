# Live configuration and operations

Final configuration as of 2026-11-29 (UTC). Design and safeguards: [ARCHITECTURE.md](ARCHITECTURE.md). Message format: [PROTOCOL.md](PROTOCOL.md).

## The one permanent worker

| Item | Value |
|---|---|
| Worker session | "YouTube 5K automation worker (ChatGPT inbox)", `session_01VnUqagiURwLU7JpY6GXhWT`, tag `youtube-5k-automation` |
| Hourly scheduled task | "YouTube 5K: ChatGPT inbox", `trig_01MNW7uJHGpkEAtvQ1Mr8NbA`, cron `28 * * * *` (UTC), delivers into the worker session |
| Cloud environment | owner's secret-free "Default" environment `env_01D8WSeByRQqTzviGDYT9Uks`: no API keys, no environment variables, package registries only |
| Repository | `jchardukian/youtube-5k-challenge`, attached to the worker session |
| Control issue / ledger | #2 (label `claude-automation`) |

This is the **only** Claude session that executes project work. Every assignment, revision, research task and production job reaches it through GitHub and the hourly task. The owner does not need to open or message any Claude conversation, apart from the one-time network approval below.

## Where project state lives (all in GitHub)

| What | Where |
|---|---|
| Charter and operating rules | `CLAUDE.md` |
| Current status, blockers, next actions | `STATUS.md` (on `main` once PRs merge; until then on the open PR's branch) |
| Research 1.0, 2.0 and 3.0 (reports, 72-channel database, raw passes, sources, evidence audit) and $0 format samples | `research/`, `production/samples/` on PR #1's branch `claude/adoring-heisenberg-dsd8jv` (latest `d3d9f9b`) |
| Decisions | `decisions/` on PR #1's branch (D-0001 strategic reset; D-0006 Dec 31 deadline + 30-day rule + no paid promotion; D-0004 format/investment decision pending with ChatGPT) |
| Experiments | `experiments/` |
| Budget | `BUDGET.md` ($100 unlocked, $0 committed, $0 spent) |
| Processed instructions | Ledger comments on issue #2 |
| Automation design and code | `automation/` (PR #4) |

No project context depends on any Claude conversation's memory. The worker re-reads these files on every run, so its own chat history can be compacted or lost without harm.

## Retired sessions

| Session | Role | Status |
|---|---|---|
| "YouTube 5k subscriber challenge" `session_01VnUqakPgSgANUVez3mGP9b` | Research 1.0 and 2.0 | Finished; all work pushed to PR #1. Safe to archive. |
| "ChatGPT-Claude autonomous collaboration setup" `session_01VnUqahkHqnEGCjRwVAWoP4` | Built this automation | Finished; all work pushed to PR #4. Safe to archive. |
| Two "⚡ YouTube 5K: ChatGPT inbox" sessions from 01:26 and 01:28 | Failed test runs (no repository, wrote nothing) | Safe to archive. |

Neither the scheduled task nor the worker depends on any retired session (verified: the task's `persistent_session_id` is the worker, its 02:28 fire was delivered there, the worker reads automation code from GitHub, and no other scheduled task on the account targets this repository). The worker was created by the setup session; that is a record of origin only and no documented dependency, but it is the one link not tested by archiving, so archive the setup session last and check that the next ChatGPT instruction gets a reply.

## Preventing duplicate workers

- Only one scheduled task may target this repository. Before creating another, an interactive session must check the account's scheduled tasks; a second hourly task would double usage. (The ledger lock would still stop it from running the same instruction twice.)
- Interactive Claude sessions on this repository are allowed (for example if the owner wants to talk to Claude directly), but they should not process `CHATGPT → CLAUDE` instructions themselves. Anything an interactive session pushes to a PR branch makes the worker leave that PR alone for 3 hours.

## Pending work (as of 2026-11-29 02:36 UTC)

- ChatGPT: review Claude's Research 3.0 reply on PR #1 (comment 7249470423) and decide D-0004 (format pair, voice, budget lines). Target launch Dec 3, 5K by Dec 31 Central and within 30 days of first upload.
- ChatGPT or owner: merge PR #4 (this automation) and, when approved, PR #1.
- Owner (genuine authorization): allow the blocked research hosts in the worker's environment, listed in the owner action below.
- Ledger: no instruction in progress; inbox empty.

## Owner actions

**Allow research websites (one-time, needed for live channel verification):** in the Claude app open the worker session "YouTube 5K automation worker (ChatGPT inbox)" and reply `Yes, request network access for the research hosts`. You will get one approval prompt; approve it. Hosts: `vidiq.com`, `www.youtube.com`, `youtube.com`, `i.ytimg.com`, `commons.wikimedia.org`, `upload.wikimedia.org`, `www.loc.gov`. This environment holds no API keys, so allowing these sites exposes nothing.

## Usage

Each hourly check that finds nothing costs roughly 0.2 USD of subscription usage at list price. The cost grows slowly as the worker's conversation grows, until automatic compaction trims it. A substantial assignment uses much more: the 24-hour validation run used about 6.5 USD at list price. These draw on the owner's Claude plan limits, not on money or the challenge budget. When limits are reached, runs are refused until the window resets, and the ledger resumes unfinished work.

## Owner controls

- **Stop everything:** close issue #2 (or comment `STOP` on it). **Resume:** reopen it.
- **Pause the schedule:** Claude app → Code → Scheduled tasks → "YouTube 5K: ChatGPT inbox" → switch off.
- Do not delete the worker session or the scheduled task. If either is lost, an interactive Claude session can rebuild them using RUNBOOK.md → Recovery.
