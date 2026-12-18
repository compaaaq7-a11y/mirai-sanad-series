// لوحة القصة للنسخة المشرقة المجسّمة: 12 لقطة مفتاحية على كلمات «ماما زمانها جاية».
import * as THREE from 'three';
import * as R from './lib/rig.js';
import * as Wd from './lib/world.js';
import { makeStage, lens, keyLight } from './lib/stage.js';
import { mat, mesh, grp, SPH } from './lib/rig.js';

let S;
const shots = {};
const BRIGHT_STREET = { sky: [[0, '#3FA0F0'], [0.55, '#8FD4FF'], [1, '#E8F7FF']], fog: '#CDEBFF', cols: ['#FF9AA2', '#FFD166', '#7FD1AE', '#A0C4FF', '#FFB37A', '#C3A6FF'], cobble: [[1, 0.92, 0.8], '#C9A27E', 170], house: { win: '#7EC8FF', winI: 0.5, balc: '#FFFFFF', rail: '#FFFFFF', flowers: true }, lit: 0.6, lanterns: 0.6, trees: true, clouds: 8, balloons: 10 };
const BRIGHT_HOME = { bg: '#FFE9C7', wall: '#8FD3C8', frame: '#FFFFFF', curtain: '#FF8FA3', rug: '#FFB547', rugEdge: '#FF5E7E', clockRim: '#3FA9F5', lamp: 1.5, sun: '#FFF4B8', sky: [[0, '#4FB3F6'], [0.6, '#9EDCFF'], [1, '#FFE7B5']], outCols: ['#FF9AA2', '#FFD166', '#7FD1AE', '#A0C4FF', '#FFB37A'], outLit: 0, outTrees: true, clouds: 4, toys: true, plant: true };

function day(sc, k = 3.0, pos = [-4, 7, 4], tgt = [0, 0.8, 0], size = 6) {
  sc.add(new THREE.HemisphereLight('#D8F1FF', '#E0B88A', 1.3));
  keyLight(sc, '#FFF0D0', k, pos, tgt, size);
  const f = new THREE.DirectionalLight('#FFF2DC', 0.8); f.position.set(2, 2, 5); sc.add(f);
}
function look(sat = 1.25, warm = 0.45, vig = 0.25) { const u = S.grade.uniforms; u.uSat.value = sat; u.uWarm.value = warm; u.uVig.value = vig; }
function cam(mm, p, t) { lens(S.camera, mm); S.camera.position.set(...p); S.camera.lookAt(...t); }
function thin(c, k = 0.55) { for (const L of c.legs) for (const g of [L.a, L.b]) for (const m of g.children) if (m.isMesh) { m.scale.x *= k; m.scale.z *= k; } }
function sit(c, y = 0.55) { c.hips.position.y = y; for (const L of c.legs) { L.a.rotation.x = -1.45; L.b.rotation.x = 1.35; } }

