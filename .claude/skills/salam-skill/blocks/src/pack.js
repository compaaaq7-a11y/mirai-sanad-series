// محرّك «باقة الشورتس»: كلام عربي ثلاثي الأبعاد يظهر على وقت كل كلمة، وكاميرا لا تتوقف، ومجسّمات لكل لقطة.
// أربعة عوالم: sana (توهّج كحلي) · marsh (مرشملو وردي) · ufuq (سماء وغيوم) · wajiha (واجهة جوال فاخرة).
// المواصفات تُكتب في pack_spec.json بواسطة shorts-pack/pack.py.
import { THREE, setup, rbox, clamp, sm, lerp, eob, seg, rnd } from './lib.js';
import SPEC from './pack_spec.json';

const P = new URLSearchParams(location.search), W = +(P.get('w') || 540), H = +(P.get('h') || 960);
const PI = Math.PI, V = (x, y, z) => new THREE.Vector3(x, y, z);

const STYLES = {
  sana: { sky: ['#01040f', '#0a1f52'], font: 'Tajawal', file: 'Tajawal-800', weight: 800, face: '#ffffff', depth: '#1d4ed8', hi: '#9fd3ff',
    glow: 1.12, hiGlow: 1.7, bloom: [0.55, 0.4, 0.35], expo: 1.0, floor: '#050b1f', props: ['phone', 'orb', 'clock', 'cube'], sway: 0.35 },
  marsh: { sky: ['#f6edff', '#dccbff'], font: 'Baloo Bhaijaan 2', file: 'BalooBhaijaan2-800', weight: 800, face: '#ff4f9a', depth: '#b8326c', hi: '#8b5cf6',
    glow: 1.0, hiGlow: 1.15, bloom: [0.06, 0.3, 0.99], expo: 0.95, floor: '#e9dcff', props: ['button', 'note', 'candy', 'ribbon'], sway: 0.2 },
  ufuq: { sky: ['#5aa8ff', '#eef6ff'], font: 'IBM Plex Sans Arabic', file: 'IBMPlexSansArabic-700', weight: 700, face: '#17307a', depth: '#a9c1f0', hi: '#2563eb',
    glow: 1.0, hiGlow: 1.0, bloom: [0.1, 0.4, 0.99], expo: 0.95, floor: null, props: ['card', 'list', 'photo', 'card'], sway: 0.12 },
  wajiha: { sky: ['#06122b', '#123a7a'], font: 'Tajawal', file: 'Tajawal-800', weight: 800, face: '#ffffff', depth: '#4b5d82', hi: '#5fb0ff',
    glow: 1.15, hiGlow: 1.6, bloom: [0.35, 0.5, 0.6], expo: 0.95, floor: '#071630', props: ['phone', 'layers', 'logo', 'phone'], sway: 0.5 },
};
const S = STYLES[SPEC.style] || STYLES.sana;
const { scene, cam, comp, bloom, r: renderer, sun } = setup(W, H, S.sky);
bloom.strength = S.bloom[0]; bloom.radius = S.bloom[1]; bloom.threshold = S.bloom[2]; renderer.toneMappingExposure = S.expo;
const R = rnd(SPEC.seed || 7);
const BRAND = SPEC.brand ? SPEC.brand.replace(/\s*\|\s*/g, ' و') : null;
const isDark = SPEC.style === 'sana' || SPEC.style === 'wajiha';
if (isDark) { scene.environmentIntensity = 0.6; sun.intensity = 0.6; }
cam.fov = 40; cam.updateProjectionMatrix();
scene.fog = new THREE.Fog(S.sky[1], 16, 48);

/* ---------------- النص: كل كلمة لوح بطبقات عمق (مظهر مجسّم) ---------------- */
function wordMesh(str, h) {
  const c = document.createElement('canvas'), g = c.getContext('2d'), px = 260;
  const F = `${S.weight} ${px}px "${S.font}"`; g.font = F; const w = Math.ceil(g.measureText(str).width) + 60; c.width = w; c.height = Math.round(px * 1.6);
  const draw = (col, front) => { g.clearRect(0, 0, c.width, c.height); g.font = F; g.textAlign = 'center'; g.textBaseline = 'middle'; g.direction = 'rtl'; g.lineJoin = 'round';
    if (SPEC.style === 'marsh') { g.lineWidth = front ? 14 : 16; g.strokeStyle = front ? '#ffffff' : col; g.strokeText(str, c.width / 2, c.height * 0.55); }   // حدّ أبيض رفيع يفصل الحروف
    g.fillStyle = front && SPEC.style === 'marsh' ? '#ff4f9a' : col; g.fillText(str, c.width / 2, c.height * 0.55); };
  const tex = (col, front) => { draw(col, front); const cc = document.createElement('canvas'); cc.width = c.width; cc.height = c.height; cc.getContext('2d').drawImage(c, 0, 0); const t = new THREE.CanvasTexture(cc); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; };
  const ww = h * c.width / c.height, grp = new THREE.Group(), geo = new THREE.PlaneGeometry(ww, h);
  const K = SPEC.style === 'ufuq' ? 4 : 14, dt = tex(S.depth);
  for (let k = K; k >= 1; k--) { const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: dt, transparent: true, depthWrite: false })); m.position.set(0, -k * 0.0028, -k * 0.008); m.material.color.setScalar(1 - k / (K * 2.2)); grp.add(m); }
  const front = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: tex('#ffffff', true), transparent: true, depthWrite: false }));
  grp.add(front);
  grp.userData = { ...grp.userData, front, width: ww }; return grp;
}

/* ---------------- تقطيع الكلام إلى لقطات ---------------- */
const words = SPEC.words.map(w => ({ ...w })), shots = [];
if (SPEC.brand && SPEC.endcard !== false && words.length) {   // بطاقة ختام تلقائية: اسم المتجر/الحساب
  const last = words[words.length - 1]; last.p = true; let t = last.end + 0.45;
  SPEC.brand.split('|').forEach((part, pi, arr) => { part.trim().split(/\s+/).forEach((b, bi, ws) => { words.push({ w: b, start: t, end: t + 0.5, end_card: true, p: bi === ws.length - 1 }); t += 0.2; }); t += 0.55; }); }
{ let cur = [];
  words.forEach((w, i) => { cur.push(i); const nx = words[i + 1]; const punct = (w.p && !(w.end_card && nx && nx.end_card)) || (!w.end_card && /[،,.!؟?:]$/.test(w.w)) || (nx && nx.end_card && !w.end_card); const gap = nx ? nx.start - w.end : 9;
    if ((cur.length >= (SPEC.perShot || 3) && !(w.end_card && nx && nx.end_card)) || punct || gap > 0.35 || !nx) { shots.push(cur); cur = []; } }); }
