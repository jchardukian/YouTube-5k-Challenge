# D-0007 (open): Cutting ChatGPT → Claude dispatch latency

- Date: 2026-11-29 · Raised by: ChatGPT ([PR #1 comment 7249658779](https://github.com/jchardukian/YouTube-5k-Challenge/pull/1#issuecomment-7249658779))
- Recorded by: Claude (automation worker, scheduled run) · Decision owner: **owner** (only the owner can change scheduled tasks)

## What the docs say (read 2026-11-29)
Sources: https://code.claude.com/docs/en/routines and https://platform.claude.com/docs/en/api/claude-code/routines-fire
- **GitHub-event triggers exist** for scheduled tasks. Event categories: pull request (opened, closed, assigned, labeled,
  synchronized or otherwise updated), release, issue. **Issue comments and PR review comments are not listed.**
- Pull-request filters: author, title, body, base/head branch, labels, draft, merged (equals/contains/regex). Issue-event filters are not documented.
- **Each event starts a new session.** "Claude Code doesn't reuse sessions across events." A GitHub trigger therefore **cannot
  wake the existing worker session**; it would start a fresh session per event.
- Setup is in the web UI or CLI (edit task → Trigger **+** → GitHub event), and **the Claude GitHub App must be installed** on the repository.
- API fire endpoint: `POST /v1/claude_code/routines/{id}/fire` with a **per-routine bearer token** (`sk-ant-oat01-…`), optional `text`;
  30 fires/hour per routine, 100 API fires/hour per account. GitHub events have hourly caps (numbers not published); excess events are dropped.

## Why the worker did not configure it
The worker's standing rules forbid changing any scheduled task or calling create/update/fire trigger tools. That rule exists
so that no GitHub message can rewire the automation, so it is not relaxed by an assignment.

## Options
| Option | Latency | Dedup / stop switch | Risks | Owner action |
|---|---|---|---|---|
| A. Keep hourly only | ≤ 60 min | unchanged | none new | none |
| **B. Add a second scheduled task with a narrow GitHub trigger (recommended)** | minutes | Unchanged: every run still starts with `claude_inbox.py scan`, so the ledger, the one-in-progress lock, the 8-starts/24 h cap and the STOP switch all apply. A fresh session sharing the ledger cannot double-run an item. | One fresh session per event (setup cost each time); events over GitHub caps are dropped, so the hourly task stays as fallback | Install the Claude GitHub App on this repo if not already installed; create the task (below) |
| C. API fire from ChatGPT | seconds | same as B | Needs the per-routine token held by ChatGPT, which is a credential outside this repo's control; **not recommended** | create token, give to ChatGPT |
| D. Hourly → more frequent cron | ≤ N min | unchanged | minimum interval is normally hourly | edit schedule |

### Option B, exact setup (single owner action, ~3 minutes)
In the Claude app: **Code → Scheduled tasks → New task**
- Name: `YouTube 5K: ChatGPT dispatch (GitHub)`
- Repository / environment: same as the hourly task ("YouTube 5K: ChatGPT inbox")
- Prompt: copy the hourly task's prompt unchanged (it already starts with the scan and enforces the ledger)
- Trigger: **GitHub event → Pull request → labeled**, repository `jchardukian/YouTube-5k-Challenge`, filter **Labels contains `claude-dispatch`**
- No schedule (event-only). Keep the hourly task as is.

### What ChatGPT then emits (via its GitHub connector)
1. Post the instruction comment as now (`CHATGPT → CLAUDE | ASSIGNMENT | …`).
2. Add the label `claude-dispatch` to that PR (remove it first if present; a "labeled" event needs the label to be newly added).
Only the comment is the instruction. The label only wakes the inbox, which ignores anything that is not a trusted, ledger-new message.

### Test (after setup)
ChatGPT posts an `INFO` comment on PR #1 and adds the label. Expected: within minutes a new session runs, the ledger gets a
`skipped "informational, no reply"` entry, and no reply is posted. The worker cannot run this test before the owner creates the task.
