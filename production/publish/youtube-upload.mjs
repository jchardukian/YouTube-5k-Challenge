#!/usr/bin/env node
// ============================================================================
// production/publish/youtube-upload.mjs
//
// Uploads one video (long-form or Short) to the Son of a Story YouTube channel
// with the official YouTube Data API v3 (free). Adapted from ReccoDesk's
// scripts/video/youtube-upload.mjs (same owner, same OAuth client pattern).
//
// Media files live on a media-only branch (e.g. media-p1; large files split into
// .part-aa/.part-ab chunks under GitHub's 100 MB limit), checked out by the workflow
// at ./media. The manifest names them ("release" = the media branch):
//   production/publish/manifests/<slug>.json
//   { "release": "media-p1", "video": "V2-long-form-MASTER.mp4", "thumbnail": "V2-thumbnail-A.jpg",
//     "captions": "V2-long-form-MASTER.srt", "title": "...", "description": "...", "tags": [...],
//     "categoryId": "27", "contains_synthetic_media": true }
// Description placeholders like {{V2_URL}} are filled from --vars "V2_URL=https://youtu.be/...".
//
// Sets: title, description, tags, category, language, privacy or scheduled publish
// time (publishAt), "made for kids: no", the altered/synthetic-content flag, the
// custom thumbnail (phone-verified channel needed) and an English caption track
// (needs the youtube.force-ssl scope; a failure there is a warning, not an error).
//
// Runs in GitHub Actions (.github/workflows/youtube-upload.yml) with secrets
// YOUTUBE_CLIENT_ID, YOUTUBE_CLIENT_SECRET, YOUTUBE_REFRESH_TOKEN, plus the
// media branch checked out next to the code. Never prints credentials.
//
// USAGE  node production/publish/youtube-upload.mjs <slug> [--privacy unlisted|public|private]
//          [--publish-at 2026-12-03T18:00:00Z] [--vars "K=V;K2=V2"] [--dry-run]
// ============================================================================

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const REPO = process.env.GITHUB_REPOSITORY || "jchardukian/YouTube-5k-Challenge";

function args() {
  const a = process.argv.slice(2);
  const o = { slug: a.find((x) => !x.startsWith("--")) };
  for (let i = 0; i < a.length; i++) if (a[i].startsWith("--")) o[a[i].slice(2)] = a[i + 1] && !a[i + 1].startsWith("--") ? a[i + 1] : true;
  return o;
}

function fill(text, vars) {
  let out = text;
  for (const [k, v] of Object.entries(vars)) out = out.split(`{{${k}}}`).join(v);
  const missing = out.match(/\{\{[A-Z0-9_]+\}\}/g);
  if (missing) throw new Error(`Unfilled placeholders: ${[...new Set(missing)].join(", ")} (pass --vars)`);
  return out;
}

