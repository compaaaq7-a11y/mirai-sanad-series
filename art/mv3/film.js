// الفيلم الكامل: «ماما زمانها جاية» — النسخة المجسّمة المشرقة (يبدأ من «ماما» = الثانية 30.9 من الأصل).
// renderAt(t) يرسم الإطار عند الزمن t بالثواني (زمن الفيديو).
import * as THREE from 'three';
import * as R from './lib/rig.js';
import * as Wd from './lib/world.js';
import * as P from './lib/props.js';
import { makeStage, lens, keyLight } from './lib/stage.js';
import { mat, mesh, grp } from './lib/rig.js';

const DUR = 80.6;   // النسخة القصيرة: تنتهي بعد «ماما زمانها جاية» الثانية
const WAKS = [18.86, 19.42, 19.9, 95.12, 95.72, 96.12, 175.94, 176.48, 177.0];
let S;
const E = {};   // المشاهد
const BRIGHT_STREET = { sky: [[0, '#3FA0F0'], [0.55, '#8FD4FF'], [1, '#E8F7FF']], fog: '#CDEBFF', cols: ['#FF9AA2', '#FFD166', '#7FD1AE', '#A0C4FF', '#FFB37A', '#C3A6FF'], cobble: [[1, 0.92, 0.8], '#C9A27E', 170], house: { win: '#7EC8FF', winI: 0.5, balc: '#FFFFFF', rail: '#FFFFFF', flowers: true }, lit: 0.6, lanterns: 0.6, trees: true, clouds: 8, balloons: 10 };
const BRIGHT_HOME = { bg: '#FFE9C7', wall: '#8FD3C8', frame: '#FFFFFF', curtain: '#FF8FA3', rug: '#FFB547', rugEdge: '#FF5E7E', clockRim: '#3FA9F5', lamp: 1.5, sun: '#FFF4B8', sky: [[0, '#4FB3F6'], [0.6, '#9EDCFF'], [1, '#FFE7B5']], outCols: ['#FF9AA2', '#FFD166', '#7FD1AE', '#A0C4FF', '#FFB37A'], outLit: 0, outTrees: true, clouds: 4, toys: true, plant: true };

// ── أدوات التوقيت والحركة ──
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ease = (u) => { u = clamp(u); return u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2; };
const eOut = (u) => 1 - Math.pow(1 - clamp(u), 3);
const mix = (a, b, u) => a + (b - a) * u;
const mix3 = (a, b, u) => a.map((v, i) => mix(v, b[i], u));
const seg = (x, a, b) => clamp((x - a) / (b - a));
const wakH = (t) => WAKS.reduce((m, w) => Math.max(m, t >= w - 0.04 ? Math.exp(-(t - w + 0.04) * 9) : 0), 0);

function day(sc, k = 3.0, pos = [-4, 7, 4], tgt = [0, 0.8, 0], size = 6) {
  sc.add(new THREE.HemisphereLight('#D8F1FF', '#E0B88A', 1.3));
  keyLight(sc, '#FFF0D0', k, pos, tgt, size);
  const f = new THREE.DirectionalLight('#FFF2DC', 0.8); f.position.set(2, 2, 5); sc.add(f);
}
function cam(mm, p, t) { lens(S.camera, mm); S.camera.position.set(...p); S.camera.lookAt(...t); }
function look(sat = 1.25, warm = 0.45, vig = 0.25) { const u = S.grade.uniforms; u.uSat.value = sat; u.uWarm.value = warm; u.uVig.value = vig; }
function setThin(c, k) {
  for (const L of c.legs) for (const g of [L.a, L.b]) for (const m of g.children) if (m.isMesh) {
    if (!m.userData.bs) m.userData.bs = m.scale.clone();
    m.scale.set(m.userData.bs.x * k, m.userData.bs.y, m.userData.bs.z * k);
  }
}
function sit(c, y = 0.55) { c.hips.position.y = y; for (const L of c.legs) { L.a.rotation.x = -1.45; L.b.rotation.x = 1.35; } }
function life(c, t, seed = 0) { R.blink(c, t, seed); R.breathe(c, t + seed); }
const walkPh = (lt, hz = 0.9) => lt * 2 * Math.PI * hz;

// تثبيت القدمين على الأرض: تُنزَل الشخصية حتى يلمس أخفض حذاء الأرض (ثم يُضاف القفز إن وُجد)
const _bx = new THREE.Box3();
function ground(c) {
  c.root.updateMatrixWorld(true); let low = Infinity;
  for (const L of c.legs) { _bx.setFromObject(L.foot); low = Math.min(low, _bx.min.y); }
  if (isFinite(low)) c.root.position.y += -low + (c.air || 0);
}

// الإمساك بالكوب من مقبضه: الكوب خارج اليد، قائم دائماً، ويميل نحو الفم عند الشرب
const POST = [];
const _v = new THREE.Vector3(), _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _m = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0);
function holdCup(cup, hand, side, drink = 0, who = null) {
  hand.updateWorldMatrix(true, false);
  const palm = hand.localToWorld(new THREE.Vector3(0, -0.025, 0));
  const d = new THREE.Vector3().setFromMatrixColumn(hand.matrixWorld, 0).multiplyScalar(side); d.y = 0;
  if (d.lengthSq() < 1e-4) d.set(side, 0, 0); d.normalize();
  const k = cup.scale.x;
  const pos = palm.clone().addScaledVector(d, 0.125 * k / 1.7); pos.y -= 0.055 * k;
  const yaw = Math.atan2(d.z, -d.x);
  const wq = new THREE.Quaternion().setFromAxisAngle(UP, yaw);
  if (drink > 0 && who) {
    const R0 = who.R; const mouth = who.head.localToWorld(new THREE.Vector3(0, R0 * -0.38, R0 * 1.0));
    const fwd = new THREE.Vector3(0, 0, 1).transformDirection(who.head.matrixWorld); fwd.y = 0; fwd.normalize();
    const axis = new THREE.Vector3().crossVectors(UP, fwd.clone().negate()).normalize();
    const tilt = new THREE.Quaternion().setFromAxisAngle(axis, 0.85 * drink);
    wq.premultiply(tilt);
    const up = UP.clone().applyQuaternion(tilt);
    const rimAtMouth = mouth.clone().addScaledVector(fwd, 0.045).addScaledVector(up, -0.11 * k); rimAtMouth.y -= 0.01;
    pos.lerp(rimAtMouth, drink);
  }
  cup.position.copy(hand.worldToLocal(pos.clone()));
  hand.getWorldQuaternion(_q); cup.quaternion.copy(_q.invert().multiply(wq));
}

