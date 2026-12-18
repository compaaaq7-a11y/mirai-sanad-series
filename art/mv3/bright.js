// النسخة المشرقة للأطفال: سماء زرقاء وغيوم، بيوت ملوّنة، أشجار وزهور وبالونات. نفس المشاهد الأربعة: 1 الطفل ينتظر عند النافذة، 2 الأم في السوق، 3 السلّة «واك»، 4 اللقاء عند الباب الذهبي.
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
    const sc = newScene(); const h = Wd.home(sc, { bg: '#FFE9C7', wall: '#8FD3C8', frame: '#FFFFFF', curtain: '#FF8FA3', rug: '#FFB547', rugEdge: '#FF5E7E', clockRim: '#3FA9F5', lamp: 1.5, moon: true, sun: '#FFF4B8', sky: [[0, '#4FB3F6'], [0.6, '#9EDCFF'], [1, '#FFE7B5']], outCols: ['#FF9AA2', '#FFD166', '#7FD1AE', '#A0C4FF', '#FFB37A'], outLit: 0, outTrees: true, clouds: 4, toys: true, plant: true });
    sc.add(new THREE.HemisphereLight('#DFF3FF', '#C89A70', 1.3));
    const moon = keyLight(sc, '#FFE7B8', 2.6, [0.6, 3.2, -6], [0, 0.6, 0], 5);
    { const f = new THREE.DirectionalLight('#FFF2DC', 1.0); f.position.set(-2, 2.5, 3); sc.add(f); }
    const kid = R.makeChild(); sc.add(kid.root);
    kid.root.position.set(0.15, 0.08, -1.45); kid.root.rotation.y = Math.PI;
    scenes[1] = { sc, setup: (t) => {
      R.rest(kid); kid.hips.position.y = 0.55;
      for (const L of kid.legs) { L.a.rotation.x = -1.45; L.b.rotation.x = 1.35; }
      kid.arms[0].a.rotation.x = -1.2; kid.arms[0].b.rotation.x = -1.3; kid.arms[1].a.rotation.x = -1.2; kid.arms[1].b.rotation.x = -1.3;
      kid.spine.rotation.x = 0.25; kid.head.rotation.x = -0.15; kid.head.rotation.y = 0.35;
      R.expr(kid, 'smile'); R.blink(kid, 1); R.look(kid, 0.5, 0.6);
      lens(S.camera, 35); S.camera.position.set(-0.95, 1.15, 1.0); S.camera.lookAt(0.05, 1.05, -1.6);
      S.grade.uniforms.uWarm.value = 0.5; S.grade.uniforms.uSat.value = 1.25; S.grade.uniforms.uVig.value = 0.25;
    } };
  }
  // 2) السوق
  {
    const sc = newScene(); Wd.street(sc, { sky: [[0, '#3FA0F0'], [0.55, '#8FD4FF'], [1, '#E8F7FF']], fog: '#CDEBFF', cols: ['#FF9AA2', '#FFD166', '#7FD1AE', '#A0C4FF', '#FFB37A', '#C3A6FF'], cobble: [[1, 0.92, 0.8], '#C9A27E', 170], house: { win: '#7EC8FF', winI: 0.5, balc: '#FFFFFF', rail: '#FFFFFF', flowers: true }, lit: 0.6, lanterns: 0.6, trees: true, clouds: 8, balloons: 10 });
    sc.add(new THREE.HemisphereLight('#CFEFFF', '#E0B88A', 1.3));
    keyLight(sc, '#FFF0D0', 3.2, [-6, 8, 3], [0, 0.8, -2], 8);
    { const f = new THREE.DirectionalLight('#FFE6C8', 0.9); f.position.set(1, 2, 4); sc.add(f); }
    const mom = R.makeMother(); const b = R.makeBasket(true); mom.arms[1].hand.add(b.root); b.root.position.set(0, -0.03, 0);
    sc.add(mom.root);
    scenes[2] = { sc, setup: (t) => {
      R.rest(mom); R.walk(mom, t * 2 * Math.PI * 0.9, 1); R.carry(mom, b, Math.sin(t * 2 * Math.PI * 0.9) * 0.1);
      R.expr(mom, 'smile'); R.blink(mom, 1); mom.root.position.set(0.2, 0, -1); mom.root.rotation.y = 0.25;
      lens(S.camera, 40); S.camera.position.set(-0.6, 1.05, 2.4); S.camera.lookAt(0.15, 1.1, -1.5);
      S.grade.uniforms.uWarm.value = 0.45; S.grade.uniforms.uSat.value = 1.25; S.grade.uniforms.uVig.value = 0.25;
    } };
  }
  // 3) السلّة «واك»
  {
    const sc = newScene(); Wd.street(sc, { sky: [[0, '#3FA0F0'], [0.55, '#8FD4FF'], [1, '#E8F7FF']], fog: '#CDEBFF', cols: ['#FF9AA2', '#FFD166', '#7FD1AE', '#A0C4FF', '#FFB37A', '#C3A6FF'], cobble: [[1, 0.92, 0.8], '#C9A27E', 170], house: { win: '#7EC8FF', winI: 0.5, balc: '#FFFFFF', rail: '#FFFFFF', flowers: true }, lit: 0.6, lanterns: 0.6, trees: true, clouds: 8, balloons: 10 });
    sc.add(new THREE.HemisphereLight('#CFEFFF', '#E0B88A', 1.4));
    keyLight(sc, '#FFF0D0', 3.0, [-3, 5, 3], [0, 0.6, 0], 4);
    const b = R.makeBasket(true); sc.add(b.root); b.root.position.set(0, 0.85, 0); b.root.scale.setScalar(1.8);
    scenes[3] = { sc, setup: (t) => {
      R.honk(b.goose, 1); R.honk(b.duck, 0.8); b.goose.neck.rotation.z = 0.2; b.duck.neck.rotation.z = -0.2;
      lens(S.camera, 85); S.camera.position.set(0.2, 1.05, 2.6); S.camera.lookAt(0, 0.78, 0);
      S.grade.uniforms.uWarm.value = 0.45; S.grade.uniforms.uSat.value = 1.25; S.grade.uniforms.uVig.value = 0.25;
    } };
  }
  // 4) اللقاء عند الباب
  {
    const sc = newScene(); const d = Wd.doorway(sc, { wall: '#FFD9A0', frame: '#FFFFFF', door: '#3FA9F5', panel: '#2E8FD8', plant: true });
    sc.background = new THREE.Color('#BFE6FF');
    const fl = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), new THREE.MeshStandardMaterial({ color: '#F2C48D', roughness: 0.7 }));
    fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; sc.add(fl);
    const glow = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 2.2), new THREE.MeshBasicMaterial({ color: '#FFE7B0' })); glow.position.set(0, 1.1, -0.2); sc.add(glow);
    const sun = new THREE.SpotLight('#FFC874', 28, 12, 0.7, 0.6, 1.2); sun.position.set(0, 1.6, -1.5); sun.target.position.set(0, 0, 3); sun.castShadow = true; sc.add(sun, sun.target);
    sc.add(new THREE.HemisphereLight('#E6F6FF', '#E8B888', 1.3));
    { const f = new THREE.PointLight('#FFE2B0', 5, 7, 1.5); f.position.set(1.5, 1.6, 2.5); sc.add(f); }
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
      S.grade.uniforms.uWarm.value = 0.6; S.grade.uniforms.uSat.value = 1.22; S.grade.uniforms.uVig.value = 0.25;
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
