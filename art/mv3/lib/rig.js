// شخصيات مجسّمة بهيكل عظمي (FK): كل عظمة Group، والأعضاء أشكال ناعمة مثبّتة على العظام.
// المحاور: الشخصية تنظر إلى +Z، الأعلى +Y. الأطراف تتدلّى نحو -Y.
// قواعد الدوران: الساق للأمام = rotation.x سالب، ثني الركبة = rotation.x موجب (للخلف)،
// ثني المرفق = rotation.x سالب (للأمام)، رفع الذراع جانبياً = rotation.z (يسار + / يمين -).
import * as THREE from 'three';

export const M = {};
export function mat(c, o = {}) {
  const k = c + JSON.stringify(o);
  if (!M[k]) M[k] = new THREE.MeshStandardMaterial({ color: c, roughness: 0.55, metalness: 0.0, ...o });
  return M[k];
}

function sh(m) { m.castShadow = true; m.receiveShadow = true; return m; }
export function grp(parent, x = 0, y = 0, z = 0, name = '') {
  const g = new THREE.Group(); g.position.set(x, y, z); g.name = name; parent.add(g); return g;
}
export function mesh(parent, geom, material, p = [0, 0, 0], r = [0, 0, 0], s = [1, 1, 1]) {
  const m = sh(new THREE.Mesh(geom, material));
  m.position.set(...p); m.rotation.set(...r); m.scale.set(...s); parent.add(m); return m;
}
export const SPH = (r, w = 32, h = 24) => new THREE.SphereGeometry(r, w, h);
export const CAP = (r, l) => new THREE.CapsuleGeometry(r, l, 10, 20);

// طرف: عظمة علوية + سفلية، كل منهما كبسولة مستدقّة قليلاً
function limb(parent, x, y, z, r1, l1, r2, l2, m1, m2) {
  const a = grp(parent, x, y, z);
  mesh(a, CAP(r1, l1), m1, [0, -l1 / 2, 0]);
  const b = grp(a, 0, -l1, 0);
  mesh(b, SPH(r2 * 1.05), m2, [0, 0, 0]);
  mesh(b, CAP(r2, l2), m2, [0, -l2 / 2, 0]);
  const end = grp(b, 0, -l2, 0);
  return { a, b, end };
}

function face(head, R, o) {
  const F = {};
  const white = mat('#FFFFFF', { roughness: 0.25 });
  const dark = mat('#24160F', { roughness: 0.3 });
  const shine = mat('#FFFFFF', { emissive: '#FFFFFF', emissiveIntensity: 0.6 });
  F.eyes = [];
  for (const s of [-1, 1]) {
    const e = grp(head, s * R * o.eyeX, R * o.eyeY, R * 0.86);
    e.rotation.y = s * 0.28;
    mesh(e, SPH(R * o.eyeR), white, [0, 0, 0], [0, 0, 0], [1, 1.12, 0.55]);
    const pup = grp(e, 0, 0, R * o.eyeR * 0.42);
    mesh(pup, SPH(R * o.eyeR * 0.68), dark, [0, 0, 0], [0, 0, 0], [1, 1.1, 0.45]);
    mesh(pup, SPH(R * o.eyeR * 0.2), shine, [R * o.eyeR * 0.22, R * o.eyeR * 0.28, R * o.eyeR * 0.3]);
    // جفن علوي للرمش
    const lid = mesh(e, new THREE.SphereGeometry(R * o.eyeR * 1.08, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), mat(o.skin), [0, 0, 0], [0, 0, 0], [1, 0.05, 0.6]);
    F.eyes.push({ e, pup, lid });
    // الحاجب
    const br = mesh(head, CAP(R * 0.028, R * 0.22), mat(o.brow), [s * R * o.eyeX, R * (o.eyeY + 0.27), R * 0.9], [0, 0, Math.PI / 2 - s * 0.12]);
    F['brow' + (s < 0 ? 'L' : 'R')] = br;
    // الخدّ
    mesh(head, SPH(R * 0.16), mat('#F08A7A', { roughness: 0.8, transparent: true, opacity: 0.45 }), [s * R * 0.55, R * (o.eyeY - 0.32), R * 0.78], [0, 0, 0], [1, 0.6, 0.4]);
    // الأذن
    if (o.ears) mesh(head, SPH(R * 0.2), mat(o.skin), [s * R * 0.98, R * 0.02, 0], [0, 0, 0], [0.45, 1, 0.8]);
  }
  mesh(head, SPH(R * 0.09), mat(o.skinD || o.skin), [0, R * (o.eyeY - 0.22), R * 0.98], [0, 0, 0], [1, 0.85, 0.8]);
  // الفم: ابتسامة (قوس) أو فم مفتوح
  const smile = mesh(head, new THREE.TorusGeometry(R * 0.17, R * 0.03, 8, 24, Math.PI), mat('#7A2E2A'), [0, R * (o.eyeY - 0.42), R * 0.93], [0, 0, Math.PI]);
  const open = mesh(head, SPH(R * 0.13), mat('#7A2E2A', { roughness: 0.4 }), [0, R * (o.eyeY - 0.47), R * 0.9], [0, 0, 0], [1.2, 0.8, 0.5]);
  mesh(open, SPH(R * 0.08), mat('#E07A72'), [0, -R * 0.05, R * 0.04], [0, 0, 0], [1.3, 0.6, 0.6]);
  open.visible = false;
  F.smile = smile; F.open = open;
  return F;
}

