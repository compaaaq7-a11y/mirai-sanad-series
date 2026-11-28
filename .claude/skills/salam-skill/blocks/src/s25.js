// إعلان «تفكيك Galaxy S25 طبقةً طبقة» — أسلوب تقني هندسي (مخطط أزرق، خطوط قياس، بطاقات مواصفات) متزامن مع التعليق الصوتي
import * as THREE from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';

const P = new URLSearchParams(location.search), W = +(P.get('w') || 540), H = +(P.get('h') || 960), S = W / 1080;
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), seg = (t, a, b) => clamp((t - a) / (b - a));
const sm = p => { p = clamp(p); return p * p * (3 - 2 * p); }, p3 = p => 1 - Math.pow(1 - clamp(p), 3), expo = p => { p = clamp(p); return p === 1 ? 1 : 1 - Math.pow(2, -10 * p); };
const back = p => { p = clamp(p); const c = 1.7; return 1 + (c + 1) * Math.pow(p - 1, 3) + c * Math.pow(p - 1, 2); };
const ACC = '#38E1FF', OFF = 0.2;   // لون التمييز، وتأخير بدء الصوت

/* ---------- المسرح: خلفية مخطط هندسي + طبقة HTML للبطاقات والخطوط ---------- */
document.body.style.cssText = 'margin:0;background:#000;overflow:hidden';
const css = document.createElement('style'); css.textContent = `
@font-face{font-family:Sch;font-weight:700;src:url(fonts/ScheherazadeNew-700-arabic.woff2)}
@font-face{font-family:Num;font-weight:600;src:url(fonts/Oswald-600-latin.woff2)}
#ui{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:0 0;transform:scale(${S});pointer-events:none;color:#E8F7FF;direction:rtl}
.lab{position:absolute;width:360px;padding:14px 22px;border:1.5px solid rgba(56,225,255,.35);border-radius:14px;background:rgba(4,18,28,.72);opacity:0}
.lab b{display:block;font:700 44px Sch;line-height:1.25} .lab span{display:block;font:600 30px Num;color:${ACC};direction:ltr;text-align:right;letter-spacing:1px}
.lab.on{border-color:${ACC};box-shadow:0 0 30px rgba(56,225,255,.35)}
#hook{position:absolute;top:250px;left:90px;right:90px;text-align:center;font:700 76px Sch;opacity:0}
#tag{position:absolute;top:360px;left:90px;right:90px;text-align:center;font:600 26px Num;letter-spacing:6px;color:${ACC};direction:ltr;opacity:0}
#end{position:absolute;left:90px;right:90px;top:1380px;text-align:center;opacity:0}
#end h1{margin:0;font:600 120px Num;letter-spacing:4px;direction:ltr} #end p{margin:6px 0 0;font:700 52px Sch;color:${ACC}}
.hud{position:absolute;width:60px;height:60px;border-color:${ACC};border-style:solid;opacity:.7}
#scan{position:absolute;left:90px;right:90px;height:3px;background:linear-gradient(90deg,transparent,${ACC},transparent);opacity:0}
#dim{position:absolute;font:600 30px Num;color:${ACC};direction:ltr;opacity:0}
svg{position:absolute;left:0;top:0;width:1080px;height:1920px;overflow:visible}`;
document.head.appendChild(css);
const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(W, H); r.setPixelRatio(1);
r.toneMapping = THREE.NeutralToneMapping; r.toneMappingExposure = 0.95; document.body.appendChild(r.domElement);
r.domElement.style.cssText = 'position:absolute;left:0;top:0';
const ui = document.createElement('div'); ui.id = 'ui'; document.body.appendChild(ui);
ui.innerHTML = `<div class="hud" style="left:60px;top:200px;border-width:3px 0 0 3px"></div><div class="hud" style="right:60px;top:200px;border-width:3px 3px 0 0"></div>
<div class="hud" style="left:60px;bottom:260px;border-width:0 0 3px 3px"></div><div class="hud" style="right:60px;bottom:260px;border-width:0 3px 3px 0"></div>
<div id="hook">ماذا يوجد داخل هاتفك؟</div><div id="tag">TEARDOWN // GALAXY S25</div><div id="scan"></div><div id="dim">6.2"</div>
<svg id="lines"></svg><div id="end"><h1>Galaxy S25</h1><p>هندسة متقنة في راحة يدك</p></div>`;