// ── أدوات الحكايات ──
function cup(parent) {
  const g = grp(parent, 0, 0, 0);
  mesh(g, new THREE.CylinderGeometry(0.045, 0.038, 0.12, 24, 1, true), new THREE.MeshPhysicalMaterial({ color: '#FFFFFF', transmission: 0.6, roughness: 0.1, transparent: true, opacity: 0.45, side: THREE.DoubleSide }), [0, 0.06, 0]);
  mesh(g, new THREE.CylinderGeometry(0.041, 0.036, 0.1, 24), mat('#FFFDF5', { roughness: 0.3 }), [0, 0.052, 0]);
  return g;
}
function matchbox(parent) {
  const g = grp(parent, 0, 0, 0);
  mesh(g, new THREE.BoxGeometry(0.09, 0.025, 0.06), mat('#E94F37'), [0, 0, 0]);
  mesh(g, new THREE.BoxGeometry(0.06, 0.026, 0.04), mat('#FFD23F'), [0, 0.001, 0]);
  return g;
}
function match(parent, fire = 1) {
  const g = grp(parent, 0, 0, 0);
  mesh(g, new THREE.CylinderGeometry(0.004, 0.004, 0.09, 6), mat('#F2D49A'), [0, 0.045, 0]);
  mesh(g, SPH(0.008), mat('#C8302A'), [0, 0.092, 0]);
  if (fire) {
    mesh(g, new THREE.ConeGeometry(0.018, 0.06, 16), new THREE.MeshBasicMaterial({ color: '#FFB347' }), [0, 0.13, 0]);
    mesh(g, new THREE.ConeGeometry(0.009, 0.035, 12), new THREE.MeshBasicMaterial({ color: '#FFF6C0' }), [0, 0.118, 0]);
    const l = new THREE.PointLight('#FFA040', 0.25 * fire, 1.0, 2); l.position.y = 0.13; g.add(l);
  }
  return g;
}
function desk(parent, x, z) {
  const g = grp(parent, x, 0, z);
  mesh(g, new THREE.BoxGeometry(0.9, 0.05, 0.5), mat('#FFB37A'), [0, 0.76, 0]);
  for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) mesh(g, new THREE.BoxGeometry(0.05, 0.76, 0.05), mat('#E2703A'), [a * 0.4, 0.38, b * 0.2]);
  for (const [i, c] of ['#3FA9F5', '#7BD389', '#FF4D6D'].entries()) mesh(g, new THREE.BoxGeometry(0.22, 0.05, 0.16), mat(c), [-0.12, 0.81 + i * 0.05, 0.14], [0, i * 0.2, 0]);
  const bk = grp(g, -0.05, 0.79, 0.05);
  for (const s of [-1, 1]) mesh(bk, new THREE.BoxGeometry(0.16, 0.012, 0.2), mat('#FFFFFF'), [s * 0.08, 0.01, 0], [0, 0, -s * 0.12]);
  const lamp = grp(g, -0.33, 0.785, -0.12);
  mesh(lamp, new THREE.CylinderGeometry(0.06, 0.07, 0.02, 20), mat('#3FA9F5'), [0, 0, 0]);
  mesh(lamp, new THREE.CylinderGeometry(0.01, 0.01, 0.3, 8), mat('#3FA9F5'), [0, 0.15, 0]);
  mesh(lamp, new THREE.ConeGeometry(0.08, 0.1, 20, 1, true), mat('#3FA9F5', { side: THREE.DoubleSide }), [0.04, 0.3, 0.04], [0.5, 0, -0.4]);
  const l = new THREE.PointLight('#FFE6A0', 1.6, 2.5, 1.6); l.position.set(0.06, 0.24, 0.08); lamp.add(l);
  return g;
}
function medal(parent) {
  const g = grp(parent, 0, 0, 0);
  for (const s of [-1, 1]) mesh(g, new THREE.BoxGeometry(0.03, 0.12, 0.005), mat('#E94F37'), [s * 0.025, 0.05, 0], [0, 0, s * 0.35]);
  const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d');
  x.fillStyle = '#FFC531'; x.fillRect(0, 0, 128, 128); x.fillStyle = '#B5770F'; x.font = 'bold 96px sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('1', 64, 70);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  mesh(g, new THREE.CylinderGeometry(0.05, 0.05, 0.012, 32), [mat('#FFC531', { metalness: 0.5, roughness: 0.3 }), new THREE.MeshStandardMaterial({ map: t, metalness: 0.4, roughness: 0.35 }), mat('#FFC531')], [0, -0.03, 0.01], [Math.PI / 2, 0, 0]);
  return g;
}

function homeShot(id, build) { const sc = new THREE.Scene(); const h = Wd.home(sc, BRIGHT_HOME); day(sc, 2.6, [0.6, 3.2, -6], [0, 0.6, 0], 5); shots[id] = build(sc, h); }
function streetShot(id, build) { const sc = new THREE.Scene(); Wd.street(sc, BRIGHT_STREET); day(sc, 3.2, [-6, 8, 3], [0, 0.8, -2], 8); shots[id] = build(sc); }
function taleShot(id, o, build) { const sc = new THREE.Scene(); Wd.taleStage(sc, o); day(sc, 3.0, [-3, 6, 4], [0, 0.6, 0], 5); shots[id] = build(sc); }

