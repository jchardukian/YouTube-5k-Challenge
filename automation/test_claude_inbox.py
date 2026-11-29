#!/usr/bin/env python3
"""Offline tests for claude_inbox.py scan logic (GitHub API mocked). Run: python3 -I automation/test_claude_inbox.py"""
import datetime as dt
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import claude_inbox as ci  # noqa: E402

NOW = dt.datetime.now(dt.timezone.utc)


def iso(hours_ago):
    return (NOW - dt.timedelta(hours=hours_ago)).strftime("%Y-%m-%dT%H:%M:%SZ")


def user(login="jchardukian", typ="User"):
    return {"login": login, "type": typ}


def comment(cid, body, thread=3, hours_ago=1.0, login="jchardukian", assoc="OWNER"):
    return {"id": cid, "body": body, "created_at": iso(hours_ago), "user": user(login), "author_association": assoc,
            "issue_url": f"https://api.github.com/repos/x/y/issues/{thread}", "html_url": f"https://x/{cid}"}


def ledger_comment(cid, source, state, hours_ago, thread=3):
    e = {"source": source, "state": state, "thread": thread, "url": "u", "run": "r", "at": iso(hours_ago)}
    return comment(cid, f"CLAUDE LEDGER | x\n{ci.CLAUDE_MARKER}\n<!-- claude-ledger {json.dumps(e)} -->", thread=2,
                   hours_ago=hours_ago)


class Fake:
    def __init__(self, comments, ledger=(), state="open", prs=None):
        self.comments, self.ledger, self.state, self.prs = list(comments), list(ledger), state, prs or {}

    def paged(self, path):
        if "issues/2/events" in path:
            return []
        if "issues/2/comments" in path:
            return self.ledger
        if path.startswith(f"repos/{ci.REPO}/issues/comments"):
            return self.comments
        if "pulls/comments" in path:
            return []
        if path.startswith(f"repos/{ci.REPO}/issues?"):
            return [{"number": 2, "state": self.state, "user": user(), "labels": [{"name": ci.CONTROL_LABEL}],
                     "author_association": "OWNER", "body": "", "created_at": iso(5), "html_url": "c"},
                    {"number": 3, "state": "open", "user": user(), "labels": [], "author_association": "OWNER",
                     "body": "plain issue", "created_at": iso(5), "html_url": "t"}]
        raise AssertionError(path)

    def gh(self, path, method="GET", fields=None):
        if "/pulls/" in path and path.split("/pulls/")[1].isdigit():
            if int(path.split("/pulls/")[1]) in self.prs:
                return self.prs[int(path.split("/pulls/")[1])]["pr"]
            raise SystemExit("404")
        if "/commits/" in path:
            sha = path.rsplit("/", 1)[1]
            for p in self.prs.values():
                if p["pr"]["head"]["sha"] == sha:
                    return p["commit"]
        raise AssertionError(path)


def run(fake):
    ci.paged, ci.gh = fake.paged, fake.gh
    return ci.scan()


A = "CHATGPT → CLAUDE | ASSIGNMENT | do x"
BASE = ci.BASELINE_COMMENT_ID