// ───────────────────────── الطفل ─────────────────────────
export function makeChild(o = {}) {
  const C = { skin: '#E9B48D', skinD: '#D29A74', shirt: o.shirt || '#3E7CB1', shorts: '#3A3F4A', hair: '#2B1A12', brow: '#2B1A12', ...o };
  const root = new THREE.Group();
  const R = 0.165;
  const legY = 0.40;
  const hips = grp(root, 0, legY, 0, 'hips');
  const mShirt = mat(C.shirt, { roughness: 0.75 }), mSkin = mat(C.skin, { roughness: 0.5 }), mShorts = mat(C.shorts, { roughness: 0.8 });
  mesh(hips, SPH(0.13), mShorts, [0, 0.02, 0], [0, 0, 0], [1.1, 0.75, 0.85]);
  const legs = [];
  for (const s of [-1, 1]) {
    const L = limb(hips, s * 0.065, 0, 0, 0.058, 0.13, 0.046, 0.14, mShorts, mSkin);
    mesh(L.b, CAP(0.049, 0.04), mat('#F4EFE6'), [0, -0.15, 0]);
    const foot = grp(L.end, 0, 0, 0);
    mesh(foot, SPH(0.06), mat('#5A3826', { roughness: 0.4 }), [0, -0.025, 0.035], [0, 0, 0], [0.85, 0.55, 1.35]);
    L.foot = foot; legs.push(L);
  }
  const spine = grp(hips, 0, 0.05, 0, 'spine');
  mesh(spine, CAP(0.13, 0.14), mShirt, [0, 0.12, 0], [0, 0, 0], [1, 1, 0.82]);
  mesh(spine, new THREE.TorusGeometry(0.06, 0.016, 8, 24), mat('#FFFFFF'), [0, 0.3, 0.02], [Math.PI / 2 - 0.25, 0, 0]);
  if (C.girl) mesh(spine, new THREE.CylinderGeometry(0.13, 0.22, 0.24, 28, 1, true), mat(C.shirt, { roughness: 0.75, side: THREE.DoubleSide }), [0, -0.04, 0]);
  const neck = grp(spine, 0, 0.3, 0, 'neck');
  mesh(neck, new THREE.CylinderGeometry(0.04, 0.045, 0.06, 16), mSkin, [0, 0.02, 0]);
  const head = grp(neck, 0, 0.06 + R * 0.9, 0.01, 'head');
  mesh(head, SPH(R, 40, 32), mSkin, [0, 0, 0], [0, 0, 0], [1, 0.97, 0.95]);
  // الشعر: قلنسوة + غرّة + خصلة
  const mHair = mat(C.hair, { roughness: 0.65 });
  mesh(head, new THREE.SphereGeometry(R * 1.045, 40, 24, 0, Math.PI * 2, 0, Math.PI * 0.42), mHair, [0, 0, -0.01], [-0.32, 0, 0]);
  mesh(head, SPH(R * 0.35), mHair, [-R * 0.25, R * 0.62, R * 0.55], [0, 0, 0.4], [1.3, 0.55, 0.7]);
  mesh(head, SPH(R * 0.3), mHair, [R * 0.3, R * 0.64, R * 0.5], [0, 0, -0.4], [1.2, 0.5, 0.7]);
  mesh(head, new THREE.TorusGeometry(R * 0.16, R * 0.05, 8, 20, Math.PI * 1.3), mHair, [0, R * 1.08, 0], [0, Math.PI / 2, 0]);
  if (C.girl) {
    for (const s of [-1, 1]) mesh(head, SPH(R * 0.32), mHair, [s * R * 0.95, R * 0.15, -R * 0.35], [0, 0, 0], [0.8, 1.3, 0.8]);
    mesh(head, SPH(R * 0.12), mat('#E94F6A'), [R * 0.6, R * 0.75, R * 0.2]);
  }
  const F = face(head, R, { eyeX: 0.36, eyeY: 0.06, eyeR: 0.2, skin: C.skin, skinD: C.skinD, brow: C.brow, ears: !C.girl });
  const arms = [];
  for (const s of [-1, 1]) {
    const A = limb(spine, s * 0.15, 0.24, 0, 0.045, 0.1, 0.038, 0.1, mShirt, mSkin);
    const hand = grp(A.end, 0, 0, 0);
    mesh(hand, SPH(0.045), mSkin, [0, -0.025, 0], [0, 0, 0], [0.9, 1.05, 0.75]);
    mesh(hand, CAP(0.014, 0.03), mSkin, [s * -0.03, -0.01, 0.025], [0.4, 0, s * 0.6]);
    A.hand = hand; arms.push(A);
  }
  return { root, hips, spine, neck, head, legs, arms, F, R, kind: 'child', legY };
}

