// رقصة سند وميراي بالمجسّمين ثلاثيي الأبعاد (من الرسم v2) — كاليبسو 108bpm، 32 نبضة، حلقة مغلقة. بلا كلام ولا كتابة.
// المجسّمان قطع منفصلة (GLB من Blender) نجمعها في مفاصل صلبة (أسلوب ألعاب الفينيل): جذع، رأس، ذراعان، ساقان، عينان، ضفيرتان.
import { THREE, setup, rbox, clamp, sm, lerp, rnd } from './lib.js';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import sanadGLB from '../../../../../ads/characters/3d/sanad.glb';
import miraiGLB from '../../../../../ads/characters/3d/mirai.glb';

const P = new URLSearchParams(location.search), W = +(P.get('w') || 540), H = +(P.get('h') || 960);
const { r, scene, cam, sun, comp } = setup(W, H, ['#7fd8d2', '#ffe3c4']);
r.toneMappingExposure = 1.0; scene.environmentIntensity = 0.45;
const PI = Math.PI, BPM = 108, BEAT = 60 / BPM, NB = 32, DUR = NB * BEAT;
const R = rnd(108);

/* ---------- المسرح: جزيرة كاليبسو — منصة دائرية، رمل، نخيل مكعبات، فوانيس تنبض ---------- */
const sand = new THREE.Mesh(new THREE.CircleGeometry(30, 64), new THREE.MeshStandardMaterial({ color: '#f3d9a8', roughness: 0.95 }));
sand.rotation.x = -PI / 2; sand.receiveShadow = true; scene.add(sand);
const stage = new THREE.Mesh(new THREE.CylinderGeometry(2.7, 2.85, 0.22, 64), new THREE.MeshStandardMaterial({ color: '#fff4e2', roughness: 0.5 }));
stage.position.y = 0.11; stage.receiveShadow = true; stage.castShadow = true; scene.add(stage);
const TILE = ['#ff7a8a', '#ffc94d', '#46c7b8', '#8f7dff'], rim = [];
for (let i = 0; i < 28; i++) { const a = i / 28 * 2 * PI; const t = rbox(0.5, 0.12, 0.3, TILE[i % 4], { r: 0.05, rough: 0.35, emissive: TILE[i % 4], ei: 0.05 });
  t.position.set(Math.sin(a) * 2.72, 0.2, Math.cos(a) * 2.72); t.rotation.y = a; scene.add(t); rim.push(t); }
function palm(x, z, s, lean) {
  const g = new THREE.Group(); let px = 0, py = 0;
  for (let i = 0; i < 7; i++) { const t = rbox(0.42 - i * 0.025, 0.55, 0.42 - i * 0.025, i % 2 ? '#a8743f' : '#93622f', { r: 0.08, rough: 0.7 });
    px += lean * 0.09 * i; py = 0.28 + i * 0.5; t.position.set(px, py, 0); t.rotation.z = -lean * 0.12 * i; g.add(t); }
  for (let k = 0; k < 6; k++) { const a = k / 6 * 2 * PI; const l = new THREE.Group(); l.position.set(px, py + 0.25, 0); l.rotation.y = a;
    for (let j = 0; j < 4; j++) { const f = rbox(0.5, 0.08, 0.36, j % 2 ? '#37b86a' : '#2fa75f', { r: 0.04, rough: 0.5 }); f.position.set(0.32 + j * 0.42, -j * j * 0.06, 0); f.rotation.z = -0.15 * j; l.add(f); }
    g.add(l); }
  for (let k = 0; k < 3; k++) { const c = new THREE.Mesh(new THREE.SphereGeometry(0.13, 16, 12), new THREE.MeshStandardMaterial({ color: '#6b4528', roughness: 0.6 }));
    c.position.set(px + Math.cos(k * 2.1) * 0.16, py + 0.05, Math.sin(k * 2.1) * 0.16); c.castShadow = true; g.add(c); }
  g.position.set(x, 0, z); g.scale.setScalar(s); g.traverse(o => { if (o.isMesh) o.castShadow = true; }); scene.add(g); return g;
}
const palms = [palm(-4.6, -3.2, 1.15, 1), palm(4.8, -3.6, 1.25, -1), palm(-6.8, -7, 1.3, 1), palm(7, -8, 1.1, -1)];
// حبل فوانيس بين النخلتين الأماميتين
const bulbs = [], BULB = ['#ffcf4d', '#ff7a8a', '#6fe3d3', '#ffffff', '#b8a6ff'];
for (let i = 0; i <= 22; i++) { const u = i / 22, x = lerp(-3.6, 3.8, u), y = 4.6 - Math.sin(u * PI) * 1.2, z = lerp(-3.2, -3.6, u);
  const m = new THREE.Mesh(new THREE.SphereGeometry(0.11, 14, 10), new THREE.MeshStandardMaterial({ color: BULB[i % 5], emissive: BULB[i % 5], emissiveIntensity: 0.6, roughness: 0.3 }));
  m.position.set(x, y, z); scene.add(m); bulbs.push(m); }
