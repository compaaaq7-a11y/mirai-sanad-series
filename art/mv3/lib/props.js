// أدوات الحكايات: كوب اللبن، علبة الكبريت والعود، مكتب سعاد، الميدالية، لوحة الترتيب.
import * as THREE from 'three';
import { mat, mesh, grp, SPH } from './rig.js';

export function cup(parent) {
  // كوب لبن واضح: كوب أزرق بمقبض، واللبن الأبيض ظاهر من فوهته
  const g = grp(parent, 0, 0, 0);
  mesh(g, new THREE.CylinderGeometry(0.045, 0.04, 0.11, 28, 1, true), mat('#3FA9F5', { roughness: 0.4, side: THREE.DoubleSide }), [0, 0.055, 0]);
  mesh(g, new THREE.CylinderGeometry(0.04, 0.04, 0.008, 28), mat('#3FA9F5'), [0, 0.004, 0]);
  mesh(g, new THREE.TorusGeometry(0.045, 0.004, 8, 28), mat('#FFFFFF'), [0, 0.11, 0], [Math.PI / 2, 0, 0]);
  mesh(g, new THREE.TorusGeometry(0.028, 0.008, 10, 20, Math.PI), mat('#3FA9F5', { roughness: 0.4 }), [0.045, 0.055, 0], [0, 0, -Math.PI / 2]);
  mesh(g, new THREE.SphereGeometry(0.012, 12, 8), mat('#FFFFFF'), [0, 0.06, 0.044], [0, 0, 0], [1, 1, 0.3]);
  const milk = mesh(g, new THREE.CylinderGeometry(0.043, 0.043, 0.004, 28), mat('#FFFDF5', { roughness: 0.25 }), [0, 0.1, 0]);
  g.userData.milk = milk;
  return g;
}
export function matchbox(parent) {
  const g = grp(parent, 0, 0, 0);
  mesh(g, new THREE.BoxGeometry(0.09, 0.025, 0.06), mat('#E94F37'), [0, 0, 0]);
  mesh(g, new THREE.BoxGeometry(0.06, 0.026, 0.04), mat('#FFD23F'), [0, 0.001, 0]);
  return g;
}
export function match(parent) {
  const g = grp(parent, 0, 0, 0);
  mesh(g, new THREE.CylinderGeometry(0.004, 0.004, 0.09, 6), mat('#F2D49A'), [0, 0.045, 0]);
  mesh(g, SPH(0.008), mat('#C8302A'), [0, 0.092, 0]);
  const fire = grp(g, 0, 0.1, 0);
  mesh(fire, new THREE.ConeGeometry(0.018, 0.06, 16), new THREE.MeshBasicMaterial({ color: '#FFB347' }), [0, 0.03, 0]);
  mesh(fire, new THREE.ConeGeometry(0.009, 0.035, 12), new THREE.MeshBasicMaterial({ color: '#FFF6C0' }), [0, 0.018, 0]);
  const l = new THREE.PointLight('#FFA040', 0.3, 1.0, 2); l.position.y = 0.03; fire.add(l);
  g.userData.fire = fire; g.userData.light = l;
  return g;
}
export function desk(parent, x, z) {
  const g = grp(parent, x, 0, z);
  mesh(g, new THREE.BoxGeometry(0.9, 0.05, 0.5), mat('#FFB37A'), [0, 0.76, 0]);
  for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) mesh(g, new THREE.BoxGeometry(0.05, 0.76, 0.05), mat('#E2703A'), [a * 0.4, 0.38, b * 0.2]);
  for (const [i, c] of ['#3FA9F5', '#7BD389', '#FF4D6D'].entries()) mesh(g, new THREE.BoxGeometry(0.22, 0.05, 0.16), mat(c), [-0.12, 0.81 + i * 0.05, 0.14], [0, i * 0.2, 0]);
  const bk = grp(g, 0.12, 0.79, -0.02);
  const pages = [];
  for (const s of [-1, 1]) pages.push(mesh(bk, new THREE.BoxGeometry(0.16, 0.012, 0.2), mat('#FFFFFF'), [s * 0.08, 0.01, 0], [0, 0, -s * 0.12]));
  const page = grp(bk, 0, 0.018, 0); mesh(page, new THREE.BoxGeometry(0.15, 0.003, 0.19), mat('#FFF6D8'), [0.075, 0, 0]);
  const lamp = grp(g, -0.33, 0.785, -0.12);
  mesh(lamp, new THREE.CylinderGeometry(0.06, 0.07, 0.02, 20), mat('#3FA9F5'), [0, 0, 0]);
  mesh(lamp, new THREE.CylinderGeometry(0.01, 0.01, 0.3, 8), mat('#3FA9F5'), [0, 0.15, 0]);
  mesh(lamp, new THREE.ConeGeometry(0.08, 0.1, 20, 1, true), mat('#3FA9F5', { side: THREE.DoubleSide }), [0.04, 0.3, 0.04], [0.5, 0, -0.4]);
  const l = new THREE.PointLight('#FFE6A0', 1.6, 2.5, 1.6); l.position.set(0.06, 0.24, 0.08); lamp.add(l);
  g.userData = { page, lampLight: l };
  return g;
}
function numTex(txt, bg, fg) {
  const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d');
  x.fillStyle = bg; x.beginPath(); x.roundRect(0, 0, 256, 256, 40); x.fill();
  x.fillStyle = fg; x.font = 'bold 150px sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(txt, 128, 140);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
export function medal(parent) {
  const g = grp(parent, 0, 0, 0);
  for (const s of [-1, 1]) mesh(g, new THREE.BoxGeometry(0.03, 0.12, 0.005), mat('#E94F37'), [s * 0.025, 0.05, 0], [0, 0, s * 0.35]);
  mesh(g, new THREE.CylinderGeometry(0.05, 0.05, 0.012, 32), [mat('#FFC531', { metalness: 0.5, roughness: 0.3 }), new THREE.MeshStandardMaterial({ map: numTex('1', '#FFC531', '#B5770F'), metalness: 0.4, roughness: 0.35 }), mat('#FFC531')], [0, -0.03, 0.01], [Math.PI / 2, 0, 0]);
  return g;
}
// لوحة الترتيب: رقم كبير على حامل
export function rankBoard(parent, txt, bg, fg) {
  const g = grp(parent, 0, 0, 0);
  for (const s of [-1, 1]) mesh(g, new THREE.CylinderGeometry(0.02, 0.02, 1.2, 8), mat('#8A5A34'), [s * 0.3, 0.6, -0.02]);
  const p = new THREE.Mesh(new THREE.PlaneGeometry(0.7, 0.7), new THREE.MeshStandardMaterial({ map: numTex(txt, bg, fg), roughness: 0.6 }));
  p.position.y = 1.15; p.castShadow = true; g.add(p);
  return g;
}
export function book(parent, col) {
  return mesh(parent, new THREE.BoxGeometry(0.18, 0.035, 0.24), mat(col), [0, 0.018, 0]);
}
