// Cinematic map engine: deterministic, frame-stepped Three.js scene driven by a JSON story spec.
// World units: km. x = east, z = south, y = up. Equirectangular around spec.origin (fine for regional maps).
import * as THREE from 'three';

const S = window.SPEC;
const W = S.size[0], H = S.size[1];
const R_LAT = 110.574, R_LON = 111.320 * Math.cos(S.origin[1] * Math.PI / 180);
const P = (lon, lat, alt = 0) => new THREE.Vector3((lon - S.origin[0]) * R_LON, alt, -(lat - S.origin[1]) * R_LAT);

// ---------- helpers ----------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ss = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const ease = x => { x = clamp(x); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const lerp = (a, b, t) => a + (b - a) * t;
const win = (t, a, b, f = 0.35) => ss((t - a) / f) * (1 - ss((t - b + f) / f)); // fade in/out window

// ---------- renderer ----------
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0;
document.getElementById('gl').appendChild(renderer.domElement);
const scene = new THREE.Scene();
const sky = new THREE.Color(S.sky || '#9fb6c9');
scene.background = sky;
scene.fog = new THREE.Fog(sky, 1e5, 2e5);
const camera = new THREE.PerspectiveCamera(S.fov || 32, W / H, 0.005, 20000);

scene.add(new THREE.HemisphereLight('#dfefff', '#4a5a40', 1.3));
const sun = new THREE.DirectionalLight('#fff4e0', 2.2); sun.position.set(-400, 900, 300); scene.add(sun);

