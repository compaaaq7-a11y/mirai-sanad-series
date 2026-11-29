// حلقة مكعبات «سند والتنين» — تنين صغير يعطس ناراً على سند، يبكي، فيعود سند بتفاحة ويصيران صديقين. بلا كلام ولا كتابة.
import { THREE, setup, rbox, character, setFace, pose, walk, clamp, sm, lerp, eob, seg, rnd } from './lib.js';

const P = new URLSearchParams(location.search), W = +(P.get('w') || 540), H = +(P.get('h') || 960);
const { scene, cam, comp } = setup(W, H, ['#4fc3ff', '#d4f1ff']);
const PI = Math.PI, V = (x, y, z) => new THREE.Vector3(x, y, z);

/* ---------------- العالم: مرج زاهٍ، جبل بكهف، أشجار، أزهار، غيوم ---------------- */
const R = rnd(21);
for (let x = -15; x <= 15; x++) for (let z = -14; z <= 13; z++) {
  const m = rbox(1, 1, 1, ['#6ee05a', '#5fd64e', '#7ae866', '#58cc49'][Math.floor(R() * 4)], { r: 0.06, rough: 0.4 }); m.position.set(x, -0.5, z); scene.add(m); }
// الجبل والكهف (مكعبات حجرية بنفسجية فاتحة)
const mount = new THREE.Group(); mount.position.set(6.2, 0, -2.2); scene.add(mount);
const ST = ['#a29bfe', '#8f87f1', '#b8b2ff', '#9c94f5'];
for (let y = 0; y < 6; y++) for (let x = -3 + Math.floor(y / 2); x <= 3 - Math.floor(y / 2); x++) for (let z = -2; z <= 1; z++) {
  if (y < 3 && z >= 0 && x >= -1 && x <= 0) continue;   // فتحة الكهف
  const s = 0.98 + R() * 0.04; const b = rbox(s, s, s, ST[Math.floor(R() * 4)], { r: 0.12, rough: 0.5 }); b.position.set(x * 1.0, 0.5 + y, z); mount.add(b); }
const caveDark = rbox(1.9, 2.8, 0.2, '#1b1036', { r: 0.05 }); caveDark.position.set(-0.5, 1.4, -0.45); mount.add(caveDark);
mount.rotation.y = -0.75;
// أشجار وأزهار وغيوم
function tree(x, z, s = 1) { const g = new THREE.Group(); for (let i = 0; i < 3; i++) { const t = rbox(0.6, 1, 0.6, '#9a6634', { r: 0.06 }); t.position.y = 0.5 + i; g.add(t); }
  [[0, 3.6, 0, 1.8], [-0.7, 3.1, 0.2, 1.1], [0.7, 3.2, -0.2, 1.2], [0, 4.4, 0, 1.1]].forEach(([a, b, c, w]) => { const l = rbox(w, w, w, ['#2bcf6b', '#20c05f', '#3be07a'][Math.floor(R() * 3)], { r: 0.18 }); l.position.set(a, b, c); g.add(l); });
  g.position.set(x, 0, z); g.scale.setScalar(s); scene.add(g); }
tree(-6.5, -4.5, 1.1); tree(-3.2, -7, 0.9); tree(1.5, -7.5, 1); tree(-8.5, -1.5, 0.8);
const FL = ['#ff5fa2', '#ffd23f', '#7b61ff', '#ff8c42', '#3ec1ff', '#ff4d6d'];
for (let i = 0; i < 40; i++) { const x = (R() - 0.5) * 18, z = -8 + R() * 11; if (x > 2.5 && z < 0) continue;
  const f = rbox(0.22, 0.22, 0.22, FL[i % 6], { rough: 0.25 }); f.position.set(x, 0.32, z); scene.add(f); const s = rbox(0.07, 0.3, 0.07, '#2f8f3a', { r: 0.02 }); s.position.set(x, 0.15, z); scene.add(s); }
