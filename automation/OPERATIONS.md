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

This is the **only** Claude session that executes project work. Every assignment, revision, research task and production job reaches it through GitHub and the hourly task. The owner does not need to open or message any Claude conversation.

## Where project state lives (all in GitHub)

| What | Where |
|---|---|
| Charter and operating rules | `CLAUDE.md` |
| Current status, blockers, next actions | `STATUS.md` (on `main` once PRs merge; until then on the open PR's branch) |
| Research 1.0 and 2.0 (report, 72-channel database, raw passes, sources) | `research/` on PR #1's branch `claude/adoring-heisenberg-dsd8jv` |
| Decisions | `decisions/` (D-0001 strategic reset; D-0004 investment decision pending with ChatGPT) |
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

Neither the scheduled task nor the worker depends on any retired session: the task is bound to the worker's ID, the worker reads automation code from GitHub, and no other scheduled task targets this repository.

## Preventing duplicate workers

- Only one scheduled task may target this repository. Before creating another, an interactive session must check the account's scheduled tasks; a second hourly task would double usage. (The ledger lock would still stop it from running the same instruction twice.)
- Interactive Claude sessions on this repository are allowed (for example if the owner wants to talk to Claude directly), but they should not process `CHATGPT → CLAUDE` instructions themselves. Anything an interactive session pushes to a PR branch makes the worker leave that PR alone for 3 hours.

## Owner controls

- **Stop everything:** close issue #2 (or comment `STOP` on it). **Resume:** reopen it.
- **Pause the schedule:** Claude app → Code → Scheduled tasks → "YouTube 5K: ChatGPT inbox" → switch off.
- Do not delete the worker session or the scheduled task. If either is lost, an interactive Claude session can rebuild them using RUNBOOK.md → Recovery.