// ---------- map layers ----------
const loader = new THREE.TextureLoader();
const layers = [];
for (const [i, L] of S.layers.entries()) {
  const tex = await loader.loadAsync(L.img);
  tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  tex.generateMipmaps = true; tex.minFilter = THREE.LinearMipmapLinearFilter;
  const [lo0, lo1, la0, la1] = L.bbox;
  const a = P(lo0, la1), b = P(lo1, la0);
  const g = new THREE.PlaneGeometry(b.x - a.x, b.z - a.z); g.rotateX(-Math.PI / 2);
  const m = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, depthTest: false, fog: false,
    uniforms: { map: { value: tex }, opacity: { value: 1 }, grade: { value: new THREE.Vector4(...(S.grade || [1.08, 1.12, 0.0, 0.0])) },
      edge: { value: L.edge ?? 0.04 }, tint: { value: new THREE.Color(S.tint || '#ffffff') } },
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);} `,
    fragmentShader: `uniform sampler2D map; uniform float opacity; uniform vec4 grade; uniform float edge; uniform vec3 tint; varying vec2 vUv;
      void main(){ vec4 c=texture2D(map,vUv); vec3 col=c.rgb;
        float l=dot(col,vec3(.299,.587,.114)); col=mix(vec3(l),col,grade.y); col=(col-.5)*grade.x+.5+grade.z; col*=tint;
        float e=min(min(vUv.x,1.-vUv.x),min(vUv.y,1.-vUv.y)); float a=smoothstep(0.,edge,e);
        float valid=step(0.02,c.r+c.g+c.b);
        gl_FragColor=vec4(col,opacity*a*valid);
        #include <colorspace_fragment>
      }`
  });
  const mesh = new THREE.Mesh(g, m);
  mesh.position.set((a.x + b.x) / 2, i * 0.002, (a.z + b.z) / 2);
  mesh.renderOrder = i;
  scene.add(mesh); layers.push({ L, mesh, m });
}
// ocean/far ground under everything
{
  const g = new THREE.PlaneGeometry(40000, 40000); g.rotateX(-Math.PI / 2);
  const m = new THREE.MeshBasicMaterial({ color: S.ground || '#2d3a2a', fog: true, depthWrite: false, depthTest: false });
  const p = new THREE.Mesh(g, m); p.position.y = -0.01; p.renderOrder = -10; scene.add(p);
}

// ---------- clouds (procedural sprites) ----------
function cloudTex(seed) {
  const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d');
  let s = seed; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let k = 0; k < 26; k++) {
    const cx = 128 + (rnd() - .5) * 120, cy = 128 + (rnd() - .5) * 60, r = 20 + rnd() * 50;
    const gr = x.createRadialGradient(cx, cy, 0, cx, cy, r);
    gr.addColorStop(0, 'rgba(255,255,255,0.55)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
    x.fillStyle = gr; x.beginPath(); x.arc(cx, cy, r, 0, 7); x.fill();
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
const clouds = [];
for (const C of (S.clouds || [])) {
  let s = C.seed || 7; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const texs = [1, 2, 3, 4].map(k => cloudTex(k * 997 + (C.seed || 7)));
  for (let i = 0; i < C.n; i++) {
    const lon = lerp(C.bbox[0], C.bbox[1], rnd()), lat = lerp(C.bbox[2], C.bbox[3], rnd());
    const sz = C.size * (0.6 + rnd() * 0.8);
    const m = new THREE.MeshBasicMaterial({ map: texs[i % 4], transparent: true, depthWrite: false, opacity: C.opacity || 0.8, fog: false });
    const g = new THREE.PlaneGeometry(sz * 2, sz); g.rotateX(-Math.PI / 2);
    const mesh = new THREE.Mesh(g, m); const p = P(lon, lat, C.alt * (0.85 + rnd() * 0.3));
    mesh.position.copy(p); mesh.rotation.y = rnd() * 6.28; mesh.renderOrder = 50;
    // shadow
    const sm = new THREE.MeshBasicMaterial({ map: m.map, color: '#000', transparent: true, opacity: 0.18, depthWrite: false, fog: false });
    const sh = new THREE.Mesh(g, sm); sh.position.set(p.x + 0.4 * C.alt, 0.01, p.z - 0.2 * C.alt); sh.rotation.y = mesh.rotation.y; sh.renderOrder = 10;
    scene.add(mesh, sh); clouds.push({ mesh, sh, m, sm, base: m.opacity, C, drift: (rnd() - .5) * 0.6 });
  }
}

// ---------- routes ----------
function routeCurve(pts, arc) {
  const v = pts.map(q => P(q[0], q[1], q[2] || 0));
  if (arc) { // lift the middle of each 2-point leg
    const out = [];
    for (let i = 0; i < v.length - 1; i++) {
      const a = v[i], b = v[i + 1], d = a.distanceTo(b);
      for (let k = 0; k <= 24; k++) { const t = k / 24; const p = a.clone().lerp(b, t); p.y += Math.sin(Math.PI * t) * d * arc; if (k || !i) out.push(p); }
    }
    return new THREE.CatmullRomCurve3(out);
  }
  return new THREE.CatmullRomCurve3(v);
}
const routes = [];
for (const Rt of (S.routes || [])) {
  const curve = routeCurve(Rt.points, Rt.arc);
  const N = 600; const pts = curve.getSpacedPoints(N);
  // screen-space-ish ribbon: tube with radius scaled per frame
  const tube = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), N, 1, 8, false);
  const m = new THREE.ShaderMaterial({
    transparent: true, depthTest: Rt.depthTest ?? false, depthWrite: false,
    uniforms: { prog: { value: 0 }, col: { value: new THREE.Color(Rt.color) }, dash: { value: Rt.dash || 0 }, op: { value: 1 }, phase: { value: 0 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);} `,
    fragmentShader: `uniform float prog; uniform vec3 col; uniform float dash; uniform float op; uniform float phase; varying vec2 vUv;
      void main(){ if(vUv.x>prog) discard; float a=op;
        if(dash>0.){ float d=fract(vUv.x*dash-phase); if(d>0.55) discard; }
        float head=smoothstep(prog-0.004,prog,vUv.x); vec3 c=mix(col,vec3(1.),head*0.6);
        gl_FragColor=vec4(c,a);
        #include <colorspace_fragment>
      }`
  });
  const mesh = new THREE.Mesh(tube, m); mesh.renderOrder = 60; mesh.frustumCulled = false; scene.add(mesh);
  // glow/shadow line on ground
  routes.push({ Rt, mesh, m, curve, pts });
}