const DUR = Math.max(SPEC.duration || 0, words.length ? words[words.length - 1].end + 1.4 : 5);

/* ---------------- المجسّمات ---------------- */
function uiCanvas(kind, wpx = 512, hpx = 1024) {
  const c = document.createElement('canvas'); c.width = wpx; c.height = hpx; const g = c.getContext('2d');
  const grd = g.createLinearGradient(0, 0, 0, hpx);
  if (kind === 'chat') { grd.addColorStop(0, '#0b1430'); grd.addColorStop(1, '#152a66'); g.fillStyle = grd; g.fillRect(0, 0, wpx, hpx);
    const B = (y, w, me) => { g.fillStyle = me ? '#3b82f6' : 'rgba(255,255,255,.14)'; g.beginPath(); g.roundRect(me ? wpx - w - 30 : 30, y, w, 70, 30); g.fill(); };
    [[160, 300, 0], [260, 220, 1], [360, 340, 0], [460, 180, 1], [560, 280, 0]].forEach(a => B(...a));
    g.fillStyle = 'rgba(255,255,255,.12)'; g.beginPath(); g.roundRect(30, hpx - 120, wpx - 60, 70, 35); g.fill(); }
  else if (kind === 'profile') { grd.addColorStop(0, '#0d0f16'); grd.addColorStop(1, '#161b2b'); g.fillStyle = grd; g.fillRect(0, 0, wpx, hpx);
    g.fillStyle = '#4da3ff'; g.beginPath(); g.arc(wpx / 2, 170, 80, 0, 7); g.fill();
    g.fillStyle = '#fff'; const bn = BRAND || 'متجري', bs = Math.min(46, Math.floor(46 * 14 / Math.max(14, bn.length))); g.font = `800 ${bs}px "${S.font}"`; g.textAlign = 'center'; g.direction = 'rtl'; g.fillText(bn, wpx / 2, 310);
    g.fillStyle = 'rgba(255,255,255,.35)'; g.fillRect(140, 340, wpx - 280, 14);
    const cols = ['#ff7a59', '#ffd166', '#06d6a0', '#4da3ff', '#c77dff', '#ef476f'];
    for (let i = 0; i < 9; i++) { g.fillStyle = cols[i % 6]; g.fillRect(20 + (i % 3) * 160, 400 + Math.floor(i / 3) * 190, 150, 180); } }
  else if (kind === 'card') { g.fillStyle = 'rgba(255,255,255,.92)'; g.fillRect(0, 0, wpx, hpx);
    g.fillStyle = '#dbe7ff'; g.beginPath(); g.roundRect(30, 30, wpx - 60, hpx * 0.42, 24); g.fill();
    g.fillStyle = '#7fb0ff'; g.beginPath(); g.moveTo(60, hpx * 0.4); g.lineTo(200, hpx * 0.22); g.lineTo(300, hpx * 0.33); g.lineTo(380, hpx * 0.25); g.lineTo(wpx - 60, hpx * 0.4); g.fill();
    [0.52, 0.6, 0.68].forEach((y, i) => { g.fillStyle = i ? '#c9d6f2' : '#4b6cb7'; g.beginPath(); g.roundRect(40, hpx * y, (wpx - 80) * (i ? 0.75 : 0.5), 26, 13); g.fill(); }); }
  else if (kind === 'note') { g.fillStyle = '#ffd6e8'; g.fillRect(0, 0, wpx, hpx); g.strokeStyle = '#ff4f9a'; g.lineWidth = 12; g.lineCap = 'round';
    g.beginPath(); for (let x = 60; x < wpx - 60; x += 8) g.lineTo(x, hpx * 0.6 + Math.sin(x / 25) * 30); g.stroke();
    g.fillStyle = '#8b5cf6'; g.font = `800 90px "${S.font}"`; g.textAlign = 'center'; g.direction = 'rtl'; g.fillText(BRAND || 'حلو!', wpx / 2, hpx * 0.35); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
function phone(screen) { const g = new THREE.Group();
  g.add(rbox(1.5, 3.05, 0.16, '#0a0c12', { r: 0.2, metal: 0.7, rough: 0.22 }));
  const sc = new THREE.Mesh(new THREE.PlaneGeometry(1.36, 2.9), new THREE.MeshBasicMaterial({ map: uiCanvas(screen) })); sc.position.z = 0.082; g.add(sc);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.012, 8, 24), new THREE.MeshBasicMaterial({ color: '#222' })); rim.position.set(0, 1.35, 0.083); g.add(rim);
  const gc = document.createElement('canvas'); gc.width = 256; gc.height = 512; const gg = gc.getContext('2d'), lg = gg.createLinearGradient(0, 0, 256, 512);
  lg.addColorStop(0, 'rgba(255,255,255,0)'); lg.addColorStop(0.42, 'rgba(255,255,255,0)'); lg.addColorStop(0.5, 'rgba(255,255,255,0.28)'); lg.addColorStop(0.58, 'rgba(255,255,255,0)'); lg.addColorStop(1, 'rgba(255,255,255,0)');
  gg.fillStyle = lg; gg.fillRect(0, 0, 256, 512); const gt = new THREE.CanvasTexture(gc); gt.wrapS = gt.wrapT = THREE.RepeatWrapping;
  const glare = new THREE.Mesh(new THREE.PlaneGeometry(1.36, 2.9), new THREE.MeshBasicMaterial({ map: gt, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); glare.position.z = 0.086; g.add(glare);
  g.userData.screen = sc; g.userData.glare = gt; return g; }
function glowMat(col, k = 2) { const m = new THREE.MeshBasicMaterial({ color: col }); m.color.multiplyScalar(k); return m; }
const BUILD = {
  phone: () => { const g = phone(SPEC.style === 'wajiha' ? 'profile' : 'chat'); g.scale.setScalar(0.62); g.userData.spin = 1; return g; },
  orb: () => { const g = new THREE.Group(); const o = new THREE.Mesh(new THREE.IcosahedronGeometry(0.55, 1), new THREE.MeshStandardMaterial({ color: '#3b82f6', emissive: '#1d4ed8', emissiveIntensity: 1.5, flatShading: true, metalness: 0.3, roughness: 0.2 })); g.add(o);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.95, 0.025, 8, 80), glowMat('#7cc4ff', 2.2)); ring.rotation.x = PI / 2.4; g.add(ring); g.userData.spin = 0.6; return g; },
  clock: () => { const g = new THREE.Group(); const rim = new THREE.Mesh(new THREE.TorusGeometry(0.8, 0.09, 16, 64), new THREE.MeshStandardMaterial({ color: '#cfd8ea', metalness: 1, roughness: 0.18 })); g.add(rim);
    const face = new THREE.Mesh(new THREE.CircleGeometry(0.78, 48), new THREE.MeshStandardMaterial({ color: '#0b1430', roughness: 0.4 })); face.position.z = -0.02; g.add(face);
    for (let i = 0; i < 12; i++) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.14, 0.02), glowMat('#ffffff', 1.4)); const a = i / 12 * PI * 2; m.position.set(Math.sin(a) * 0.62, Math.cos(a) * 0.62, 0.01); m.rotation.z = -a; g.add(m); }
    const hh = new THREE.Group(), mh = new THREE.Group(); [[hh, 0.38, 0.06], [mh, 0.56, 0.035]].forEach(([p, l, w]) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, l, 0.02), glowMat('#ffffff', 1.6)); m.position.y = l / 2; p.add(m); p.position.z = 0.03; g.add(p); });
    g.userData.hands = [hh, mh]; return g; },
  cube: () => { const g = new THREE.Group(); const b = rbox(1, 1, 1, '#2563eb', { r: 0.18, metal: 0.3, rough: 0.15, emissive: '#1e3a8a', ei: 0.6 }); g.add(b);
    const e = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(1.02, 1.02, 1.02)), new THREE.LineBasicMaterial({ color: new THREE.Color('#9fd3ff').multiplyScalar(2) })); g.add(e); g.userData.spin = 0.8; g.userData.tumble = 1; return g; },
  button: () => { const g = new THREE.Group(); const base = rbox(1.6, 0.5, 1.1, '#f9e7ff', { r: 0.22, rough: 0.5 }); g.add(base);
    const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.46, 0.32, 40), new THREE.MeshStandardMaterial({ color: '#ff4f9a', roughness: 0.25 })); cap.position.y = 0.38; g.add(cap); g.userData.press = cap; g.rotation.x = 0.5; return g; },
  note: () => { const g = new THREE.Group(); const n = new THREE.Mesh(new THREE.BoxGeometry(1.4, 1.4, 0.03), [0, 0, 0, 0].map(() => new THREE.MeshStandardMaterial({ color: '#ffd6e8' })).concat([new THREE.MeshStandardMaterial({ map: uiCanvas('note', 512, 512), roughness: 0.7 }), new THREE.MeshStandardMaterial({ color: '#ffd6e8' })])); g.add(n); g.userData.flutter = 1; return g; },
  candy: () => { const g = new THREE.Group(); const C = ['#ff8fc7', '#b794ff', '#ffd36e', '#7ee0c3', '#ff6b9e'];
    for (let i = 0; i < 7; i++) { const s = new THREE.Mesh(new THREE.SphereGeometry(0.16 + R() * 0.16, 24, 16), new THREE.MeshStandardMaterial({ color: C[i % 5], roughness: 0.2 })); s.position.set((R() - 0.5) * 2, (R() - 0.5) * 1.2, (R() - 0.5) * 0.8); g.add(s); } g.userData.float = 1; return g; },
  ribbon: () => { const pts = []; for (let i = 0; i < 8; i++) pts.push(V(Math.sin(i * 1.3) * 1.1, (i - 3.5) * 0.3, Math.cos(i * 0.9) * 0.5));
    const m = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 120, 0.07, 12), new THREE.MeshStandardMaterial({ color: '#ff7eb6', roughness: 0.25 })); const g = new THREE.Group(); g.add(m); g.userData.spin = 0.4; return g; },
  card: () => { const g = new THREE.Group(); const m = new THREE.Mesh(new THREE.BoxGeometry(1.5, 1.9, 0.05), [0, 0, 0, 0].map(() => new THREE.MeshStandardMaterial({ color: '#ffffff' })).concat([new THREE.MeshStandardMaterial({ map: uiCanvas('card', 512, 640), roughness: 0.5 }), new THREE.MeshStandardMaterial({ color: '#f4f8ff' })]));
    m.material.forEach(x => { x.transparent = true; x.opacity = 0.95; }); g.add(m); g.userData.float = 1; g.userData.flutter = 0.4; return g; },
  photo: () => { const g = BUILD.card(); g.rotation.z = 0.12; return g; },
  list: () => { const g = new THREE.Group(); const items = SPEC.list || ['سهل', 'سريع', 'مجاني'];
    items.slice(0, 3).forEach((txt, i) => { const row = new THREE.Group(); row.add(rbox(2.2, 0.42, 0.1, '#ffffff', { r: 0.2, rough: 0.4 }));
      const dot = new THREE.Mesh(new THREE.CircleGeometry(0.13, 24), new THREE.MeshBasicMaterial({ color: '#2563eb' })); dot.position.set(-0.85, 0, 0.06); row.add(dot);
      const tw = wordMesh(txt, 0.26); tw.userData.front.material.color.set(S.face); tw.position.set(0.25, 0, 0.06); row.add(tw); row.position.y = 0.55 - i * 0.55; row.userData.i = i; g.add(row); });
    g.userData.rows = g.children; return g; },
  layers: () => { const g = new THREE.Group(); const ph = phone('profile'); g.add(ph); g.userData.layers = [];
    ['card', 'chat', 'note'].forEach((k, i) => { const p = new THREE.Mesh(new THREE.PlaneGeometry(1.36, 2.9 * (0.3 + i * 0.12)), new THREE.MeshBasicMaterial({ map: uiCanvas(k === 'note' ? 'profile' : k, 512, 512), transparent: true, opacity: 0.85 }));
      p.position.set(0, 0.7 - i * 0.7, 0.09); g.add(p); g.userData.layers.push(p); });
    g.scale.setScalar(0.62); g.userData.spin = 0.5; return g; },
  router: () => { const g = new THREE.Group(); g.add(rbox(1.9, 0.34, 1.15, '#10141d', { r: 0.12, metal: 0.55, rough: 0.25 }));
    const top = rbox(1.7, 0.04, 0.95, '#1b2233', { r: 0.02, metal: 0.8, rough: 0.2 }); top.position.y = 0.18; g.add(top);
    [-0.7, 0, 0.7].forEach((x, i) => { const a = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.06, 1.0, 16), new THREE.MeshStandardMaterial({ color: '#0d1018', metalness: 0.5, roughness: 0.3 })); a.position.set(x, 0.65, -0.5); a.rotation.z = (i - 1) * 0.25; g.add(a); });
    g.userData.leds = []; for (let i = 0; i < 6; i++) { const l = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.05, 0.02), glowMat(i < 4 ? '#34d399' : '#60a5fa', 2.4)); l.position.set(-0.55 + i * 0.22, 0.02, 0.585); g.add(l); g.userData.leds.push(l); }
    g.rotation.x = 0.35; return g; },
  receiver: () => { const g = new THREE.Group(); g.add(rbox(2.1, 0.36, 1.25, '#0b0e15', { r: 0.1, metal: 0.6, rough: 0.22 }));
    const c = document.createElement('canvas'); c.width = 512; c.height = 96; const x = c.getContext('2d'); x.fillStyle = '#02060f'; x.fillRect(0, 0, 512, 96);
    x.fillStyle = '#5fb0ff'; x.font = '700 64px "Oswald", monospace'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('4K  HD  ● LIVE', 256, 50);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const d = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 0.2), new THREE.MeshBasicMaterial({ map: t })); d.material.color.setScalar(1.6); d.position.set(0.2, 0, 0.63); g.add(d);
    const pw = new THREE.Mesh(new THREE.CircleGeometry(0.05, 16), glowMat('#ef4444', 2.5)); pw.position.set(-0.8, 0, 0.63); g.add(pw); g.userData.leds = [pw];
    const remote = rbox(0.28, 0.06, 0.9, '#151a26', { r: 0.03 }); remote.position.set(0.7, -0.15, 1.1); remote.rotation.y = -0.4; g.add(remote);
    g.rotation.x = 0.3; return g; },
  dish: () => { const g = new THREE.Group(); const pts = []; for (let i = 0; i <= 20; i++) { const r = i / 20 * 1.0; pts.push(new THREE.Vector2(r, r * r * 0.35)); }
    const d = new THREE.Mesh(new THREE.LatheGeometry(pts, 64), new THREE.MeshStandardMaterial({ color: '#e8edf5', metalness: 0.5, roughness: 0.25, side: THREE.DoubleSide })); d.rotation.x = PI / 2 + 0.35; g.add(d);
    const arm = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.9, 10), new THREE.MeshStandardMaterial({ color: '#9aa6b8', metalness: 0.8 })); arm.position.set(0, -0.1, 0.45); arm.rotation.x = PI / 2 - 0.35; g.add(arm);
    const lnb = rbox(0.12, 0.12, 0.2, '#1f2937', { r: 0.03 }); lnb.position.set(0, -0.25, 0.85); g.add(lnb);
    const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 1.3, 12), new THREE.MeshStandardMaterial({ color: '#6b7280', metalness: 0.8 })); pole.position.set(0, -0.8, -0.2); g.add(pole);
    g.userData.arcs = []; for (let i = 0; i < 3; i++) { const a = new THREE.Mesh(new THREE.TorusGeometry(0.35 + i * 0.28, 0.018, 8, 48, PI * 0.7), glowMat('#60a5fa', 2.2)); a.material.transparent = true; a.position.set(0, 0.55, 0.3); a.rotation.z = PI * 0.15; g.add(a); g.userData.arcs.push(a); }
    g.userData.base = 0.85; g.userData.spin = 0.35; return g; },
  wifi: () => { const g = new THREE.Group(); const dot = new THREE.Mesh(new THREE.SphereGeometry(0.12, 20, 14), glowMat('#93c5fd', 2.4)); dot.position.y = -0.55; g.add(dot);
    g.userData.arcs = []; for (let i = 0; i < 3; i++) { const a = new THREE.Mesh(new THREE.TorusGeometry(0.35 + i * 0.3, 0.06, 12, 48, PI / 2), glowMat('#60a5fa', 2.2)); a.material.transparent = true; a.rotation.z = PI / 4; a.position.y = -0.55; g.add(a); g.userData.arcs.push(a); } return g; },
  tv: () => { const g = new THREE.Group(); g.add(rbox(2.5, 1.5, 0.1, '#07090e', { r: 0.05, metal: 0.6, rough: 0.2 }));
    const ch = (kind) => { const c = document.createElement('canvas'); c.width = 640; c.height = 360; const x = c.getContext('2d');
      if (kind === 'sport') { const gr = x.createLinearGradient(0, 0, 0, 360); gr.addColorStop(0, '#0f7a3a'); gr.addColorStop(1, '#14a34d'); x.fillStyle = gr; x.fillRect(0, 0, 640, 360);
        for (let i = 0; i < 8; i++) { x.fillStyle = i % 2 ? 'rgba(255,255,255,.05)' : 'rgba(0,0,0,.05)'; x.fillRect(i * 80, 0, 80, 360); }
        x.strokeStyle = 'rgba(255,255,255,.85)'; x.lineWidth = 5; x.strokeRect(30, 30, 580, 300); x.beginPath(); x.moveTo(320, 30); x.lineTo(320, 330); x.stroke(); x.beginPath(); x.arc(320, 180, 55, 0, 7); x.stroke();
        x.fillStyle = '#fff'; x.beginPath(); x.arc(400, 200, 12, 0, 7); x.fill();
        x.fillStyle = 'rgba(0,0,0,.55)'; x.fillRect(20, 20, 190, 46); x.fillStyle = '#fff'; x.font = '700 30px "Oswald"'; x.fillText('2 - 1   LIVE', 36, 54); x.fillStyle = '#ef4444'; x.beginPath(); x.arc(196, 43, 7, 0, 7); x.fill(); }
      else { const gr = x.createLinearGradient(0, 0, 640, 360); gr.addColorStop(0, '#f59e0b'); gr.addColorStop(1, '#ea580c'); x.fillStyle = gr; x.fillRect(0, 0, 640, 360);
        x.fillStyle = 'rgba(255,255,255,.25)'; x.beginPath(); x.arc(520, 90, 50, 0, 7); x.fill();
        x.fillStyle = '#7c2d12'; x.beginPath(); x.roundRect(120, 230, 400, 90, 20); x.fill();
        [[220, 175, 42], [320, 160, 50], [420, 180, 38], [270, 215, 26]].forEach(([cx, cy, r]) => { x.fillStyle = '#3b1408'; x.beginPath(); x.arc(cx, cy, r * 0.55, 0, 7); x.fill(); x.beginPath(); x.ellipse(cx, cy + r * 1.1, r * 0.8, r * 0.8, 0, PI, 0); x.fill(); }); }
      const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
    const sc = new THREE.Mesh(new THREE.PlaneGeometry(2.36, 1.36), new THREE.MeshBasicMaterial({ map: ch('sport') })); sc.position.z = 0.056; g.add(sc);
    const stand = rbox(0.8, 0.06, 0.4, '#0b0d12', { r: 0.03 }); stand.position.set(0, -0.85, 0); g.add(stand); const neck = rbox(0.1, 0.2, 0.06, '#0b0d12', { r: 0.02 }); neck.position.set(0, -0.76, -0.02); g.add(neck);
    BUILD._tvN = (BUILD._tvN || 0) + 1; const T2 = [ch('sport'), ch('family')]; if (BUILD._tvN % 2 === 0) T2.reverse(); sc.material.map = T2[0]; g.userData.tv = { sc, tex: T2 }; g.userData.spin = 0.25; return g; },
  rj45: () => { const g = new THREE.Group(); const body = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.16, 0.36), new THREE.MeshPhysicalMaterial({ color: '#dbeafe', transparent: true, opacity: 0.55, roughness: 0.1 })); g.add(body);
    for (let i = 0; i < 8; i++) { const pin = new THREE.Mesh(new THREE.BoxGeometry(0.014, 0.03, 0.12), new THREE.MeshStandardMaterial({ color: '#fbbf24', metalness: 1, roughness: 0.2 })); pin.position.set(-0.08 + i * 0.023, 0.05, 0.1); g.add(pin); }
    const clip = rbox(0.1, 0.03, 0.2, '#e0f2fe', { r: 0.01 }); clip.position.set(0, -0.09, 0.02); clip.rotation.x = 0.25; g.add(clip); return g; },
  spool: () => { const g = new THREE.Group(), drum = new THREE.Group(); g.add(drum);
    const fl = new THREE.MeshStandardMaterial({ color: '#475569', metalness: 0.7, roughness: 0.3 });
    [-0.42, 0.42].forEach(z => { const d = new THREE.Mesh(new THREE.CylinderGeometry(0.85, 0.85, 0.06, 48), fl); d.rotation.x = PI / 2; d.position.z = z; drum.add(d); });
    const cab = new THREE.MeshStandardMaterial({ color: '#2563eb', roughness: 0.35 });
    for (let k = 0; k < 7; k++) for (let r = 0; r < 3; r++) { const t = new THREE.Mesh(new THREE.TorusGeometry(0.38 + r * 0.12, 0.055, 10, 40), cab); t.position.z = -0.33 + k * 0.11; drum.add(t); }
    const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.9, 20), new THREE.MeshStandardMaterial({ color: '#94a3b8', metalness: 0.9, roughness: 0.2 })); hub.rotation.x = PI / 2; drum.add(hub);
    const pts = [V(0.6, 0.35, 0.1), V(1.0, 0.1, 0.4), V(1.1, -0.4, 0.8), V(0.7, -0.75, 1.05)];
    g.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, 0.055, 10), cab));
    const plug = BUILD.rj45(); plug.position.copy(pts[3]).add(V(-0.1, -0.05, 0.12)); plug.rotation.set(0.3, -0.6, 0); g.add(plug);
    const tip = new THREE.Mesh(new THREE.SphereGeometry(0.06, 12, 10), glowMat('#93c5fd', 2.5)); tip.position.copy(plug.position).add(V(-0.12, 0.05, 0.2)); g.add(tip);
    g.userData.drum = drum; g.rotation.set(0.15, -1.15, 0); return g; },
  crimper: () => { const g = new THREE.Group(); const head = new THREE.Group(); g.add(head);
    const steel = new THREE.MeshStandardMaterial({ color: '#cbd5e1', metalness: 1, roughness: 0.18 });
    const jawA = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.22, 0.2), steel), jawB = jawA.clone(); jawA.position.set(0.15, 0.13, 0); jawB.position.set(0.15, -0.13, 0); head.add(jawA, jawB);
    const pivot = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.26, 20), new THREE.MeshStandardMaterial({ color: '#475569', metalness: 0.9 })); pivot.rotation.x = PI / 2; pivot.position.x = -0.35; head.add(pivot);
    const hA = new THREE.Group(), hB = new THREE.Group(); hA.position.x = -0.35; hB.position.x = -0.35; g.add(hA, hB);
    const grip = (col) => { const m = rbox(1.5, 0.2, 0.22, col, { r: 0.09, rough: 0.5 }); m.position.x = -0.78; return m; };
    hA.add(grip('#ef4444')); hB.add(grip('#111827'));
    const plug = BUILD.rj45(); plug.rotation.y = PI / 2; head.add(plug);
    const cable = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 1.2, 12), new THREE.MeshStandardMaterial({ color: '#2563eb', roughness: 0.35 })); cable.rotation.z = PI / 2; head.add(cable);
    const flash = new THREE.Mesh(new THREE.SphereGeometry(0.25, 16, 12), glowMat('#bfdbfe', 2.5)); flash.material.transparent = true; flash.position.x = 0.15; head.add(flash);
    g.userData.crimp = { hA, hB, plug, cable, flash }; g.rotation.set(0.05, -0.15, 0.35); g.position.x = 0.4; g.userData.base = 1.3; return g; },
  switchbox: () => { const g = new THREE.Group(); g.add(rbox(2.3, 0.32, 1.0, '#0f172a', { r: 0.06, metal: 0.6, rough: 0.25 }));
    const cols = ['#3b82f6', '#facc15', '#22c55e', '#ef4444', '#a855f7'], ports = [], leds = [], cables = [];
    for (let i = 0; i < 5; i++) { const x = -0.8 + i * 0.4;
      const hole = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.16, 0.02), new THREE.MeshBasicMaterial({ color: '#020617' })); hole.position.set(x, -0.02, 0.505); g.add(hole);
      const led = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.035, 0.02), glowMat('#34d399', 2.4)); led.position.set(x, 0.11, 0.505); g.add(led); leds.push(led);
      const c = new THREE.Group(); const pl = rbox(0.22, 0.15, 0.3, cols[i], { r: 0.03 }); pl.position.z = 0.15; c.add(pl);
      const wire = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, 1.4, 10), new THREE.MeshStandardMaterial({ color: cols[i], roughness: 0.4 })); wire.rotation.x = PI / 2; wire.position.z = 1.0; c.add(wire);
      c.position.set(x, -0.02, 0.5); g.add(c); cables.push(c); }
    g.userData.plugs = { leds, cables }; g.rotation.x = 0.35; g.rotation.y = -0.25; g.userData.base = 1.0; return g; },
  logo: () => { const g = new THREE.Group(); const disc = new THREE.Mesh(new THREE.CylinderGeometry(0.7, 0.7, 0.18, 64), new THREE.MeshStandardMaterial({ color: isDark ? '#0f1b36' : '#ffffff', metalness: isDark ? 0.7 : 0.05, roughness: isDark ? 0.2 : 0.35 })); disc.rotation.x = PI / 2; g.add(disc);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.7, 0.04, 12, 80), glowMat(S.hi, 1.8)); g.add(ring);
    const t = wordMesh(SPEC.logo || BRAND || 'شعارك', 0.42); if (!isDark) t.userData.front.material.color.set(SPEC.style === 'marsh' ? '#ffffff' : S.face); t.scale.setScalar(Math.min(1, 1.15 / t.userData.width)); t.position.z = 0.1; g.add(t); g.userData.spin = 0.5; g.userData.pop = 1; return g; },
};

