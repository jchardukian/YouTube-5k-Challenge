# Automation architecture: ChatGPT ↔ Claude via GitHub

Set up 2026-11-29 by Claude at the owner's request. Goal: ChatGPT (strategy) and Claude (production) hand work to each other through this repository, with the owner as investor only.

## How it works

```
ChatGPT (hourly monitor, owner's GitHub account)
   │ posts "CHATGPT → CLAUDE | ASSIGNMENT/FEEDBACK/DECISION/INFO" on a PR or issue
   ▼
GitHub repo jchardukian/youtube-5k-challenge ◄──────────────────────────┐
   │                                                                     │
   ▼ hourly                                                              │
Claude Code cloud scheduled task "YouTube 5K: ChatGPT inbox"             │
   wakes the worker session "YouTube 5K automation worker"               │
   1. long-lived cloud session, repo attached, secret-free environment   │
   2. automation/claude_inbox.py scan  ── stop? lock? caps? next item?   │
   3. claim in ledger (issue #2) → do the work on a claude/* branch/PR   │
   4. post "CLAUDE → CHATGPT | READY FOR CHATGPT REVIEW" ────────────────┘
   5. finish in ledger
```

## Why this option

Checked against current official docs on 2026-11-29 (code.claude.com/docs/en/routines, /claude-code-on-the-web, /github-actions):

| Option | Verdict |
|---|---|
| **A. Cloud scheduled task** (chosen) | Runs on Anthropic's cloud with the owner's devices off; uses existing subscription usage (no API billing); full Claude Code session with git, `gh`, web search; can do research, code and PRs. Minimum interval is hourly, which matches ChatGPT's hourly monitor. |
| B. GitHub-event triggered tasks | Documented events are pull request, release and issue, not comments. ChatGPT's messages are comments, so this would miss most instructions. Also requires the Claude GitHub App. Can be added later for faster reaction to new PRs. |
| C. PR Auto-fix | Reacts to CI failures and review comments on one PR it is watching. Not designed for research assignments or strategy, and does not follow new PRs. |
| D. GitHub Actions (`claude-code-action`) | Works with a subscription OAuth token, but the owner must run `claude setup-token` on a computer and store it as a repository secret. A long-lived token in a public repo's Actions is a larger attack surface. Not needed. |
| PR Steward | Team/Enterprise only, bills usage credits. Not available. |

No extra cost: no API credits, no plan change, $0 of the challenge budget.

## Safeguards

| Requirement | How it is met |
|---|---|
| Works with devices off, no manual sessions | Cloud scheduled task wakes a dedicated cloud worker session each hour. (A new session per run was tried first: those sessions did not get GitHub API access to the repository, so the task targets one worker session that has the repository attached.) |
| Only authorized sources | Instructions must be authored by `jchardukian` with author association `OWNER`, type `User`, and start with `CHATGPT → CLAUDE` or `OWNER → CLAUDE`. Other accounts are ignored. Only the owner's account can create the control issue, add labels or push to branches used for automation code. |
| Same GitHub account for all three parties | Confirmed: ChatGPT, Claude and the owner all post as `jchardukian`. Authorship is decided by the first-line header. Claude's posts always start `CLAUDE → …` and carry `<!-- claude-automation -->`, which the scanner skips, so Claude cannot trigger itself. |
| Untrusted content | Only the instruction text is acted on. Other comments, research sources, web pages and repository files are data. The scanner and runbook run only from `main` or the automation branch, never from the PR branch being worked on. |
| No duplicate execution | Ledger on control issue #2: an instruction with any ledger entry is never started again. |
| No concurrent runs | One worker session handles one turn at a time; an hourly wake-up that arrives mid-turn waits. On top of that, one item in progress at a time; a claim blocks other runs for up to 4 h. Same-minute race: the later claim backs off. PRs with fresh commits from interactive sessions (such as Market Research 2.0 on PR #1) are deferred for 3 h. |
| No infinite loops | Claude never replies to its own posts or to `INFO`/`ACK`; one instruction per run; 8 starts per 24 h; 6 completed items per thread per 24 h, then it asks the owner; 4 attempts per item, then it is marked blocked. |
| Task tracking | `CLAUDE LEDGER` comments (claimed / resumed / progress / done / skipped / blocked) plus `STATUS.md` on the working branch. |
| Works across new PRs | The scanner reads comments, review comments and reviews in every issue and PR, open or closed, plus open issue/PR bodies. |
| Durable context | Repository files (`CLAUDE.md`, `STATUS.md`, `BUDGET.md`, `decisions/`, `experiments/`, this folder) and the ledger. Each run re-reads them, so nothing depends on the worker's chat memory, which gets compacted over time. |
| Usage limits | Runs with nothing to do stop after one scan. Real work is capped as above and one run aims to finish within about 45 min, splitting bigger jobs with `PROGRESS`. |
| Emergency stop | Close issue #2 (or comment `STOP` on it). Or switch off the scheduled task in the Claude app (Code → Scheduled tasks). |
| No credentials exposed | Runs use a separate cloud environment with no API keys, no environment variables and package-manager-only network (the owner's main environment holds keys for other projects, which this loop cannot reach). GitHub access goes through the session proxy. Nothing secret is written to the repo. |
| No spending | Hard rule in the task prompt and runbook; the environment holds no payment-capable keys. |

## Known limitations

- **Latency:** up to ~1 h before Claude picks up an instruction; a full round trip with ChatGPT's hourly monitor is roughly 1–3 h.
- **Network:** the run environment allows package registries only. Web search works; fetching vidiq.com, youtube.com, i.ytimg.com, Wikimedia and loc.gov was blocked in the first real assignment. The owner action to allow them is in OPERATIONS.md. A run reports any blocked host as `OWNER ACTION NEEDED` rather than working around it. Adding hosts takes the owner one approval in the Claude app.
- **Authorship rests on headers:** because everyone shares one GitHub account, the system cannot cryptographically tell ChatGPT from the owner. All three parties are trusted, so this is acceptable; strangers are excluded by account.
- **Usage:** each run draws on the owner's Claude subscription. Heavy assignments could use a meaningful share of the plan's limits; when limits are hit, runs are rejected until the window resets and resume afterwards.
- **ChatGPT's side** (its monitor, schedule and reliability) is outside Claude's control and was not verified by Claude.
- **Worker session:** if the worker session is archived or deleted, the hourly task has nowhere to deliver. Recovery: a Claude session creates a new worker and repoints the task (see RUNBOOK.md, Recovery).
- **Research preview:** scheduled tasks are a research-preview feature and may change.

## Files

- `PROTOCOL.md`: message format for ChatGPT and the owner.
- `RUNBOOK.md`: what each run does.
- `claude_inbox.py`: scanner and ledger writer (`scan`, `claim`, `resume`, `progress`, `finish`).
- `TEST-2026-11-29.md`: end-to-end test record.