// ---------- aircraft (procedural, generic twin-engine widebody, no livery) ----------
function makeJet() {
  // Generic twin-aisle airliner (767-like proportions, plain livery, no markings). Length 1 unit = ~48.5 m.
  const g = new THREE.Group();
  // cabin windows + cheatline texture wrapped around the fuselage (u along length, v around)
  const c = document.createElement('canvas'); c.width = 2048; c.height = 256; const x = c.getContext('2d');
  x.fillStyle = '#f2f4f7'; x.fillRect(0, 0, 2048, 256);
  x.fillStyle = '#b4bcc6'; x.fillRect(0, 0, 2048, 34); x.fillRect(0, 222, 2048, 34);
  x.fillStyle = '#1f3b63'; x.fillRect(120, 52, 1700, 7); x.fillRect(120, 197, 1700, 7);
  x.fillStyle = '#222a33';
  for (const yy of [70, 172]) for (let i = 0; i < 48; i++) { const u = 260 + i * 29; if (u > 1640) break; if (i === 5 || i === 27) continue; x.beginPath(); x.roundRect(u, yy, 11, 13, 4); x.fill(); }
  for (const yy of [62, 164]) { x.fillRect(170, yy, 15, 30); x.fillRect(1010, yy, 15, 30); x.fillRect(1660, yy, 15, 30); }
  x.fillStyle = '#0c141c'; for (const yy of [100, 130]) { x.beginPath(); x.roundRect(60, yy - 10, 70, 22, 6); x.fill(); }
  const ftex = new THREE.CanvasTexture(c); ftex.colorSpace = THREE.SRGBColorSpace; ftex.anisotropy = 8;
  const skin = new THREE.MeshStandardMaterial({ map: ftex, roughness: .32, metalness: .15 });
  const white = new THREE.MeshStandardMaterial({ color: '#eef1f5', roughness: .35, metalness: .15 });
  const metal = new THREE.MeshStandardMaterial({ color: '#c7ccd3', roughness: .25, metalness: .8 });
  const dark = new THREE.MeshStandardMaterial({ color: '#1a2129', roughness: .25, metalness: .2 });
  const glass = new THREE.MeshStandardMaterial({ color: '#0d1620', roughness: .05, metalness: .6 });
  const R = 0.052;
  // fuselage via lathe: profile from nose (z=-0.5) to tail (z=0.5)
  const prof = [];
  for (let i = 0; i <= 60; i++) {
    const u = i / 60, z = -0.5 + u;
    let r = R;
    if (u < 0.12) r = R * Math.pow(Math.sin(u / 0.12 * Math.PI / 2), 0.55);
    if (u > 0.78) r = R * (1 - 0.82 * Math.pow((u - 0.78) / 0.22, 1.6));
    prof.push(new THREE.Vector2(Math.max(r, 0.0005), z));
  }
  const lg = new THREE.LatheGeometry(prof, 40); // around y axis; we rotate so length is z
  // remap uv: u = along length, v = around
  const uv = lg.attributes.uv; for (let i = 0; i < uv.count; i++) { const u = uv.getX(i), v = uv.getY(i); uv.setXY(i, v, u); }
  const fus = new THREE.Mesh(lg, skin); fus.rotation.x = Math.PI / 2; g.add(fus);
  // the tail upsweep: shift tail cone up a little
  const pos = lg.attributes.position; for (let i = 0; i < pos.count; i++) { const zz = pos.getY(i); if (zz > 0.28) pos.setZ(i, pos.getZ(i) - (zz - 0.28) * 0.12); }
  lg.computeVertexNormals();
  // cockpit windscreen
  const ws = new THREE.Mesh(new THREE.SphereGeometry(R * 0.98, 24, 8, -0.9, 1.8, 0.75, 0.42), glass); ws.rotation.x = -Math.PI / 2; ws.rotation.z = Math.PI; ws.position.set(0, 0.004, -0.415); ws.scale.set(1, 1.0, 1.25); g.add(ws);
  // wing: airfoil-ish extrusion with sweep and dihedral
  function wing(span, root, tip, sweep, thick, dihedral) {
    const sh = new THREE.Shape(); sh.moveTo(0, 0); sh.quadraticCurveTo(root * 0.25, thick, root, 0); sh.quadraticCurveTo(root * 0.3, -thick * 0.35, 0, 0);
    const geo = new THREE.ExtrudeGeometry(sh, { depth: span, bevelEnabled: false, steps: 8, curveSegments: 10 });
    const p = geo.attributes.position;
    for (let i = 0; i < p.count; i++) { const sp = p.getZ(i) / span; const sc = lerp(1, tip / root, sp); p.setX(i, p.getX(i) * sc + sweep * sp); p.setY(i, p.getY(i) * sc + Math.tan(dihedral) * p.getZ(i)); }
    geo.computeVertexNormals(); return geo;
  }
  const place = (geo, mirror) => { const g2 = geo.clone(); g2.rotateY(-Math.PI / 2); if (mirror) g2.scale(-1, 1, 1); g2.computeVertexNormals(); return g2; };
  const wgeo = wing(0.48, 0.26, 0.07, 0.24, 0.022, 0.09);
  const white2 = white.clone(); white2.side = THREE.DoubleSide;
  for (const s of [1, -1]) {
    const w = new THREE.Mesh(place(wgeo, s > 0), white2); w.position.set(s * 0.035, -0.03, -0.13); g.add(w);
  }
  const hgeo = wing(0.17, 0.11, 0.045, 0.09, 0.01, 0.12);
  for (const s of [1, -1]) { const w = new THREE.Mesh(place(hgeo, s > 0), white2); w.position.set(s * 0.02, 0.012, 0.36); g.add(w); }
  const vgeo = wing(0.17, 0.17, 0.07, 0.15, 0.012, 0); const vg2 = vgeo.clone(); vg2.translate(0, 0, 0); vg2.rotateX(-Math.PI / 2); vg2.rotateY(-Math.PI / 2); vg2.computeVertexNormals();
  const fin = new THREE.Mesh(vg2, white2); fin.position.set(0.006, 0.035, 0.30); g.add(fin);
  // engines: lathe nacelles under the wings
  const np = []; for (let i = 0; i <= 20; i++) { const u = i / 20; const r = 0.033 * (u < 0.15 ? 0.85 + u : 1 - 0.35 * Math.pow(Math.max(0, u - 0.55) / 0.45, 1.3)); np.push(new THREE.Vector2(r, -0.09 + u * 0.18)); }
  const ng = new THREE.LatheGeometry(np, 32);
  const engines = [];
  for (const s of [1, -1]) {
    const e = new THREE.Mesh(ng, white); e.rotation.x = Math.PI / 2; e.position.set(s * 0.16, -0.06, -0.15); g.add(e);
    const lip = new THREE.Mesh(new THREE.TorusGeometry(0.029, 0.005, 8, 32), metal); lip.position.set(s * 0.16, -0.06, -0.24); g.add(lip);
    const fan = new THREE.Mesh(new THREE.CircleGeometry(0.028, 32), dark); fan.position.set(s * 0.16, -0.06, -0.236); fan.rotation.y = Math.PI; g.add(fan);
    const spin = new THREE.Mesh(new THREE.ConeGeometry(0.009, 0.02, 16), metal); spin.rotation.x = -Math.PI / 2; spin.position.set(s * 0.16, -0.06, -0.244); g.add(spin);
    const pylon = new THREE.Mesh(new THREE.BoxGeometry(0.008, 0.035, 0.13), white); pylon.position.set(s * 0.16, -0.04, -0.12); g.add(pylon);
    const glow = new THREE.Mesh(new THREE.ConeGeometry(0.02, 0.6, 16, 1, true), new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, opacity: .12, depthWrite: false }));
    glow.rotation.x = -Math.PI / 2; glow.position.set(s * 0.16, -0.06, 0.39); g.add(glow); engines.push(glow);
  }
  const rat = new THREE.Group();
  const strut = new THREE.Mesh(new THREE.BoxGeometry(0.004, 0.022, 0.006), metal); strut.position.y = -0.011; rat.add(strut);
  const hub = new THREE.Mesh(new THREE.SphereGeometry(0.004, 12, 8), dark); hub.position.set(0, -0.024, -0.004); rat.add(hub);
  const prop = new THREE.Group(); prop.position.set(0, -0.024, -0.006);
  const disk = new THREE.Mesh(new THREE.CircleGeometry(0.016, 32), new THREE.MeshBasicMaterial({ color: '#2a323c', transparent: true, opacity: 0.35, side: THREE.DoubleSide, depthWrite: false })); prop.add(disk);
  for (const r of [0, Math.PI]) { const bl = new THREE.Mesh(new THREE.BoxGeometry(0.003, 0.016, 0.001), dark); bl.position.y = 0.008; const p2 = new THREE.Group(); p2.rotation.z = r; p2.add(bl); prop.add(p2); }
  rat.add(prop);
  rat.position.set(0.05, -0.05, -0.06); rat.scale.setScalar(2.6); rat.visible = false; g.add(rat);
  g.userData = { engines, rat, prop };
  return g;
}
// image-based lighting for nicer metal/paint
{ const pm = new THREE.PMREMGenerator(renderer); const { RoomEnvironment } = await import('/three-addons/environments/RoomEnvironment.js'); scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.6; }
const jet = S.plane ? makeJet() : null;
let jetShadow = null;
if (jet) {
  jet.traverse(o => { if (o.material) { o.material.transparent = true; o.renderOrder = 80; } });
  scene.add(jet);
  const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d');
  const gr = x.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(0,0,0,.45)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = gr; x.fillRect(0, 0, 128, 128);
  const g = new THREE.PlaneGeometry(1, 1); g.rotateX(-Math.PI / 2);
  jetShadow = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, fog: false }));
  jetShadow.renderOrder = 20; scene.add(jetShadow);
}
// sparks (nose scraping the runway)
const NSP = 220; const spGeo = new THREE.BufferGeometry(); spGeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(NSP * 3), 3));
const sparks = new THREE.Points(spGeo, new THREE.PointsMaterial({ color: '#ffb347', size: 6, sizeAttenuation: false, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
sparks.renderOrder = 90; sparks.frustumCulled = false; scene.add(sparks);
const spSeed = Array.from({ length: NSP }, (_, i) => [Math.random(), Math.random(), Math.random(), Math.random()]);
// contrail particles (static trail points re-sampled each frame)
const trail = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, opacity: .55, depthWrite: false, side: THREE.DoubleSide, fog: false }));
trail.renderOrder = 55; trail.frustumCulled = false; scene.add(trail);