// ───────────────────────── الأم ─────────────────────────
export function makeMother(o = {}) {
  const C = { skin: '#E3AE88', skinD: '#C98E68', dress: '#B5525C', scarf: '#F2E6D0', hair: '#2B1A12', brow: '#3A2418', ...o };
  const root = new THREE.Group();
  const R = 0.15;
  const legY = 0.84;
  const hips = grp(root, 0, legY, 0, 'hips');
  const mDress = mat(C.dress, { roughness: 0.78 }), mSkin = mat(C.skin, { roughness: 0.5 }), mScarf = mat(C.scarf, { roughness: 0.85 });
  const legs = [];
  for (const s of [-1, 1]) {
    const L = limb(hips, s * 0.08, 0, 0, 0.07, 0.36, 0.055, 0.38, mat('#5A3A30'), mat('#5A3A30'));
    for (const g of [L.a, L.b]) for (const m of g.children) if (m.isMesh) m.visible = false;
    const foot = grp(L.end, 0, 0, 0);
    mesh(foot, SPH(0.06), mat('#3B2620', { roughness: 0.35 }), [0, -0.03, 0.045], [0, 0, 0], [0.8, 0.5, 1.6]);
    L.foot = foot; legs.push(L);
  }
  // التنّورة: شكل دوراني يتّسع للأسفل
  const pts = [];
  for (let i = 0; i <= 16; i++) {
    const u = i / 16;
    pts.push(new THREE.Vector2(0.14 + 0.17 * Math.pow(u, 1.3) + 0.008 * Math.sin(u * 30), 0.06 - u * 0.84));
  }
  const skirt = grp(hips, 0, 0, 0, 'skirt');
  mesh(skirt, new THREE.LatheGeometry(pts, 48), mat(C.dress, { roughness: 0.78, side: THREE.DoubleSide }));
  mesh(skirt, new THREE.TorusGeometry(0.31, 0.012, 8, 48), mat('#8E3B44'), [0, -0.77, 0], [Math.PI / 2, 0, 0]);
  const spine = grp(hips, 0, 0.04, 0, 'spine');
  mesh(spine, CAP(0.12, 0.2), mDress, [0, 0.16, 0], [0, 0, 0], [1, 1, 0.75]);
  mesh(spine, SPH(0.15), mDress, [0, 0.31, 0], [0, 0, 0], [1.2, 0.62, 0.78]);
  mesh(spine, new THREE.TorusGeometry(0.14, 0.018, 8, 40), mat('#8E3B44'), [0, 0.02, 0], [Math.PI / 2, 0, 0], [1, 0.75, 1]);
  const neck = grp(spine, 0, 0.42, 0, 'neck');
  mesh(neck, new THREE.CylinderGeometry(0.045, 0.05, 0.08, 16), mSkin, [0, 0.03, 0]);
  const head = grp(neck, 0, 0.08 + R * 0.92, 0.01, 'head');
  mesh(head, SPH(R, 40, 32), mSkin, [0, 0, 0], [0, 0, 0], [0.95, 1.06, 0.95]);
  // غطاء الرأس: قوقعة حول الرأس بفتحة للوجه + ستارة على الكتفين
  const open = 2.35;
  mesh(head, new THREE.SphereGeometry(R * 1.16, 40, 28, Math.PI / 2 + open / 2, Math.PI * 2 - open, 0, Math.PI * 0.78), mat(C.scarf, { roughness: 0.85, side: THREE.DoubleSide }), [0, R * 0.04, -R * 0.02]);
  mesh(head, new THREE.SphereGeometry(R * 1.165, 40, 10, 0, Math.PI * 2, 0, Math.PI * 0.2), mScarf, [0, R * 0.05, -R * 0.02]);
  const dp = [];
  for (let i = 0; i <= 10; i++) { const u = i / 10; dp.push(new THREE.Vector2(0.075 + 0.1 * Math.pow(u, 2.2), -u * 0.15)); }
  mesh(head, new THREE.LatheGeometry(dp, 40), mat(C.scarf, { roughness: 0.85, side: THREE.DoubleSide }), [0, -R * 0.72, -0.005], [0, 0, 0], [1, 1, 0.85]);
  const F = face(head, R, { eyeX: 0.36, eyeY: 0.08, eyeR: 0.17, skin: C.skin, skinD: C.skinD, brow: C.brow, ears: false });
  const arms = [];
  for (const s of [-1, 1]) {
    const A = limb(spine, s * 0.17, 0.34, 0, 0.05, 0.22, 0.042, 0.2, mDress, mDress);
    const hand = grp(A.end, 0, 0, 0);
    mesh(hand, SPH(0.045), mSkin, [0, -0.03, 0], [0, 0, 0], [0.85, 1.15, 0.7]);
    mesh(hand, CAP(0.014, 0.035), mSkin, [s * -0.03, -0.015, 0.025], [0.4, 0, s * 0.6]);
    A.hand = hand; arms.push(A);
  }
  return { root, hips, spine, neck, head, legs, arms, F, R, skirt, kind: 'mother', legY };
}