// صَدَفات ونجوم بحر على الرمل
for (let i = 0; i < 26; i++) { const a = R() * 2 * PI, d = 3.3 + R() * 6; const x = Math.sin(a) * d, z = Math.cos(a) * d - 1; if (z > 4) continue;
  const m = rbox(0.18, 0.08, 0.18, ['#ff9e8a', '#fff1dc', '#ffcf4d', '#f7a6c1'][i % 4], { r: 0.04, rough: 0.5 }); m.position.set(x, 0.04, z); m.rotation.y = R() * PI; scene.add(m); }
// قصاصات احتفال (تنفجر عند هبوط القفزة الدوّارة) ونجوم صغيرة (عند كفّ اليد بكف)
const confetti = []; for (let i = 0; i < 90; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(0.09, 0.15), new THREE.MeshStandardMaterial({ color: TILE[i % 4], side: THREE.DoubleSide, emissive: TILE[i % 4], emissiveIntensity: 0.25 }));
  m.userData = { x: (R() - 0.5) * 5.5, z: (R() - 0.5) * 3 - 0.3, h: 5.5 + R() * 2.5, sp: 0.6 + R() * 0.6, ph: R() * 6, rx: R() * 9, ry: R() * 9 }; m.visible = false; scene.add(m); confetti.push(m); }
const stars = []; for (let i = 0; i < 14; i++) { const m = new THREE.Mesh(new THREE.OctahedronGeometry(0.06), new THREE.MeshStandardMaterial({ color: '#ffe27a', emissive: '#ffd23f', emissiveIntensity: 1.2 }));
  m.userData = { a: i / 14 * 2 * PI + R() * 0.3, s: 0.7 + R() * 0.6 }; m.visible = false; scene.add(m); stars.push(m); }
sun.position.set(5, 12, 9);