// ---------- keyframe interpolation ----------
function interpKeys(keys, t) {
  const fin = k => Object.assign({}, k, { followW: k.follow ? 1 : 0 });
  if (t <= keys[0].t) return fin(keys[0]);
  for (let i = 0; i < keys.length - 1; i++) {
    const a = keys[i], b = keys[i + 1];
    if (t <= b.t) {
      const u = (b.ease === 'linear') ? clamp((t - a.t) / (b.t - a.t)) : ease((t - a.t) / (b.t - a.t));
      const o = {};
      for (const k of Object.keys(b)) if (typeof b[k] === 'number' && typeof a[k] === 'number') o[k] = (k === 'dist') ? a[k] * Math.pow(b[k] / a[k], u) : lerp(a[k], b[k], u);
      if (a.target && b.target) o.target = [lerp(a.target[0], b.target[0], u), lerp(a.target[1], b.target[1], u), lerp(a.target[2] || 0, b.target[2] || 0, u)];
      o.follow = u < 0.5 ? a.follow : b.follow; o.followW = lerp(a.follow ? 1 : 0, b.follow ? 1 : 0, u);
      return o;
    }
  }
  return fin(keys[keys.length - 1]);
}
function planeAt(t) {
  const k = S.plane.path; // [t, lon, lat, altKm]
  if (t <= k[0][0]) return k[0].slice(1);
  for (let i = 0; i < k.length - 1; i++) {
    const a = k[i], b = k[i + 1];
    if (t <= b[0]) { const u = (t - a[0]) / (b[0] - a[0]); const v = b[4] === 'ease' ? ease(u) : u; return [lerp(a[1], b[1], v), lerp(a[2], b[2], v), lerp(a[3], b[3], v)]; }
  }
  return k[k.length - 1].slice(1);
}