// ───────────────────────── السلّة والطيور ─────────────────────────
export function weaveTex() {
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const g = c.getContext('2d');
  g.fillStyle = '#C8904A'; g.fillRect(0, 0, 128, 128);
  for (let y = 0; y < 128; y += 16) for (let x = 0; x < 128; x += 16) {
    g.fillStyle = ((x + y) / 16) % 2 ? '#A8742F' : '#DDA860';
    g.fillRect(x + 1, y + 1, 14, 14);
  }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(14, 4); t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

export function makeBird(kind = 'goose') {
  const goose = kind === 'goose';
  const col = goose ? '#F7F4EE' : '#F6D046';
  const m = mat(col, { roughness: 0.7 }), mb = mat('#F28C28', { roughness: 0.4 });
  const root = new THREE.Group();
  const body = grp(root, 0, goose ? 0.16 : 0.1, 0);
  const s = goose ? 1 : 0.62;
  mesh(body, SPH(0.13 * s), m, [0, 0, 0], [0, 0, 0], [0.9, 0.8, 1.35]);
  mesh(body, new THREE.ConeGeometry(0.06 * s, 0.12 * s, 16), m, [0, 0.04 * s, -0.17 * s], [-2.2, 0, 0]);
  for (const k of [-1, 1]) mesh(body, SPH(0.09 * s), mat(goose ? '#E6E0D4' : '#E8B92C'), [k * 0.1 * s, 0.02 * s, -0.02 * s], [0, 0, 0], [0.35, 0.65, 1.3]);
  const neck = grp(body, 0, 0.06 * s, 0.12 * s);
  const n1 = grp(neck, 0, 0, 0);
  mesh(n1, CAP(0.035 * s, goose ? 0.14 : 0.03), m, [0, (goose ? 0.09 : 0.03) * s, 0]);
  const head = grp(n1, 0, (goose ? 0.2 : 0.08) * s, 0.01);
  mesh(head, SPH(0.055 * s), m);
  const up = grp(head, 0, -0.005, 0.045 * s), lo = grp(head, 0, -0.02 * s, 0.04 * s);
  mesh(up, new THREE.ConeGeometry(0.025 * s, 0.08 * s, 12), mb, [0, 0, 0.04 * s], [Math.PI / 2, 0, 0], [1, 1, 0.55]);
  mesh(lo, new THREE.ConeGeometry(0.02 * s, 0.065 * s, 12), mat('#D9701C'), [0, 0, 0.032 * s], [Math.PI / 2, 0, 0], [1, 1, 0.45]);
  for (const k of [-1, 1]) {
    mesh(head, SPH(0.013 * s), mat('#1A120C', { roughness: 0.2 }), [k * 0.042 * s, 0.015 * s, 0.025 * s]);
    mesh(head, SPH(0.004 * s), mat('#FFFFFF', { emissive: '#FFFFFF' }), [k * 0.047 * s, 0.02 * s, 0.03 * s]);
    const leg = grp(body, k * 0.05 * s, -0.08 * s, 0);
    mesh(leg, new THREE.CylinderGeometry(0.01 * s, 0.01 * s, 0.1 * s, 8), mb, [0, -0.05 * s, 0]);
    mesh(leg, SPH(0.03 * s), mb, [0, -0.1 * s, 0.02 * s], [0, 0, 0], [1, 0.25, 1.3]);
  }
  return { root, body, neck: n1, head, up, lo, kind };
}

export function makeBasket(withBirds = true) {
  const root = new THREE.Group();
  const tex = weaveTex();
  const m = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.85, side: THREE.DoubleSide });
  mesh(root, new THREE.CylinderGeometry(0.2, 0.16, 0.2, 32, 1, true), m, [0, -0.12, 0]);
  mesh(root, new THREE.CircleGeometry(0.16, 32), m, [0, -0.22, 0], [-Math.PI / 2, 0, 0]);
  mesh(root, new THREE.TorusGeometry(0.2, 0.012, 8, 40), mat('#8A5A28'), [0, -0.02, 0], [Math.PI / 2, 0, 0]);
  mesh(root, new THREE.TorusGeometry(0.17, 0.012, 8, 30, Math.PI), mat('#6B4423'), [0, -0.02, 0]);
  const B = { root };
  if (withBirds) {
    const g = makeBird('goose'), d = makeBird('duck');
    g.root.scale.setScalar(0.62); g.root.position.set(-0.07, -0.16, -0.02); root.add(g.root);
    d.root.scale.setScalar(0.85); d.root.position.set(0.08, -0.1, 0.03); d.root.rotation.y = -0.5; root.add(d.root);
    mesh(root, SPH(0.045), mat('#E94F37'), [0.02, -0.03, 0.12]);
    B.goose = g; B.duck = d;
  }
  return B;
}