/* ---------- تحويل GLB إلى «دمية» بمفاصل صلبة ---------- */
const loader = new GLTFLoader();
const parse = u8 => new Promise((res, rej) => loader.parse(u8.buffer.slice(u8.byteOffset, u8.byteOffset + u8.byteLength), '', res, rej));
const HEAD = /_(head|ear|eyeW|iris|pupil|hl|brow|cheek|lash|earring|nose|smile|hairCap|curl|fringe|bang|tail|bead)/;
const EYE = /_(eyeW|iris|pupil|hl)/;
function pivot(parent, x, y, z) { parent.updateMatrixWorld(true); const g = new THREE.Group(); g.position.copy(parent.worldToLocal(new THREE.Vector3(x, y, z))); parent.add(g); g.updateMatrixWorld(true); return g; }
function puppet(gltf, cx, who) {
  const root = new THREE.Group(); root.position.set(cx, 0, 0); scene.add(root); root.updateMatrixWorld(true);
  const meshes = [...gltf.scene.children]; gltf.scene.updateMatrixWorld(true);
  const torso = pivot(root, cx, 0.52, 0), head = pivot(torso, cx, 1.15, 0), eyes = pivot(head, cx, 1.55, -0.42);
  const arm = { N: pivot(torso, cx - 0.29, 1.07, 0), P: pivot(torso, cx + 0.29, 1.07, 0) };
  const leg = { N: pivot(root, cx - 0.12, 0.55, 0), P: pivot(root, cx + 0.12, 0.55, 0) };
  const tail = who === 'M' ? { N: pivot(head, cx - 0.55, 1.7, -0.08), P: pivot(head, cx + 0.55, 1.7, -0.08) } : null;
  for (const m of meshes) {
    const n = m.name; m.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
    const side = /-1$/.test(n) || /tail-1|bead-1/.test(n) ? 'N' : 'P';
    if (/_(arm|hand)/.test(n)) arm[side].attach(m);
    else if (/_(leg|shoe)/.test(n)) leg[side].attach(m);
    else if (tail && /_(tail|bead)/.test(n)) tail[side].attach(m);
    else if (EYE.test(n)) eyes.attach(m);
    else if (HEAD.test(n)) head.attach(m);
    else torso.attach(m);
  }
  // نُعيد كل مفصل حول نقطته: الجذر عند القدمين تحت مركز الشخصية
  return { root, torso, head, eyes, arm, leg, tail, cx, who };
}