// ---------- DOM overlays ----------
const ov = document.getElementById('ov');
const domEls = [];
function addEl(cls, html) { const d = document.createElement('div'); d.className = cls; d.innerHTML = html; ov.appendChild(d); return d; }
for (const M of (S.markers || [])) domEls.push({ M, el: addEl('marker ' + (M.style || ''), `<div class="dot"></div><div class="lbl">${M.label || ''}</div>`) });
for (const M of (S.labels || [])) domEls.push({ M, el: addEl('region ' + (M.style || ''), M.text) });
const badges = (S.badges || []).map(B => ({ B, el: addEl('badge ' + (B.style || ''), B.html) }));
const counters = (S.counters || []).map(C => ({ C, el: addEl('counter ' + (C.style || ''), '') }));

function project(v) { const p = v.clone().project(camera); return [(p.x + 1) / 2 * W, (1 - p.y) / 2 * H, p.z]; }
function fmt(n) { return Math.round(n).toLocaleString('en-US'); }

// ---------- frame ----------
window.renderAt = (t) => {
  const c = interpKeys(S.camera, t);
  let tgt = P(c.target[0], c.target[1], c.target[2] || 0);
  let pl = null;
  if (jet) {
    pl = planeAt(t); const p = P(pl[0], pl[1], pl[2]);
    const pa = planeAt(t + 0.25); const p2 = P(pa[0], pa[1], pa[2]);
    jet.position.copy(p);
    const dir = p2.clone().sub(p); if (dir.lengthSq() > 1e-10) jet.lookAt(p.clone().sub(dir)); // model nose is -z
    const bank = (S.plane.bank ? interpKeys(S.plane.bank, t).v : 0);
    jet.rotateZ(bank * Math.PI / 180);
    if (S.plane.pitch) jet.rotateX(-interpKeys(S.plane.pitch, t).v * Math.PI / 180);
    const sz = Math.max(S.plane.minScale || 0.0485, c.dist * (S.plane.screenScale || 0.012));
    jet.scale.setScalar(sz);
    const eng = interpKeys(S.plane.engines, t).v; // 1 on, 0 off
    jet.userData.engines.forEach((e, i) => { e.material.opacity = 0.12 * clamp(eng * 2 - i); });
    const rat = interpKeys(S.plane.rat || [{ t: 0, v: 0 }], t).v; jet.userData.rat.visible = rat > 0.5; jet.userData.prop.rotation.z = t * 37;
    jetShadow.position.set(p.x + 0.25 * pl[2], 0.03, p.z - 0.12 * pl[2]); jetShadow.scale.setScalar(sz * 1.2 * (1 + pl[2] * 0.15));
    jetShadow.material.opacity = clamp(1 - pl[2] / 14) * 0.9;
    if (c.followW) tgt.lerp(p, c.followW);
    jet.updateMatrixWorld(true);
    const spk = S.plane.sparks ? win(t, S.plane.sparks[0], S.plane.sparks[1], 0.2) : 0; sparks.visible = spk > 0.01;
    if (sparks.visible) { const nose = new THREE.Vector3(0, -0.05, -0.55).applyMatrix4(jet.matrixWorld); const back = new THREE.Vector3(0, 0, 1).transformDirection(jet.matrixWorld);
      const arr = spGeo.attributes.position.array; spSeed.forEach((q, i) => { const age = ((t * 2.2 + q[0]) % 1); const v = back.clone().multiplyScalar(age * sz * (0.6 + q[1])); arr[i * 3] = nose.x + v.x + (q[2] - .5) * sz * 0.3 * age; arr[i * 3 + 1] = nose.y + Math.abs(q[3]) * sz * 0.15 * age * (1 - age) * 4; arr[i * 3 + 2] = nose.z + v.z + (q[3] - .5) * sz * 0.3 * age; });
      spGeo.attributes.position.needsUpdate = true; sparks.material.opacity = spk; }
    // trail
    const tr = S.plane.trail; if (tr) {
      const pts = []; const n = 60; const tt0 = Math.max(S.plane.path[0][0], t - tr.len);
      for (let i = 0; i <= n; i++) { const tt = lerp(tt0, t, i / n); const q = planeAt(tt); pts.push(P(q[0], q[1], q[2])); }
      if (pts.length > 2 && pts[0].distanceTo(pts[pts.length - 1]) > 1e-4) {
        const geo = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 60, sz * 0.012, 6, false);
        trail.geometry.dispose(); trail.geometry = geo;
      }
      trail.material.opacity = 0.5 * interpKeys(tr.op, t).v;
    }
  }
  // camera orbit: tilt from vertical, heading (0 = north up)
  const tilt = (c.tilt || 0) * Math.PI / 180, hd = (c.heading || 0) * Math.PI / 180;
  const off = new THREE.Vector3(Math.sin(tilt) * Math.sin(hd) * -1, Math.cos(tilt), Math.sin(tilt) * Math.cos(hd)).multiplyScalar(c.dist);
  camera.position.copy(tgt).add(off);
  camera.up.set(Math.sin(hd), 0, -Math.cos(hd));
  if (tilt > 0.01) camera.up.set(0, 1, 0);
  camera.lookAt(tgt);
  camera.near = Math.max(0.002, c.dist * 0.002); camera.far = c.dist * 40 + 200; camera.updateProjectionMatrix();
  scene.fog.near = c.dist * (S.fogNear || 2.2); scene.fog.far = c.dist * (S.fogFar || 9);
  // layer fades by camera distance
  for (const { L, m } of layers) if (L.fade) { const [d0, d1] = L.fade; m.uniforms.opacity.value = 1 - ss((c.dist - d0) / (d1 - d0)); }
  // clouds
  for (const k of clouds) { const vis = k.C.vis ? interpKeys(k.C.vis, t).v : 1; k.m.opacity = k.base * vis; k.sm.opacity = 0.18 * vis; k.mesh.position.x += 0; }
  // routes
  for (const r of routes) {
    const Rt = r.Rt; r.m.uniforms.prog.value = Rt.draw ? lerp(0, 1, (Rt.drawEase === 'linear' ? clamp : ease)((t - Rt.draw[0]) / (Rt.draw[1] - Rt.draw[0]))) : 1;
    r.m.uniforms.op.value = Rt.show ? win(t, Rt.show[0], Rt.show[1]) : 1;
    r.m.uniforms.phase.value = t * (Rt.flow || 0);
    const rad = c.dist * (Rt.width || 0.0035) / 2; r.mesh.scale.set(1, 1, 1);
    // rebuild radius cheaply via uniform scale is wrong for tubes; instead scale geometry radius by regenerating occasionally
    if (!r.lastRad || Math.abs(rad / r.lastRad - 1) > 0.04) { r.mesh.geometry.dispose(); r.mesh.geometry = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(r.pts), 600, rad, 8, false); r.lastRad = rad; }
  }
  renderer.render(scene, camera);
  // overlays
  for (const { M, el } of domEls) {
    const v = P(M.lon, M.lat, M.alt || 0); const [x, y, z] = project(v);
    const a = win(t, M.t0, M.t1, M.fade || 0.3) * (z < 1 ? 1 : 0);
    el.style.opacity = a; el.style.transform = `translate(${x}px,${y}px) translate(-50%,-50%) scale(${0.85 + 0.15 * ss((t - M.t0) / 0.4)})`;
  }
  for (const { B, el } of badges) {
    const a = win(t, B.t0, B.t1, 0.25); el.style.opacity = a;
    const pop = 1 + 0.12 * Math.sin(clamp((t - B.t0) / 0.35) * Math.PI);
    let x = B.x, y = B.y; if (B.lon !== undefined) { [x, y] = project(P(B.lon, B.lat, B.alt || 0)); x += B.dx || 0; y += B.dy || 0; }
    el.style.transform = `translate(${x}px,${y}px) translate(-50%,-50%) scale(${pop * ss((t - B.t0) / 0.2) * 0.3 + 0.7})`;
  }
  for (const { C, el } of counters) {
    const a = win(t, C.t0, C.t1, 0.25); el.style.opacity = a;
    const v = interpKeys(C.keys, t).v; el.innerHTML = C.tpl.replace('{v}', fmt(v)).replace('{bar}', `<div class="bar"><i style="width:${clamp(v / C.max) * 100}%"></i></div>`);
    let x = C.x, y = C.y; if (C.follow && pl) { [x, y] = project(P(pl[0], pl[1], pl[2])); x += C.dx || 0; y += C.dy || 0; }
    el.style.transform = `translate(${x}px,${y}px) translate(-50%,-50%)`;
  }
  // global grade
  document.getElementById('vig').style.opacity = 1;
  const fl = S.flash ? S.flash.reduce((m, f) => Math.max(m, Math.exp(-Math.max(0, t - f) * 6) * (t >= f ? 1 : 0)), 0) : 0;
  document.getElementById('flash').style.opacity = fl * 0.6;
  return true;
};
window.READY = true;
