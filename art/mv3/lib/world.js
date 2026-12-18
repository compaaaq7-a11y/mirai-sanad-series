// أماكن الفيلم المجسّمة: غرفة البيت بالنافذة، شارع السوق القديم، مدخل البيت.
import * as THREE from 'three';
import { mat, mesh, grp, SPH } from './rig.js';
import { gradTex } from './stage.js';

function canvasTex(w, h, draw, rep = [1, 1]) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); t.anisotropy = 4;
  return t;
}

export function rnd(seed) { let s = seed; return () => (s = (s * 16807) % 2147483647) / 2147483647; }

const woodTex = () => canvasTex(256, 256, (g, w, h) => {
  g.fillStyle = '#7A4E30'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? '#6E452A' : '#865736'; g.fillRect(0, i * 32, w, 31); }
  g.strokeStyle = 'rgba(40,20,10,0.25)'; for (let i = 0; i < 40; i++) { g.beginPath(); g.moveTo(Math.random() * w, Math.random() * h); g.lineTo(Math.random() * w, Math.random() * h); g.stroke(); }
}, [4, 4]);

const cobbleTex = (st = [1, 0.8, 0.62], grout = '#3A2A20', base = 120) => canvasTex(512, 512, (g, w, h) => {
  g.fillStyle = grout; g.fillRect(0, 0, w, h);
  const r = rnd(7);
  for (let y = 0; y < h; y += 40) for (let x = ((y / 40) % 2) * 26; x < w; x += 52) {
    const c = base + r() * 50; g.fillStyle = `rgb(${Math.min(255, c * st[0]) | 0},${Math.min(255, c * st[1]) | 0},${Math.min(255, c * st[2]) | 0})`;
    g.beginPath(); g.roundRect(x + 3 + r() * 3, y + 3 + r() * 3, 44 - r() * 6, 33 - r() * 5, 10); g.fill();
    g.fillStyle = 'rgba(255,230,200,0.12)'; g.fillRect(x + 8, y + 6, 20, 5);
  }
}, [4, 20]);

const awningTex = (a, b) => canvasTex(128, 32, (g, w, h) => {
  for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? a : b; g.fillRect(i * 16, 0, 16, h); }
});

const windowLights = (seed, lit = 0.5, warm = '#FFC874') => canvasTex(256, 512, (g, w, h) => {
  g.fillStyle = '#000'; g.fillRect(0, 0, w, h);
  const r = rnd(seed);
  for (let y = 30; y < h - 40; y += 90) for (let x = 30; x < w - 40; x += 100) {
    if (r() < lit) { g.fillStyle = warm; g.beginPath(); g.roundRect(x, y, 50, 62, [25, 25, 2, 2]); g.fill(); }
  }
});

function house(parent, x, z, w, h, d, col, seed, lit = 0.45, rotY = 0, o = {}) {
  const g = grp(parent, x, 0, z); g.rotation.y = rotY;
  const m = mat(col, { roughness: 0.9 });
  mesh(g, new THREE.BoxGeometry(w, h, d), m, [0, h / 2, 0]);
  mesh(g, new THREE.BoxGeometry(w + 0.12, 0.12, d + 0.12), mat(new THREE.Color(col).multiplyScalar(0.7).getStyle()), [0, h, 0]);
  // واجهة النوافذ المضيئة
  const tex = windowLights(seed, lit, o.win || '#FFC874');
  const face = new THREE.Mesh(new THREE.PlaneGeometry(w * 0.86, h * 0.8), new THREE.MeshStandardMaterial({ color: '#000', emissive: '#FFFFFF', emissiveMap: tex, emissiveIntensity: o.winI ?? 1.6, transparent: true, alphaMap: tex, roughness: 1 }));
  face.position.set(0, h * 0.52, d / 2 + 0.01); g.add(face);
  // شرفات
  for (let k = 1; k < Math.floor(h / 1.6); k++) {
    mesh(g, new THREE.BoxGeometry(w * 0.5, 0.06, 0.35), mat(o.balc || '#5A3B26'), [0, k * 1.6, d / 2 + 0.17]);
    if (o.flowers) flowerBox(g, w * 0.5, k * 1.6 + 0.06, d / 2 + 0.3, seed + k);
    for (let b = 0; b < 7; b++) mesh(g, new THREE.CylinderGeometry(0.012, 0.012, 0.32, 6), mat(o.rail || '#3A2618'), [-w * 0.24 + b * w * 0.08, k * 1.6 + 0.18, d / 2 + 0.33]);
  }
  return g;
}