/* ---------------- العالم الخلفي لكل أسلوب ---------------- */
const SPACING = 7.5;
if (S.floor) { const f = new THREE.Mesh(new THREE.PlaneGeometry(400, 80), new THREE.MeshStandardMaterial({ color: S.floor, metalness: isDark ? 0.85 : 0, roughness: isDark ? 0.35 : 0.9 })); f.rotation.x = -PI / 2; f.position.set(shots.length * SPACING / 2, -1.6, -10); f.receiveShadow = true; scene.add(f); }
if (isDark) { // نجوم وغبار مضيء
  const n = 900, pos = new Float32Array(n * 3); for (let i = 0; i < n; i++) { pos[i * 3] = -20 + R() * (shots.length * SPACING + 40); pos[i * 3 + 1] = -1 + R() * 14; pos[i * 3 + 2] = -30 + R() * 34; }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  scene.add(new THREE.Points(geo, new THREE.PointsMaterial({ color: new THREE.Color(S.hi).multiplyScalar(1.5), size: 0.05, transparent: true, opacity: 0.8 })));
  const hc = document.createElement('canvas'); hc.width = hc.height = 256; const hg = hc.getContext('2d'), rg = hg.createRadialGradient(128, 128, 0, 128, 128, 128);
  rg.addColorStop(0, 'rgba(59,130,246,0.28)'); rg.addColorStop(0.5, 'rgba(37,99,235,0.08)'); rg.addColorStop(1, 'rgba(30,64,175,0)'); hg.fillStyle = rg; hg.fillRect(0, 0, 256, 256);
  const halo = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(hc), transparent: true, depthWrite: false, fog: false }));
  for (let i = 0; i < shots.length; i++) { const h = halo.clone(); h.scale.setScalar(6); h.position.set(i * SPACING, 0.6, -12); scene.add(h); } }
