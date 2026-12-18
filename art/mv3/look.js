// معاينة المشاهد المجسّمة: 1 الطفل ينتظر عند النافذة، 2 الأم في السوق، 3 السلّة «واك»، 4 اللقاء عند الباب الذهبي.
import * as THREE from 'three';
import * as R from './lib/rig.js';
import * as Wd from './lib/world.js';
import { makeStage, lens, keyLight, gradTex } from './lib/stage.js';

let S;
const scenes = {};

function newScene() { const s = new THREE.Scene(); return s; }

export async function init(canvas) {
  S = makeStage(canvas);
  // 1) البيت
  {
    const sc = newScene(); const h = Wd.home(sc, {});
    sc.add(new THREE.HemisphereLight('#6E86A8', '#2A1810', 0.55));
    const moon = keyLight(sc, '#9FB8E0', 1.1, [1.5, 4, -8], [0, 1, -1], 4);
    const kid = R.makeChild(); sc.add(kid.root);
    kid.root.position.set(0.15, 0.08, -1.45); kid.root.rotation.y = Math.PI;
    scenes[1] = { sc, setup: (t) => {
      R.rest(kid); kid.hips.position.y = 0.55;
      for (const L of kid.legs) { L.a.rotation.x = -1.45; L.b.rotation.x = 1.35; }
      kid.arms[0].a.rotation.x = -1.2; kid.arms[0].b.rotation.x = -1.3; kid.arms[1].a.rotation.x = -1.2; kid.arms[1].b.rotation.x = -1.3;
      kid.spine.rotation.x = 0.25; kid.head.rotation.x = -0.15; kid.head.rotation.y = 0.35;
      R.expr(kid, 'sad'); R.blink(kid, 1); R.look(kid, 0.5, 0.6);
      lens(S.camera, 35); S.camera.position.set(-1.2, 1.25, 1.6); S.camera.lookAt(0.05, 1.05, -1.6);
      S.grade.uniforms.uWarm.value = 0.35;
    } };
  }
  // 2) السوق
  {
    const sc = newScene(); Wd.street(sc, {});
    sc.add(new THREE.HemisphereLight('#FFE2C0', '#4A3020', 0.7));
    keyLight(sc, '#FFC88A', 2.8, [-6, 6, 3], [0, 0.8, -2], 8);
    { const f = new THREE.DirectionalLight('#FFE6C8', 0.9); f.position.set(1, 2, 4); sc.add(f); }
    const mom = R.makeMother(); const b = R.makeBasket(true); mom.arms[1].hand.add(b.root); b.root.position.set(0, -0.03, 0);
    sc.add(mom.root);
    scenes[2] = { sc, setup: (t) => {
      R.rest(mom); R.walk(mom, t * 2 * Math.PI * 0.9, 1); R.carry(mom, b, Math.sin(t * 2 * Math.PI * 0.9) * 0.1);
      R.expr(mom, 'smile'); R.blink(mom, 1); mom.root.position.set(0.2, 0, -1); mom.root.rotation.y = 0.25;
      lens(S.camera, 40); S.camera.position.set(-0.6, 1.05, 2.4); S.camera.lookAt(0.15, 1.1, -1.5);
      S.grade.uniforms.uWarm.value = 0.75;
    } };
  }
  // 3) السلّة «واك»
  {
    const sc = newScene(); Wd.street(sc, {});
    sc.add(new THREE.HemisphereLight('#FFE2C0', '#4A3020', 0.8));
    keyLight(sc, '#FFC88A', 2.6, [-3, 4, 3], [0, 0.6, 0], 4);
    const b = R.makeBasket(true); sc.add(b.root); b.root.position.set(0, 0.85, 0); b.root.scale.setScalar(1.8);
    scenes[3] = { sc, setup: (t) => {
      R.honk(b.goose, 1); R.honk(b.duck, 0.8); b.goose.neck.rotation.z = 0.2; b.duck.neck.rotation.z = -0.2;
      lens(S.camera, 85); S.camera.position.set(0.2, 1.05, 2.6); S.camera.lookAt(0, 0.78, 0);
      S.grade.uniforms.uWarm.value = 0.8;
    } };
  }
  // 4) اللقاء عند الباب
  {
    const sc = newScene(); const d = Wd.doorway(sc);
    sc.background = new THREE.Color('#2A1C16');
    const fl = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), new THREE.MeshStandardMaterial({ color: '#6E4A32', roughness: 0.7 }));
    fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; sc.add(fl);
    const glow = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 2.2), new THREE.MeshBasicMaterial({ color: '#FFE7B0' })); glow.position.set(0, 1.1, -0.2); sc.add(glow);
    const sun = new THREE.SpotLight('#FFC874', 60, 12, 0.7, 0.6, 1.2); sun.position.set(0, 1.6, -1.5); sun.target.position.set(0, 0, 3); sun.castShadow = true; sc.add(sun, sun.target);
    sc.add(new THREE.HemisphereLight('#FFD9A8', '#2A1810', 0.5));
    { const f = new THREE.PointLight('#FFC88A', 3, 6, 1.5); f.position.set(1.5, 1.6, 2.5); sc.add(f); }
    const mom = R.makeMother(), kid = R.makeChild(); sc.add(mom.root, kid.root);
    scenes[4] = { sc, setup: (t) => {
      d.userData.hinge.rotation.y = -1.7;
      R.rest(mom); R.rest(kid);
      mom.root.position.set(0, 0, 0.55); kid.root.position.set(0.05, 0, 1.1); kid.root.rotation.y = Math.PI;
      mom.hips.position.y = 0.55; for (const L of mom.legs) { L.a.rotation.x = -1.2; L.b.rotation.x = 1.6; }
      mom.legs[1].a.rotation.x = -0.2; mom.legs[1].b.rotation.x = 1.9;
      mom.spine.rotation.x = 0.15;
      for (const [i, A] of mom.arms.entries()) { A.a.rotation.x = -1.1; A.a.rotation.z = (i ? -1 : 1) * 0.5; A.b.rotation.x = -0.6; }
      for (const [i, A] of kid.arms.entries()) { A.a.rotation.z = (i ? -1 : 1) * 2.4; A.b.rotation.z = (i ? -1 : 1) * 0.3; }
      R.walk(kid, 1.2, 1, 1); kid.arms.forEach((A, i) => { A.a.rotation.x = -0.4; A.a.rotation.z = (i ? -1 : 1) * 2.2; });
      R.expr(mom, 'happy'); R.expr(kid, 'open', 0.8); R.blink(mom, 1); R.blink(kid, 1);
      mom.head.rotation.x = 0.15;
      lens(S.camera, 35); S.camera.position.set(1.4, 1.0, 3.6); S.camera.lookAt(0, 0.95, 0.4);
      S.grade.uniforms.uWarm.value = 1.0;
    } };
  }
}

export async function renderAt(arg) {
  const k = +arg; const s = scenes[k];
  s.setup(2.0);
  S.composer.passes[0].scene = s.sc;
  S.grade.uniforms.uTime.value = k;
  S.composer.render();
}
window.renderAt = renderAt;