export function lantern(parent, x, y, z, color = '#FFB25A', intensity = 3, dist = 6) {
  const g = grp(parent, x, y, z);
  mesh(g, new THREE.CylinderGeometry(0.004, 0.004, 0.5, 6), mat('#2A1C18'), [0, 0.3, 0]);
  mesh(g, new THREE.CylinderGeometry(0.09, 0.07, 0.2, 6), mat('#FFD27A', { emissive: color, emissiveIntensity: 2.2, transparent: true, opacity: 0.95 }));
  mesh(g, new THREE.ConeGeometry(0.11, 0.08, 6), mat('#2A1C18'), [0, 0.14, 0]);
  const l = new THREE.PointLight(color, intensity, dist, 1.6); g.add(l);
  return g;
}

function stall(parent, x, z, kind, rotY = 0) {
  const g = grp(parent, x, 0, z); g.rotation.y = rotY;
  const cols = [['#C8453A', '#F2E6D0'], ['#2E7D6B', '#F2E6D0'], ['#D9A441', '#7A3B2E']][kind % 3];
  const aw = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 0.8), new THREE.MeshStandardMaterial({ map: awningTex(...cols), side: THREE.DoubleSide, roughness: 0.9 }));
  aw.position.set(0, 1.85, 0.25); aw.rotation.x = -1.0; aw.castShadow = true; g.add(aw);
  for (const s of [-1, 1]) mesh(g, new THREE.CylinderGeometry(0.025, 0.025, 1.9, 8), mat('#5A3B26'), [s * 0.75, 0.95, 0.5]);
  mesh(g, new THREE.BoxGeometry(1.5, 0.7, 0.6), woodMat(), [0, 0.35, 0.1]);
  const r = rnd(kind + 3);
  const fruit = [['#E94F37', '#F28C28', '#F6D046'], ['#6BA34A', '#3F7A3A', '#9BC25A'], ['#8E3B6B', '#E94F37', '#F6D046']][kind % 3];
  for (let i = 0; i < 26; i++) mesh(g, SPH(0.05 + r() * 0.025, 12, 10), mat(fruit[i % 3], { roughness: 0.35 }), [-0.65 + r() * 1.3, 0.74 + r() * 0.06, -0.1 + r() * 0.4]);
  return g;
}

let _wood;
function woodMat() { return _wood || (_wood = new THREE.MeshStandardMaterial({ map: woodTex(), roughness: 0.7 })); }

// ───────────── شارع السوق ─────────────
export function street(scene, o = {}) {
  const root = grp(scene, 0, 0, 0);
  const sky = o.sky || [[0, '#2C4C63'], [0.5, '#E8A25E'], [1, '#F6D3A0']];
  scene.background = gradTex(sky);
  scene.fog = new THREE.Fog(o.fog || '#C98E5E', 8, 38);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(14, 80), new THREE.MeshStandardMaterial({ map: cobbleTex(...(o.cobble || [])), roughness: 0.85 }));
  ground.rotation.x = -Math.PI / 2; ground.position.z = -30; ground.receiveShadow = true; root.add(ground);
  const cols = o.cols || ['#C9A27E', '#B98C6A', '#D8B48E', '#A87C5E', '#C49A70'];
  const r = rnd(11);
  for (let i = 0; i < 14; i++) {
    const z = 4 - i * 5;
    for (const s of [-1, 1]) {
      const h = 5 + r() * 5;
      house(root, s * 5.2, z, 3.2, h, 4.6, cols[(i * 2 + (s > 0)) % cols.length], 20 + i * 2 + (s > 0), o.lit ?? 0.45, s > 0 ? -Math.PI / 2 : Math.PI / 2, o.house || {});
      if (o.trees && (i + (s > 0)) % 2 === 0) tree(root, s * 3.25, z + 1.6, 1 + r() * 0.3, i);
    }
    if (i % 2 === 0) { stall(root, -2.6, z - 1, i, Math.PI / 2 - 0.2); stall(root, 2.6, z - 3.5, i + 1, -Math.PI / 2 + 0.2); }
    if (i % 2 === 1) lantern(root, (i % 4 === 1 ? -1 : 1) * 2.2, 2.9, z, '#FFB25A', o.lanterns ?? 3);
  }
  // حبل زينة عبر الشارع
  for (let i = 0; i < 6; i++) {
    const z = 1 - i * 9;
    const curve = new THREE.QuadraticBezierCurve3(new THREE.Vector3(-3.6, 4.2, z), new THREE.Vector3(0, 3.5, z), new THREE.Vector3(3.6, 4.2, z));
    mesh(root, new THREE.TubeGeometry(curve, 20, 0.008, 6), mat('#2A1C18'));
    for (let k = 1; k < 10; k++) {
      const p = curve.getPoint(k / 10);
      mesh(root, new THREE.ConeGeometry(0.09, 0.18, 3), mat(['#E94F37', '#F6D046', '#2E7D6B', '#F2E6D0'][k % 4], { side: THREE.DoubleSide }), [p.x, p.y - 0.1, p.z], [Math.PI, 0, 0]);
    }
  }
  if (o.clouds) clouds(scene, o.clouds);
  if (o.balloons) balloons(root, o.balloons);
  return root;
}