const clouds = []; for (let i = 0; i < 5; i++) { const c = new THREE.Group(); for (let k = 0; k < 4; k++) { const b = rbox(1.6, 0.9, 1.2, '#ffffff', { r: 0.3, rough: 0.6, shadow: false }); b.position.set(k * 1.1 - 1.6, (k % 2) * 0.35, 0); c.add(b); } c.position.set(-14 + i * 7, 10 + R() * 3, -14); scene.add(c); clouds.push(c); }

/* ---------------- التنين الصغير ---------------- */
function dragonFace(kind) { const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); g.fillStyle = '#1fd18b'; g.fillRect(0, 0, 256, 256);
  const eye = (x, y, r = 30) => { g.fillStyle = '#fff'; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.fillStyle = '#2b1b4a'; g.beginPath(); g.arc(x + 4, y + 4, r * 0.58, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(x + 12, y - 6, r * 0.2, 0, 7); g.fill(); };
  g.lineCap = 'round'; g.strokeStyle = '#2b1b4a'; g.lineWidth = 12;
  if (kind === 'sneeze') { g.beginPath(); g.moveTo(50, 110); g.lineTo(100, 128); g.lineTo(50, 146); g.moveTo(206, 110); g.lineTo(156, 128); g.lineTo(206, 146); g.stroke(); }
  else if (kind === 'laugh') { g.beginPath(); g.moveTo(50, 135); g.quadraticCurveTo(80, 95, 110, 135); g.moveTo(146, 135); g.quadraticCurveTo(176, 95, 206, 135); g.stroke(); }
  else if (kind === 'sad' || kind === 'cry') { eye(80, 130, 26); eye(176, 130, 26); g.beginPath(); g.moveTo(45, 80); g.lineTo(105, 98); g.moveTo(211, 80); g.lineTo(151, 98); g.stroke();
    if (kind === 'cry') { g.fillStyle = '#4dabf7'; [[70, 175], [186, 175], [62, 215], [194, 215]].forEach(([x, y]) => { g.beginPath(); g.ellipse(x, y, 11, 17, 0, 0, 7); g.fill(); }); } }
  else if (kind === 'shock') { eye(80, 125, 36); eye(176, 125, 36); }
  else { eye(80, 125); eye(176, 125); }
  if (kind !== 'shock') { g.fillStyle = 'rgba(255,120,170,.45)'; g.beginPath(); g.arc(40, 190, 20, 0, 7); g.arc(216, 190, 20, 0, 7); g.fill(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
const DF = {}; ['happy', 'sad', 'cry', 'shock', 'sneeze', 'laugh'].forEach(k => DF[k] = dragonFace(k));
function snoutTex(kind) { const c = document.createElement('canvas'); c.width = 256; c.height = 160; const g = c.getContext('2d'); g.fillStyle = '#3ee6a0'; g.fillRect(0, 0, 256, 160);
  g.fillStyle = '#145c45'; g.beginPath(); g.ellipse(80, 45, 14, 10, 0, 0, 7); g.ellipse(176, 45, 14, 10, 0, 0, 7); g.fill();
  g.strokeStyle = '#2b1b4a'; g.lineWidth = 10; g.lineCap = 'round';
  if (kind === 'open') { g.fillStyle = '#8a1c2c'; g.beginPath(); g.ellipse(128, 110, 60, 34, 0, 0, 7); g.fill(); }
  else if (kind === 'sad') { g.beginPath(); g.moveTo(80, 125); g.quadraticCurveTo(128, 95, 176, 125); g.stroke(); }
  else { g.beginPath(); g.moveTo(70, 100); g.quadraticCurveTo(128, 145, 186, 100); g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
const SN = { smile: snoutTex('smile'), open: snoutTex('open'), sad: snoutTex('sad') };
const GR = '#1fd18b', BELLY = '#ffe066', WING = '#b197fc', SPK = '#ff922b';
const dragon = { root: new THREE.Group(), body: new THREE.Group() }; dragon.root.add(dragon.body); scene.add(dragon.root);
{ const b = dragon.body;
  const torso = rbox(1.3, 1.15, 1.7, GR, { r: 0.3 }); torso.position.set(0, 1.05, 0); b.add(torso);
  const belly = rbox(0.8, 0.7, 0.1, BELLY, { r: 0.05 }); belly.position.set(0, 1.0, 0.86); b.add(belly);
  dragon.legs = [[-0.42, 0.55], [0.42, 0.55], [-0.42, -0.55], [0.42, -0.55]].map(([x, z]) => { const p = new THREE.Group(); p.position.set(x, 0.55, z); const l = rbox(0.38, 0.6, 0.42, GR, { r: 0.12 }); l.position.y = -0.27; p.add(l); b.add(p); return p; });
  const neck = new THREE.Group(); neck.position.set(0, 1.55, 0.6); b.add(neck); dragon.neck = neck;
  const skin = new THREE.MeshStandardMaterial({ color: GR, roughness: 0.35 }); dragon.faceM = new THREE.MeshStandardMaterial({ map: DF.happy, roughness: 0.35 });
  const head = new THREE.Mesh(new (rbox(1, 1, 1, '#000').geometry.constructor)(1.15, 1.0, 1.0, 3, 0.25), [skin, skin, skin, skin, dragon.faceM, skin]);
  head.castShadow = true; head.position.set(0, 0.55, 0.25); neck.add(head); dragon.head = head;
  dragon.snM = new THREE.MeshStandardMaterial({ map: SN.smile, roughness: 0.35 });
  const snout = new THREE.Mesh(new (head.geometry.constructor)(0.78, 0.46, 0.5, 3, 0.15), [skin, skin, skin, skin, dragon.snM, skin]); snout.position.set(0, -0.22, 0.62); head.add(snout); dragon.snout = snout;
  [-0.32, 0.32].forEach(x => { const h = rbox(0.14, 0.34, 0.14, '#ffd43b', { r: 0.05 }); h.position.set(x, 0.62, -0.1); h.rotation.z = -x * 0.6; head.add(h); });
  for (let i = 0; i < 4; i++) { const s = rbox(0.18, 0.28, 0.22, SPK, { r: 0.06 }); s.position.set(0, 1.72, 0.45 - i * 0.42); b.add(s); }
  const tail = new THREE.Group(); tail.position.set(0, 0.95, -0.85); b.add(tail); dragon.tail = [];
  let par = tail; [0.7, 0.55, 0.4].forEach((s, i) => { const g = new THREE.Group(); g.position.z = i ? -0.45 : 0; const m = rbox(s, s, 0.6, GR, { r: 0.15 }); m.position.z = -0.3; g.add(m); par.add(g); dragon.tail.push(g); par = g; });
  const tip = rbox(0.3, 0.3, 0.3, SPK, { r: 0.08 }); tip.position.z = -0.65; tip.rotation.y = PI / 4; par.add(tip);
  dragon.wings = [-1, 1].map(sd => { const p = new THREE.Group(); p.position.set(sd * 0.6, 1.5, -0.1); const w = rbox(1.2, 0.08, 0.9, WING, { r: 0.04 }); w.position.x = sd * 0.6; p.add(w); const w2 = rbox(0.6, 0.08, 0.6, '#9775fa', { r: 0.04 }); w2.position.set(sd * 1.25, 0, -0.15); p.add(w2); b.add(p); p.userData.sd = sd; return p; });
}
function setDFace(k, s) { if (dragon.fk !== k) { dragon.fk = k; dragon.faceM.map = DF[k]; dragon.faceM.needsUpdate = true; } if (dragon.sk !== s) { dragon.sk = s; dragon.snM.map = SN[s]; dragon.snM.needsUpdate = true; } }

/* ---------------- سند ---------------- */
const sanad = character({ skin: '#f2c49b', shirt: '#ff7a1a', stripe: '#ffffff', pants: '#2f4ab0', shoes: '#f4f4f4', hairColor: '#4a2c17',
  hair: [[0.92, 0.22, 0.92, 0, 0.42, 0], [0.92, 0.5, 0.2, 0, 0.2, -0.38], [0.3, 0.16, 0.2, 0.25, 0.32, 0.4]] });
scene.add(sanad.root);
const sootMats = []; sanad.root.traverse(o => { if (o.isMesh) [].concat(o.material).forEach(m => { if (m.color && !m.map) sootMats.push([m, m.color.clone()]); }); });
const SOOT = new THREE.Color('#3a3a3a');
function soot(k) { sootMats.forEach(([m, c]) => m.color.copy(c).lerp(SOOT, k)); }
// تفاحة
const apple = new THREE.Group(); { const a = rbox(0.5, 0.48, 0.5, '#ff2d55', { r: 0.18, rough: 0.2 }); apple.add(a); const st = rbox(0.06, 0.18, 0.06, '#7a4b24', { r: 0.02 }); st.position.y = 0.3; apple.add(st); const lf = rbox(0.22, 0.05, 0.12, '#40c057', { r: 0.02 }); lf.position.set(0.12, 0.33, 0); lf.rotation.z = 0.5; apple.add(lf); }
scene.add(apple);
// نار المخيم
const camp = new THREE.Group(); camp.position.set(0.2, 0, 1.6); scene.add(camp);
[0, 1, 2].forEach(i => { const l = rbox(1.1, 0.22, 0.22, '#8b5a2b', { r: 0.08 }); l.rotation.y = i * PI / 3; l.position.y = 0.12; camp.add(l); });
for (let i = 0; i < 8; i++) { const s = rbox(0.3, 0.22, 0.3, '#868e96', { r: 0.08 }); const a = i / 8 * PI * 2; s.position.set(Math.cos(a) * 0.75, 0.1, Math.sin(a) * 0.75); camp.add(s); }
const campLight = new THREE.PointLight('#ffa94d', 0, 7, 1.6); campLight.position.set(0, 0.8, 0); camp.add(campLight);

/* ---------------- جسيمات: نار، دخان، دموع، قلوب، قصاصات ---------------- */
function pool(n, mk) { const a = []; for (let i = 0; i < n; i++) { const m = mk(i); m.visible = false; scene.add(m); a.push(m); } return a; }
const FIRE = ['#fff3bf', '#ffd43b', '#ff922b', '#ff6b6b'];
const fire = pool(90, i => { const m = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.42, 0.42), new THREE.MeshBasicMaterial({ color: FIRE[i % 4], transparent: true })); m.material.color.multiplyScalar(1.6); return m; });
const smoke = pool(26, () => rbox(0.5, 0.5, 0.5, '#adb5bd', { r: 0.2, shadow: false }));
smoke.forEach(s => { s.material.transparent = true; });
const tears = pool(10, () => new THREE.Mesh(new THREE.SphereGeometry(0.07, 10, 8), new THREE.MeshStandardMaterial({ color: '#4dabf7', roughness: 0.1 })));
function heartTex() { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); g.fillStyle = '#ff4d8d'; g.beginPath(); g.moveTo(64, 112); g.bezierCurveTo(-10, 60, 20, 0, 64, 34); g.bezierCurveTo(108, 0, 138, 60, 64, 112); g.fill(); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
const HT = heartTex(); const hearts = pool(6, () => new THREE.Sprite(new THREE.SpriteMaterial({ map: HT, transparent: true })));
const CONF = ['#ff3b6b', '#ffd23f', '#33d1ff', '#7cff6b', '#c77dff', '#ff8c42'];
const conf = pool(60, i => rbox(0.14, 0.14, 0.03, CONF[i % 6], { r: 0.02, shadow: false }));
// تشغيل النار: من فم التنين نحو اتجاه، بين t0 و t0+dur، بقوة
function emitFire(t, t0, dur, power, target, base, startIdx, count) {
  for (let i = 0; i < count; i++) { const m = fire[startIdx + i], R2 = rnd(500 + startIdx + i), life = 0.45 + R2() * 0.35, st = t0 + R2() * dur, k = (t - st) / life;
    m.visible = k > 0 && k < 1; if (!m.visible) continue;
    const spread = 0.25 + 0.6 * k * power, dir = target.clone().sub(base).normalize();
    const side = V(-dir.z, 0, dir.x);
    m.position.copy(base).addScaledVector(dir, k * power * 3.2).addScaledVector(side, (R2() - 0.5) * spread * 2).add(V(0, (R2() - 0.4) * spread + k * 0.5, 0));
    m.scale.setScalar((1 - k) * (0.8 + power * 0.7)); m.material.opacity = 1 - k * 0.6; m.rotation.set(k * 5 + i, k * 3, 0); } }

/* ---------------- الكاميرا ---------------- */
const CAM_FAR = 1.35;   // إبعاد الكاميرا عن المشهد (بلا زوم) — تفضيل ثابت للمستخدم
const CAM = [ // [t, pos, look]
  [0, [-10, 3.4, 7.5], [3, 1.8, -2]], [3.8, [-6.5, 3.0, 7.5], [2.5, 1.6, -1.5]],
  [4.6, [0.3, 2.8, 9.5], [0.6, 1.5, -0.2]], [8.4, [0.2, 2.6, 8.2], [0.3, 1.6, 0]],
  [8.5, [-2.4, 2.4, 4.9], [-0.6, 1.9, 0.4]], [10.9, [-2.6, 2.4, 5.1], [-0.8, 1.9, 0.4]],
  [11.0, [0.0, 2.9, 10.5], [-1.5, 1.5, 0]], [12.0, [0.5, 2.6, 7.2], [1.6, 1.7, 0]],
  [13.4, [1.2, 2.4, 5.4], [1.8, 1.8, -0.2]],
  [13.5, [-2.5, 2.9, 9.5], [-2.2, 1.5, 0]], [16.8, [0.0, 2.8, 8.6], [0.2, 1.5, 0.2]],
  [20.0, [0.4, 2.7, 8.0], [0.3, 1.4, 0.6]],
  [24.0, [0.8, 3.0, 9.0], [0.3, 1.4, 0.6]], [25.2, [0.6, 2.6, 9.6], [0.0, 2.4, 0]], [27.2, [-1.6, 1.7, 12.5], [-0.6, 4.3, -0.6]], [29.6, [-1.8, 1.8, 12.5], [-0.4, 4.6, -0.8]], [33, [-2.6, 2.2, 10.5], [3.5, 6.5, -14]],
];
function camAt(t) { let i = 0; while (i < CAM.length - 1 && CAM[i + 1][0] <= t) i++; const a = CAM[i], b = CAM[Math.min(i + 1, CAM.length - 1)];
  const cut = b[0] - a[0] < 0.25, q = b === a || cut ? 0 : sm((t - a[0]) / (b[0] - a[0])); const look = a[2].map((x, k) => lerp(x, b[2][k], q)); return { pos: a[1].map((x, k) => look[k] + (lerp(x, b[1][k], q) - look[k]) * CAM_FAR), look }; }

/* ---------------- الزمن ---------------- */
const SNEEZE = 8.55;
// مسار الطيران: صعود عالٍ فوق سند ← دورة كاملة فوق رأسه ← ابتعاد واضح نحو الجبال البعيدة
function flyPath(t) {
  if (t < 27.0) { const k = sm(seg(t, 25.0, 27.0)); return V(lerp(1.6, 0.4, k), k * 6.5 + Math.sin(t * 3) * 0.15, lerp(-0.4, -0.2, k)); }
  if (t < 29.6) { const a = seg(t, 27.0, 29.6) * PI * 2; return V(-1.1 + Math.cos(a) * 1.5, 6.5 + Math.sin(t * 3) * 0.25, -0.2 - Math.sin(a) * 1.0 - 1.0 * (1 - Math.cos(a)) * 0); }
  const k = seg(t, 29.6, 33); const e = k * k * (3 - 2 * k) * 0.5 + k * 0.5;
  return V(lerp(0.4, 14, e), lerp(6.5, 13, e) + Math.sin(t * 3) * 0.2, lerp(-0.2, -38, e)); }
function holdAt(obj, ch, off) { ch.root.updateMatrixWorld(true); obj.position.copy(ch.aR.localToWorld(V(...off))); }
function update(t) {
  clouds.forEach((c, i) => c.position.x = -14 + i * 7 + t * 0.25);
  // --- سند
  let sx = -1.1, sry = PI / 2 - 0.6, Pz = {}, face = 'happy';
  if (t < 4.2) { const q = seg(t, 0, 4.0); sx = lerp(-7, -1.1, sm(q * 1.08)); sry = PI / 2 - 0.6 * seg(t, 3.4, 4.2); Pz = q < 0.98 ? walk(t) : {}; }
  else if (t < SNEEZE) { Pz = { turn: t > 6.4 ? 0.0 : 0 }; face = t < 5.3 ? 'shock' : 'happy'; if (t > 7.2) Pz = { aR: -0.6 + Math.sin(t * 6) * 0.15, nod: 0.1 }; }
  else if (t < 11) { const k = seg(t, SNEEZE, SNEEZE + 0.25); Pz = { lean: -0.25 * k, y: Math.sin(clamp((t - SNEEZE) / 0.4) * PI) * 0.15 }; face = t < SNEEZE + 0.35 ? 'shock' : 'burnt'; }
  else if (t < 13.4) { const q = seg(t, 11.3, 13.2); sx = lerp(-1.1, -9, q * q); sry = -PI / 2; Pz = q > 0 ? { ...walk(t * 1.6, 1.4), lean: 0.25 } : {}; face = 'burnt'; }
  else if (t < 17) { const q = seg(t, 14.0, 16.6); sx = lerp(-8, -1.1, sm(q)); sry = q < 1 ? PI / 2 : PI / 2 - 0.6; Pz = q < 1 ? { ...walk(t), aR: -1.2 } : { aR: -1.2 }; face = 'happy'; }
  else if (t < 20) { Pz = { aR: lerp(-1.2, -1.5, seg(t, 17, 17.5)), lean: 0.1 }; face = t > 18.6 ? 'laugh' : 'happy'; if (t > 18.4) Pz = { aR: lerp(-1.5, 0, seg(t, 18.4, 18.8)) }; }
  else if (t < 24) { face = 'laugh'; Pz = { aL: -0.4, aR: -0.4 }; }
  else { face = 'laugh'; const w = Math.sin(t * 10); Pz = t > 25 ? { aR: -2.9 + w * 0.3, aRz: -0.3, y: Math.abs(Math.sin(t * 5)) * 0.25 } : {}; sry = PI / 2 - 0.6 - sm(seg(t, 24.5, 25.5)) * 0.5; }
  sanad.root.position.set(sx, 0, 0.6); sanad.root.rotation.y = sry; pose(sanad, Pz); setFace(sanad, face);
  soot(face === 'burnt' ? 0.6 : 0);
  // --- التنين
  let dx = 4.2, dz = -0.4, dy = 0, dry = -PI / 2 + 0.55, df = 'happy', ds = 'smile';
  if (t < 4.6) { dx = 4.4; dragon.root.visible = t > 4.0; dy = 0; df = 'shock'; }
  else if (t < 6.4) { const q = seg(t, 4.6, 6.2); dx = lerp(4.4, 1.6, sm(q)); df = 'happy'; }
  else dx = 1.6;
  if (t >= 4.0) dragon.root.visible = true; else dragon.root.visible = false;
  // العطسة: تحضير (الرأس للخلف) ثم انفجار
  let neckX = 0;
  if (t > 7.0 && t < SNEEZE) { const k = seg(t, 7.0, SNEEZE); neckX = -0.5 * sm(k); df = 'sneeze'; ds = k > 0.6 ? 'open' : 'smile'; }
  if (t >= SNEEZE && t < 9.4) { neckX = 0.35 * (1 - seg(t, SNEEZE, 9.4)); df = 'sneeze'; ds = 'open'; }
  if (t >= 9.4 && t < 11.2) { df = 'shock'; ds = 'open'; }
  if (t >= 11.2 && t < 17.2) { df = t < 12 ? 'sad' : 'cry'; ds = 'sad'; }
  if (t >= 17.2 && t < 18.6) { df = 'shock'; ds = 'smile'; }
  if (t >= 18.6) { df = t > 19.2 ? 'laugh' : 'happy'; ds = t > 18.7 && t < 19.6 ? 'open' : 'smile'; }
  if (t >= 20.4 && t < 21.8) { ds = 'open'; df = 'happy'; }
  // الطيران
  if (t > 25.0) { const P0 = flyPath(t), P1 = flyPath(t + 0.05); dx = P0.x; dy = P0.y; dz = P0.z; dry = Math.atan2(P1.x - P0.x, P1.z - P0.z); df = 'laugh'; }
  dragon.root.position.set(dx, dy, dz); dragon.root.rotation.y = dry;
  const walking = (t > 4.6 && t < 6.2); dragon.legs.forEach((l, i) => l.rotation.x = walking ? Math.sin(t * 10 + (i % 2) * PI) * 0.5 : 0);
  dragon.body.position.y = walking ? Math.abs(Math.sin(t * 10)) * 0.06 : 0;
  dragon.neck.rotation.x = neckX + (t > 11.2 && t < 17.2 ? 0.25 : 0) + Math.sin(t * 1.5) * 0.04;
  dragon.tail.forEach((g, i) => g.rotation.y = Math.sin(t * (df === 'laugh' ? 7 : 2.5) - i * 0.6) * (0.25 + i * 0.1));
  const flap = t > 25 ? Math.sin(t * 16) * 0.8 : (df === 'laugh' ? Math.sin(t * 9) * 0.35 : Math.sin(t * 2) * 0.08);
  dragon.wings.forEach(w => w.rotation.z = w.userData.sd * (0.25 + flap));
  setDFace(df, ds);
  // --- النار: عطسة كبيرة نحو سند، ثم نار هادئة للمخيم
  dragon.root.updateMatrixWorld(true);
  const mouth = dragon.snout.localToWorld(V(0, -0.05, 0.35));
  emitFire(t, SNEEZE, 0.55, 1.0, sanad.head.getWorldPosition(V(0, 0, 0)), mouth, 0, 60);
  emitFire(t, 20.4, 1.2, 0.3, V(0.2, 0.3, 1.6), mouth, 60, 30);
  // --- نار المخيم (تشتعل بعد النفخة الهادئة)
  const lit = sm(seg(t, 21.0, 21.6)); camp.visible = t > 19.6; campLight.intensity = lit * (2.2 + Math.sin(t * 13) * 0.4);
  if (!camp.userData.fl) { camp.userData.fl = []; for (let i = 0; i < 22; i++) { const f = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.26, 0.26), new THREE.MeshBasicMaterial({ color: FIRE[i % 4] })); f.material.color.multiplyScalar(1.5); camp.add(f); camp.userData.fl.push(f); } }
  camp.userData.fl.forEach((f, i) => { const ph = ((t * 1.6 + i * 0.137) % 1); f.visible = lit > 0.05; f.position.set(Math.sin(i * 2.3) * 0.25 * (1 - ph), 0.3 + ph * 1.5, Math.cos(i * 1.7) * 0.25 * (1 - ph)); f.scale.setScalar((1 - ph) * 1.3 * lit); });
  // --- دخان: من الكهف في البداية، ومن رأس سند بعد التسخيم
  smoke.forEach((s, i) => { let on = false, base, ph, R3 = rnd(900 + i);
    if (i < 14) { ph = ((t * 0.35 + i / 14) % 1); on = t < 4.6; base = V(5.6 + R3() * 0.3, 2.8, -1.2); }
    else { ph = ((t * 0.8 + (i - 14) / 12) % 1); on = t > SNEEZE + 0.3 && t < 13.2; base = sanad.head.getWorldPosition(V(0, 0, 0)).add(V(0, 0.45, 0)); }
    s.visible = on; if (!on) return; s.position.copy(base).add(V(Math.sin(ph * 6 + i) * 0.35, ph * 2.2, 0)); s.scale.setScalar(0.4 + ph * 1.1); s.material.opacity = 0.8 * (1 - ph); });
  // --- دموع التنين
  tears.forEach((d, i) => { const ph = ((t * 1.3 + i * 0.21) % 1); d.visible = t > 12 && t < 17.2; if (!d.visible) return; const hp = dragon.head.localToWorld(V((i % 2 ? 0.3 : -0.3), 0.05, 0.52)); d.position.copy(hp).add(V(0, -ph * 1.3, 0.1 * ph)); d.scale.setScalar(1 - ph * 0.5); });
  // --- التفاحة: يحملها سند ثم يقدّمها، فيأكلها التنين
  apple.visible = t > 13.5 && t < 19.2;
  if (t < 18.5) holdAt(apple, sanad, [0, -1.02, 0.15]);
  else { const k = sm(seg(t, 18.5, 18.85)); const m = dragon.snout.localToWorld(V(0, 0, 0.3)); apple.position.lerp(m, k); apple.scale.setScalar(1 - seg(t, 18.85, 19.2)); }
  if (t <= 18.5) apple.scale.setScalar(1);
  // --- قلوب حول التنين بعد الأكل
  hearts.forEach((h, i) => { const st = 19.2 + i * 0.25, k = (t - st) / 1.6; h.visible = k > 0 && k < 1 && t < 25; if (!h.visible) return; const hp = dragon.head.getWorldPosition(V(0, 0, 0)); h.position.set(hp.x + (i - 2.5) * 0.35, hp.y + 0.6 + k * 1.6, hp.z + 0.3); h.scale.setScalar(0.85 * eob(clamp(k * 3)) * (1 - k * 0.5)); h.material.opacity = 1 - k; });
  // --- قصاصات الختام
  conf.forEach((c, i) => { const R5 = rnd(300 + i), st = 25.5 + R5() * 1.0, k = (t - st) / 2.4; c.visible = k > 0 && k < 1; if (!c.visible) return; const a = R5() * 6.28, sp = 1 + R5() * 2.5; c.position.set(Math.cos(a) * sp * k, 2 + Math.sin(k * PI) * 4 - k * 2, Math.sin(a) * sp * k); c.rotation.set(k * 10 + i, k * 7, i); });
  // --- اهتزاز الكاميرا عند العطسة
  const C = camAt(t), sh = t > SNEEZE && t < SNEEZE + 0.5 ? (1 - seg(t, SNEEZE, SNEEZE + 0.5)) * 0.12 : 0;
  cam.position.set(C.pos[0] + Math.sin(t * 90) * sh, C.pos[1] + Math.cos(t * 77) * sh, C.pos[2]); cam.lookAt(...C.look);
  comp.render();
}
window.seek = t => { update(t); return true; };
window.engineReady = Promise.resolve(true);
window.DURATION = 33;
