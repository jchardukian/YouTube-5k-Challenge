# D-0011: upload gate at 8/10 on all four criteria

- **Date:** 2026-11-29
- **Decided by:** the owner
- **Status:** in force

## Decision
A video may not be uploaded until it scores at least 8/10 on each of story, picture, hook and watchability. Below that, it gets more fixes and a new review, repeated until it passes. Recurring fixes go into `production/quality-playbook.md`, so the system improves over time.

## How it stays honest
- Every round uses a new reviewer that did not make the film and does not see earlier scores.
- Reviews are scored against the benchmark channel.
- Every round's scores are logged in the repo.

## Consequence
The Dec 3 launch date depends on the gate. A film that scores below 8 does not ship on schedule.
