// لوحة الدوران: الأم والطفل والوزّة والبطّة من الأمام/ثلاثة أرباع/الجانب/الظهر في استوديو دافئ.
import * as THREE from 'three';
import * as R from './lib/rig.js';
import { makeStage, lens, keyLight, gradTex } from './lib/stage.js';

let S, mom, kid, goose, duck, basket, turn;

export async function init(canvas) {
  S = makeStage(canvas);
  const { scene, camera } = S;
  scene.background = gradTex([[0, '#3A2A24'], [0.6, '#7A4E3A'], [1, '#C98E5E']]);
  const floor = new THREE.Mesh(new THREE.CircleGeometry(6, 64), new THREE.MeshStandardMaterial({ color: '#8C5E44', roughness: 0.9 }));
  floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  scene.add(new THREE.HemisphereLight('#FFE2C0', '#3A2418', 0.9));
  keyLight(scene, '#FFD9A8', 2.6, [2.5, 5, 4]);
  const rim = new THREE.DirectionalLight('#9FE3E6', 1.6); rim.position.set(-3, 3, -4); scene.add(rim);
  turn = new THREE.Group(); scene.add(turn);
  mom = R.makeMother(); kid = R.makeChild(); goose = R.makeBird('goose'); duck = R.makeBird('duck');
  basket = R.makeBasket(true);
  mom.root.position.set(-0.35, 0, 0); kid.root.position.set(0.42, 0, 0.1);
  goose.root.position.set(0.9, 0, 0.35); duck.root.position.set(1.15, 0, 0.5);
  turn.add(mom.root, kid.root, goose.root, duck.root);
  mom.arms[1].hand.add(basket.root); basket.root.position.set(0, -0.03, 0);
  lens(camera, 50);
  camera.position.set(0.35, 1.0, 4.6); camera.lookAt(0.35, 0.82, 0);
}

export async function renderAt(arg) {
  // arg = زاوية الدوران بالدرجات
  const a = (+arg) * Math.PI / 180;
  for (const c of [mom, kid]) { R.rest(c); R.blink(c, 1.0); R.expr(c, 'smile'); }
  R.carry(mom, basket);
  kid.arms[0].a.rotation.z = 0.25; kid.arms[1].a.rotation.z = -0.25;
  R.honk(goose, 0.6); R.honk(duck, 0.3);
  for (const o of [mom.root, kid.root, goose.root, duck.root]) o.rotation.y = a;
  S.grade.uniforms.uWarm.value = 0.7;
  S.composer.render();
}
window.renderAt = renderAt;