const scene = new THREE.Scene();
{ const c = document.createElement('canvas'); c.width = 1080; c.height = 1920; const g = c.getContext('2d');
  const gr = g.createRadialGradient(540, 900, 100, 540, 900, 1300); gr.addColorStop(0, '#0b2233'); gr.addColorStop(1, '#03080d'); g.fillStyle = gr; g.fillRect(0, 0, 1080, 1920);
  g.strokeStyle = 'rgba(56,225,255,.07)'; g.lineWidth = 1; for (let x = 0; x <= 1080; x += 40) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 1920); g.stroke(); } for (let y = 0; y <= 1920; y += 40) { g.beginPath(); g.moveTo(0, y); g.lineTo(1080, y); g.stroke(); }
  g.strokeStyle = 'rgba(56,225,255,.14)'; for (let x = 0; x <= 1080; x += 200) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 1920); g.stroke(); } for (let y = 0; y <= 1920; y += 200) { g.beginPath(); g.moveTo(0, y); g.lineTo(1080, y); g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; scene.background = t; }
const pm = new THREE.PMREMGenerator(r); scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.7;
const cam = new THREE.PerspectiveCamera(38, W / H, 0.1, 200);
const key = new THREE.DirectionalLight('#dff6ff', 2.2); key.position.set(4, 10, 6); scene.add(key);
const rim = new THREE.DirectionalLight('#38E1FF', 1.6); rim.position.set(-6, 3, -6); scene.add(rim);
scene.add(new THREE.AmbientLight('#7fb3c9', 0.35));
const comp = new EffectComposer(r); comp.addPass(new RenderPass(scene, cam));
comp.addPass(new UnrealBloomPass(new THREE.Vector2(W, H), 0.22, 0.35, 0.93)); comp.addPass(new OutputPass());

/* ---------- الطبقات ---------- */
const PW = 3.4, PL = 7.2;   // عرض وطول الهاتف
const phone = new THREE.Group(); scene.add(phone);
function tex(draw, w = 512, h = 1024) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
function edges(mesh, col = ACC) { const l = new THREE.LineSegments(new THREE.EdgesGeometry(mesh.geometry, 30), new THREE.LineBasicMaterial({ color: col, transparent: true, opacity: 0.5 })); mesh.add(l); return l; }
const L = [];
function layer(name, mesh, base, exp) { const g = new THREE.Group(); g.add(mesh); phone.add(g); const o = { name, g, mesh, base, exp, line: edges(mesh) }; L.push(o); return o; }
// 1) الزجاج الأمامي
const glass = layer('glass', new THREE.Mesh(new RoundedBoxGeometry(PW - 0.02, 0.05, PL - 0.02, 4, 0.025), new THREE.MeshStandardMaterial({ color: '#bfe9ff', transparent: true, opacity: 0.22, roughness: 0.03, metalness: 0.2 })), 0.465, 5.2);
// 2) الشاشة (خلفية ملونة مضيئة)
const scrT = tex((g, w, h) => { const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, '#1b3cff'); gr.addColorStop(.45, '#7a2cff'); gr.addColorStop(.75, '#ff3fa4'); gr.addColorStop(1, '#ffb13b'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 6; i++) { g.fillStyle = `rgba(255,255,255,${0.05 + i * 0.02})`; g.beginPath(); g.ellipse(w * 0.5, h * (0.2 + i * 0.13), w * 0.7, 60, 0.4, 0, 7); g.fill(); }
  g.fillStyle = '#000'; g.beginPath(); g.arc(w / 2, 40, 14, 0, 7); g.fill(); });