if (SPEC.style === 'sana') { for (let i = 0; i < 6 + shots.length * 1.5; i++) { const l = new THREE.Mesh(new THREE.BoxGeometry(2 + R() * 4, 0.008, 0.008), glowMat(R() > 0.5 ? '#60a5fa' : '#c4b5fd', 1.3));
  l.position.set(-8 + R() * (shots.length * SPACING + 16), -1 + R() * 7, -18 + R() * 8); scene.add(l); } }
function softShadow() { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'), rg = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  rg.addColorStop(0, isDark ? 'rgba(0,0,0,.55)' : 'rgba(90,60,140,.28)'); rg.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = rg; g.fillRect(0, 0, 128, 128);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 1.2), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false })); m.rotation.x = -PI / 2; return m; }
if (SPEC.bug) { const B = document.createElement('div'); const fs = Math.round(H * 0.017);
  B.style.cssText = `position:fixed;top:${Math.round(H * 0.075)}px;left:0;right:0;display:flex;justify-content:center;pointer-events:none;z-index:5`;
  B.innerHTML = `<div dir="rtl" style="display:flex;align-items:center;gap:${fs * 0.6}px;padding:${fs * 0.45}px ${fs * 1.1}px;border-radius:${fs * 2}px;background:rgba(255,255,255,${isDark ? 0.08 : 0.55});border:1px solid rgba(255,255,255,${isDark ? 0.22 : 0.8});backdrop-filter:blur(6px);font:${S.weight} ${fs}px '${S.font}';color:${isDark ? '#e6f0ff' : S.face};letter-spacing:.2px">
    <span style="display:inline-block;width:${fs * 0.55}px;height:${fs * 0.55}px;border-radius:50%;background:${S.hi};box-shadow:0 0 ${fs * 0.6}px ${S.hi}"></span>${SPEC.bug}</div>`;
  document.body.appendChild(B); window._bug = B; }
const FX = document.createElement('div'); FX.style.cssText = `position:fixed;inset:0;pointer-events:none;background:radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,${isDark ? 0.55 : 0.12}) 100%)`; document.body.appendChild(FX);
const GR = document.createElement('canvas'); GR.width = 270; GR.height = 480; GR.style.cssText = 'position:fixed;inset:0;width:100%;height:100%;pointer-events:none;opacity:' + (isDark ? 0.07 : 0.04); document.body.appendChild(GR);
function grain(t) { const g = GR.getContext('2d'), im = g.createImageData(270, 480), r = rnd(Math.floor(t * 30) + 1); for (let i = 0; i < im.data.length; i += 4) { const v = r() * 255; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; } g.putImageData(im, 0, 0); }
if (SPEC.style === 'ufuq') { const sc = document.createElement('canvas'); sc.width = sc.height = 256; const sg = sc.getContext('2d'), srg = sg.createRadialGradient(128, 128, 0, 128, 128, 128);
  srg.addColorStop(0, 'rgba(255,250,230,.95)'); srg.addColorStop(0.25, 'rgba(255,245,210,.45)'); srg.addColorStop(1, 'rgba(255,240,200,0)'); sg.fillStyle = srg; sg.fillRect(0, 0, 256, 256);
  const sun = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(sc), transparent: true, depthWrite: false, fog: false })); sun.scale.setScalar(14); sun.position.set(0, 9, -40); scene.add(sun); window._sun = sun; }