// ───────────── غرفة البيت ─────────────
export function home(scene, o = {}) {
  const root = grp(scene, 0, 0, 0);
  scene.background = new THREE.Color(o.bg || '#1A120E');
  scene.fog = null;
  const wallM = mat(o.wall || '#B98A62', { roughness: 0.95 });
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), new THREE.MeshStandardMaterial({ map: woodTex(), roughness: 0.6 }));
  floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; root.add(floor);
  // الحائط الخلفي بفتحة نافذة (عرض 1.6، ارتفاع 1.7، من 0.9)
  const wx = 0, ww = 1.6, wh = 1.7, wy = 0.9, wz = -2;
  mesh(root, new THREE.BoxGeometry(10, wy, 0.2), wallM, [0, wy / 2, wz]);
  mesh(root, new THREE.BoxGeometry(10, 4 - wy - wh, 0.2), wallM, [0, wy + wh + (4 - wy - wh) / 2, wz]);
  mesh(root, new THREE.BoxGeometry((10 - ww) / 2, wh, 0.2), wallM, [-(ww / 2 + (10 - ww) / 4), wy + wh / 2, wz]);
  mesh(root, new THREE.BoxGeometry((10 - ww) / 2, wh, 0.2), wallM, [(ww / 2 + (10 - ww) / 4), wy + wh / 2, wz]);
  mesh(root, new THREE.BoxGeometry(0.2, 4, 10), wallM, [-3.5, 2, 3]);
  // إطار النافذة الخشبي والعتبة
  const fm = mat(o.frame || '#6B4423', { roughness: 0.6 });
  mesh(root, new THREE.BoxGeometry(ww + 0.2, 0.1, 0.3), fm, [0, wy + wh, wz + 0.05]);
  mesh(root, new THREE.BoxGeometry(ww + 0.4, 0.08, 0.45), fm, [0, wy - 0.02, wz + 0.12]);
  for (const s of [-1, 0, 1]) mesh(root, new THREE.BoxGeometry(0.07, wh, 0.12), fm, [s * ww / 2, wy + wh / 2, wz + 0.02]);
  mesh(root, new THREE.BoxGeometry(ww, 0.06, 0.12), fm, [0, wy + wh * 0.55, wz + 0.02]);
  // ما وراء النافذة: سماء وبيوت بعيدة
  const out = grp(root, 0, 0, wz - 0.2);
  const skyM = new THREE.MeshBasicMaterial({ map: gradTex(o.sky || [[0, '#1B2C45'], [0.55, '#4C5A7A'], [1, '#E09060']]) });
  const skyP = new THREE.Mesh(new THREE.PlaneGeometry(14, 8), skyM); skyP.position.set(0, 3, -9); out.add(skyP);
  const r = rnd(5);
  for (let i = 0; i < 10; i++) house(out, -6 + i * 1.35, -6 - r() * 2, 1.2, 2.5 + r() * 2.5, 1, (o.outCols || ['#4A4250', '#3E3848', '#55485A'])[i % (o.outCols ? o.outCols.length : 3)], 60 + i, o.outLit ?? 0.5, 0, o.outHouse || {});
  if (o.outTrees) for (let i = 0; i < 5; i++) tree(out, -4.5 + i * 2.2, -4.2 - r(), 0.8, i);
  if (o.clouds) clouds(out, o.clouds, -8.6);
  if (o.moon !== false) mesh(out, SPH(o.sun ? 0.5 : 0.25), new THREE.MeshBasicMaterial({ color: o.sun || '#FFF1CF' }), [1.6, o.sun ? 3.6 : 4.6, -8.5]);
  // الستائر
  for (const s of [-1, 1]) {
    const g = new THREE.PlaneGeometry(0.7, 2.2, 16, 1);
    const p = g.attributes.position;
    for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin(p.getX(i) * 18) * 0.04);
    g.computeVertexNormals();
    mesh(root, g, mat(o.curtain || '#C7A04E', { roughness: 0.9, side: THREE.DoubleSide }), [s * (ww / 2 + 0.3), wy + wh / 2 + 0.1, wz + 0.15]);
  }
  // المصباح الأرضي والسجادة والكرسي
  const lamp = grp(root, -1.7, 0, -1.2);
  mesh(lamp, new THREE.CylinderGeometry(0.015, 0.015, 1.5, 8), mat('#3A2A20'), [0, 0.75, 0]);
  mesh(lamp, new THREE.CylinderGeometry(0.12, 0.2, 0.25, 24, 1, true), mat('#F2D49A', { emissive: '#FFB25A', emissiveIntensity: 0.9, side: THREE.DoubleSide }), [0, 1.55, 0]);
  const pl = new THREE.PointLight('#FFB25A', o.lamp ?? 4, 7, 1.5); pl.position.set(0, 1.5, 0); pl.castShadow = true; pl.shadow.mapSize.set(1024, 1024); lamp.add(pl);
  mesh(root, new THREE.CircleGeometry(1.3, 48), mat(o.rug || '#8E3B3B', { roughness: 1 }), [0, 0.005, -0.3], [-Math.PI / 2, 0, 0], [1, 0.7, 1]);
  mesh(root, new THREE.TorusGeometry(1.15, 0.02, 6, 60), mat(o.rugEdge || '#E2B860'), [0, 0.01, -0.3], [-Math.PI / 2, 0, 0], [1, 0.7, 1]);
  const stool = grp(root, 0.15, 0, -1.45);
  mesh(stool, new THREE.CylinderGeometry(0.24, 0.24, 0.05, 24), woodMat(), [0, 0.5, 0]);
  for (let k = 0; k < 4; k++) mesh(stool, new THREE.CylinderGeometry(0.02, 0.025, 0.5, 8), mat('#5A3B26'), [Math.cos(k * 1.57 + 0.78) * 0.16, 0.25, Math.sin(k * 1.57 + 0.78) * 0.16]);
  // ساعة الحائط
  const clock = grp(root, 2.15, 2.55, wz + 0.12);
  mesh(clock, new THREE.CylinderGeometry(0.22, 0.22, 0.05, 32), mat('#F2E6D0'), [0, 0, 0], [Math.PI / 2, 0, 0]);
  mesh(clock, new THREE.TorusGeometry(0.22, 0.025, 8, 32), mat(o.clockRim || '#6B4423'));
  if (o.toys) toys(root);
  if (o.plant) pot(root, 1.5, 0, -1.6);
  for (let k = 0; k < 12; k++) { const a = k * Math.PI / 6; mesh(clock, new THREE.BoxGeometry(k % 3 ? 0.012 : 0.02, k % 3 ? 0.03 : 0.045, 0.01), mat('#2A1C18'), [Math.sin(a) * 0.18, Math.cos(a) * 0.18, 0.03], [0, 0, -a]); }
  mesh(clock, new THREE.CylinderGeometry(0.018, 0.018, 0.02, 16), mat('#FF5E7E'), [0, 0, 0.06], [Math.PI / 2, 0, 0]);
  const hh = grp(clock, 0, 0, 0.035), mm = grp(clock, 0, 0, 0.045);
  mesh(hh, new THREE.BoxGeometry(0.018, 0.12, 0.01), mat('#2A1C18'), [0, 0.05, 0]);
  mesh(mm, new THREE.BoxGeometry(0.012, 0.17, 0.01), mat('#2A1C18'), [0, 0.075, 0]);
  root.userData = { clockH: hh, clockM: mm, stool, lampLight: pl };
  return root;
}