const display = layer('display', new THREE.Mesh(new RoundedBoxGeometry(PW - 0.3, 0.06, PL - 0.3, 4, 0.03), [0, 1, 2, 3, 4, 5].map(i => new THREE.MeshStandardMaterial(i === 2 ? { map: scrT, emissive: '#ffffff', emissiveMap: scrT, emissiveIntensity: 0.55, roughness: 0.25 } : { color: '#111', roughness: 0.4 }))), 0.4, 4.2);
// 3) الإطار الألمنيوم (حلقة بحواف مستديرة)
const fs = new THREE.Shape(); const rr = (s, x, y, w, h, q) => { s.moveTo(x + q, y); s.lineTo(x + w - q, y); s.quadraticCurveTo(x + w, y, x + w, y + q); s.lineTo(x + w, y + h - q); s.quadraticCurveTo(x + w, y + h, x + w - q, y + h); s.lineTo(x + q, y + h); s.quadraticCurveTo(x, y + h, x, y + h - q); s.lineTo(x, y + q); s.quadraticCurveTo(x, y, x + q, y); };
rr(fs, -PW / 2, -PL / 2, PW, PL, 0.42); const hole = new THREE.Path(); rr(hole, -PW / 2 + 0.12, -PL / 2 + 0.12, PW - 0.24, PL - 0.24, 0.34); fs.holes.push(hole);
const fg = new THREE.ExtrudeGeometry(fs, { depth: 0.38, bevelEnabled: true, bevelSize: 0.03, bevelThickness: 0.03, bevelSegments: 3 }); fg.rotateX(-Math.PI / 2); fg.translate(0, -0.19, 0);
const frame = layer('frame', new THREE.Mesh(fg, new THREE.MeshStandardMaterial({ color: '#c7ced6', metalness: 0.95, roughness: 0.28 })), 0.225, 3.2);
// 4) اللوحة الأم + المعالج
const pcbT = tex((g, w, h) => { g.fillStyle = '#0d3b2e'; g.fillRect(0, 0, w, h); g.strokeStyle = '#2bd38f'; g.globalAlpha = 0.55; g.lineWidth = 3;
  let s = 3; const R = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
  for (let i = 0; i < 90; i++) { let x = R() * w, y = R() * h; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 4; k++) { R() < 0.5 ? (x += (R() - 0.5) * 160) : (y += (R() - 0.5) * 160); g.lineTo(x, y); } g.stroke(); }
  g.globalAlpha = 1; g.fillStyle = '#c9a14a'; for (let i = 0; i < 60; i++) { g.beginPath(); g.arc(R() * w, R() * h, 4, 0, 7); g.fill(); } }, 512, 512);
const board = new THREE.Mesh(new RoundedBoxGeometry(PW - 0.42, 0.06, PL - 0.6, 3, 0.03), new THREE.MeshStandardMaterial({ map: pcbT, roughness: 0.5, metalness: 0.2 }));
const bo = layer('board', board, 0.28, 2.2);
const chipT = tex((g, w, h) => { g.fillStyle = '#1a1d22'; g.fillRect(0, 0, w, h); g.strokeStyle = '#38E1FF'; g.lineWidth = 6; g.strokeRect(14, 14, w - 28, h - 28); g.fillStyle = '#E8F7FF'; g.font = '600 64px Num, sans-serif'; g.textAlign = 'center'; g.fillText('8 ELITE', w / 2, h / 2 + 4); g.font = '600 30px Num, sans-serif'; g.fillStyle = '#38E1FF'; g.fillText('SNAPDRAGON', w / 2, h / 2 + 56); }, 256, 256);
const chip = new THREE.Mesh(new RoundedBoxGeometry(1.1, 0.05, 1.1, 2, 0.02), [0, 1, 2, 3, 4, 5].map(i => new THREE.MeshStandardMaterial(i === 2 ? { map: chipT, emissive: '#38E1FF', emissiveMap: chipT, emissiveIntensity: 0.2 } : { color: '#2a2e35', metalness: 0.6, roughness: 0.3 })));
chip.position.set(0.3, 0.045, -1.9); bo.g.add(chip);
[[-0.95, -2.5, 0.6, 0.5], [-0.95, -1.2, 0.5, 0.7], [1.0, 2.6, 0.5, 0.4], [-0.9, 2.7, 0.6, 0.35]].forEach(([x, z, w, d]) => { const m = new THREE.Mesh(new RoundedBoxGeometry(w, 0.05, d, 2, 0.015), new THREE.MeshStandardMaterial({ color: '#9aa3ad', metalness: 0.9, roughness: 0.25 })); m.position.set(x, 0.045, z); bo.g.add(m); });
// 5) البطارية
const batT = tex((g, w, h) => { g.fillStyle = '#22262c'; g.fillRect(0, 0, w, h); g.fillStyle = '#38E1FF'; g.fillRect(0, h * 0.42, w, 6); g.fillStyle = '#E8F7FF'; g.font = '600 92px Num, sans-serif'; g.textAlign = 'center'; g.fillText('4000', w / 2, h * 0.36); g.font = '600 52px Num, sans-serif'; g.fillText('mAh', w / 2, h * 0.36 + 70); g.globalAlpha = 0.4; g.font = '600 30px Num'; g.fillText('Li-ion  3.89V', w / 2, h * 0.62); }, 512, 640);
const battery = new THREE.Mesh(new RoundedBoxGeometry(PW - 0.7, 0.2, 3.8, 3, 0.06), [0, 1, 2, 3, 4, 5].map(i => new THREE.MeshStandardMaterial(i === 2 ? { map: batT, roughness: 0.5 } : { color: '#2b3038', roughness: 0.5, metalness: 0.3 })));
battery.position.z = 0.6; const ba = layer('battery', battery, 0.14, 1.2);
// 6) الغطاء الخلفي + ثلاث كاميرات (تظهر حين ينقلب)
const backM = new THREE.Mesh(new RoundedBoxGeometry(PW, 0.07, PL, 4, 0.035), new THREE.MeshStandardMaterial({ color: '#8fb3c6', metalness: 0.55, roughness: 0.18 }));
const bk = layer('back', backM, 0.0, 0.0);
for (let i = 0; i < 3; i++) { const ring = new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.09, 16, 40), new THREE.MeshStandardMaterial({ color: '#d8dde2', metalness: 1, roughness: 0.2 })); ring.rotation.x = Math.PI / 2; ring.position.set(-1.0, -0.08, -2.6 + i * 1.05); bk.g.add(ring);
  const lens = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, 0.06, 32), new THREE.MeshStandardMaterial({ color: '#05070a', metalness: 0.8, roughness: 0.05, emissive: '#1a3cff', emissiveIntensity: 0.25 })); lens.position.set(-1.0, -0.09, -2.6 + i * 1.05); bk.g.add(lens); }

