#!/usr/bin/env python3
"""Deterministic inbox + ledger for the ChatGPT <-> Claude GitHub loop.

Every scheduled Claude run calls this first. It decides, without model
judgement, whether there is trusted work, whether the loop is stopped, and
whether limits or locks forbid starting. See automation/PROTOCOL.md.

Subcommands
  scan                          print JSON: stop state, locks, caps, next item
  claim <source>                record that this run started <source>
  progress <source> "<note>"    record partial progress; next run resumes it
  finish <source> <done|skipped|blocked> "<note>"
                                record the final outcome of <source>

Uses only `gh api` (REST). Needs no secrets of its own.
"""
import datetime as dt
import json
import os
import re
import subprocess
import sys

REPO = "jchardukian/youtube-5k-challenge"
TRUSTED_LOGIN = "jchardukian"          # owner; ChatGPT and Claude also post as this account
TRUSTED_ASSOC = {"OWNER"}
CONTROL_LABEL = "claude-automation"
# Comments older than this id were handled interactively before the loop existed.
BASELINE_COMMENT_ID = 7248635333
INSTRUCTION_HEADER = re.compile(r"^\s*\**\s*(CHATGPT|OWNER)\s*(→|->)\s*CLAUDE\b", re.I)
CLAUDE_MARKER = "<!-- claude-automation -->"
LEDGER_RE = re.compile(r"<!-- claude-ledger (\{.*?\}) -->")
INFO_TYPES = re.compile(r"^\s*\**\s*(CHATGPT|OWNER)\s*(→|->)\s*CLAUDE\s*\|\s*(INFO|ACK|FYI|NO[- ]ACTION)\b", re.I)

MAX_STARTS_PER_24H = 8      # claims + resumes across all threads
MAX_DONE_PER_THREAD_24H = 6  # loop guard per issue/PR
MAX_STARTS_PER_ITEM = 4     # claims + resumes of one item before it is marked blocked
CLAIM_STALE_HOURS = 4      # a claim with no later entry older than this is treated as crashed
INTERACTIVE_DEFER_HOURS = 3  # defer a PR whose branch has fresh non-automation commits
AUTOMATION_TRAILER = "Automation-Run: scheduled"


def gh(path, method="GET", fields=None):
    cmd = ["gh", "api", "-X", method, path]
    for k, v in (fields or {}).items():
        cmd += ["-f", f"{k}={v}"]
    out = subprocess.run(cmd, capture_output=True, text=True)
    if out.returncode != 0:
        raise SystemExit(f"gh api {method} {path} failed: {out.stderr.strip()}")
    return json.loads(out.stdout) if out.stdout.strip() else None


def paged(path):
    items, page = [], 1
    sep = "&" if "?" in path else "?"
    while True:
        batch = gh(f"{path}{sep}per_page=100&page={page}")
        items += batch
        if len(batch) < 100:
            return items
        page += 1


def now():
    return dt.datetime.now(dt.timezone.utc)