// ───────────── مدخل البيت (من الخارج / الداخل) ─────────────
export function doorway(scene, o = {}) {
  const root = grp(scene, 0, 0, 0);
  const wallM = mat(o.wall || '#C9A27E', { roughness: 0.95 });
  mesh(root, new THREE.BoxGeometry(3, 3.2, 0.25), wallM, [-2.05, 1.6, 0]);
  mesh(root, new THREE.BoxGeometry(3, 3.2, 0.25), wallM, [2.05, 1.6, 0]);
  mesh(root, new THREE.BoxGeometry(1.1, 1.0, 0.25), wallM, [0, 2.7, 0]);
  mesh(root, new THREE.BoxGeometry(1.3, 0.12, 0.35), mat(o.frame || '#6B4423'), [0, 2.2, 0.03]);
  const hinge = grp(root, -0.55, 0, 0.0);
  const door = mesh(hinge, new THREE.BoxGeometry(1.1, 2.2, 0.06), mat(o.door || '#8A5A34', { roughness: 0.6 }), [0.55, 1.1, 0]);
  mesh(door, SPH(0.035), mat('#E2B860', { metalness: 0.6, roughness: 0.3 }), [0.42, 0, 0.05]);
  for (const y of [0.5, -0.4]) mesh(door, new THREE.BoxGeometry(0.8, 0.7, 0.02), mat(o.panel || '#7A4E2E'), [0, y, 0.035]);
  if (o.plant) { pot(root, -0.95, 0, 0.45); pot(root, 0.95, 0, 0.45); }
  root.userData = { hinge };
  return root;
}