if (SPEC.style === 'ufuq') { // غيوم كثيرة على أعماق مختلفة
  const cm = new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 1, emissive: '#dfeaff', emissiveIntensity: 0.35 });
  for (let i = 0; i < 14 + shots.length * 4; i++) { const c = new THREE.Group(); for (let k = 0; k < 6; k++) { const s = new THREE.Mesh(new THREE.SphereGeometry(0.7 + R() * 0.8, 20, 14), cm); s.position.set((k - 2.5) * 0.8, R() * 0.6, R() * 0.6); s.scale.y = 0.75; c.add(s); }
    c.position.set(-12 + R() * (shots.length * SPACING + 24), -5 + R() * 12, -32 + R() * 24); c.scale.setScalar(0.8 + R() * 1.4); if (Math.abs(c.position.y - 1.5) < 2.2 && c.position.z > -14) c.position.z -= 10; scene.add(c); } }
if (SPEC.style === 'marsh') { const C = ['#ffb3d9', '#cdb4ff', '#ffe08a', '#a7f3d0'];
  for (let i = 0; i < 40 + shots.length * 6; i++) { const s = new THREE.Mesh(new THREE.SphereGeometry(0.12 + R() * 0.3, 20, 14), new THREE.MeshStandardMaterial({ color: C[i % 4], roughness: 0.25 })); s.position.set(-10 + R() * (shots.length * SPACING + 20), -1.2 + R() * 8, -16 + R() * 14); scene.add(s); }
  const pts = []; for (let i = 0; i <= shots.length * 4 + 4; i++) pts.push(V(-6 + i * SPACING / 4, -0.9 + Math.sin(i * 1.7) * 1.4, -6.5 + Math.cos(i * 1.1) * 2));
  scene.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), shots.length * 120 + 100, 0.11, 14), new THREE.MeshStandardMaterial({ color: '#ff8fc0', roughness: 0.25 }))); }