/* ---------- البطاقات (مرتبطة بلحظة النطق) ---------- */
const SPEC = [ // [الطبقة، الاسم، المواصفة، بداية التمييز، الجهة 1=يمين]
  ['glass', 'الزجاج الأمامي', 'GORILLA GLASS VICTUS 2', 7.15, 1],
  ['display', 'الشاشة', '6.2" AMOLED · 120Hz', 9.55, -1],
  ['frame', 'الإطار', 'ARMOR ALUMINUM', 15.05, 1],
  ['board', 'المعالج', 'SNAPDRAGON 8 ELITE', 17.65, -1],
  ['battery', 'البطارية', '4000 mAh', 20.7, 1],
  ['back', 'الكاميرا الرئيسية', '50 MP · 12 MP · 10 MP', 24.3, -1],
].map(s => ({ name: s[0], ar: s[1], en: s[2], t: s[3] + OFF, side: s[4] }));
SPEC.forEach((s, i) => { const d = document.createElement('div'); d.className = 'lab'; d.innerHTML = `<b>${s.ar}</b><span>${s.en}</span>`; ui.appendChild(d); s.el = d; s.L = L.find(l => l.name === s.name); });
const lines = document.getElementById('lines');
const END = [...SPEC.map(s => s.t), 27.9 + OFF];