// ───────────────────────── الحركة ─────────────────────────
export function rest(c) {
  for (const L of c.legs) { L.a.rotation.set(0, 0, 0); L.b.rotation.set(0, 0, 0); L.foot.rotation.set(0, 0, 0); }
  for (const A of c.arms) { A.a.rotation.set(0, 0, 0); A.b.rotation.set(0, 0, 0); }
  c.hips.position.y = c.legY; c.hips.rotation.set(0, 0, 0); c.spine.rotation.set(0, 0, 0); c.neck.rotation.set(0, 0, 0); c.head.rotation.set(0, 0, 0);
  c.root.position.y = 0;
  if (c.skirt) c.skirt.rotation.set(0, 0, 0);
}

// دورة مشي/ركض: ph طور الدورة، amp سعة، run للركض
export function walk(c, ph, amp = 1, run = 0) {
  const s = Math.sin(ph);
  const sw = (0.42 + 0.25 * run) * amp;
  for (const [i, L] of c.legs.entries()) {
    const p = ph + i * Math.PI;
    L.a.rotation.x = -Math.sin(p) * sw;
    L.b.rotation.x = Math.max(0, Math.sin(p - 1.2)) * (0.9 + 0.6 * run) * amp + 0.05;
    L.foot.rotation.x = -L.a.rotation.x * 0.3 - L.b.rotation.x * 0.25;
  }
  for (const [i, A] of c.arms.entries()) {
    const p = ph + (1 - i) * Math.PI;
    A.a.rotation.x = -Math.sin(p) * (0.35 + 0.4 * run) * amp;
    A.a.rotation.z = (i ? -1 : 1) * 0.08;
    A.b.rotation.x = -(0.25 + 0.6 * run) * amp;
  }
  const bob = Math.abs(Math.cos(ph)) * (c.kind === 'child' ? 0.025 : 0.022) * amp * (1 + run);
  c.hips.position.y = c.legY - 0.012 * amp + bob;
  c.hips.rotation.y = Math.sin(ph) * 0.07 * amp;
  c.spine.rotation.y = -Math.sin(ph) * 0.1 * amp;
  c.spine.rotation.x = 0.04 * amp + 0.12 * run;
  c.head.rotation.y = Math.sin(ph) * 0.04 * amp;
  if (c.skirt) { c.skirt.rotation.x = Math.sin(ph * 2) * 0.03 * amp; c.skirt.rotation.z = Math.sin(ph) * 0.035 * amp; }
}

