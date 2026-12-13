// Procedural 3D explainer: the Leaning Tower of Pisa. Deterministic, frame-stepped; driven by SPEC beats.
// Units: metres. y up. Tower leans toward -z ("south"); north = +z.
import * as THREE from 'three';
import * as CANNON from 'cannon-es';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { SAOPass } from 'three/addons/postprocessing/SAOPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

const S = window.SPEC, W = S.size[0], H = S.size[1];
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ss = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const ease = x => { x = clamp(x); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const lerp = (a, b, t) => a + (b - a) * t;
const win = (t, a, b, f = 0.3) => ss((t - a) / f) * (1 - ss((t - b + f) / f));
const B = S.beats; // named times

// ---------- renderer ----------
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.localClippingEnabled = true;
document.getElementById('gl').appendChild(renderer.domElement);
const scene = new THREE.Scene();
const pm = new THREE.PMREMGenerator(renderer);
scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.45;
// sky dome gradient
{
  const g = new THREE.SphereGeometry(3000, 32, 16);
  const m = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: {},
    vertexShader: `varying vec3 vp; void main(){ vp=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader: `varying vec3 vp; void main(){ float h=clamp(vp.y,0.,1.); vec3 top=vec3(.18,.42,.78), hor=vec3(.78,.86,.93); vec3 c=mix(hor,top,pow(h,.55)); gl_FragColor=vec4(c,1.);
      #include <colorspace_fragment>
    }` });
  scene.add(new THREE.Mesh(g, m));
}
scene.fog = new THREE.Fog('#c9d6e2', 250, 1400);
const camera = new THREE.PerspectiveCamera(30, W / H, 0.3, 5000);
const hemi = new THREE.HemisphereLight('#dceaff', '#8a7a5a', 0.9); scene.add(hemi);
const sun = new THREE.DirectionalLight('#fff1dc', 3.0); sun.position.set(60, 110, 70); sun.castShadow = true;
sun.shadow.mapSize.set(4096, 4096); Object.assign(sun.shadow.camera, { left: -60, right: 60, top: 80, bottom: -40, near: 10, far: 400 }); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.03;
scene.add(sun); scene.add(sun.target);

// ---------- procedural textures ----------
function noiseCanvas(w, h, base, spread, seed = 1, streaks = 0) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d');
  x.fillStyle = base; x.fillRect(0, 0, w, h);
  let s = seed; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < w * h / 30; i++) { const v = (r() - .5) * spread; x.fillStyle = v > 0 ? `rgba(255,255,255,${v})` : `rgba(60,50,40,${-v})`; x.fillRect(r() * w, r() * h, 1 + r() * 3, 1 + r() * 2); }
  for (let i = 0; i < streaks; i++) { x.strokeStyle = `rgba(120,110,95,${0.05 + r() * 0.08})`; x.lineWidth = 1 + r() * 2; x.beginPath(); const y0 = r() * h; x.moveTo(0, y0); for (let k = 0; k < 8; k++) x.lineTo(w * k / 7, y0 + (r() - .5) * 20); x.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t;
}
const marbleTex = noiseCanvas(512, 512, '#ece6da', 0.18, 3, 40);
const marble = new THREE.MeshStandardMaterial({ map: marbleTex, roughness: 0.55, metalness: 0.0, color: '#fbf6ec' });
const marbleDark = new THREE.MeshStandardMaterial({ map: marbleTex, roughness: 0.6, color: '#d8cfbf' });
const shadowIn = new THREE.MeshStandardMaterial({ color: '#4d4740', roughness: 0.9 });
const grassTex = noiseCanvas(512, 512, '#4f8a3a', 0.25, 9); grassTex.repeat.set(30, 30);
const grass = new THREE.MeshStandardMaterial({ map: grassTex, roughness: 0.95 });
const paveTex = noiseCanvas(512, 512, '#d9d1c2', 0.2, 5); paveTex.repeat.set(10, 10);
const pave = new THREE.MeshStandardMaterial({ map: paveTex, roughness: 0.8 });

// ---------- tower ----------
// Dimensions (approx., from published figures): ~56 m above ground, outer base diameter ~15.5 m, 8 storeys incl. bell chamber.
const tower = new THREE.Group(); // pivot group (at the south edge of the foundation)
const towerBody = new THREE.Group(); tower.add(towerBody);
const R0 = 7.74; const storeys = [ // [height, kind]
  [11.0, 'base'], [4.9, 'gallery'], [4.9, 'gallery'], [4.9, 'gallery'], [4.9, 'gallery'], [4.9, 'gallery'], [4.9, 'gallery'], [7.0, 'bell']];
let y = 0;
const storeyGroups = []; let curG = null;
const colGeo = new THREE.CylinderGeometry(0.26, 0.3, 1, 12);
const capGeo = new THREE.BoxGeometry(0.75, 0.25, 0.75);
function ring(r, h, yy, mat, open = false) { const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, 60, 1, open), mat); m.position.y = yy + h / 2; m.castShadow = m.receiveShadow = true; curG.add(m); return m; }
function arches(n, r, yy, h, mat) { // arch tops as half-torus segments
  for (let i = 0; i < n; i++) {
    const a = (i + 0.5) / n * Math.PI * 2; const w = 2 * Math.PI * r / n;
    const t = new THREE.Mesh(new THREE.TorusGeometry(w * 0.42, 0.14, 6, 12, Math.PI), mat);
    t.position.set(Math.sin(a) * r, yy + h, Math.cos(a) * r); t.rotation.y = a; t.castShadow = true; curG.add(t);
  }
}
for (const [h, kind] of storeys) {
  curG = new THREE.Group(); curG.userData = { y0: y, h }; towerBody.add(curG); storeyGroups.push(curG);
  if (kind === 'base') {
    ring(R0 * 0.93, h, y, marble); ring(R0, 0.6, y, marbleDark); ring(R0 + 0.05, 0.5, y + h - 0.5, marbleDark);
    const n = 15, im = new THREE.InstancedMesh(colGeo, marble, n); im.castShadow = true;
    for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2; const m = new THREE.Matrix4().compose(new THREE.Vector3(Math.sin(a) * R0 * 0.97, y + 0.6 + (h - 1.6) / 2, Math.cos(a) * R0 * 0.97), new THREE.Quaternion(), new THREE.Vector3(1.4, h - 1.6, 1.4)); im.setMatrixAt(i, m); }
    curG.add(im); arches(15, R0 * 0.97, y, h - 1.4, marble);
  } else {
    const rr = kind === 'bell' ? R0 * 0.62 : R0 * 0.98, n = kind === 'bell' ? 16 : 30;
    ring(rr * 0.78, h, y, shadowIn);            // inner wall (in shade behind the colonnade)
    ring(rr, 0.55, y, marbleDark);               // floor / cornice
    ring(rr + 0.12, 0.5, y + h - 0.5, marble);   // entablature
    const im = new THREE.InstancedMesh(colGeo, marble, n); im.castShadow = true;
    for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2; const m = new THREE.Matrix4().compose(new THREE.Vector3(Math.sin(a) * rr * 0.97, y + 0.55 + (h - 1.4) / 2, Math.cos(a) * rr * 0.97), new THREE.Quaternion(), new THREE.Vector3(1, h - 1.4, 1)); im.setMatrixAt(i, m); }
    curG.add(im); arches(n, rr * 0.97, y, h - 0.95, marble);
    if (kind === 'bell') { const roof = new THREE.Mesh(new THREE.CylinderGeometry(rr * 0.9, rr * 1.02, 0.6, 48), marbleDark); roof.position.y = y + h + 0.3; curG.add(roof); }
  }
  { const cap = new THREE.Mesh(new THREE.CircleGeometry((kind === 'bell' ? R0 * 0.62 : R0 * 0.98) * 0.99, 64), marbleDark); cap.rotation.x = -Math.PI / 2; cap.position.y = y + h + 0.01; cap.receiveShadow = true; curG.add(cap); }
  y += h;
}
const TOWER_H = y;
// foundation ring (below ground) — visible in cross-section
const found = new THREE.Mesh(new THREE.CylinderGeometry(9.8, 9.8, 3, 64), new THREE.MeshStandardMaterial({ color: '#9b9286', roughness: .9 }));
found.position.y = -1.5; towerBody.add(found);
towerBody.position.z = 9.8; // pivot at south edge of foundation (z=-9.8 in body coords)
tower.position.z = -9.8;
tower.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
scene.add(tower);
// centre of gravity marker + plumb line
const cog = new THREE.Mesh(new THREE.SphereGeometry(1.1, 24, 16), new THREE.MeshBasicMaterial({ color: '#ffd23f', depthTest: false, transparent: true }));
cog.renderOrder = 100; scene.add(cog);
const plumb = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.18, 1, 8), new THREE.MeshBasicMaterial({ color: '#ffd23f', depthTest: false, transparent: true }));
plumb.renderOrder = 100; scene.add(plumb);
const baseRing = new THREE.Mesh(new THREE.RingGeometry(9.3, 9.8, 96), new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, depthTest: false, side: THREE.DoubleSide }));
baseRing.rotation.x = -Math.PI / 2; baseRing.position.y = 0.15; baseRing.renderOrder = 99; scene.add(baseRing);

// ---------- ground + soil block (cross-section) ----------
const groundGroup = new THREE.Group(); scene.add(groundGroup);
const cut = new THREE.Plane(new THREE.Vector3(1, 0, 0), 0); // reveals x<0 half when enabled... we clip x>offset
const lawn = new THREE.Mesh(new THREE.PlaneGeometry(1600, 1600), grass); lawn.rotation.x = -Math.PI / 2; lawn.receiveShadow = true; groundGroup.add(lawn);
const plaza = new THREE.Mesh(new THREE.CircleGeometry(16, 64), pave); plaza.rotation.x = -Math.PI / 2; plaza.position.y = 0.03; plaza.receiveShadow = true; groundGroup.add(plaza);
const soil = new THREE.Group(); scene.add(soil);
const strata = [ // [top, bottom, colour, label]  (depths below ground, m; simplified from Burland's profile)
  [0, 10, '#a88d64', 'Silts & clays'], [10, 40, '#6f7f86', 'Soft marine clay'], [40, 60, '#c9b27a', 'Sand']];
const soilMats = [];
for (const [a, b, col] of strata) {
  const m = new THREE.MeshStandardMaterial({ color: col, roughness: 1, transparent: true, opacity: 1 });
  const box = new THREE.Mesh(new THREE.BoxGeometry(90, b - a, 120), m); box.position.set(-45, -(a + b) / 2 - 0.02, 0); box.receiveShadow = false; soil.add(box); soilMats.push(m);
}
soil.visible = false;
const halfLawn = new THREE.Mesh(new THREE.PlaneGeometry(90, 120), grass); halfLawn.rotation.x = -Math.PI / 2; halfLawn.position.set(-45, 0.01, 0); halfLawn.receiveShadow = true; soil.add(halfLawn);
// water droplets squeezed out of the clay (consolidation)
const dropGeo = new THREE.SphereGeometry(0.35, 8, 6); const dropMat = new THREE.MeshStandardMaterial({ color: '#5fb6ff', emissive: '#1b6fc2', emissiveIntensity: .6, transparent: true });
const drops = new THREE.InstancedMesh(dropGeo, dropMat, 160); drops.renderOrder = 5; scene.add(drops);
let s0 = 11; const rnd = () => (s0 = (s0 * 16807) % 2147483647) / 2147483647;
const dropSeeds = Array.from({ length: 160 }, () => [(rnd() - .5) * 60, -10 - rnd() * 28, rnd(), 0.6 + rnd() * 0.8]);

// ---------- lead counterweights: real rigid-body simulation, precomputed ----------
const world = new CANNON.World({ gravity: new CANNON.Vec3(0, -9.82, 0) });
world.defaultContactMaterial.friction = 0.6; world.defaultContactMaterial.restitution = 0.05;
const groundBody = new CANNON.Body({ mass: 0, shape: new CANNON.Plane() }); groundBody.quaternion.setFromEuler(-Math.PI / 2, 0, 0); world.addBody(groundBody);
const ING = [1.6, 0.6, 0.8]; const ingots = []; const NI = 60;
for (let i = 0; i < NI; i++) {
  const row = i % 10, layer = Math.floor(i / 10);
  const ang = (row - 4.5) / 10 * 1.5 + (layer % 2) * 0.07;
  const r = 12.3;
  const b = new CANNON.Body({ mass: 11, shape: new CANNON.Box(new CANNON.Vec3(ING[0] / 2, ING[1] / 2, ING[2] / 2)) });
  b.position.set(Math.sin(ang) * r, 0.7 + layer * ING[1] + 1.2, Math.cos(ang) * r);
  b.quaternion.setFromEuler(0, ang + Math.PI / 2 + (rnd() - .5) * .06, 0);
  b.allowSleep = true; b.sleepSpeedLimit = 0.05; ingots.push({ b, drop: (layer * 10 + row) * 0.055 });
}
// a rigid concrete ring for them to sit on
{ const ring = new CANNON.Body({ mass: 0 }); for (let k = 0; k < 24; k++) { const a = (k - 11.5) / 24 * 1.9; const sh = new CANNON.Box(new CANNON.Vec3(0.9, 0.35, 1.6)); const q = new CANNON.Quaternion(); q.setFromEuler(0, a + Math.PI / 2, 0); ring.addShape(sh, new CANNON.Vec3(Math.sin(a) * 12.3, 0.35, Math.cos(a) * 12.3), q); } world.addBody(ring); }
world.allowSleep = true;
const SIM_FPS = 60, SIM_T = 6.0; const simFrames = [];
{
  const added = new Set();
  for (let f = 0; f <= SIM_T * SIM_FPS; f++) {
    const t = f / SIM_FPS;
    ingots.forEach((o, i) => { if (!added.has(i) && t >= o.drop) { world.addBody(o.b); added.add(i); } });
    world.step(1 / SIM_FPS);
    simFrames.push(ingots.map(o => added.has(o.b === undefined ? -1 : ingots.indexOf(o)) ? [o.b.position.x, o.b.position.y, o.b.position.z, o.b.quaternion.x, o.b.quaternion.y, o.b.quaternion.z, o.b.quaternion.w] : null));
  }
}
const leadMat = new THREE.MeshStandardMaterial({ color: '#5c6670', roughness: .35, metalness: .9 });
const leadMesh = new THREE.InstancedMesh(new THREE.BoxGeometry(...ING), leadMat, NI); leadMesh.castShadow = true; leadMesh.receiveShadow = true; scene.add(leadMesh);
const ringBeam = new THREE.Mesh(new THREE.CylinderGeometry(14.0, 14.0, 0.7, 64, 1, false, -0.95, 1.9), new THREE.MeshStandardMaterial({ color: '#b5b0a6', roughness: .9 }));
{ const inner = new THREE.CylinderGeometry(10.6, 10.6, 0.7, 64, 1, true, -0.95, 1.9); }
ringBeam.position.set(0, 0.35, 0); ringBeam.castShadow = ringBeam.receiveShadow = true; scene.add(ringBeam);

// ---------- soil extraction drills ----------
const drillMat = new THREE.MeshStandardMaterial({ color: '#d33a2c', metalness: .5, roughness: .35 });
const drills = []; for (let i = 0; i < 6; i++) {
  const g = new THREE.Group(); const tube = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.25, 26, 12), drillMat); tube.rotation.z = Math.PI / 2; tube.position.x = 13; g.add(tube);
  const a = (i - 2.5) * 0.17; g.position.set(Math.sin(a) * 2, -3.2 - (i % 2) * 0.6, 22 + Math.cos(a) * 0); g.rotation.y = Math.PI / 2 + a; g.rotation.z = -0.32;
  g.visible = false; scene.add(g); drills.push(g);
}
const spoilGeo = new THREE.DodecahedronGeometry(0.45); const spoilMat = new THREE.MeshStandardMaterial({ color: '#7a6a52', roughness: 1 });
const spoil = new THREE.InstancedMesh(spoilGeo, spoilMat, 240); spoil.castShadow = true; scene.add(spoil);
const spoilSeeds = Array.from({ length: 240 }, () => [Math.floor(rnd() * 6), rnd(), rnd(), rnd()]);

// ---------- DOM overlays ----------
const ov = document.getElementById('ov');
const add = (cls, html) => { const d = document.createElement('div'); d.className = cls; d.innerHTML = html; ov.appendChild(d); return d; };
const cards = (S.cards || []).map(c => ({ c, el: add('badge ' + (c.style || ''), c.html) }));
const angleEl = add('badge', `<div class="card red"><b id="ang">0.0°</b><span>Lean</span></div>`);
const stratumEls = strata.map(s => add('region small', s[3]));

// ---------- tilt timeline (degrees) ----------
function tiltAt(t) {
  const k = S.tilt; if (t <= k[0][0]) return k[0][1];
  for (let i = 0; i < k.length - 1; i++) if (t <= k[i + 1][0]) return lerp(k[i][1], k[i + 1][1], ease((t - k[i][0]) / (k[i + 1][0] - k[i][0])));
  return k[k.length - 1][1];
}
function camAt(t) {
  const k = S.camera; let a = k[0], b = k[0], u = 0;
  for (let i = 0; i < k.length - 1; i++) if (t >= k[i].t && t <= k[i + 1].t) { a = k[i]; b = k[i + 1]; u = (b.cut ? (t >= b.t ? 1 : 0) : ease((t - a.t) / (b.t - a.t))); break; }
  if (t > k[k.length - 1].t) { a = b = k[k.length - 1]; }
  const L = (p, q) => p.map((v, i) => lerp(v, q[i], u));
  return { pos: L(a.pos, b.pos), look: L(a.look, b.look), fov: lerp(a.fov || 30, b.fov || 30, u), section: u < .5 ? a.section : b.section };
}

function project(v) { const p = v.clone().project(camera); return [(p.x + 1) / 2 * W, (1 - p.y) / 2 * H, p.z]; }
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const sao = new SAOPass(scene, camera); sao.params.saoIntensity = 0.012; sao.params.saoScale = 40; sao.params.saoKernelRadius = 30; sao.params.saoBlur = true; composer.addPass(sao);
composer.addPass(new OutputPass());

const yearEl = add('badge', `<div class="date" id="yr">1173</div>`);
function keyAt(k, t) { if (t <= k[0][0]) return k[0][1]; for (let i = 0; i < k.length - 1; i++) if (t <= k[i + 1][0]) return lerp(k[i][1], k[i + 1][1], (k[i + 1][2] === 'lin' ? clamp : ease)((t - k[i][0]) / (k[i + 1][0] - k[i][0]))); return k[k.length - 1][1]; }
window.renderAt = (t) => {
  const nb = S.build ? keyAt(S.build, t) : 8;
  storeyGroups.forEach((g, i) => { const f = clamp(nb - i); g.visible = f > 0.001; g.scale.y = Math.max(f, 0.001); g.position.y = g.userData.y0 * (1 - g.scale.y); });
  if (S.year) { const yv = keyAt(S.year.keys, t); yearEl.style.opacity = Math.max(win(t, S.year.t0, S.year.t1, 0.25), S.year.hook ? win(t, S.year.hook[0], S.year.hook[1], 0.05) : 0); yearEl.style.transform = `translate(${t < (S.year.hook ? S.year.hook[1] : -1) ? 260 : 540}px,${S.year.y || 330}px) translate(-50%,-50%)`; document.getElementById('yr').textContent = Math.round(yv); }
  // tilt
  const deg = tiltAt(t) + (S.wobble ? S.wobble.a * win(t, S.wobble.t0, S.wobble.t1, 0.5) * Math.sin((t - S.wobble.t0) * 2.2) : 0); tower.rotation.x = -deg * Math.PI / 180; // lean toward -z (south)
  // settle: tower sinks a little as it tilts
  tower.position.y = -0.04 * deg;
  // centre of gravity (approx. at ~22.6 m above foundation base along the axis)
  const cg = new THREE.Vector3(0, 22.6, 0); towerBody.localToWorld(cg); cog.position.copy(cg);
  plumb.position.set(cg.x, cg.y / 2, cg.z); plumb.scale.set(1, cg.y, 1);
  const showCog = Math.max(win(t, B.cog[0], B.cog[1]), B.cog0 ? win(t, B.cog0[0], B.cog0[1], 0.05) : 0); cog.material.opacity = plumb.material.opacity = showCog; baseRing.material.opacity = showCog * 0.9;
  const near = clamp((-cg.z) / 9.8); cog.material.color.set(near > 0.55 ? '#ff4d40' : '#ffd23f'); plumb.material.color.copy(cog.material.color);
  // camera
  const c = camAt(t); camera.position.set(...c.pos); camera.lookAt(new THREE.Vector3(...c.look)); camera.fov = c.fov; camera.updateProjectionMatrix();
  // cross-section: clip everything on +x side of a plane so we see inside the ground
  const sec = c.section ? 1 : 0; soil.visible = !!sec; lawn.visible = plaza.visible = !sec;
  // droplets (consolidation during the construction pause)
  const dw = win(t, B.squeeze[0], B.squeeze[1]); const mtx = new THREE.Matrix4();
  dropSeeds.forEach((d, i) => { const u = ((t - B.squeeze[0]) * 0.25 * d[3] + d[2]) % 1; const p = new THREE.Vector3(0.6, d[1] + u * 14, d[0]); mtx.compose(p, new THREE.Quaternion(), new THREE.Vector3().setScalar(dw * (1 - u) + 0.0001)); drops.setMatrixAt(i, mtx); });
  drops.instanceMatrix.needsUpdate = true; drops.visible = dw > 0.01 && !!sec;
  // lead ingots from the precomputed rigid-body sim
  const lt = (t - B.lead[0]); const fi = clamp(Math.round(lt * SIM_FPS), 0, simFrames.length - 1);
  const fr = simFrames[fi]; const show = t >= B.lead[0] && t < B.lead[2];
  ingots.forEach((o, i) => { const q = fr[i]; if (!show || !q || lt < o.drop) mtx.makeScale(0, 0, 0); else mtx.compose(new THREE.Vector3(q[0], q[1], q[2]), new THREE.Quaternion(q[3], q[4], q[5], q[6]), new THREE.Vector3(1, 1, 1)); leadMesh.setMatrixAt(i, mtx); });
  leadMesh.instanceMatrix.needsUpdate = true; ringBeam.visible = show;
  // drills + spoil
  const dr = clamp((t - B.drill[0]) / 1.2); drills.forEach((g, i) => { g.visible = t >= B.drill[0] && t < B.drill[1]; g.children[0].position.x = lerp(30, 13, ease(dr - i * 0.05)); });
  spoilSeeds.forEach((d, i) => {
    const u = ((t - B.drill[0] - 1.2) * 0.35 + d[1]) % 1; const g = drills[d[0]];
    if (t < B.drill[0] + 1.2 || t > B.drill[1]) { mtx.makeScale(0, 0, 0); spoil.setMatrixAt(i, mtx); return; }
    const p = new THREE.Vector3(lerp(0.5, 26, u), (d[2] - .5) * .3, (d[3] - .5) * .3); g.localToWorld(p);
    mtx.compose(p, new THREE.Quaternion().setFromEuler(new THREE.Euler(u * 9, d[2] * 6, 0)), new THREE.Vector3().setScalar(0.8)); spoil.setMatrixAt(i, mtx);
  });
  spoil.instanceMatrix.needsUpdate = true;
  composer.render();
  // overlays
  const [ax, ay] = project(new THREE.Vector3(0, TOWER_H + 4, 0).applyMatrix4(new THREE.Matrix4().makeRotationX(-deg * Math.PI / 180)));
  angleEl.style.opacity = win(t, B.angle[0], B.angle[1]); angleEl.style.transform = `translate(${S.angleXY ? S.angleXY[0] : 540}px,${S.angleXY ? S.angleXY[1] : 300}px) translate(-50%,-50%)`;
  document.getElementById('ang').textContent = deg.toFixed(1) + '°';
  strata.forEach((s, i) => { const [x, yy] = project(new THREE.Vector3(0, -(s[0] + s[1]) / 2, 3)); stratumEls[i].style.opacity = sec ? win(t, B.strata[0], B.strata[1]) : 0; stratumEls[i].style.transform = `translate(${x}px,${yy}px) translate(-50%,-50%)`; });
  for (const { c, el } of cards) { const a = win(t, c.t0, c.t1, 0.25); el.style.opacity = a; el.style.transform = `translate(${c.x}px,${c.y}px) translate(-50%,-50%) scale(${0.8 + 0.2 * ss((t - c.t0) / 0.3)})`; }
  const fl = (S.flash || []).reduce((m, f) => Math.max(m, t >= f ? Math.exp(-(t - f) * 7) : 0), 0); document.getElementById('flash').style.opacity = fl * 0.5;
  return true;
};
window.READY = true;