export async function init(canvas) {
  S = makeStage(canvas);
  // 1) «ماما زمانها جاية» — الطفل عند النافذة ينتظر
  homeShot(1, (sc) => {
    const kid = R.makeChild(); sc.add(kid.root); kid.root.position.set(0.15, 0.08, -1.45); kid.root.rotation.y = Math.PI;
    return { sc, setup: () => {
      R.rest(kid); sit(kid);
      for (const A of kid.arms) { A.a.rotation.x = -1.2; A.b.rotation.x = -1.3; }
      kid.spine.rotation.x = 0.25; kid.head.rotation.y = 0.35; R.expr(kid, 'smile'); R.blink(kid, 1);
      cam(35, [-0.95, 1.15, 1.0], [0.05, 1.05, -1.6]); look();
    } };
  });
  // 2) «جاية بعد شوية» — الأم تمشي في السوق نحو الكاميرا
  streetShot(2, (sc) => {
    const mom = R.makeMother(); const b = R.makeBasket(true); mom.arms[1].hand.add(b.root); b.root.position.set(0, -0.03, 0); sc.add(mom.root);
    return { sc, setup: (t) => {
      R.rest(mom); R.walk(mom, t * 5.6, 1); R.carry(mom, b, Math.sin(t * 5.6) * 0.1); R.expr(mom, 'smile'); R.blink(mom, 1);
      mom.root.position.set(0, 0, -2); mom.root.rotation.y = 0.05;
      cam(50, [0.3, 1.2, 2.6], [0, 1.0, -2]); look();
    } };
  });
  // 3) «واك واك واك» — السلّة من قريب
  streetShot(3, (sc) => {
    const b = R.makeBasket(true); sc.add(b.root); b.root.position.set(0, 0.85, 0); b.root.scale.setScalar(1.8);
    return { sc, setup: () => {
      R.honk(b.goose, 1); R.honk(b.duck, 0.8); b.goose.neck.rotation.z = 0.2; b.duck.neck.rotation.z = -0.2;
      cam(85, [0.2, 1.05, 2.6], [0, 0.78, 0]); look();
    } };
  });
  // 4) حكاية ولد اللبن: يرفض الكوب ورجلاه رفيعتان
  taleShot(4, { floor: '#A8E08A' }, (sc) => {
    const boy = R.makeChild({ shirt: '#FFD23F' }); thin(boy, 0.5); sc.add(boy.root);
    const mom = R.makeMother({ dress: '#FF8FA3' }); sc.add(mom.root); const c = cup(mom.arms[0].hand); c.position.set(0, -0.07, 0.03); c.scale.setScalar(1.7);
    return { sc, setup: () => {
      R.rest(boy); R.rest(mom);
      boy.root.position.set(0.35, 0, 0.2); boy.root.rotation.y = -0.7; boy.head.rotation.y = 0.7; boy.head.rotation.x = -0.1;
      for (const [i, A] of boy.arms.entries()) { A.a.rotation.x = -0.3; A.a.rotation.z = (i ? -1 : 1) * 0.5; A.b.rotation.x = -1.9; }
      R.expr(boy, 'sad'); R.blink(boy, 1);
      mom.root.position.set(-0.45, 0, -0.1); mom.root.rotation.y = 0.6; mom.spine.rotation.x = 0.12;
      mom.arms[0].a.rotation.x = -1.1; mom.arms[0].a.rotation.z = 0.15; mom.arms[0].b.rotation.x = -0.4;
      R.expr(mom, 'smile'); R.blink(mom, 1);
      cam(40, [0.2, 1.0, 3.0], [0, 0.75, 0]); look();
    } };
  });
  // 5) ولد اللبن يشرب ويقوى ويجري فرحاً
  taleShot(5, { floor: '#A8E08A', seed: 8 }, (sc) => {
    const boy = R.makeChild({ shirt: '#FFD23F' }); sc.add(boy.root); const c = cup(boy.arms[0].hand); c.position.set(0, -0.06, 0.03); c.scale.setScalar(1.7);
    return { sc, setup: () => {
      R.rest(boy); R.walk(boy, 1.3, 1.2, 1); boy.root.position.set(0, 0.05, 0); boy.root.rotation.y = -0.5;
      boy.arms[0].a.rotation.z = -2.7; boy.arms[0].a.rotation.x = 0; boy.arms[0].b.rotation.x = -0.2;
      R.expr(boy, 'open', 1); R.blink(boy, 1);
      cam(28, [0.6, 0.45, 2.0], [0, 0.75, 0]); look(1.3);
    } };
  });
  // 6) اللازمة الثانية — الأم بين الدكاكين بزاوية منخفضة
  streetShot(6, (sc) => {
    const mom = R.makeMother(); const b = R.makeBasket(true); mom.arms[1].hand.add(b.root); b.root.position.set(0, -0.03, 0); sc.add(mom.root);
    return { sc, setup: (t) => {
      R.rest(mom); R.walk(mom, 2.6, 1); R.carry(mom, b, 0.08); R.expr(mom, 'happy'); R.blink(mom, 1);
      mom.root.position.set(0.1, 0, -3); mom.root.rotation.y = -1.1;
      cam(24, [-0.3, 0.3, -1.0], [0.1, 1.25, -3.1]); look();
    } };
  });
  // 7) حكاية أحمد: يلعب بالكبريت وأخته خائفة
  taleShot(7, { floor: '#FFE08A', sky: [[0, '#FFB36B'], [0.6, '#FFD9A0'], [1, '#FFF3D6']], seed: 5 }, (sc) => {
    const ahmed = R.makeChild({ shirt: '#3FA9F5' }); const sis = R.makeChild({ girl: true, shirt: '#FF8FA3' }); sc.add(ahmed.root, sis.root);
    matchbox(ahmed.arms[1].hand).position.set(0, -0.04, 0.02); const m = match(ahmed.arms[0].hand, 1); m.position.set(0, -0.04, 0.03); m.scale.setScalar(2.2); m.rotation.x = 0.5;
    return { sc, setup: () => {
      R.rest(ahmed); R.rest(sis);
      ahmed.root.position.set(-0.15, 0, 0); ahmed.root.rotation.y = 0.35; ahmed.hips.position.y = 0.26;
      for (const L of ahmed.legs) { L.a.rotation.x = -1.7; L.b.rotation.x = 2.3; L.foot.rotation.x = -0.6; }
      ahmed.spine.rotation.x = 0.3; ahmed.head.rotation.x = 0.25;
      for (const [i, A] of ahmed.arms.entries()) { A.a.rotation.x = -0.75; A.a.rotation.z = (i ? 1 : -1) * 0.3; A.b.rotation.x = -0.5; }
      R.expr(ahmed, 'smile'); R.blink(ahmed, 1); R.look(ahmed, 0, -0.6);
      sis.root.position.set(0.55, 0, -0.35); sis.root.rotation.y = -0.6;
      for (const [i, A] of sis.arms.entries()) { A.a.rotation.x = -0.9; A.a.rotation.z = (i ? 1 : -1) * 0.35; A.b.rotation.x = -2.2; }
      R.expr(sis, 'open', 0.7); R.blink(sis, 1);
      cam(40, [0.1, 0.9, 2.4], [0.1, 0.5, 0]); look();
    } };
  });
  // 8) أحمد يعطي علبة الكبريت لأمه
  taleShot(8, { floor: '#FFE08A', sky: [[0, '#FFB36B'], [0.6, '#FFD9A0'], [1, '#FFF3D6']], seed: 6 }, (sc) => {
    const ahmed = R.makeChild({ shirt: '#3FA9F5' }); const mom = R.makeMother({ dress: '#7FD1AE' }); sc.add(ahmed.root, mom.root);
    matchbox(ahmed.arms[1].hand).position.set(0, -0.05, 0.03);
    return { sc, setup: () => {
      R.rest(ahmed); R.rest(mom);
      ahmed.root.position.set(0.3, 0, 0.1); ahmed.root.rotation.y = -1.2;
      ahmed.arms[1].a.rotation.x = -1.35; ahmed.arms[1].b.rotation.x = -0.2; ahmed.head.rotation.x = -0.25;
      R.expr(ahmed, 'smile'); R.blink(ahmed, 1);
      mom.root.position.set(-0.4, 0, 0); mom.root.rotation.y = 1.3; mom.spine.rotation.x = 0.3; mom.head.rotation.x = 0.2;
      mom.arms[0].a.rotation.x = -0.9; mom.arms[0].b.rotation.x = -0.4; mom.arms[1].a.rotation.x = -0.7; mom.arms[1].b.rotation.x = -0.5;
      R.expr(mom, 'happy'); R.blink(mom, 1);
      cam(45, [0, 1.0, 2.7], [0, 0.8, 0]); look();
    } };
  });
  // 9) اللازمة الثالثة — الطفل يركض في الغرفة نحو الباب
  homeShot(9, (sc) => {
    const kid = R.makeChild(); sc.add(kid.root);
    return { sc, setup: () => {
      R.rest(kid); R.walk(kid, 0.9, 1.2, 1); kid.root.position.set(-0.2, 0.04, -0.6); kid.root.rotation.y = 1.3;
      R.expr(kid, 'open', 0.9); R.blink(kid, 1);
      cam(28, [0.9, 0.55, 1.4], [-0.2, 0.7, -0.7]); look();
    } };
  });
  // 10) حكاية سعاد: تذاكر تحت المصباح
  taleShot(10, { floor: '#C3A6FF', sky: [[0, '#8C7BFF'], [0.6, '#C3B6FF'], [1, '#FFE3F1']], seed: 9 }, (sc) => {
    const suad = R.makeChild({ girl: true, shirt: '#B86BFF' }); sc.add(suad.root); desk(sc, 0, 0.45);
    const stool = grp(sc, 0, 0, -0.05); mesh(stool, new THREE.CylinderGeometry(0.2, 0.2, 0.05, 24), mat('#FFD23F'), [0, 0.47, 0]);
    for (let k = 0; k < 4; k++) mesh(stool, new THREE.CylinderGeometry(0.02, 0.02, 0.47, 8), mat('#E2A030'), [Math.cos(k * 1.57 + 0.78) * 0.13, 0.235, Math.sin(k * 1.57 + 0.78) * 0.13]);
    return { sc, setup: () => {
      R.rest(suad); sit(suad, 0.53); suad.root.position.set(0, 0, -0.05);
      suad.spine.rotation.x = 0.3; suad.head.rotation.x = 0.35;
      for (const [i, A] of suad.arms.entries()) { A.a.rotation.x = -1.0; A.a.rotation.z = (i ? 1 : -1) * 0.2; A.b.rotation.x = -0.9; }
      R.expr(suad, 'smile'); R.blink(suad, 1); R.look(suad, 0, -0.7);
      cam(35, [1.55, 1.15, 1.25], [0, 0.9, 0.1]); look(1.2, 0.55);
    } };
  });
  // 11) سعاد الأولى — تقفز بالميدالية
  taleShot(11, { floor: '#C3A6FF', sky: [[0, '#8C7BFF'], [0.6, '#C3B6FF'], [1, '#FFE3F1']], seed: 10 }, (sc) => {
    const suad = R.makeChild({ girl: true, shirt: '#B86BFF' }); sc.add(suad.root); const md = medal(suad.spine); md.position.set(0, 0.2, 0.13);
    const conf = grp(sc, 0, 0, 0); const r = Wd.rnd(4);
    for (let i = 0; i < 60; i++) mesh(conf, new THREE.BoxGeometry(0.03, 0.05, 0.004), mat(['#FF4D6D', '#FFD23F', '#3FA9F5', '#7BD389', '#FFFFFF'][i % 5]), [(r() - 0.5) * 2.4, 0.3 + r() * 2, (r() - 0.5) * 1.5], [r() * 6, r() * 6, r() * 6]);
    return { sc, setup: () => {
      R.rest(suad); suad.root.position.set(0, 0.18, 0);
      for (const [i, A] of suad.arms.entries()) { A.a.rotation.z = (i ? 1 : -1) * 2.6; A.b.rotation.z = (i ? 1 : -1) * 0.2; }
      for (const [i, L] of suad.legs.entries()) { L.a.rotation.x = i ? -0.3 : 0.2; L.b.rotation.x = 0.7; }
      suad.head.rotation.x = -0.15; R.expr(suad, 'open', 1); R.blink(suad, 1);
      cam(30, [0, 0.5, 1.9], [0, 0.85, 0]); look(1.3);
    } };
  });
  // 12) «ماما» الأخيرة — الباب ينفتح والعناق في الضوء الذهبي
  {
    const sc = new THREE.Scene(); const d = Wd.doorway(sc, { wall: '#FFD9A0', frame: '#FFFFFF', door: '#3FA9F5', panel: '#2E8FD8', plant: true });
    sc.background = new THREE.Color('#BFE6FF');
    const fl = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), new THREE.MeshStandardMaterial({ color: '#F2C48D', roughness: 0.7 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; sc.add(fl);
    mesh(sc, new THREE.PlaneGeometry(1.1, 2.2), new THREE.MeshBasicMaterial({ color: '#FFE7B0' }), [0, 1.1, -0.2]);
    const sun = new THREE.SpotLight('#FFC874', 28, 12, 0.7, 0.6, 1.2); sun.position.set(0, 1.6, -1.5); sun.target.position.set(0, 0, 3); sun.castShadow = true; sc.add(sun, sun.target);
    sc.add(new THREE.HemisphereLight('#E6F6FF', '#E8B888', 1.3));
    { const f = new THREE.PointLight('#FFE2B0', 5, 7, 1.5); f.position.set(1.5, 1.6, 2.5); sc.add(f); }
    const mom = R.makeMother(), kid = R.makeChild(); const b = R.makeBasket(true); sc.add(mom.root, kid.root, b.root);
    shots[12] = { sc, setup: () => {
      d.userData.hinge.rotation.y = -1.7; R.rest(mom); R.rest(kid);
      mom.root.position.set(0, 0, 0.55); kid.root.position.set(0.05, 0, 1.1); kid.root.rotation.y = Math.PI;
      mom.hips.position.y = 0.55; for (const L of mom.legs) { L.a.rotation.x = -1.2; L.b.rotation.x = 1.6; }
      mom.legs[1].a.rotation.x = -0.2; mom.legs[1].b.rotation.x = 1.9; mom.spine.rotation.x = 0.15;
      for (const [i, A] of mom.arms.entries()) { A.a.rotation.x = -1.1; A.a.rotation.z = (i ? -1 : 1) * 0.5; A.b.rotation.x = -0.6; }
      R.walk(kid, 1.2, 1, 1); kid.arms.forEach((A, i) => { A.a.rotation.x = -0.4; A.a.rotation.z = (i ? -1 : 1) * 2.2; });
      R.expr(mom, 'happy'); R.expr(kid, 'open', 0.8); R.blink(mom, 1); R.blink(kid, 1); mom.head.rotation.x = 0.15;
      b.root.position.set(-0.75, 0, 0.9); b.root.rotation.y = 0.6; R.honk(b.goose, 1); R.honk(b.duck, 1);
      cam(30, [1.5, 1.0, 3.8], [0, 0.85, 0.5]); look(1.22, 0.6);
    } };
  }
}

export async function renderAt(arg) {
  const k = +arg; const s = shots[k];
  s.setup(2.0);
  S.composer.passes[0].scene = s.sc;
  S.grade.uniforms.uTime.value = k;
  S.composer.render();
}
window.renderAt = renderAt;