// ───────────── زينة الأجواء المشرقة للأطفال ─────────────
export function flowerBox(parent, w, y, z, seed) {
  const r = rnd(seed * 7 + 3);
  mesh(parent, new THREE.BoxGeometry(w * 0.9, 0.12, 0.14), mat('#C8603C'), [0, y + 0.06, z]);
  for (let i = 0; i < 7; i++) {
    const x = -w * 0.4 + i * w * 0.8 / 6;
    mesh(parent, SPH(0.07), mat('#5FAE4E', { roughness: 0.8 }), [x, y + 0.16, z], [0, 0, 0], [1, 0.8, 1]);
    mesh(parent, SPH(0.045), mat(['#FF5A8A', '#FFD23F', '#FF7B39', '#B86BFF', '#FFFFFF'][(r() * 5) | 0], { roughness: 0.6 }), [x + 0.02, y + 0.23, z + 0.04]);
  }
}
export function tree(parent, x, z, s = 1, seed = 0) {
  const g = grp(parent, x, 0, z); g.scale.setScalar(s);
  mesh(g, new THREE.CylinderGeometry(0.07, 0.1, 1.4, 10), mat('#8A5A34'), [0, 0.7, 0]);
  const r = rnd(seed * 13 + 5);
  for (let k = 0; k < 5; k++) mesh(g, SPH(0.45 + r() * 0.15), mat(['#4CB648', '#63C94E', '#3FA244'][k % 3], { roughness: 0.85 }), [(r() - 0.5) * 0.6, 1.6 + r() * 0.5, (r() - 0.5) * 0.6]);
  for (let k = 0; k < 6; k++) mesh(g, SPH(0.06), mat('#FF6B4A'), [(r() - 0.5) * 0.9, 1.4 + r() * 0.8, 0.45]);
  return g;
}
export function clouds(parent, n = 6, zBase = -40, y0 = 7) {
  const r = rnd(99); const m = new THREE.MeshBasicMaterial({ color: '#FFFFFF', fog: false });
  for (let i = 0; i < n; i++) {
    const g = grp(parent, (r() - 0.5) * 16, y0 + r() * 5, zBase - r() * (y0 < 7 ? 1.5 : 8));
    for (let k = 0; k < 5; k++) { const b = mesh(g, SPH(0.6 + r() * 0.5), m, [k * 0.7 - 1.4, Math.sin(k) * 0.3, 0]); b.scale.y = 0.7; b.castShadow = false; }
  }
}
export function balloons(parent, n = 8) {
  const r = rnd(31);
  for (let i = 0; i < n; i++) {
    const x = (r() < 0.5 ? -1 : 1) * (1.6 + r() * 1.2), y = 2.6 + r() * 1.6, z = -2 - i * 3.5;
    const col = ['#FF4D6D', '#FFD23F', '#3FA9F5', '#7BD389', '#B86BFF', '#FF8C42'][i % 6];
    mesh(parent, SPH(0.16), mat(col, { roughness: 0.25, metalness: 0.05 }), [x, y, z], [0, 0, 0], [1, 1.15, 1]);
    mesh(parent, new THREE.CylinderGeometry(0.004, 0.004, 1.0, 4), mat('#FFFFFF'), [x, y - 0.68, z]);
  }
}
export function pot(parent, x, y, z) {
  const g = grp(parent, x, y, z);
  mesh(g, new THREE.CylinderGeometry(0.16, 0.12, 0.3, 20), mat('#E2703A'), [0, 0.15, 0]);
  for (let k = 0; k < 6; k++) mesh(g, SPH(0.14), mat('#4CB648'), [Math.cos(k) * 0.1, 0.42 + (k % 2) * 0.12, Math.sin(k) * 0.1]);
  for (let k = 0; k < 4; k++) mesh(g, SPH(0.055), mat(['#FF5A8A', '#FFD23F'][k % 2]), [Math.cos(k * 1.6) * 0.15, 0.55, Math.sin(k * 1.6) * 0.15]);
  return g;
}
export function toys(parent) {
  mesh(parent, SPH(0.14), mat('#FF4D6D', { roughness: 0.4 }), [-0.9, 0.14, -0.6]);
  mesh(parent, new THREE.TorusGeometry(0.14, 0.012, 6, 40), mat('#FFFFFF'), [-0.9, 0.14, -0.6], [0, 0.6, 0]);
  const blocks = ['#3FA9F5', '#FFD23F', '#7BD389', '#FF8C42'];
  blocks.forEach((c, i) => mesh(parent, new THREE.BoxGeometry(0.16, 0.16, 0.16), mat(c, { roughness: 0.6 }), [1.0 + (i % 2) * 0.17, 0.08 + (i > 1 ? 0.16 : 0), -0.4], [0, i * 0.3, 0]));
}