// ── بناء المشاهد ──
function buildHome() {
  const sc = new THREE.Scene(); const h = Wd.home(sc, BRIGHT_HOME); day(sc, 2.6, [0.6, 3.2, -6], [0, 0.6, 0], 5);
  const kid = R.makeChild(); sc.add(kid.root);
  E.home = { sc, h, kid };
}
function buildStreet() {
  const sc = new THREE.Scene(); Wd.street(sc, BRIGHT_STREET); day(sc, 3.2, [-6, 8, 3], [0, 0.8, -2], 8);
  const mom = R.makeMother(); const b = R.makeBasket(true); mom.arms[1].hand.add(b.root); b.root.position.set(0, -0.03, 0); sc.add(mom.root);
  const b2 = R.makeBasket(true); sc.add(b2.root); b2.root.position.set(0, 0.85, -40); b2.root.scale.setScalar(1.8);
  { const k = new THREE.DirectionalLight('#FFF0D0', 1.2); k.position.set(-2, 3, -37); k.target.position.set(0, 0.8, -40); sc.add(k, k.target); }
  E.street = { sc, mom, b, b2 };
}
function buildMilk() {
  const sc = new THREE.Scene(); Wd.taleStage(sc, { floor: '#A8E08A' }); day(sc, 3.0, [-3, 6, 4], [0, 0.6, 0], 6);
  const boy = R.makeChild({ shirt: '#FFD23F' }); const mom = R.makeMother({ dress: '#FF8FA3' });
  const f1 = R.makeChild({ shirt: '#7BD389' }), f2 = R.makeChild({ girl: true, shirt: '#FF8C42' });
  sc.add(boy.root, mom.root, f1.root, f2.root);
  const c1 = P.cup(mom.arms[0].hand); c1.scale.setScalar(1.5);
  const c2 = P.cup(boy.arms[0].hand); c2.scale.setScalar(1.3);
  const spark = grp(sc, 0, 0, 0); const r = Wd.rnd(12);
  for (let i = 0; i < 40; i++) mesh(spark, new THREE.OctahedronGeometry(0.03), new THREE.MeshBasicMaterial({ color: ['#FFFFFF', '#FFE45C', '#9FE3FF'][i % 3] }), [(r() - 0.5) * 1.2, r() * 1.4, (r() - 0.5) * 0.8]);
  E.milk = { sc, boy, mom, f1, f2, c1, c2, spark };
}
function buildMatch() {
  const sc = new THREE.Scene(); Wd.taleStage(sc, { floor: '#FFE08A', sky: [[0, '#FFB36B'], [0.6, '#FFD9A0'], [1, '#FFF3D6']], seed: 5 }); day(sc, 3.0, [-3, 6, 4], [0, 0.6, 0], 6);
  const ahmed = R.makeChild({ shirt: '#3FA9F5' }), sis = R.makeChild({ girl: true, shirt: '#FF8FA3' }), mom = R.makeMother({ dress: '#7FD1AE' });
  sc.add(ahmed.root, sis.root, mom.root);
  const box = P.matchbox(ahmed.arms[1].hand); box.position.set(0, -0.045, 0.02);
  const m = P.match(ahmed.arms[0].hand); m.position.set(0, -0.04, 0.03); m.scale.setScalar(2.2);
  const box2 = P.matchbox(mom.arms[0].hand); box2.position.set(0, -0.05, 0.03);
  const fallen = P.match(sc); fallen.scale.setScalar(2.2); fallen.rotation.z = Math.PI / 2; fallen.userData.fire.visible = false;
  E.match = { sc, ahmed, sis, mom, box, m, box2, fallen };
}
function buildSuad() {
  const sc = new THREE.Scene(); Wd.taleStage(sc, { floor: '#C3A6FF', sky: [[0, '#8C7BFF'], [0.6, '#C3B6FF'], [1, '#FFE3F1']], seed: 9 }); day(sc, 3.0, [-3, 6, 4], [0, 0.6, 0], 6);
  const suad = R.makeChild({ girl: true, shirt: '#B86BFF' }), teacher = R.makeMother({ dress: '#5B7DB1', scarf: '#FFFFFF' });
  sc.add(suad.root, teacher.root);
  const dk = P.desk(sc, 0, 0.45);
  const stool = grp(sc, 0, 0, -0.05); mesh(stool, new THREE.CylinderGeometry(0.2, 0.2, 0.05, 24), mat('#FFD23F'), [0, 0.47, 0]);
  for (let k = 0; k < 4; k++) mesh(stool, new THREE.CylinderGeometry(0.02, 0.02, 0.47, 8), mat('#E2A030'), [Math.cos(k * 1.57 + 0.78) * 0.13, 0.235, Math.sin(k * 1.57 + 0.78) * 0.13]);
  const b20 = P.rankBoard(sc, '20', '#FFFFFF', '#7A7A9A'); b20.position.set(1.0, 0, -0.9); b20.rotation.y = -0.3;
  const b1 = P.rankBoard(sc, '1', '#FFC531', '#FFFFFF'); b1.position.set(1.0, 0, -0.9); b1.rotation.y = -0.3;
  const md = P.medal(suad.spine); md.position.set(0, 0.2, 0.13);
  const books = grp(sc, 0, 0, 0); const r = Wd.rnd(21);
  for (let i = 0; i < 5; i++) { const b = P.book(books, ['#3FA9F5', '#FF4D6D', '#7BD389', '#FFD23F', '#FF8C42'][i]); b.position.set(-1.4 + i * 0.7 + r() * 0.2, 0.018, 0.6 - r() * 1.4); b.rotation.y = r() * 3; }
  const conf = grp(sc, 0, 0, 0); const cs = [];
  for (let i = 0; i < 90; i++) { const c = mesh(conf, new THREE.BoxGeometry(0.03, 0.05, 0.004), mat(['#FF4D6D', '#FFD23F', '#3FA9F5', '#7BD389', '#FFFFFF'][i % 5]), [0, 0, 0]); cs.push([c, (r() - 0.5) * 2.6, (r() - 0.5) * 1.6, r() * 2.4, r() * 6, 0.5 + r()]); }
  E.suad = { sc, suad, teacher, dk, stool, b20, b1, md, books, conf, cs };
}
function buildDoor() {
  const sc = new THREE.Scene(); const d = Wd.doorway(sc, { wall: '#FFD9A0', frame: '#FFFFFF', door: '#3FA9F5', panel: '#2E8FD8', plant: true });
  sc.background = new THREE.Color('#BFE6FF');
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), new THREE.MeshStandardMaterial({ color: '#F2C48D', roughness: 0.7 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; sc.add(fl);
  const glowM = new THREE.MeshBasicMaterial({ color: '#FFE7B0' }); mesh(sc, new THREE.PlaneGeometry(1.1, 2.2), glowM, [0, 1.1, -0.2]);
  const sun = new THREE.SpotLight('#FFC874', 28, 12, 0.7, 0.6, 1.2); sun.position.set(0, 1.6, -1.5); sun.target.position.set(0, 0, 3); sun.castShadow = true; sc.add(sun, sun.target);
  sc.add(new THREE.HemisphereLight('#E6F6FF', '#E8B888', 1.3));
  { const f = new THREE.PointLight('#FFE2B0', 5, 7, 1.5); f.position.set(1.5, 1.6, 2.5); sc.add(f); }
  const mom = R.makeMother(), kid = R.makeChild(); const b = R.makeBasket(true); sc.add(mom.root, kid.root, b.root);
  E.door = { sc, d, sun, mom, kid, b };
}

// ── اللقطات ──
// البيت
function H_window(lt, u, t, o = {}) {
  const { kid, h } = E.home; kid.skip = 1; R.rest(kid); kid.root.position.set(0.15, 0.08, -1.45); kid.root.rotation.y = Math.PI; sit(kid);
  for (const A of kid.arms) { A.a.rotation.x = -1.2; A.b.rotation.x = -1.3; }
  kid.spine.rotation.x = 0.25; kid.head.rotation.y = 0.35 * Math.sin(lt * 0.6) ; R.expr(kid, 'smile'); life(kid, t);
  if (o.bounce) { const b = Math.abs(Math.sin(t * Math.PI / 0.448)); kid.hips.position.y += b * 0.04; for (const A of kid.arms) A.a.rotation.z += 0; kid.head.rotation.x = -0.15 * b; R.expr(kid, 'open', 0.7); }
  h.userData.clockM.rotation.z = -t * 0.8; h.userData.clockH.rotation.z = -t * 0.07;
  const e = ease(u);
  cam(35, mix3([-1.35, 1.3, 1.7], [-0.85, 1.12, 0.85], e), [0.05, 1.05, -1.6]); look();
}
function H_face(lt, u, t) {   // من خارج النافذة: وجه الطفل
  const { kid } = E.home; kid.skip = 1; R.rest(kid); kid.root.position.set(0.15, 0.08, -1.45); kid.root.rotation.y = Math.PI; sit(kid);
  for (const A of kid.arms) { A.a.rotation.x = -1.2; A.b.rotation.x = -1.3; }
  kid.spine.rotation.x = 0.25; kid.head.rotation.y = -0.2 + 0.25 * ease(u); kid.head.rotation.x = -0.1;
  R.expr(kid, u > 0.45 ? 'happy' : 'smile'); R.look(kid, 0.3 * Math.sin(lt), 0.2); life(kid, t, 2);
  cam(50, mix3([0.55, 1.12, -2.9], [0.35, 1.1, -2.45], ease(u)), [0.15, 1.08, -1.45]); look();
}
function H_run(lt, u, t) {
  const { kid } = E.home; R.rest(kid);
  const x = mix(1.6, -1.6, u); kid.root.position.set(x, 0, -0.5); kid.root.rotation.y = -Math.PI / 2;
  R.walk(kid, walkPh(lt, 1.7), 1.2, 1); R.expr(kid, 'open', 0.8); life(kid, t, 1);
  cam(28, [x * 0.6 + 0.2, 0.7, 1.6], [x, 0.7, -0.5]); look();
}
function H_clock(lt, u, t) {
  const { h, kid } = E.home; kid.root.position.set(0, -5, 0);
  h.userData.clockM.rotation.z = -t * 2.5; h.userData.clockH.rotation.z = -t * 0.2;
  cam(50, mix3([1.75, 2.4, -0.4], [2.05, 2.5, -0.95], ease(u)), [2.15, 2.55, -1.88]); look();
}
// الشارع
function S_front(lt, u, t) {
  const { mom, b } = E.street; R.rest(mom); const z = -16 + lt * 0.85;
  mom.root.position.set(0.1, 0, z); mom.root.rotation.y = 0; R.walk(mom, walkPh(lt), 1); R.carry(mom, b, Math.sin(walkPh(lt)) * 0.1);
  R.expr(mom, 'smile'); life(mom, t, 3); R.honk(b.goose, wakH(t)); R.honk(b.duck, wakH(t - 0.1));
  cam(50, [0.35 - 0.3 * u, 1.25, z + 2.8 - 0.4 * ease(u)], [0.1, 1.05, z]); look();
}
function S_side(lt, u, t) {
  const { mom, b } = E.street; R.rest(mom); const z = -8 - lt * 0.85;
  mom.root.position.set(-0.2, 0, z); mom.root.rotation.y = Math.PI; R.walk(mom, walkPh(lt), 1); R.carry(mom, b, Math.sin(walkPh(lt)) * 0.1);
  R.expr(mom, 'happy'); life(mom, t, 3);
  cam(35, [1.9, 1.1, z + 0.4 - 0.3 * u], [-0.2, 1.05, z - 0.2]); look();
}
function S_basket(lt, u, t) {
  const { b2 } = E.street; const h = wakH(t) + (u < 0.02 ? 0 : 0);
  R.honk(b2.goose, h); R.honk(b2.duck, wakH(t - 0.08)); b2.goose.neck.rotation.z = 0.2 + 0.1 * h; b2.duck.neck.rotation.z = -0.2 - 0.1 * h;
  b2.root.rotation.y = 0.2 * Math.sin(lt * 0.8);
  const punch = 0.25 * wakH(t);
  cam(85, [0.2, 1.05, -40 + 2.8 - 0.4 * ease(u) - punch], [0, 0.78, -40]); look(1.3);
}
function S_crane(lt, u, t) {
  const { mom, b } = E.street; R.rest(mom); const z = -12 + lt * 0.85;
  mom.root.position.set(0.1, 0, z); mom.root.rotation.y = 0; R.walk(mom, walkPh(lt), 1); R.carry(mom, b, Math.sin(walkPh(lt)) * 0.1); R.expr(mom, 'smile'); life(mom, t);
  const e = ease(u); cam(30, [mix(0.5, -0.4, e), mix(1.4, 6.5, e), z + mix(3, 6.5, e)], [0.1, mix(1.1, 0.6, e), z - 1]); look();
}
function S_low(lt, u, t) {
  const { mom, b } = E.street; R.rest(mom); const z = -20 + lt * 0.85;
  mom.root.position.set(0.1, 0, z); mom.root.rotation.y = 0.15; R.walk(mom, walkPh(lt), 1); R.carry(mom, b, Math.sin(walkPh(lt)) * 0.1); R.expr(mom, 'happy'); life(mom, t);
  cam(24, [-0.5, 0.3, z + 1.9], [0.1, 1.3, z]); look();
}
function S_orbit(lt, u, t) {
  const { mom, b } = E.street; R.rest(mom); const z = -24 + lt * 0.85;
  mom.root.position.set(0.1, 0, z); mom.root.rotation.y = 0; R.walk(mom, walkPh(lt), 1); R.carry(mom, b, Math.sin(walkPh(lt)) * 0.1); R.expr(mom, 'smile'); life(mom, t);
  const a = mix(-0.9, 0.9, ease(u)); cam(35, [0.1 + Math.sin(a) * 2.5, 1.2, z + Math.cos(a) * 2.5], [0.1, 1.05, z]); look();
}
function S_feet(lt, u, t) {
  const { mom, b } = E.street; R.rest(mom); const z = -30 - lt * 0.85;
  mom.root.position.set(0.1, 0, z); mom.root.rotation.y = Math.PI; R.walk(mom, walkPh(lt), 1); R.carry(mom, b, Math.sin(walkPh(lt)) * 0.1);
  cam(40, [1.1, 0.25, z + 0.3], [0.1, 0.25, z]); look();
}
// حكاية ولد اللبن
function milkSetup() { const M = E.milk; for (const c of [M.boy, M.mom, M.f1, M.f2]) { R.rest(c); c.root.position.set(0, -10, 0); c.root.rotation.set(0, 0, 0); } M.c1.visible = M.c2.visible = false; M.spark.visible = false; return M; }
function M_legs(lt, u, t) {
  const M = milkSetup(); const b = M.boy; setThin(b, 0.5);
  b.root.position.set(0, 0, 0); b.root.rotation.y = 0.2;
  for (const L of b.legs) L.b.rotation.x = 0.12 + 0.08 * Math.sin(t * 9); b.hips.position.y -= 0.01;
  R.expr(b, 'sad'); R.look(b, 0, -0.5); life(b, t);
  const e = ease(u); cam(35, mix3([0.1, 0.3, 1.1], [0.15, 0.85, 1.7], e), mix3([0, 0.22, 0], [0, 0.78, 0], e)); look();
}
function M_offer(lt, u, t) {
  const M = milkSetup(); const b = M.boy, m = M.mom; setThin(b, 0.5); M.c1.visible = true; POST.push(() => holdCup(M.c1, m.arms[0].hand, 1));
  b.root.position.set(0.35, 0, 0.2); b.root.rotation.y = -0.7;
  const shake = u > 0.35 ? Math.sin((lt) * 7) * 0.45 * (1 - seg(u, 0.85, 1)) : 0;
  b.head.rotation.y = 0.5 + shake; for (const [i, A] of b.arms.entries()) { A.a.rotation.x = -0.3; A.a.rotation.z = (i ? -1 : 1) * 0.5; A.b.rotation.x = -1.9; }
  R.expr(b, 'sad'); life(b, t);
  m.root.position.set(-0.45, 0, -0.1); m.root.rotation.y = 0.6; m.spine.rotation.x = 0.12;
  const reach = ease(seg(u, 0, 0.3)); m.arms[0].a.rotation.x = -1.1 * reach; m.arms[0].a.rotation.z = 0.15; m.arms[0].b.rotation.x = -0.4 - 0.4 * (1 - reach);
  R.expr(m, 'smile'); life(m, t, 4);
  cam(40, mix3([0.5, 1.0, 3.0], [0.1, 1.0, 2.5], ease(u)), [0, 0.75, 0]); look();
}
function M_sad(lt, u, t) {
  const M = milkSetup(); const b = M.boy; setThin(b, 0.5);
  const x = mix(-0.6, 0.6, u); b.root.position.set(x, 0, 0); b.root.rotation.y = Math.PI / 2;
  R.walk(b, walkPh(lt, 0.7), 0.7); for (const L of b.legs) L.b.rotation.x += 0.1 * Math.sin(t * 11);
  b.spine.rotation.x = 0.2; b.head.rotation.x = 0.25; R.expr(b, 'sad'); life(b, t);
  const a = mix(0.6, -0.4, ease(u)); cam(35, [x + Math.sin(a) * 2.2, 0.9, Math.cos(a) * 2.2], [x, 0.6, 0]); look();
}
function M_friends(lt, u, t) {
  const M = milkSetup(); const b = M.boy; setThin(b, 0.5);
  b.root.position.set(0, 0, -0.3); b.root.rotation.y = 0; b.spine.rotation.x = 0.15; b.head.rotation.x = 0.25; R.expr(b, 'sad'); life(b, t);
  for (const [k, f] of [M.f1, M.f2].entries()) {
    const s = k ? 1 : -1; f.root.position.set(s * 0.7, 0, 0.25); f.root.rotation.y = -s * 0.7;
    const bo = Math.abs(Math.sin(t * 7 + k)); f.air = bo * 0.03; f.spine.rotation.x = -0.15 + 0.1 * bo;
    for (const [i, A] of f.arms.entries()) { A.a.rotation.x = -0.5; A.a.rotation.z = (i ? -1 : 1) * 0.3; A.b.rotation.x = -1.4; }
    f.head.rotation.x = -0.25 * bo; R.expr(f, 'open', 0.6 + 0.4 * bo); life(f, t, k + 5);
  }
  cam(35, mix3([0, 1.0, 2.8], [0, 0.9, 2.2], ease(u)), [0, 0.65, 0]); look();
}
function M_drink(lt, u, t) {
  const M = milkSetup(); const b = M.boy; M.c2.visible = true;
  const grow = ease(seg(u, 0.45, 0.7)); setThin(b, mix(0.5, 1, grow));
  b.root.position.set(0, 0, 0); b.root.rotation.y = 0.15;
  const lift = ease(seg(u, 0, 0.2)) * (1 - ease(seg(u, 0.45, 0.6)));
  const A = b.arms[0]; A.a.rotation.x = -1.3 * lift; A.a.rotation.z = 0.55 * lift; A.b.rotation.x = -1.6 * lift - 0.2;
  b.head.rotation.x = -0.3 * lift; POST.push(() => holdCup(M.c2, b.arms[0].hand, 1, ease(seg(u, 0.08, 0.2)) * (1 - ease(seg(u, 0.42, 0.55))), b)); M.c2.userData.milk.position.y = 0.1 - 0.085 * seg(u, 0.15, 0.45);
  if (grow > 0.02) { // استعراض القوّة
    const B = b.arms[1]; B.a.rotation.z = -1.4 * grow; B.b.rotation.x = -1.8 * grow; R.expr(b, 'open', 1);
    M.spark.visible = true; M.spark.rotation.y = t * 1.5; M.spark.scale.setScalar(0.6 + grow);
  } else R.expr(b, 'smile');
  life(b, t);
  S.grade.uniforms.uFlash.value = Math.max(S.grade.uniforms.uFlash.value, 0.55 * Math.exp(-Math.abs(u - 0.5) * 30));
  cam(35, mix3([0.6, 0.85, 2.0], [0.2, 0.75, 1.6], ease(u)), [0, 0.7, 0]); look(1.3);
}
function M_run(lt, u, t) {
  const M = milkSetup(); const b = M.boy; setThin(b, 1);
  const x = mix(-1.5, 1.5, u); b.root.position.set(x, 0, 0); b.air = Math.abs(Math.sin(walkPh(lt, 1.6))) * 0.04; b.root.rotation.y = Math.PI / 2;
  R.walk(b, walkPh(lt, 1.6), 1.2, 1); R.expr(b, 'open', 1); life(b, t);
  cam(28, [x - 0.3, 0.45, 1.9], [x, 0.75, 0]); look(1.3);
}
// حكاية أحمد
function matchSetup() { const M = E.match; for (const c of [M.ahmed, M.sis, M.mom]) { R.rest(c); c.root.position.set(0, -10, 0); c.root.rotation.set(0, 0, 0); } M.box.visible = true; M.box2.visible = false; M.m.visible = false; M.fallen.visible = false; return M; }
function crouch(a) { a.hips.position.y = 0.26; for (const L of a.legs) { L.a.rotation.x = -1.7; L.b.rotation.x = 2.3; L.foot.rotation.x = -0.6; } a.spine.rotation.x = 0.3; a.head.rotation.x = 0.25; }
function A_walk(lt, u, t) {
  const M = matchSetup(); const a = M.ahmed; const z = mix(-1.2, 0.6, u);
  a.root.position.set(0, 0, z); R.walk(a, walkPh(lt, 1.1), 1);
  const A = a.arms[1]; A.a.rotation.x = -1.2; A.a.rotation.z = -0.3; A.b.rotation.x = -1.2 + 0.15 * Math.sin(t * 12); // يهزّ العلبة قرب أذنه
  a.head.rotation.z = -0.15; R.expr(a, 'happy'); R.look(a, -0.6, 0.2); life(a, t);
  cam(40, [0.3, 0.95, z + 2.3], [0, 0.75, z]); look();
}
function A_light(lt, u, t) {
  const M = matchSetup(); const a = M.ahmed, s = M.sis; M.m.visible = true;
  a.root.position.set(-0.15, 0, 0); a.root.rotation.y = 0.35; crouch(a);
  for (const [i, A] of a.arms.entries()) { A.a.rotation.x = -0.75; A.a.rotation.z = (i ? 1 : -1) * 0.3; A.b.rotation.x = -0.5; }
  const strike = seg(u, 0.12, 0.22); a.arms[0].b.rotation.x = -0.5 - 0.3 * Math.sin(strike * Math.PI);
  const on = u > 0.2; M.m.userData.fire.visible = on;
  const fl = 1 + 0.15 * Math.sin(t * 31) + 0.1 * Math.sin(t * 17); M.m.userData.fire.scale.set(1, fl, 1); M.m.userData.light.intensity = on ? 0.3 * fl : 0;
  if (u > 0.2 && u < 0.24) S.grade.uniforms.uFlash.value = 0.25;
  R.expr(a, on ? 'happy' : 'smile'); R.look(a, 0, -0.6); life(a, t);
  s.root.position.set(0.55, 0, -0.35); s.root.rotation.y = -0.6; life(s, t, 2); R.expr(s, 'sad');
  cam(50, mix3([0.25, 0.75, 1.6], [0.05, 0.62, 1.05], ease(u)), [-0.08, 0.5, 0]); look(1.25, 0.6);
}
function A_sister(lt, u, t) {
  const M = matchSetup(); const a = M.ahmed, s = M.sis; M.m.visible = true; M.m.userData.fire.visible = true;
  const fl = 1 + 0.15 * Math.sin(t * 31); M.m.userData.fire.scale.set(1, fl, 1);
  a.root.position.set(-0.15, 0, 0); a.root.rotation.y = 0.35; crouch(a);
  for (const [i, A] of a.arms.entries()) { A.a.rotation.x = -0.75; A.a.rotation.z = (i ? 1 : -1) * 0.3; A.b.rotation.x = -0.5; }
  R.expr(a, 'happy'); R.look(a, 0, -0.6); life(a, t);
  s.root.position.set(0.55, 0, -0.35); s.root.rotation.y = -0.6;
  const fear = ease(seg(u, 0.1, 0.4));
  for (const [i, A] of s.arms.entries()) { A.a.rotation.x = -0.9 * fear; A.a.rotation.z = (i ? 1 : -1) * 0.35 * fear; A.b.rotation.x = -2.2 * fear; }
  s.head.rotation.x = 0.1; R.expr(s, 'open', 0.5 + 0.3 * fear); R.look(s, -0.6, -0.5); life(s, t, 2);
  const e = ease(u); cam(40, mix3([1.5, 1.0, 1.5], [0.8, 0.9, 2.1], e), mix3([0.25, 0.55, -0.1], [0.2, 0.6, -0.1], e)); look();
}
function A_sting(lt, u, t) {
  const M = matchSetup(); const a = M.ahmed, s = M.sis;
  a.root.position.set(-0.15, 0, 0); a.root.rotation.y = 0.35; crouch(a);
  for (const [i, A] of a.arms.entries()) { A.a.rotation.x = -0.75; A.a.rotation.z = (i ? 1 : -1) * 0.3; A.b.rotation.x = -0.5; }
  const ow = seg(u, 0.3, 0.38);
  if (u < 0.34) { M.m.visible = true; M.m.userData.fire.visible = true; M.m.userData.fire.scale.setScalar(1 + 1.2 * seg(u, 0, 0.3)); }
  else { M.fallen.visible = true; M.fallen.position.set(-0.05, 0.01, 0.35); }
  if (ow > 0) { const A = a.arms[0]; A.a.rotation.x = -0.75 + 0.9 * ease(ow); A.b.rotation.x = -0.5 - 1.6 * ease(ow); a.hips.position.y = 0.26 + 0.2 * ease(ow); for (const L of a.legs) { L.a.rotation.x = mix(-1.7, -0.6, ease(ow)); L.b.rotation.x = mix(2.3, 0.9, ease(ow)); } a.head.rotation.x = 0.25 - 0.5 * ease(ow); }
  if (u > 0.3 && u < 0.36) S.grade.uniforms.uFlash.value = 0.35;
  R.expr(a, u > 0.3 ? 'open' : 'happy', u > 0.3 ? 1 : 0); if (u > 0.55) R.expr(a, 'sad'); life(a, t);
  s.root.position.set(0.55, 0, -0.35); s.root.rotation.y = -0.6;
  for (const [i, A] of s.arms.entries()) { A.a.rotation.x = -0.9; A.a.rotation.z = (i ? 1 : -1) * 0.35; A.b.rotation.x = -2.2; }
  R.expr(s, 'open', 0.9); life(s, t, 2);
  const shake = u > 0.3 && u < 0.45 ? Math.sin(t * 60) * 0.02 : 0;
  cam(45, [0.15 + shake, 0.85, 1.9], [0.05, 0.6, 0]); look();
}
function A_give(lt, u, t) {
  const M = matchSetup(); const a = M.ahmed, m = M.mom;
  const g = ease(seg(u, 0, 0.35)); a.root.position.set(mix(1.2, 0.3, g), 0, 0.1); a.root.rotation.y = -Math.PI / 2 - 0.2 * g;
  if (g < 1) R.walk(a, walkPh(lt, 1.1), 1 - g);
  const give = ease(seg(u, 0.35, 0.5)), taken = u > 0.52;
  M.box.visible = !taken; M.box2.visible = taken;
  a.arms[1].a.rotation.x = -1.35 * give * (taken ? 1 - ease(seg(u, 0.55, 0.65)) : 1); a.arms[1].b.rotation.x = -0.2;
  a.head.rotation.x = -0.25; R.expr(a, 'smile'); life(a, t);
  m.root.position.set(-0.4, 0, 0); m.root.rotation.y = 1.3; m.spine.rotation.x = 0.3; m.head.rotation.x = 0.2;
  m.arms[0].a.rotation.x = -0.9 * (taken ? 0.5 : give); m.arms[0].b.rotation.x = -0.4;
  const pat = ease(seg(u, 0.65, 0.78)); m.arms[1].a.rotation.x = -1.3 * pat; m.arms[1].a.rotation.z = 0.3 * pat; m.arms[1].b.rotation.x = -0.6 * pat - 0.15 * pat * Math.sin(t * 8);
  if (pat > 0.5) R.expr(a, 'happy');
  R.expr(m, 'happy'); life(m, t, 3);
  cam(45, mix3([0.4, 1.05, 3.0], [0.0, 0.95, 2.4], ease(u)), [0, 0.8, 0]); look();
}
// حكاية سعاد
function suadSetup() {
  const Q = E.suad; for (const c of [Q.suad, Q.teacher]) { R.rest(c); c.root.position.set(0, -10, 0); c.root.rotation.set(0, 0, 0); }
  Q.b20.visible = Q.b1.visible = Q.md.visible = Q.books.visible = Q.conf.visible = false; Q.dk.visible = Q.stool.visible = true; return Q;
}
function Q_teacher(lt, u, t) {
  const Q = suadSetup(); const s = Q.suad, te = Q.teacher; Q.dk.visible = Q.stool.visible = false;
  s.root.position.set(0.3, 0, 0.3); s.root.rotation.y = -0.6; s.head.rotation.x = 0.3; s.spine.rotation.x = 0.1;
  for (const [i, A] of s.arms.entries()) { A.a.rotation.x = -0.2; A.a.rotation.z = (i ? -1 : 1) * 0.25; A.b.rotation.x = -1.3; }
  R.expr(s, 'sad'); R.look(s, 0, -0.6); life(s, t);
  te.root.position.set(-0.4, 0, -0.1); te.root.rotation.y = 0.7;
  for (const [i, A] of te.arms.entries()) { A.a.rotation.x = -0.3; A.a.rotation.z = (i ? -1 : 1) * 0.3; A.b.rotation.x = -1.5; }
  te.head.rotation.y = Math.sin(lt * 4) * 0.25 * (u > 0.3 && u < 0.7 ? 1 : 0); R.expr(te, 'sad'); life(te, t, 5);
  cam(40, mix3([0.8, 1.2, 3.0], [0.4, 1.0, 2.4], ease(u)), [0, 0.85, 0]); look();
}
function Q_books(lt, u, t) {
  const Q = suadSetup(); const s = Q.suad; Q.dk.visible = Q.stool.visible = false; Q.books.visible = true;
  const x = mix(-1.0, 0.8, ease(u)); s.root.position.set(x, 0, 0.0); s.root.rotation.y = Math.PI / 2;
  R.walk(s, walkPh(lt, 0.8), 0.6); s.spine.rotation.x = 0.35; s.head.rotation.y = Math.sin(lt * 1.8) * 0.6; s.head.rotation.x = 0.35;
  R.expr(s, 'sad'); R.look(s, Math.sin(lt * 1.8), -0.7); life(s, t);
  cam(30, [x * 0.5, 1.6, 2.2], [x * 0.8, 0.3, -0.1]); look();
}
function Q_rank20(lt, u, t) {
  const Q = suadSetup(); const s = Q.suad; Q.dk.visible = Q.stool.visible = false; Q.b20.visible = true;
  s.root.position.set(0.1, 0, 0.2); s.root.rotation.y = 0.6 - 0.2 * ease(u);
  s.spine.rotation.x = 0.1; s.head.rotation.x = mix(-0.2, 0.35, ease(seg(u, 0.4, 0.7)));
  for (const [i, A] of s.arms.entries()) { A.a.rotation.z = (i ? -1 : 1) * 0.1; }
  R.expr(s, 'sad'); life(s, t);
  const e = ease(u); cam(40, mix3([1.6, 1.4, 1.2], [0.2, 0.95, 2.2], e), mix3([1.0, 1.15, -0.9], [0.1, 0.8, 0.2], e)); look(1.15);
}
function Q_study(lt, u, t) {
  const Q = suadSetup(); const s = Q.suad; s.skip = 1;
  s.root.position.set(0, 0, -0.05); sit(s, 0.53); s.spine.rotation.x = 0.3; s.head.rotation.x = 0.35 + 0.06 * Math.sin(t * 2.2);
  for (const [i, A] of s.arms.entries()) { A.a.rotation.x = -1.0; A.a.rotation.z = (i ? 1 : -1) * 0.2; A.b.rotation.x = -0.9; }
  s.arms[1].b.rotation.y = 0.2 * Math.sin(t * 6);
  Q.dk.userData.page.rotation.z = Math.PI * ease(((lt % 2.6) / 2.6 - 0.6) / 0.35) * (((lt % 2.6) / 2.6) > 0.6 ? 1 : 0);
  R.expr(s, 'smile'); R.look(s, 0, -0.7); life(s, t);
  const a = mix(0.9, 0.3, ease(u)); cam(35, [Math.sin(a) * 1.9, 1.2, Math.cos(a) * 1.9], [0, 0.9, 0.1]); look(1.2, 0.55);
}
function Q_medal(lt, u, t) {
  const Q = suadSetup(); const s = Q.suad, te = Q.teacher; Q.dk.visible = Q.stool.visible = false; Q.b1.visible = true; Q.md.visible = true; Q.conf.visible = true;
  const jp = Math.abs(Math.sin(lt * 4.2)); s.root.position.set(0, 0, 0.2); s.air = 0.16 * jp;
  for (const [i, A] of s.arms.entries()) { A.a.rotation.z = (i ? 1 : -1) * (2.3 + 0.3 * jp); A.b.rotation.z = (i ? 1 : -1) * 0.2; }
  for (const [i, L] of s.legs.entries()) { L.a.rotation.x = (i ? -0.3 : 0.2) * jp; L.b.rotation.x = 0.7 * jp; }
  s.head.rotation.x = -0.15; R.expr(s, 'open', 1); life(s, t);
  te.root.position.set(-0.75, 0, -0.3); te.root.rotation.y = 0.6;
  const cl = Math.abs(Math.sin(t * 9)); for (const [i, A] of te.arms.entries()) { A.a.rotation.x = -1.0; A.a.rotation.z = (i ? -1 : 1) * (0.2 + 0.25 * cl); A.b.rotation.x = -0.8; }
  R.expr(te, 'happy'); life(te, t, 5);
  for (const [c, x, z, y0, ph, sp] of Q.cs) { const y = 2.6 - ((lt * sp * 0.6 + y0) % 2.6); c.position.set(x + 0.1 * Math.sin(lt * 2 + ph), y, z); c.rotation.set(lt * 3 + ph, lt * 2, ph); }
  if (u < 0.05) S.grade.uniforms.uFlash.value = 0.4 * (1 - u / 0.05);
  cam(30, mix3([0.2, 0.55, 2.4], [0, 0.65, 1.9], ease(u)), [0, 0.85, 0]); look(1.3);
}
// الباب واللقاء
function doorSetup() { const D = E.door; for (const c of [D.mom, D.kid]) { R.rest(c); c.root.position.set(0, -10, 0); c.root.rotation.set(0, 0, 0); } D.b.root.position.set(0, -10, 0); return D; }
function D_wait(lt, u, t) {
  const D = doorSetup(); const k = D.kid; D.d.userData.hinge.rotation.y = 0; D.sun.intensity = 0;
  k.root.position.set(0.1, 0, 2.0); k.root.rotation.y = Math.PI;
  const step = ease(seg(u, 0.4, 0.8)); k.root.position.z = mix(2.0, 1.7, step); if (step > 0 && step < 1) R.walk(k, walkPh(lt, 1.2), 0.6);
  k.head.rotation.y = u < 0.35 ? 0.5 * Math.sin(lt * 2) : 0; k.head.rotation.x = -0.1; R.expr(k, u > 0.6 ? 'open' : 'smile', 0.5); life(k, t);
  cam(35, mix3([0.9, 0.7, 3.6], [0.5, 0.75, 3.1], ease(u)), [0, 1.0, 0.5]); look(1.2, 0.55);
}
function D_open(lt, u, t) {
  const D = doorSetup(); const k = D.kid, m = D.mom;
  const op = ease(seg(u, 0, 0.3)); D.d.userData.hinge.rotation.y = -1.7 * op; D.sun.intensity = 28 * op;
  S.grade.uniforms.uFlash.value = Math.max(0, 0.8 * (1 - seg(u, 0.0, 0.4)));
  const inM = ease(seg(u, 0.1, 0.55)); m.root.position.set(0, 0, mix(-0.1, 0.55, inM));
  const kn = ease(seg(u, 0.5, 0.85)); if (kn > 0) m.skip = 1; m.hips.position.y = mix(m.legY, 0.55, kn);
  for (const L of m.legs) { L.a.rotation.x = -1.2 * kn; L.b.rotation.x = 1.6 * kn; } m.legs[1].a.rotation.x = -0.2 * kn; m.legs[1].b.rotation.x = 1.9 * kn;
  if (inM < 1) R.walk(m, walkPh(lt), 1 - kn);
  for (const [i, A] of m.arms.entries()) { A.a.rotation.x = -1.1 * kn; A.a.rotation.z = (i ? 1 : -1) * 0.7 * kn; A.b.rotation.x = -0.3 * kn; }
  R.expr(m, 'happy'); life(m, t, 3);
  const run = ease(seg(u, 0.25, 1.0)); k.root.position.set(0.05, 0, mix(1.7, 1.12, run)); k.root.rotation.y = Math.PI;
  if (run > 0 && run < 1) R.walk(k, walkPh(lt, 1.7), 1.1, 1);
  k.arms.forEach((A, i) => { A.a.rotation.x = -0.6 * run; A.a.rotation.z += (i ? -1 : 1) * 0.0; });
  R.expr(k, 'open', 1); life(k, t);
  cam(30, mix3([1.6, 0.95, 4.0], [1.2, 1.0, 3.4], ease(u)), [0, 0.95, 0.6]); look(1.22, 0.6);
}
function hugPose(D, t) {
  const k = D.kid, m = D.mom; D.d.userData.hinge.rotation.y = -1.7; D.sun.intensity = 28;
  m.root.position.set(0, 0, 0.55); m.hips.position.y = 0.55; for (const L of m.legs) { L.a.rotation.x = -1.2; L.b.rotation.x = 1.6; } m.legs[1].a.rotation.x = -0.2; m.legs[1].b.rotation.x = 1.9;
  m.spine.rotation.x = 0.15; m.head.rotation.x = 0.15; m.head.rotation.z = 0.15;
  for (const [i, A] of m.arms.entries()) { A.a.rotation.x = -1.1; A.a.rotation.z = (i ? -1 : 1) * 0.55; A.b.rotation.x = -0.7; }
  k.root.position.set(0.03, 0, 0.98); k.root.rotation.y = Math.PI; k.spine.rotation.x = 0.1; k.head.rotation.y = 0.4;
  for (const [i, A] of k.arms.entries()) { A.a.rotation.x = -1.35; A.a.rotation.z = (i ? -1 : 1) * 0.45; A.b.rotation.x = -0.5; }
  const sway = Math.sin(t * 1.4) * 0.05; m.spine.rotation.z = sway; k.root.rotation.z = sway * 0.5;
  R.expr(m, 'happy'); R.expr(k, 'happy'); life(m, t, 3); life(k, t);
}
function D_hug(lt, u, t) {
  const D = doorSetup(); hugPose(D, t); D.mom.skip = 1;
  S.grade.uniforms.uFade.value = ease(seg(t, DUR - 0.9, DUR));
  const a = mix(0.45, -0.35, ease(u)); cam(40, [Math.sin(a) * 2.4, 1.0, 0.75 + Math.cos(a) * 2.4], [0, 0.95, 0.75]); look(1.22, 0.65);
}
function D_end(lt, u, t) {
  const D = doorSetup(); hugPose(D, t);
  D.b.root.position.set(-0.7, 0, 1.0); D.b.root.rotation.y = 0.6; R.honk(D.b.goose, Math.max(0, Math.sin(lt * 5)) * (u < 0.6 ? 1 : 0)); R.honk(D.b.duck, Math.max(0, Math.sin(lt * 5 + 1.5)) * (u < 0.6 ? 1 : 0));
  const e = ease(u); cam(32, mix3([1.0, 1.1, 3.2], [0.4, 3.0, 4.6], e), mix3([-0.2, 0.8, 0.8], [0, 0.6, 0.6], e)); look(1.22, 0.65);
  S.grade.uniforms.uFade.value = ease(seg(t, DUR - 1.4, DUR));
}

// ── الخط الزمني ──
const SH = [];
const add = (a, b, sc, fn, o) => SH.push({ a, b, sc, fn, o });
// اللازمة الأولى
add(0.0, 5.5, 'home', H_window); add(5.5, 10.0, 'street', S_front); add(10.0, 14.5, 'home', H_face);
add(14.5, 18.5, 'street', S_side); add(18.5, 20.6, 'street', S_basket); add(20.6, 25.2, 'street', S_crane);
// المقطع الأول: ولد اللبن
add(25.2, 34.5, 'milk', M_legs); add(34.5, 42.8, 'milk', M_offer); add(42.8, 48.3, 'milk', M_sad);
add(48.3, 52.0, 'home', H_clock); add(52.0, 62.5, 'milk', M_friends); add(62.5, 66.4, 'street', S_low);
add(66.4, 72.7, 'milk', M_drink);
// «ماما زمانها» الثانية: الباب ينفتح على الكلمة واللقاء، ثم النهاية
add(72.7, 77.0, 'door', D_wait); add(77.0, 78.8, 'door', D_open); add(78.8, DUR + 0.5, 'door', D_hug);

const TALES = new Set(['milk', 'match', 'suad']);
export async function init(canvas) {
  S = makeStage(canvas);
  buildHome(); buildStreet(); buildMilk(); buildMatch(); buildSuad(); buildDoor();
}
export async function renderAt(arg) {
  const t = +arg; const s = SH.find((x) => t >= x.a && t < x.b) || SH[SH.length - 1];
  const prev = SH[SH.indexOf(s) - 1];
  const lt = t - s.a, u = (t - s.a) / (s.b - s.a);
  const G = S.grade.uniforms; G.uFlash.value = 0; G.uFade.value = 0;
  // انتقالات: ومضة حالمة عند دخول الحكاية، ومضة خفيفة عند القطع على الإيقاع
  if (TALES.has(s.sc) && prev && prev.sc !== s.sc) G.uFlash.value = 0.7 * Math.exp(-lt * 5);
  else if (prev && prev.sc === s.sc && s.sc === 'milk') G.uFlash.value = 0;
  else if (prev) G.uFlash.value = 0.18 * Math.exp(-lt * 14);
  if (t < 1.0) G.uFade.value = 1 - eOut(t / 1.0);
  const chars = Object.values(E[s.sc]).filter((v) => v && v.legs && v.root);
  for (const c of chars) { c.skip = 0; c.air = 0; }
  POST.length = 0;
  s.fn(lt, u, t, s.o || {});
  for (const c of chars) if (c.root.position.y > -5 && !c.skip) ground(c);
  for (const f of POST) f();
  S.composer.passes[0].scene = E[s.sc].sc;
  G.uTime.value = t;
  S.composer.render();
}
window.renderAt = renderAt;