if (SPEC.style === 'wajiha') { const spot = new THREE.SpotLight('#9cc8ff', 40, 40, 0.5, 0.6); spot.position.set(0, 10, 6); scene.add(spot); scene.add(spot.target); window._spot = spot; }

/* ---------------- بناء اللقطات ---------------- */
let SH = [];
function buildShots() { SH = shots.map((idx, si) => {
  const anchor = V(si * SPACING, 0, (si % 2 ? -2.2 : 0)), grp = new THREE.Group(); grp.position.copy(anchor); scene.add(grp);
  const ws = idx.map(i => ({ i, m: wordMesh(words[i].w, SPEC.style === 'sana' ? 0.78 : SPEC.style === 'marsh' ? 0.82 : 0.68) }));
  const maxW = 3.2, gapW = 0.16, lines = [[]]; let lw = 0;
  ws.forEach(o => { const w = o.m.userData.width; if (lw + w > maxW && lines[lines.length - 1].length) { lines.push([]); lw = 0; } lines[lines.length - 1].push(o); lw += w + gapW; });
  const lh = 0.82; lines.forEach((L, li) => { const tot = L.reduce((a, o) => a + o.m.userData.width, 0) + gapW * (L.length - 1); let x = tot / 2;   // من اليمين لليسار
    L.forEach(o => { const w = o.m.userData.width; o.home = V(x - w / 2, 2.15 + (lines.length - 1) * lh / 2 - li * lh, 0); x -= w + gapW; o.m.position.copy(o.home); grp.add(o.m); }); });
  const kinds = SPEC.props || S.props, isEnd = words[idx[0]].end_card, kind = isEnd ? (SPEC.endProp || 'logo') : kinds[si % kinds.length]; let prop = null;
  if (kind && kind !== 'none' && BUILD[kind]) { prop = BUILD[kind](); prop.position.set(0, 0.1, -0.6); grp.add(prop); if (S.floor) { const sh = softShadow(); sh.position.set(0, -1.58, -0.6); grp.add(sh); } }
  const t0 = words[idx[0]].start - 0.04, t1 = si + 1 < shots.length ? words[shots[si + 1][0]].start - 0.04 : DUR;
  return { grp, ws, prop, kind, t0, t1, anchor };
}); }

