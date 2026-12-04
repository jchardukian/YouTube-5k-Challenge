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
const queue = JSON.parse(fs.readFileSync(path.join(HERE, "queue.json"), "utf8"));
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
fs.writeFileSync(path.join(HERE, "last-run.log"), `${new Date().toISOString()}\n${log.join("\n")}\n`);
console.log(log.join("\n"));
if (failed) process.exitCode = 1;