/* ---------- الحركات (b = النبضة المحلية) ---------- */
const dip = b => 0.5 + 0.5 * Math.cos(2 * PI * b);           // 1 على النبضة
const Z = () => ({ x: 0, y: 0, turn: 0, sway: 0, twist: 0, lean: 0, aNz: -0.12, aPz: 0.12, aNx: 0, aPx: 0, lN: 0, lP: 0, tilt: 0, nod: 0, hturn: 0 });
const MOVES = {
  hooray: (b, k) => { const p = Z(); const s = Math.sin(PI * b);
    p.aNz = -(2.55 + 0.22 * Math.sin(2 * PI * b)); p.aPz = 2.55 + 0.22 * Math.sin(2 * PI * b + PI);
    p.x = 0.12 * s; p.lN = -0.45 * Math.max(0, s); p.lP = -0.45 * Math.max(0, -s); p.y = -0.05 * dip(b); p.tilt = 0.14 * s; p.sway = -0.06 * s; return p; },
  sway: (b, k) => { const p = Z(); const s = Math.sin(PI * b);
    p.x = 0.14 * s; p.sway = -0.13 * s; p.y = -0.06 * dip(b); p.tilt = 0.16 * s; p.nod = 0.06 * dip(b);
    p.aNz = -(0.75 + 0.3 * s); p.aPz = 0.75 - 0.3 * s; p.aNx = -0.55 - 0.25 * s; p.aPx = -0.55 + 0.25 * s; p.twist = 0.12 * s; return p; },
  highfive: (b, k) => { const p = Z(); const u = sm(b / 1.4) * (1 - sm((b - 2.6) / 1.2));   // يلتفتان ويقتربان ثم يعودان
    p.turn = 0.38 * k * u; p.x = -0.03 * k * u; p.y = -0.05 * dip(b);
    const up = sm((b - 0.6) / 1.2) * (1 - sm((b - 2.4) / 1.0));
    if (k > 0) { p.aPz = lerp(0.12, 1.3, up); p.aPx = -0.25 * up; p.aNz = -0.35; p.aNx = 0.25; }   // كفّ بكف جانبي على مستوى الصدر
    else { p.aNz = lerp(-0.12, -1.3, up); p.aNx = -0.25 * up; p.aPz = 0.35; p.aPx = 0.25; }
    p.tilt = 0.12 * k * u; p.nod = 0.08 * Math.max(0, 1 - Math.abs(b - 2) * 2); return p; },
  build: (b, k) => { const p = Z(); const g = sm(b / 3.6);
    p.y = -0.06 - 0.16 * g - 0.04 * dip(2 * b); p.lean = 0.22 * g; p.aNx = 0.7 * g; p.aPx = 0.7 * g; p.aNz = -0.2; p.aPz = 0.2;
    p.lN = -0.25 * g; p.lP = -0.25 * g; p.nod = 0.1 * g + 0.05 * dip(2 * b); return p; },
  twist: (b, k) => { const p = Z(); const s = Math.sin(PI * b);
    p.twist = 0.38 * s; p.turn = 0.18 * Math.sin(PI * b / 2) * k; p.lN = -0.65 * Math.max(0, s); p.lP = -0.65 * Math.max(0, -s);
    p.aNx = -0.9 * s; p.aPx = 0.9 * s; p.aNz = -0.35; p.aPz = 0.35; p.y = -0.05 * dip(b) + 0.05 * Math.abs(s); p.hturn = -0.2 * s; p.nod = 0.07 * dip(b); return p; },
  pose: (b, k) => { const p = MOVES.hooray(0, k); const g = sm(b / 0.8);     // وضعية V ثم تحفّز للقفز
    p.aNz = -2.4; p.aPz = 2.4; p.x = 0; p.lN = p.lP = 0; p.tilt = 0.12 * k * g;
    const c = sm((b - 1.1) / 0.5); p.y = -0.2 * c; p.aNx = p.aPx = 0.6 * c; p.aNz = lerp(-2.4, -0.6, c); p.aPz = lerp(2.4, 0.6, c); p.lean = 0.2 * c; return p; },
};
const PLAN = [[0, 8, 'hooray'], [8, 16, 'sway'], [16, 20, 'highfive'], [20, 23.6, 'build'], [23.6, 30, 'twist'], [30, 32, 'pose']];
function poseAt(b, k) {
  b = ((b % NB) + NB) % NB;
  let i = PLAN.findIndex(([a, e]) => b >= a && b < e); if (i < 0) i = 0;
  const [a, , n] = PLAN[i], p = MOVES[n](b - a, k);
  const bl = 0.45; if (b - a < bl) { const [pa, , pn] = PLAN[(i + PLAN.length - 1) % PLAN.length]; const q = MOVES[pn](b - pa + (i === 0 ? NB : 0), k), w = sm((b - a) / bl);
    for (const key in p) p[key] = lerp(q[key], p[key], w); }
  return p;
}
// القفزتان: (1) حلقة البداية/النهاية: إقلاع 31.55 ← هبوط 0.35 (h=0.75)، (2) قفزة دوّارة 23.6 ← 24.45 (h=0.95، لفّة كاملة)
function jumps(b) {
  const out = { y: 0, spin: 0, sq: 0, air: 0 };
  const J = [[31.55, 32.35, 0.75, 0], [23.6, 24.45, 0.95, 1]];
  for (const [t0, t1, h, sp] of J) {
    const bb = t0 > 30 && b < 2 ? b + NB : b, u = (bb - t0) / (t1 - t0);
    if (u >= 0 && u <= 1) { out.y = 4 * h * u * (1 - u); out.air = 1; out.spin = sp * 2 * PI * sm(u); out.sq = -0.08 * Math.sin(PI * u); }
    const after = (bb - t1) / 0.35; if (after >= 0 && after < 1) out.sq = 0.2 * Math.sin(PI * after) * (1 - after * 0.5);   // انضغاط الهبوط
    const before = (t0 - bb) / 0.3; if (before >= 0 && before < 1) out.sq = 0.12 * Math.sin(PI * (1 - before));            // تحفّز
  }
  return out;
}
const BLINK = { S: [6.3, 13.7, 21.2, 28.8], M: [7.1, 15.2, 22.3, 29.6] };