// ───────────── مسرح الحكايات (عالم الخيال المشرق) ─────────────
export function taleStage(scene, o = {}) {
  const root = grp(scene, 0, 0, 0);
  scene.background = new THREE.Color(o.bg || '#9ED8FF'); scene.fog = null;
  const cyc = new THREE.Mesh(new THREE.CylinderGeometry(9, 9, 14, 64, 1, true), new THREE.MeshBasicMaterial({ map: gradTex(o.sky || [[0, '#5BB8F5'], [0.6, '#A8E0FF'], [1, '#FFF1C9']]), side: THREE.BackSide, fog: false }));
  cyc.position.y = 6; root.add(cyc);
  const fl = new THREE.Mesh(new THREE.CircleGeometry(9, 64), mat(o.floor || '#9BDB7A', { roughness: 0.95 }));
  fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; root.add(fl);
  const r = rnd(o.seed || 3);
  for (let i = 0; i < 9; i++) { const a = Math.PI * (0.15 + i * 0.09) + Math.PI; mesh(root, SPH(1.6 + r() * 1.2), mat(['#7CCB5E', '#5FBA4E', '#8ED66C'][i % 3], { roughness: 0.95 }), [Math.cos(a) * 7.2, -0.6, Math.sin(a) * 7.2], [0, 0, 0], [1.4, 0.8, 1]); }
  for (let i = 0; i < 4; i++) tree(root, -4 + i * 2.7 + r(), -5.2 - r(), 0.9 + r() * 0.3, i + 3);
  for (let i = 0; i < 18; i++) { const x = (r() - 0.5) * 8, z = -1 - r() * 4; mesh(root, SPH(0.05), mat(['#FF5A8A', '#FFD23F', '#FFFFFF', '#B86BFF'][i % 4]), [x, 0.05, z]); }
  clouds(root, 6, -6.5, 3.2);
  return root;
}