async function accessToken() {
  const { YOUTUBE_CLIENT_ID: id, YOUTUBE_CLIENT_SECRET: secret, YOUTUBE_REFRESH_TOKEN: refresh } = process.env;
  if (!id || !secret || !refresh) throw new Error("Set YOUTUBE_CLIENT_ID, YOUTUBE_CLIENT_SECRET and YOUTUBE_REFRESH_TOKEN.");
  const res = await fetch("https://oauth2.googleapis.com/token", {
    method: "POST",
    headers: { "content-type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({ client_id: id, client_secret: secret, refresh_token: refresh, grant_type: "refresh_token" }),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok || !data.access_token) throw new Error(`Token refresh failed (${res.status}): ${data.error || ""} ${data.error_description || ""}`.trim());
  return data.access_token;
}

async function releaseAsset(_branch, name) {
  // Media lives on a media-only branch checked out at $MEDIA_DIR (default ./media). Files over GitHub's 100 MB limit are
  // stored as <name>.part-aa, <name>.part-ab, ... and joined here.
  if (!name) return null;
  const dir = process.env.MEDIA_DIR || "media";
  const whole = path.join(dir, name);
  if (fs.existsSync(whole)) return fs.readFileSync(whole);
  const parts = fs.existsSync(dir) ? fs.readdirSync(dir).filter((f) => f.startsWith(name + ".part-")).sort() : [];
  if (!parts.length) throw new Error(`Media file ${name} not found in ${dir}`);
  return Buffer.concat(parts.map((f) => fs.readFileSync(path.join(dir, f))));
}

async function setThumbnail(token, id, img) {
  if (!img) return;
  const th = await fetch(`https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId=${id}&uploadType=media`, {
    method: "POST", headers: { authorization: `Bearer ${token}`, "content-type": "image/jpeg" }, body: img,
  });
  if (th.ok) console.log("thumbnail set");
  else console.log(`::warning::thumbnail not set (${th.status}): ${(await th.text()).slice(0, 300)} - custom thumbnails need a phone-verified channel (youtube.com/verify)`);
}

async function addCaptions(token, id, srt) {
  if (!srt) return;
  const boundary = "sonofastory" + Date.now();
  const meta = JSON.stringify({ snippet: { videoId: id, language: "en", name: "English", isDraft: false } });
  const body = Buffer.concat([
    Buffer.from(`--${boundary}\r\ncontent-type: application/json; charset=UTF-8\r\n\r\n${meta}\r\n--${boundary}\r\ncontent-type: application/octet-stream\r\n\r\n`),
    srt,
    Buffer.from(`\r\n--${boundary}--\r\n`),
  ]);
  const res = await fetch("https://www.googleapis.com/upload/youtube/v3/captions?uploadType=multipart&part=snippet", {
    method: "POST", headers: { authorization: `Bearer ${token}`, "content-type": `multipart/related; boundary=${boundary}` }, body,
  });
  if (res.ok) console.log("captions added");
  else console.log(`::warning::captions not added (${res.status}): ${(await res.text()).slice(0, 300)} - the refresh token needs the youtube.force-ssl scope`);
}

async function main() {
  const o = args();
  if (!o.slug) throw new Error("usage: youtube-upload.mjs <slug> [--privacy unlisted] [--publish-at ISO] [--vars K=V;...]");
  const man = JSON.parse(fs.readFileSync(path.join(HERE, "manifests", `${o.slug}.json`), "utf8"));
  const vars = Object.fromEntries(String(o.vars || "").split(";").filter(Boolean).map((kv) => kv.split(/=(.*)/s).slice(0, 2)));
  const isUpdate = Boolean(o["video-id"]) && !o["refresh-snippet"]; // visibility change only: no title/description needed
  const title = isUpdate ? "" : fill(man.title, vars).slice(0, 100);
  const description = isUpdate ? "" : fill(man.description, vars).slice(0, 5000);
  const publishAt = o["publish-at"] && o["publish-at"] !== true ? o["publish-at"] : "";
  if (publishAt && !(Date.parse(publishAt) > Date.now() + 15 * 60000)) throw new Error("--publish-at must be at least 15 minutes in the future");
  const privacy = publishAt ? "private" : (o.privacy || "private");
  if (man.contains_synthetic_media !== true) throw new Error("Policy: every Son of a Story upload declares containsSyntheticMedia=true");

  // Change an uploaded video's visibility: --video-id ID (--privacy public | --publish-at ISO)
  if (o["video-id"]) {
    const token = await accessToken();
    const id = o["video-id"];
    if (o["refresh-snippet"]) {
      // Snippet-only update (title, description, tags); visibility is left as it is.
      const snippet = { title, description, tags: man.tags || [], categoryId: man.categoryId || "27", defaultLanguage: "en", defaultAudioLanguage: "en" };
      const r = await fetch("https://www.googleapis.com/youtube/v3/videos?part=snippet", {
        method: "PUT", headers: { authorization: `Bearer ${token}`, "content-type": "application/json" }, body: JSON.stringify({ id, snippet }),
      });
      if (!r.ok) throw new Error(`Snippet update failed (${r.status}): ${(await r.text()).slice(0, 300)}`);
      console.log(`updated snippet https://youtu.be/${id}`);
      return;
    }
    // --clear-schedule: YouTube keeps an existing publishAt when the field is omitted, so null it explicitly
    const status = { privacyStatus: publishAt ? "private" : (o.privacy || "private"), ...(publishAt ? { publishAt } : o["clear-schedule"] ? { publishAt: null } : {}),
      selfDeclaredMadeForKids: false, embeddable: true, license: "youtube", publicStatsViewable: true, containsSyntheticMedia: true };
    const res = await fetch("https://www.googleapis.com/youtube/v3/videos?part=status", {
      method: "PUT", headers: { authorization: `Bearer ${token}`, "content-type": "application/json" }, body: JSON.stringify({ id, status }),
    });
    if (!res.ok) throw new Error(`Status update failed (${res.status}): ${(await res.text()).slice(0, 300)}`);
    // read back, so the log shows what YouTube actually stored (e.g. that a schedule was really cleared)
    let chk = await (await fetch(`https://www.googleapis.com/youtube/v3/videos?part=status&id=${id}`, { headers: { authorization: `Bearer ${token}` } })).json();
    // YouTube often keeps the old publishAt after the first update (both when clearing and when moving a
    // schedule); repeat the identical update until the read-back matches, at most twice more.
    const wrong = (c) => {
      const got = c.items?.[0]?.status?.publishAt;
      if (publishAt) return !got || Date.parse(got) !== Date.parse(publishAt);
      return o["clear-schedule"] && !!got;
    };
    for (let k = 0; k < 2 && wrong(chk); k++) {
      await fetch("https://www.googleapis.com/youtube/v3/videos?part=status", {
        method: "PUT", headers: { authorization: `Bearer ${token}`, "content-type": "application/json" }, body: JSON.stringify({ id, status }),
      });
      chk = await (await fetch(`https://www.googleapis.com/youtube/v3/videos?part=status&id=${id}`, { headers: { authorization: `Bearer ${token}` } })).json();
    }
    const st = chk.items?.[0]?.status || {};
    if (wrong(chk)) throw new Error(`Schedule not applied: YouTube still shows ${st.publishAt || "no publish time"} for https://youtu.be/${id}`);
    console.log(`updated https://youtu.be/${id} -> ${st.privacyStatus}${st.publishAt ? ` publishes ${st.publishAt}` : " (no scheduled publish)"}`);
    return;
  }
  if (o["dry-run"]) {
    console.log(JSON.stringify({ title, privacy, publishAt, video: man.video, thumbnail: man.thumbnail, captions: man.captions, description }, null, 2));
    return;
  }
  const token = await accessToken();
  const video = await releaseAsset(man.release, man.video);
  console.log(`video ${(video.length / 1e6).toFixed(1)} MB`);

  const resource = {
    snippet: { title, description, tags: man.tags || [], categoryId: man.categoryId || "27", defaultLanguage: "en", defaultAudioLanguage: "en" },
    status: {
      privacyStatus: privacy,
      ...(publishAt ? { publishAt } : {}),
      selfDeclaredMadeForKids: false,
      embeddable: true,
      license: "youtube",
      containsSyntheticMedia: true,
    },
  };
  const start = await fetch("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status&notifySubscribers=true", {
    method: "POST",
    headers: {
      authorization: `Bearer ${token}`,
      "content-type": "application/json; charset=UTF-8",
      "x-upload-content-type": "video/mp4",
      "x-upload-content-length": String(video.length),
    },
    body: JSON.stringify(resource),
  });
  if (!start.ok) throw new Error(`Upload start failed (${start.status}): ${(await start.text()).slice(0, 500)}`);
  const put = await fetch(start.headers.get("location"), { method: "PUT", headers: { "content-type": "video/mp4", "content-length": String(video.length) }, body: video });
  const out = await put.json().catch(() => ({}));
  if (!put.ok || !out.id) throw new Error(`Upload failed (${put.status}): ${JSON.stringify(out).slice(0, 500)}`);
  console.log(`uploaded https://youtu.be/${out.id} (${out.status?.privacyStatus}${publishAt ? `, publishes ${publishAt}` : ""})`);

  await setThumbnail(token, out.id, await releaseAsset(man.release, man.thumbnail).catch((e) => (console.log(`::warning::${e.message}`), null)));
  await addCaptions(token, out.id, await releaseAsset(man.release, man.captions).catch((e) => (console.log(`::warning::${e.message}`), null)));
  if (process.env.GITHUB_STEP_SUMMARY) {
    fs.appendFileSync(process.env.GITHUB_STEP_SUMMARY, `Uploaded **${title}**: https://youtu.be/${out.id} (${privacy}${publishAt ? `, publishes ${publishAt}` : ""})\n`);
  }
}

main().catch((e) => { console.error(e.message || e); process.exit(1); });