/* ---------- الزمن ---------- */
const V = (x, y, z) => new THREE.Vector3(x, y, z);
function proj(v) { const p = v.clone().project(cam); return [(p.x + 1) / 2 * 1080, (1 - p.y) / 2 * 1920]; }
const $ = id => document.getElementById(id);
function update(t) {
  const active = SPEC.findIndex((s, i) => t >= s.t && t < END[i + 1]);
  phone.rotation.y = -0.5 + Math.sin(t * 0.3) * 0.12 + (t < 3 + OFF ? (1 - p3(seg(t, 0, 3))) * -0.9 : 0) + sm(seg(t, 28.6 + OFF, 30 + OFF)) * 0.3;
  const REL = { glass: SPEC[0].t, display: SPEC[1].t, frame: SPEC[2].t, board: SPEC[3].t, battery: SPEC[4].t };
  const ORD = ['battery', 'board', 'frame', 'display', 'glass'];   // ترتيب العودة: من الداخل للخارج
  let top = 0;
  L.forEach(l => {
    const rel = REL[l.name], up = rel == null ? 0 : expo(seg(t, rel, rel + 0.9));
    const k = ORD.indexOf(l.name), dn = k < 0 ? 0 : p3(seg(t, 28.0 + OFF + k * 0.14, 28.55 + OFF + k * 0.14));
    const e = up * (1 - dn), isA = active >= 0 && SPEC[active].L === l;
    const jig = t > 2.8 + OFF && t < 5.2 + OFF ? Math.sin(seg(t, 2.8 + OFF, 5.2 + OFF) * Math.PI) * 0.06 * (L.indexOf(l) + 1) : 0;   // اهتزاز «لنُفكّك»
    l.g.position.y = l.base + (l.exp - l.base) * e + jig + (isA ? sm(seg(t, SPEC[active].t + 0.5, SPEC[active].t + 0.9)) * 0.15 : 0);
    top = Math.max(top, l.g.position.y);
    l.line.material.opacity = active < 0 ? 0.4 : (isA ? 0.95 : 0.12); l.line.material.color.set(isA ? '#ffffff' : ACC);
  });
  // الغطاء الخلفي ينقلب ليُظهر الكاميرات
  const flip = sm(seg(t, 24.3 + OFF, 25.0 + OFF)) * (1 - sm(seg(t, 27.4 + OFF, 27.95 + OFF))); bk.g.rotation.x = flip * Math.PI; bk.g.position.z = 0;
  display.mesh.material[2].emissiveIntensity = 0.35 + (active === 1 ? 0.45 + 0.15 * Math.sin(t * 6) : 0);
  chip.material[2].emissiveIntensity = active === 3 ? 0.8 + 0.3 * Math.sin(t * 8) : 0.15;
  // الكاميرا: تقترب في البداية، ثم تبتعد لتسع الطبقات، ثم تتقدم للنهاية
  const endZ = sm(seg(t, 28.6 + OFF, 30.2 + OFF)), lvl = top * (1 - endZ);
  const dist = 11.5 + lvl * 1.55 + endZ * 3.5, ang = 0.72 - lvl * 0.025;
  cam.position.set(Math.sin(t * 0.2) * 0.5, Math.sin(ang) * dist, Math.cos(ang) * dist); cam.lookAt(0, lvl * 0.5 - endZ * 0.7, 0);
  cam.updateMatrixWorld(); phone.updateMatrixWorld(true);
  // واجهة HTML
  $('hook').style.opacity = p3(seg(t, 0.1, 0.6)) * (1 - seg(t, 2.6 + OFF, 3.0 + OFF)); $('tag').style.opacity = $('hook').style.opacity;
  const sc = seg(t, 0.6, 2.4); $('scan').style.opacity = sc > 0 && sc < 1 ? 0.9 : 0; $('scan').style.top = (600 + 760 * sc) + 'px';
  let svg = '';
  SPEC.forEach((s, i) => {
    const on = t >= s.t && t < 28.0 + OFF, cur = i === active;
    const a = s.L.g.localToWorld(V(s.side * (s.name === 'battery' ? (PW - 0.7) : PW) * 0.5, 0, s.name === 'battery' ? 0.6 : 0));
    const [ax, ay] = proj(a), lx = s.side > 0 ? 990 - 360 : 90, ly = Math.max(420, Math.min(1500, ay - 50));
    const k = p3(seg(t, s.t, s.t + 0.4)); s.el.style.left = lx + 'px'; s.el.style.top = ly + 'px';
    s.el.style.opacity = cur ? k * (1 - seg(t, END[i + 1] - 0.25, END[i + 1])) : 0; s.el.className = 'lab' + (cur ? ' on' : ''); s.el.style.transform = `translateX(${(1 - k) * 40 * s.side}px)`;
    if (cur) { const ex = s.side > 0 ? lx : lx + 360, ey = ly + 50, d = cur ? k : 1;
      svg += `<path d="M${ax} ${ay} L${ax + (ex - ax) * 0.5 * d} ${ay} L${ax + (ex - ax) * d} ${ay + (ey - ay) * d}" stroke="${ACC}" stroke-width="${cur ? 2.5 : 1.2}" fill="none" opacity="${cur ? 1 : 0.4}"/><circle cx="${ax}" cy="${ay}" r="${cur ? 9 : 5}" fill="${ACC}"/>`; } });
  // خط قياس الشاشة 6.2"
  if (active === 1) { const p1 = proj(display.g.localToWorld(V(-PW * 0.6, 0, -PL / 2))), p2 = proj(display.g.localToWorld(V(-PW * 0.6, 0, PL / 2))), k = p3(seg(t, SPEC[1].t + 0.3, SPEC[1].t + 1.0));
    const x2 = p1[0] + (p2[0] - p1[0]) * k, y2 = p1[1] + (p2[1] - p1[1]) * k;
    svg += `<path d="M${p1[0]} ${p1[1]} L${x2} ${y2}" stroke="#fff" stroke-width="2" stroke-dasharray="8 6"/><circle cx="${p1[0]}" cy="${p1[1]}" r="5" fill="#fff"/>`;
    $('dim').style.opacity = k; $('dim').style.left = ((p1[0] + p2[0]) / 2 - 90) + 'px'; $('dim').style.top = ((p1[1] + p2[1]) / 2 - 20) + 'px'; } else $('dim').style.opacity = 0;
  lines.innerHTML = svg;
  const en = p3(seg(t, 29.2 + OFF, 29.9 + OFF)); $('end').style.opacity = en; $('end').style.transform = `translateY(${(1 - en) * 40}px)`;
  comp.render();
}
window.seek = t => { update(t); return true; };
window.engineReady = document.fonts.ready.then(() => document.fonts.load('600 40px Num')).then(() => document.fonts.load('700 40px Sch')).then(() => true);
window.DURATION = 33.5;