/* ---------------- الكاميرا: تتحرك دائماً، وتطير بين اللقطات ---------------- */
function camFor(si, t) { const s = SH[si], k = clamp((t - s.t0) / Math.max(0.5, s.t1 - s.t0)), a = s.anchor, sw = S.sway * (si % 2 ? 1 : -1);
  const pos = V(a.x + sw * lerp(-1, 1, k) * 1.6, a.y + 1.75 + Math.sin(k * PI) * 0.15, a.z + lerp(9.6, 8.4, k));
  const look = V(a.x + sw * lerp(-1, 1, k) * 0.3, a.y + 1.5, a.z - 0.4); return { pos, look }; }
function update(t) {
  let si = SH.findIndex(s => t < s.t1); if (si < 0) si = SH.length - 1;
  let C = camFor(si, t);
  const TR = Math.min(0.45, (SH[si].t1 - SH[si].t0) * 0.28); if (si + 1 < SH.length && t > SH[si].t1 - TR) { const q = sm((t - (SH[si].t1 - TR)) / TR), D = camFor(si + 1, SH[si].t1);
    C = { pos: C.pos.clone().lerp(D.pos, q).add(V(0, Math.sin(q * PI) * 0.4, Math.sin(q * PI) * 0.8)), look: C.look.clone().lerp(D.look, q) }; }
  if (t < 0.6) C.pos.z += (1 - sm(t / 0.6)) * 3;   // دخول افتتاحي
  cam.position.copy(C.pos); cam.lookAt(C.look);
  let punch = 0; for (const w of words) { const d = t - w.start; if (d >= 0 && d < 0.35) punch = Math.max(punch, Math.sin(d / 0.35 * PI)); }
  cam.fov = 40 - punch * (SPEC.style === 'ufuq' ? 0.4 : 1.1); cam.updateProjectionMatrix();
  cam.rotateZ(Math.sin(t * 0.7) * 0.018 * (SPEC.style === 'ufuq' ? 0.4 : 1));
  SH.forEach((s, k) => {
    const near = Math.abs(k - si) <= 1; s.grp.visible = near; if (!near) return;
    s.ws.forEach(o => { const w = words[o.i], a = t - w.start, m = o.m, on = a > -0.05;
      const pop = SPEC.style === 'marsh' ? eob(clamp(a / 0.32)) : SPEC.style === 'ufuq' ? sm(clamp(a / 0.35)) : eob(clamp(a / 0.22));
      m.visible = on; if (!on) return;
      const active = t >= w.start && t <= w.end + 0.12, glow = active ? S.hiGlow : S.glow;
      if (SPEC.style === 'marsh') m.userData.front.material.color.set(active ? '#ffe3f1' : '#ffffff'); else m.userData.front.material.color.set(active ? S.hi : S.face).multiplyScalar(glow);
      if (SPEC.style === 'ufuq') { m.position.set(o.home.x, o.home.y - (1 - pop) * 0.35, o.home.z); m.children.forEach(c => c.material.opacity = pop); }
      else { const sq = SPEC.style === 'marsh' ? Math.sin(clamp(a / 0.45) * PI) * 0.18 * (1 - clamp(a / 0.45)) : 0; m.scale.set(Math.max(0.001, pop * (1 + sq)), Math.max(0.001, pop * (1 - sq)), 1); m.position.set(o.home.x, o.home.y + (active ? 0.05 : 0), o.home.z + (1 - clamp(a / 0.22)) * 0.8); }
      if (SPEC.style === 'sana') m.rotation.y = (1 - sm(clamp(a / 0.3))) * -0.6; });
    if (s.prop) { const p = s.prop, a = t - s.t0, ap = eob(clamp(a / 0.5)); p.scale.setScalar((p.userData.base || (s.kind === 'phone' || s.kind === 'layers' ? 0.85 : 1.15)) * Math.max(0.001, ap));
      if (p.userData.spin) p.rotation.y = (p.userData.ry0 ?? (p.userData.ry0 = p.rotation.y)) + p.userData.spin * Math.sin(a * 0.9) * 0.7 + a * 0.25 * p.userData.spin;
      if (p.userData.tumble) p.rotation.x = a * 0.6;
      if (p.userData.float) p.position.y = 0.1 + Math.sin(a * 1.8) * 0.12;
      if (p.userData.flutter) p.rotation.z = Math.sin(a * 2.2) * 0.12 * p.userData.flutter;
      p.traverse(o => { if (o.userData.glare) o.userData.glare.offset.set(((a * 0.35) % 1.6) - 0.8, 0); });
      if (p.userData.leds) p.userData.leds.forEach((l, i) => { l.visible = Math.sin(a * (7 + i * 1.7) + i * 2.1) > -0.3; });
      if (p.userData.arcs) p.userData.arcs.forEach((r, i) => { const ph = ((a * 1.2 - i * 0.25) % 1 + 1) % 1; r.material.opacity = 0.25 + 0.75 * Math.sin(ph * PI); });
      if (p.userData.drum) p.userData.drum.rotation.z = -a * 1.6;
      if (p.userData.crimp) { const C = p.userData.crimp, push = sm(seg(a, 0.15, 0.7)), clk = sm(seg(a, 0.75, 0.9)) * (1 - sm(seg(a, 1.15, 1.5)));
        C.plug.position.x = lerp(1.1, 0.15, push); C.cable.position.x = C.plug.position.x + 0.75; C.hA.rotation.z = 0.42 - clk * 0.36; C.hB.rotation.z = -0.42 + clk * 0.36;
        C.flash.material.opacity = Math.max(0, 1 - Math.abs(a - 0.85) / 0.18) * 0.9; C.flash.visible = C.flash.material.opacity > 0.01; }
      if (p.userData.plugs) p.userData.plugs.cables.forEach((c, i) => { const ti = 0.35 + i * 0.28, q = sm(seg(a, ti - 0.25, ti)); c.position.z = 0.5 + (1 - q) * 1.2; p.userData.plugs.leds[i].visible = a > ti && Math.sin(a * (9 + i * 2) + i) > -0.5; });
      if (p.userData.tv) { const k = Math.floor(Math.max(0, a) / 1.3) % 2; p.userData.tv.sc.material.map = p.userData.tv.tex[k]; }
      if (p.userData.hands) { p.userData.hands[0].rotation.z = -a * 1.2; p.userData.hands[1].rotation.z = -a * 7; }
      if (p.userData.press) p.userData.press.position.y = 0.38 - Math.max(0, Math.sin(a * 5)) * 0.14;
      if (p.userData.layers) p.userData.layers.forEach((l, i) => { l.position.z = 0.09 + sm(seg(a, 0.6, 1.6)) * (0.5 + i * 0.45); l.position.x = sm(seg(a, 0.6, 1.6)) * (i - 1) * 0.35; });
      if (p.userData.rows) p.userData.rows.forEach(rw => { const q = eob(clamp((a - 0.2 - rw.userData.i * 0.25) / 0.35)); rw.scale.setScalar(Math.max(0.001, q)); });
      if (p.userData.pop) p.position.z = -0.6 + sm(seg(a, 0, 0.8)) * 0.9; }
  });
  grain(t); if (window._bug) window._bug.style.opacity = String(sm(clamp((t - 0.4) / 0.5)) * (1 - sm(clamp((t - (DUR - 2.6)) / 0.4)))); if (window._sun) window._sun.position.x = cam.position.x;
  if (window._spot) { window._spot.position.set(cam.position.x, 10, 6); window._spot.target.position.set(cam.position.x, 0, 0); }
  comp.render();
}
window.seek = t => { update(t); return true; };
window.DURATION = DUR;
window.engineReady = (async () => { try { const ff = new FontFace(S.font, `url(fonts/${S.file}-arabic.woff2)`, { weight: String(S.weight) }); await ff.load(); document.fonts.add(ff); const os = new FontFace('Oswald', 'url(fonts/Oswald-600-latin.woff2)', { weight: '700' }); await os.load(); document.fonts.add(os); } catch (e) { console.error('font', e.message); } buildShots(); return true; })();
