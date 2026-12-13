// Deterministic frame renderer for the map engine.
// usage: node render.js spec.json outdir [--from s] [--to s] [--every n] [--stills t1,t2,...]
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const args = process.argv.slice(2);
const specPath = path.resolve(args[0]), out = path.resolve(args[1]);
const opt = k => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : null; };
const here = __dirname, nm = process.env.ENGINE_NODE_MODULES || path.resolve(here, '../node_modules');
const spec = JSON.parse(fs.readFileSync(specPath));
const specDir = path.dirname(specPath);
const page = opt('page') || 'map';
const routes = page === 'map' ? { '/': path.join(here, 'index.html'), '/engine.js': path.join(here, 'engine.js') }
  : (() => { const d = fs.existsSync(page) ? path.resolve(page) : path.join(here, '..', page); return { '/': path.join(d, 'index.html'), '/engine.js': path.join(d, 'scene.js') }; })();
const srv = http.createServer((q, r) => {
  let u = decodeURIComponent(q.url.split('?')[0]); let f;
  if (u === '/spec.json') { r.writeHead(200, { 'content-type': 'application/json' }); return r.end(JSON.stringify(spec)); }
  if (routes[u]) f = routes[u];
  else if (u.startsWith('/three-addons/')) f = path.join(nm, 'three/examples/jsm', u.slice(14));
  else if (u.startsWith('/cannon/')) f = path.join(nm, 'cannon-es/dist', u.slice(8));
  else if (u.startsWith('/three/')) f = path.join(nm, 'three/build', u.slice(7));
  else if (u.startsWith('/fonts/')) f = path.join(nm, '@fontsource/playfair-display/files', u.slice(7));
  else if (u.startsWith('/assets/')) f = path.join(specDir, u.slice(8));
  if (!f || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  const ext = path.extname(f); const ct = { '.js': 'text/javascript', '.html': 'text/html', '.png': 'image/png', '.jpg': 'image/jpeg', '.woff2': 'font/woff2' }[ext] || 'application/octet-stream';
  r.writeHead(200, { 'content-type': ct }); fs.createReadStream(f).pipe(r);
});
(async () => {
  await new Promise(ok => srv.listen(0, ok)); const port = srv.address().port;
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: spec.size[0], height: spec.size[1] } });
  p.on('console', m => { if (m.type() === 'error') console.error('page:', m.text()); });
  p.on('pageerror', e => console.error('pageerror:', e.message));
  await p.goto(`http://127.0.0.1:${port}/`);
  await p.waitForFunction(() => window.READY === true, null, { timeout: 300000 });
  const fps = spec.fps || 30;
  let frames;
  if (opt('stills')) frames = opt('stills').split(',').map(Number).map(t => Math.round(t * fps));
  else { const a = Math.round((+opt('from') || 0) * fps), z = Math.round((+(opt('to') || spec.duration)) * fps); const ev = +(opt('every') || 1); frames = []; for (let f = a; f < z; f += ev) frames.push(f); }
  const t0 = Date.now(); let n = 0;
  for (const f of frames) {
    const fn = path.join(out, `f_${String(f).padStart(5, '0')}.png`);
    if (fs.existsSync(fn) && !opt('stills')) continue;
    await p.evaluate(t => window.renderAt(t), f / fps);
    await p.screenshot({ path: fn });
    if (++n % 30 === 0) console.log(`${n}/${frames.length} ${((Date.now() - t0) / n / 1000).toFixed(2)} s/frame`);
  }
  console.log(`done ${n} frames in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
  await b.close(); srv.close();
})();