export function breathe(c, t, k = 1) {
  c.spine.scale.y = 1 + Math.sin(t * 1.6) * 0.008 * k;
  c.head.rotation.z += Math.sin(t * 0.7) * 0.02 * k;
}

export function blink(c, t, seed = 0) {
  const p = (t + seed * 1.37) % 3.7;
  const b = p < 0.14 ? Math.sin(p / 0.14 * Math.PI) : 0;
  for (const E of c.F.eyes) E.lid.scale.y = 0.05 + 0.95 * b;
}

export function look(c, x = 0, y = 0) {
  for (const E of c.F.eyes) { E.pup.position.x = x * c.R * 0.06; E.pup.position.y = y * c.R * 0.05; }
}

export function expr(c, kind = 'smile', open = 0) {
  c.F.smile.visible = !(kind === 'open' || open > 0.2);
  c.F.open.visible = !c.F.smile.visible;
  if (c.F.open.visible) c.F.open.scale.set(1.2, 0.5 + 0.8 * Math.max(open, 0.5), 0.5);
  c.F.smile.scale.set(1, kind === 'sad' ? -0.6 : 1, 1);
  c.F.smile.position.y = c.R * (kind === 'sad' ? -0.42 : -0.36);
  const tilt = kind === 'sad' ? 0.35 : kind === 'happy' ? -0.1 : 0;
  c.F.browL.rotation.z = Math.PI / 2 + 0.12 + tilt; c.F.browR.rotation.z = Math.PI / 2 - 0.12 - tilt;
}

export function honk(b, h) {
  b.up.rotation.x = -0.35 * h; b.lo.rotation.x = 0.5 * h;
  b.neck.rotation.x = -0.12 * h; b.head.rotation.x = -0.08 * h;
}

// حمل السلّة: الذراع متدلّية مع ثني خفيف، والسلّة تبقى عمودية مهما انثنت الذراع
export function carry(c, basket, swing = 0) {
  const A = c.arms[1];
  A.a.rotation.x = -0.12 + swing; A.a.rotation.z = -0.16; A.b.rotation.x = -0.35;
  basket.root.rotation.x = -(A.a.rotation.x + A.b.rotation.x) - c.spine.rotation.x;
  basket.root.rotation.z = -A.a.rotation.z;
}