class ScanTests(unittest.TestCase):
    def test_picks_oldest_trusted_instruction(self):
        r = run(Fake([comment(BASE + 2, A, hours_ago=1), comment(BASE + 1, "OWNER -> CLAUDE | FEEDBACK", hours_ago=2)]))
        self.assertEqual((r["action"], r["item"]["source"]), ("start", f"ic:{BASE + 1}"))

    def test_ignores_untrusted_untagged_own_and_baseline(self):
        r = run(Fake([comment(BASE + 1, A, login="stranger", assoc="NONE"),
                      comment(BASE + 2, "please do x"),
                      comment(BASE + 3, "CLAUDE → CHATGPT | READY\n" + ci.CLAUDE_MARKER),
                      comment(BASE + 4, A + "\n" + ci.CLAUDE_MARKER),
                      comment(BASE, A)]))
        self.assertEqual(r["action"], "exit")

    def test_stop_when_closed(self):
        r = run(Fake([comment(BASE + 1, A)], state="closed"))
        self.assertIn("emergency stop", r["reason"])

    def test_stop_comment(self):
        r = run(Fake([comment(BASE + 1, A)], ledger=[comment(BASE + 9, "STOP now", thread=2)]))
        self.assertIn("STOP comment", r["reason"])

    def test_no_duplicate_after_done(self):
        r = run(Fake([comment(BASE + 1, A)], ledger=[ledger_comment(BASE + 5, f"ic:{BASE + 1}", "done", 0.5)]))
        self.assertEqual(r["action"], "exit")

    def test_in_progress_claim_blocks(self):
        r = run(Fake([comment(BASE + 1, A), comment(BASE + 2, A)],
                     ledger=[ledger_comment(BASE + 5, f"ic:{BASE + 1}", "claimed", 1)]))
        self.assertEqual(r["action"], "exit")
        self.assertIn("in progress", r["reason"])

    def test_stale_claim_resumes(self):
        r = run(Fake([comment(BASE + 1, A)], ledger=[ledger_comment(BASE + 5, f"ic:{BASE + 1}", "claimed", 5)]))
        self.assertEqual(r["action"], "resume")

    def test_progress_resumes(self):
        r = run(Fake([comment(BASE + 1, A)], ledger=[ledger_comment(BASE + 5, f"ic:{BASE + 1}", "claimed", 2),
                                                    ledger_comment(BASE + 6, f"ic:{BASE + 1}", "progress", 1.5)]))
        self.assertEqual(r["action"], "resume")

    def test_give_up_after_repeated_starts(self):
        led = [ledger_comment(BASE + 10 + i, f"ic:{BASE + 1}", "claimed" if i == 0 else "resumed", 30 - i * 5)
               for i in range(ci.MAX_STARTS_PER_ITEM)]
        r = run(Fake([comment(BASE + 1, A, hours_ago=40)], ledger=led))
        self.assertEqual(r["action"], "give_up")

    def test_daily_cap(self):
        led = []
        for i in range(ci.MAX_STARTS_PER_24H):
            led += [ledger_comment(BASE + 100 + 2 * i, f"ic:{BASE + 50 + i}", "claimed", 20 - i, thread=10 + i),
                    ledger_comment(BASE + 101 + 2 * i, f"ic:{BASE + 50 + i}", "done", 19.9 - i, thread=10 + i)]
        r = run(Fake([comment(BASE + 1, A)], ledger=led))
        self.assertIn("daily cap", r["reason"])

    def test_loop_guard(self):
        led = [ledger_comment(BASE + 100 + i, f"ic:{BASE + 50 + i}", "done", 10 - i) for i in range(ci.MAX_DONE_PER_THREAD_24H)]
        r = run(Fake([comment(BASE + 1, A)], ledger=led))
        self.assertEqual(r["action"], "loop_guard")

    def test_info_recorded_without_work(self):
        r = run(Fake([comment(BASE + 1, "CHATGPT → CLAUDE | INFO | thanks")]))
        self.assertEqual(r["action"], "record_info")

    def test_defers_pr_with_fresh_interactive_commit(self):
        pr = {"state": "open", "head": {"sha": "abc", "repo": {"full_name": ci.REPO}}}
        commit = {"commit": {"committer": {"date": iso(0.5)}, "message": "Research notes\n\nClaude-Session: x"}}
        r = run(Fake([comment(BASE + 1, A, thread=1)], prs={1: {"pr": pr, "commit": commit}}))
        self.assertIn("deferred", r["reason"])
        commit["commit"]["message"] += "\n" + ci.AUTOMATION_TRAILER
        r = run(Fake([comment(BASE + 1, A, thread=1)], prs={1: {"pr": pr, "commit": commit}}))
        self.assertEqual(r["action"], "start")


if __name__ == "__main__":
    unittest.main(verbosity=1)