def ts(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def control_issue():
    # Filter locally: the ?labels= query can lag behind a freshly added label.
    issues = [i for i in paged(f"repos/{REPO}/issues?state=all&sort=created&direction=asc")
              if i["user"]["login"] == TRUSTED_LOGIN and "pull_request" not in i
              and any(l["name"] == CONTROL_LABEL for l in i["labels"])]
    if not issues:
        raise SystemExit("No control issue labelled claude-automation: refusing to run.")
    return sorted(issues, key=lambda i: i["number"])[0]


def ledger(issue_no):
    entries = []
    for c in paged(f"repos/{REPO}/issues/{issue_no}/comments"):
        if c["user"]["login"] != TRUSTED_LOGIN:
            continue
        for m in LEDGER_RE.finditer(c["body"]):
            try:
                e = json.loads(m.group(1))
            except json.JSONDecodeError:
                continue
            e["_comment"] = c["id"]
            entries.append(e)
    entries.sort(key=lambda e: (e.get("at", ""), e["_comment"]))
    return entries


def stop_requested(issue, issue_no):
    if issue["state"] != "open":
        return "control issue is closed"
    # A STOP comment stays in force until the issue is closed and reopened after it.
    reopened = [e["created_at"] for e in paged(f"repos/{REPO}/issues/{issue_no}/events") if e["event"] == "reopened"]
    last_reopen = max(reopened) if reopened else ""
    for c in paged(f"repos/{REPO}/issues/{issue_no}/comments"):
        if c["created_at"] <= last_reopen:
            continue
        if c["user"]["login"] != TRUSTED_LOGIN or CLAUDE_MARKER in c["body"]:
            continue
        first = c["body"].strip().splitlines()[0].upper() if c["body"].strip() else ""
        if first.startswith("STOP"):
            return f"STOP comment {c['id']} on control issue (close and reopen the issue to clear)"
    return None


def trusted(obj):
    return (obj["user"]["login"] == TRUSTED_LOGIN
            and obj.get("author_association") in TRUSTED_ASSOC
            and obj["user"].get("type") == "User")


def instructions(control_no):
    """All trusted, headed instructions anywhere in the repo, oldest first."""
    found = []

    def consider(source, body, created, thread, url):
        if not body or CLAUDE_MARKER in body or not INSTRUCTION_HEADER.match(body):
            return
        found.append({"source": source, "thread": thread, "created_at": created,
                      "url": url, "info_only": bool(INFO_TYPES.match(body)),
                      "first_line": body.strip().splitlines()[0][:200]})

    for c in paged(f"repos/{REPO}/issues/comments?sort=created&direction=asc"):
        thread = int(c["issue_url"].rsplit("/", 1)[1])
        if c["id"] <= BASELINE_COMMENT_ID or thread == control_no or not trusted(c):
            continue
        consider(f"ic:{c['id']}", c["body"], c["created_at"], thread, c["html_url"])
    for c in paged(f"repos/{REPO}/pulls/comments?sort=created&direction=asc"):
        thread = int(c["pull_request_url"].rsplit("/", 1)[1])
        if trusted(c):
            consider(f"rc:{c['id']}", c["body"], c["created_at"], thread, c["html_url"])
    for i in paged(f"repos/{REPO}/issues?state=open&sort=created&direction=asc"):
        if i["number"] == control_no or not trusted(i):
            continue
        consider(f"issue:{i['number']}", i.get("body") or "", i["created_at"], i["number"], i["html_url"])
        if "pull_request" in i:
            for r in gh(f"repos/{REPO}/pulls/{i['number']}/reviews?per_page=100"):
                if trusted(r) and r.get("submitted_at"):
                    consider(f"rv:{r['id']}", r.get("body") or "", r["submitted_at"], i["number"], r["html_url"])
    found.sort(key=lambda x: x["created_at"])
    return found


def interactive_defer(thread):
    """True if the thread is a PR whose branch has fresh commits from a non-automation session."""
    try:
        pr = gh(f"repos/{REPO}/pulls/{thread}")
    except SystemExit:
        return None
    if pr["state"] != "open" or pr["head"]["repo"]["full_name"].lower() != REPO:
        return None
    commit = gh(f"repos/{REPO}/commits/{pr['head']['sha']}")
    when = ts(commit["commit"]["committer"]["date"])
    fresh = now() - when < dt.timedelta(hours=INTERACTIVE_DEFER_HOURS)
    if fresh and AUTOMATION_TRAILER not in commit["commit"]["message"]:
        return f"PR #{thread} branch had a non-automation commit at {when.isoformat()}: an interactive session may be working on it"
    return None


def scan():
    issue = control_issue()
    no = issue["number"]
    result = {"control_issue": no, "checked_at": now().isoformat()}
    stop = stop_requested(issue, no)
    if stop:
        result.update(action="exit", reason=f"emergency stop: {stop}")
        return result

    entries = ledger(no)
    latest = {}
    for e in entries:
        latest[e["source"]] = e
    day_ago = now() - dt.timedelta(hours=24)
    recent = [e for e in entries if ts(e["at"]) > day_ago]
    starts = [e for e in recent if e["state"] in ("claimed", "resumed")]
    result["starts_last_24h"] = len(starts)

    # 1. A claim in flight blocks everything (one item at a time).
    for src, e in latest.items():
        if e["state"] in ("claimed", "resumed"):
            age = now() - ts(e["at"])
            if age < dt.timedelta(hours=CLAIM_STALE_HOURS):
                result.update(action="exit", reason=f"{src} is in progress by run {e.get('run')} since {e['at']}")
                return result

    if len(starts) >= MAX_STARTS_PER_24H:
        result.update(action="exit", reason=f"daily cap reached ({len(starts)}/{MAX_STARTS_PER_24H} starts in 24h)")
        return result

    # 2. Resume unfinished work first (progress, or a stale claim from a crashed run).
    for src, e in latest.items():
        if e["state"] == "progress" or e["state"] in ("claimed", "resumed"):
            tries = sum(1 for x in entries if x["source"] == src and x["state"] in ("claimed", "resumed"))
            if tries >= MAX_STARTS_PER_ITEM:
                result.update(action="give_up", item={"source": src, "thread": e.get("thread"), "url": e.get("url")},
                              reason=f"{src} was started {tries} times without finishing")
                return result
            result.update(action="resume", item={"source": src, "thread": e.get("thread"),
                                                 "url": e.get("url"), "last_note": e.get("note", "")})
            return result

    # 3. Next new trusted instruction.
    for ins in instructions(no):
        if ins["source"] in latest:
            continue
        thread_done = [e for e in recent if e.get("thread") == ins["thread"] and e["state"] == "done"]
        if len(thread_done) >= MAX_DONE_PER_THREAD_24H:
            ins["loop_guard"] = True
            result.update(action="loop_guard", item=ins,
                          reason=f"thread #{ins['thread']} had {len(thread_done)} completed items in 24h")
            return result
        if ins["info_only"]:
            result.update(action="record_info", item=ins)
            return result
        defer = interactive_defer(ins["thread"])
        if defer:
            result.update(action="exit", reason=f"deferred: {defer}", item=ins)
            return result
        result.update(action="start", item=ins)
        return result

    result.update(action="exit", reason="no new trusted instructions")
    return result


def record(source, state, note=""):
    issue = control_issue()
    no = issue["number"]
    if state in ("claimed", "resumed"):
        stop = stop_requested(issue, no)
        if stop:
            raise SystemExit(f"Refusing to claim: {stop}")
    thread, url = None, None
    for ins in instructions(no):
        if ins["source"] == source:
            thread, url = ins["thread"], ins["url"]
    for e in ledger(no):
        if e["source"] == source:
            thread, url = thread or e.get("thread"), url or e.get("url")
    entry = {"source": source, "state": state, "thread": thread, "url": url,
             "run": os.environ.get("CLAUDE_CODE_REMOTE_SESSION_ID") or os.environ.get("CLAUDE_SESSION_ID") or "unknown",
             "at": now().strftime("%Y-%m-%dT%H:%M:%SZ"), "note": note[:300]}
    body = (f"CLAUDE LEDGER | `{source}` → **{state}**"
            + (f" (thread #{thread})" if thread else "")
            + (f"\n\n{note}" if note else "")
            + f"\n\n{CLAUDE_MARKER}\n<!-- claude-ledger {json.dumps(entry)} -->")
    c = gh(f"repos/{REPO}/issues/{no}/comments", "POST", {"body": body})
    print(json.dumps({"recorded": entry, "comment": c["html_url"]}))
    # Race check: if another run claimed the same source first, back off.
    if state in ("claimed", "resumed"):
        rivals = [e for e in ledger(no) if e["source"] == source and e["state"] in ("claimed", "resumed")
                  and e["_comment"] < c["id"] and now() - ts(e["at"]) < dt.timedelta(minutes=10)]
        if rivals:
            raise SystemExit("Another run claimed this item moments earlier: stop now without working on it.")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["scan"]:
        print(json.dumps(scan(), indent=2))
    elif len(args) in (2, 3) and args[0] in ("claim", "resume"):
        record(args[1], "claimed" if args[0] == "claim" else "resumed", args[2] if len(args) == 3 else "")
    elif len(args) == 3 and args[0] == "progress":
        record(args[1], "progress", args[2])
    elif len(args) == 4 and args[0] == "finish" and args[2] in ("done", "skipped", "blocked"):
        record(args[1], args[2], args[3])
    else:
        print(__doc__)
        sys.exit(2)
