#!/usr/bin/env node
// ============================================================================
// production/publish/run-queue.mjs
//
// Runs the publish queue (production/publish/queue.json) in GitHub Actions on every push to the
// publish-queue branch. Each item is uploaded once: its YouTube video ID is recorded in
// production/publish/state.json, which the workflow commits back to the branch, so re-running is
// safe (already-uploaded slugs are skipped).
//
// queue.json: [{ "slug": "p1-v2-longform", "publish_at": "2026-12-05T18:00:00Z",
//                "vars": { "V2_URL": "@p1-v2-longform" } }]
// A var value "@<slug>" becomes https://youtu.be/<that slug's uploaded id>; an item whose
// reference isn't uploaded yet waits for a later run.
// ============================================================================

import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, "../..");
const raw = JSON.parse(fs.readFileSync(path.join(HERE, "queue.json"), "utf8"));
const queue = Array.isArray(raw) ? raw : raw.videos || [];
const updates = Array.isArray(raw) ? [] : raw.updates || [];
const statePath = path.join(HERE, "state.json");
const state = fs.existsSync(statePath) ? JSON.parse(fs.readFileSync(statePath, "utf8")) : {};
const log = [];

function media(branch) {
  const dir = path.join(ROOT, ".media", branch);
  if (!fs.existsSync(dir)) {
    execFileSync("git", ["fetch", "--depth", "1", "origin", `${branch}:refs/remotes/origin/${branch}`], { cwd: ROOT, stdio: "inherit" });
    execFileSync("git", ["worktree", "add", "--detach", dir, `origin/${branch}`], { cwd: ROOT, stdio: "inherit" });
  }
  return dir;
}

let failed = false;
for (const item of queue) {
  if (state[item.slug]) { log.push(`skip ${item.slug}: already uploaded (${state[item.slug]})`); continue; }
  const vars = {};
  let waiting = false;
  for (const [k, v] of Object.entries(item.vars || {})) {
    if (String(v).startsWith("@")) {
      const id = state[v.slice(1)];
      if (!id) { waiting = true; break; }
      vars[k] = `https://youtu.be/${id}`;
    } else vars[k] = v;
  }
  if (waiting) { log.push(`wait ${item.slug}: a referenced video is not uploaded yet`); continue; }
  const man = JSON.parse(fs.readFileSync(path.join(HERE, "manifests", `${item.slug}.json`), "utf8"));
  const args = [path.join(HERE, "youtube-upload.mjs"), item.slug];
  if (item.publish_at) args.push("--publish-at", item.publish_at);
  const vs = Object.entries(vars).map(([k, v]) => `${k}=${v}`).join(";");
  if (vs) args.push("--vars", vs);
  try {
    const out = execFileSync("node", args, { cwd: ROOT, env: { ...process.env, MEDIA_DIR: media(man.release) }, encoding: "utf8" });
    process.stdout.write(out);
    const m = out.match(/uploaded https:\/\/youtu\.be\/([\w-]+)/);
    if (!m) throw new Error("no video id in output");
    state[item.slug] = m[1];
    fs.writeFileSync(statePath, JSON.stringify(state, null, 1) + "\n");
    log.push(`ok ${item.slug}: https://youtu.be/${m[1]} publishes ${item.publish_at || "(private)"}\n${out.split("\n").filter((l) => /warning|thumbnail|captions/.test(l)).join("\n")}`);
  } catch (e) {
    failed = true;
    log.push(`FAIL ${item.slug}: ${(e.stderr || e.message || String(e)).toString().slice(0, 600)}`);
    break; // stop at the first failure so order is kept
  }
}
// Visibility changes: queue.json may be {"videos": [...], "updates": [{"op": "...", "slug": "...", "privacy": "public"}]}
for (const u of updates) {
  state._ops = state._ops || {};
  if (state._ops[u.op]) { log.push(`skip op ${u.op}: done`); continue; }
  const id = state[u.slug];
  if (!id) { log.push(`wait op ${u.op}: ${u.slug} not uploaded`); continue; }
  // "requires": slugs that must be uploaded first (e.g. never unschedule a video before its replacement is up)
  const missing = (u.requires || []).filter((s) => !state[s]);
  if (missing.length) { log.push(`wait op ${u.op}: needs ${missing.join(", ")} uploaded first`); continue; }
  const args = [path.join(HERE, "youtube-upload.mjs"), u.slug, "--video-id", id];
  if (u.privacy) args.push("--privacy", u.privacy);
  if (u.publish_at) args.push("--publish-at", u.publish_at);
  if (u.clear_schedule) args.push("--clear-schedule");
  if (u.refresh_snippet) {
    // re-write title/description/tags from the manifest, e.g. to point a Short at a re-uploaded long-form
    const vs = Object.entries(u.vars || {}).map(([k, v]) => `${k}=${String(v).startsWith("@") ? `https://youtu.be/${state[v.slice(1)]}` : v}`).join(";");
    args.push("--refresh-snippet");
    if (vs) args.push("--vars", vs);
  }
  try {
    const out = execFileSync("node", args, { cwd: ROOT, encoding: "utf8" });
    state._ops[u.op] = new Date().toISOString();
    fs.writeFileSync(statePath, JSON.stringify(state, null, 1) + "\n");
    log.push(`ok op ${u.op}: ${out.trim()}`);
  } catch (e) {
    failed = true;
    log.push(`FAIL op ${u.op}: ${(e.stderr || e.message || String(e)).toString().slice(0, 600)}`);
  }
}
fs.writeFileSync(path.join(HERE, "last-run.log"), `${new Date().toISOString()}\n${log.join("\n")}\n`);
console.log(log.join("\n"));
if (failed) process.exitCode = 1;