function drive(pp, b) {
  const k = pp.who === 'S' ? 1 : -1, p = poseAt(b, k), late = poseAt(b - 0.14, k), j = jumps(((b % NB) + NB) % NB);
  pp.root.position.set(pp.cx + p.x, p.y + j.y, 0);      // الجذر عند القدمين تحت مركز الشخصية: الدوران والانضغاط حوله
  pp.root.rotation.y = p.turn + j.spin;
  const sy = 1 - j.sq, sxz = 1 / Math.sqrt(sy); pp.root.scale.set(sxz, sy, sxz);
  pp.torso.rotation.set(p.lean, p.twist, p.sway);
  pp.head.rotation.set(late.nod, late.hturn, late.tilt - p.sway * 0.5);        // الرأس يتأخر قليلاً (follow-through)
  pp.arm.N.rotation.set(-late.aNx, 0, late.aNz + 0.12); pp.arm.P.rotation.set(-late.aPx, 0, late.aPz - 0.12);   // الذراع منمذجة مائلة 14° أصلاً
  pp.leg.N.rotation.set(p.lN + (j.air ? -0.35 : 0), 0, 0); pp.leg.P.rotation.set(p.lP + (j.air ? -0.2 : 0), 0, 0);
  const bl = BLINK[pp.who].map(x => Math.max(0, 1 - Math.abs(b % NB - x) / 0.13)).reduce((a, x) => Math.max(a, x), 0);
  pp.eyes.scale.set(1, 1 - 0.88 * bl, 1);
  if (pp.tail) {   // الضفيرتان تتأرجحان متأخرتين عن الرأس، وترتفعان في الهبوط
    const lag = poseAt(b - 0.3, k), vy = jumps(((b - 0.08) % NB + NB) % NB).y - j.y;
    pp.tail.N.rotation.z = -(lag.tilt - lag.sway) * 1.2 - 0.25 * (lag.x - p.x) * 6 - vy * 2.2;
    pp.tail.P.rotation.z = -(lag.tilt - lag.sway) * 1.2 - 0.25 * (lag.x - p.x) * 6 + vy * 2.2;
  }
}

let S, M;
function update(t) {
  const b = t / BEAT;
  drive(S, b); drive(M, b);
  // مؤثرات المشهد
  const d = dip(b);
  bulbs.forEach((m, i) => { m.material.emissiveIntensity = 0.35 + 1.4 * Math.max(0, Math.cos(2 * PI * (b - i * 0.09))) ** 6; });
  rim.forEach((m, i) => { m.material.emissiveIntensity = 0.05 + 0.6 * (Math.floor(b) % 4 === i % 4 ? d : 0); });
  palms.forEach((g, i) => { g.rotation.z = 0.025 * Math.sin(t * 1.3 + i); });
  const ct = b - 24.3;
  confetti.forEach(m => { const u = m.userData; m.visible = ct > 0 && ct < 7;
    if (m.visible) { const ft = ct * BEAT; m.position.set(u.x + 0.25 * Math.sin(ft * 2 + u.ph), Math.max(0.05, u.h - ft * u.sp * 1.6), u.z); m.rotation.set(u.rx + ft * 4, u.ry + ft * 3, 0); } });
  const st = (b - 17.9) / 1.3;   // نجوم كفّ اليد بكف فوق المنتصف
  stars.forEach(m => { const u = m.userData; m.visible = st > 0 && st < 1;
    if (m.visible) { const e = 1 - (1 - st) ** 3; m.position.set(Math.cos(u.a) * 0.8 * e * u.s, 1.05 + Math.sin(u.a) * 0.55 * e * u.s, 0.35); m.scale.setScalar(1.4 * (1 - st) + 0.2); m.rotation.y = st * 6; } });
  // الكاميرا: واسعة (أبعد ~35٪)، بلا زوم، تمايل بطيء مع الموسيقى
  const a = 0.13 * Math.sin(2 * PI * t / DUR);
  cam.fov = 36; cam.updateProjectionMatrix();
  cam.position.set(Math.sin(a) * 9.3, 2.15 + 0.04 * d, Math.cos(a) * 9.3); cam.lookAt(0, 1.4, 0);
  comp.render();
}

window.engineReady = (async () => {
  const [gs, gm] = await Promise.all([parse(sanadGLB), parse(miraiGLB)]);
  S = puppet(gs, -0.68, 'S'); M = puppet(gm, 0.68, 'M');
  update(0); return true;
})();
window.seek = t => { update(t); return true; };
window.DURATION = DUR;
