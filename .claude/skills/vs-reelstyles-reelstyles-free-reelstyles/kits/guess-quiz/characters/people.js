// =====================================================================
//  characters/people.js: the STORY CAST of the guess-quiz kit: game-show contestants, family and host, drawn in the kit's
//  candy look (flat band colours, a thick plum outline, a rim light, a soft contact shadow, chunky rounded limbs).
//  Classic script; needs engine/runtime.js, engine/safe.js, sets/items.js, characters/cast.js (itemBox) first.
//
//    PEOPLE[id]                 fixed designs: 'pip' (child), 'jo' (elder, Nana Jo), 'sam' (man, dad), 'rosa' (woman, quiz host)
//    person(id, o)              draws one character standing on the floor point (o.x, o.y) (world px, feet at y), returns its box.
//      o.h        full height in px (default: the design's height; adult 640 = 33% of the 1920 frame at camera z 1)
//      o.dir      1 faces right, -1 faces left
//      o.act      acting name (ACTS below) or a timeline [[0,'walk'],[1.2,'wave']] (each change blends over 0.25 s, eased)
//      o.t        local time of the acting (s); o.g global time (blinks, breathing; default TT)
//      o.d        distance walked in px (feet lock to the floor: the stride follows the distance, never sliding)
//      o.face     'calm' | 'happy' | 'sad' (tears) | 'angry' | 'surprised' | 'scared' (shiver, sweat) | 'laugh' (shake)
//                 or a timeline like o.act;  o.talk 0..1 mouth shapes (visemes cycle);  o.look -1..1 eyes left/right
//      o.prop     null | { kind:'card', item:'cat', sil:true } (a silhouette card held up) | { kind:'mic' } | { kind:'letter' }
//                 | { kind:'trophy' }: held in the front hand, drawn with the figure
//      o.role     'hero' (the shot's focus: the layout guard sizes and checks it) | 'extra' (checked whole) | 'bg' (unchecked, far)
//      o.rim      rim-light colour (the place's light), o.rimDir [dx,dy] toward the light
//      o.partner  x of the other character for 'hug' / 'hands' (the arms reach to them)
//    ACTS: idle, walk, run, sit, fall, getup, talk, point, wave, cheer, jump, hug, hands (hold hands), cry, shrug, think,
//          show (holds the prop up high), scared (cower), laugh, sleep (sitting, head down), bow
//    Motion craft: every act eases between keys; the head lags the torso, hair/ponytail/scarf swing from the body's speed
//    (follow-through), arms trail the body by 60 ms (overlap), anticipation before point, fall, jump.
// =====================================================================
const INK = '#2B1150';   // the kit's plum outline (people + place props)
const PEOPLE = {
  pip:  { name: 'PIP',  h: 495, head: 0.20, torso: 0.26, leg: 0.33, arm: 0.30, w: 0.20, skin: '#F2B48A', hair: '#4A2A1A', hairStyle: 'tuft',
          top: '#FF8A3D', top2: '#FFB36B', bottom: '#17A6D6', shoe: '#FFFFFF', cheek: '#FF7A8A' },
  jo:   { name: 'NANA JO', h: 610, head: 0.16, torso: 0.31, leg: 0.35, arm: 0.35, w: 0.22, skin: '#E8A27E', hair: '#EFEAF7', hairStyle: 'bun', glasses: true, stoop: 0.10,
          top: '#9457FF', top2: '#B48CFF', bottom: '#FF5FA2', shoe: '#5C2A14', cheek: '#FF7A8A', scarf: '#46E39B' },
  sam:  { name: 'SAM', h: 630, head: 0.15, torso: 0.32, leg: 0.39, arm: 0.37, w: 0.25, skin: '#A8653F', hair: '#1A0F2A', hairStyle: 'short', beard: true,
          top: '#17A6D6', top2: '#5CE1FF', bottom: '#2D1B7A', shoe: '#1A0F3A', cheek: '#D9705A' },
  rosa: { name: 'ROSA', h: 620, head: 0.15, torso: 0.31, leg: 0.40, arm: 0.36, w: 0.22, skin: '#C98559', hair: '#8A2B1E', hairStyle: 'pony',
          top: '#FFE14D', top2: '#FFF0A0', bottom: '#FF3D86', shoe: '#FF3D86', cheek: '#E86A6A', dress: true },
};

// ---- pose: angles from straight down, + = forward (toward the facing side). shin = hip - knee; forearm = sh + el.
const P0 = { x: 0, y: 0, rot: 0, lean: 0, hipL: 0.06, kneeL: 0.04, hipR: -0.06, kneeR: 0.04, shL: 0.12, elL: 0.12, shR: -0.12, elR: 0.12, head: 0, sq: 1, air: 0 };
const _br = (g, s = 0) => Math.sin(g * 2.2 + s);                     // breathing
const ACTS = {
  idle: (t, c) => ({ lean: 0.015 * _br(c.g, c.seed), y: -2 * (0.5 + 0.5 * _br(c.g, c.seed)), shL: 0.1 + 0.04 * _br(c.g - 0.2, c.seed), shR: -0.1 - 0.04 * _br(c.g - 0.2, c.seed), head: 0.03 * Math.sin(c.g * 0.9 + c.seed) }),
  walk: (t, c) => { const p = c.d / c.stride * Math.PI, s = Math.sin(p), k = (x) => Math.max(0, x);
    return { hipL: 0.42 * s, kneeL: 0.08 + 0.75 * k(-Math.cos(p)) * k(s + 0.3), hipR: -0.42 * s, kneeR: 0.08 + 0.75 * k(Math.cos(p)) * k(-s + 0.3),
      shL: -0.45 * s, elL: 0.35, shR: 0.45 * s, elR: 0.35, lean: 0.06, y: -6 * Math.abs(Math.cos(p)), head: 0.03 * s }; },
  run: (t, c) => { const p = c.d / (c.stride * 1.5) * Math.PI, s = Math.sin(p), k = (x) => Math.max(0, x);
    return { hipL: 0.85 * s, kneeL: 0.2 + 1.5 * k(-Math.cos(p)), hipR: -0.85 * s, kneeR: 0.2 + 1.5 * k(Math.cos(p)),
      shL: -0.9 * s, elL: 1.5, shR: 0.9 * s, elR: 1.5, lean: 0.24, y: -16 * Math.abs(Math.sin(p)), air: 1, head: -0.08 }; },
  sit: (t, c) => ({ hipL: 1.5, kneeL: 1.5, hipR: 1.42, kneeR: 1.42, shL: 0.5, elL: 0.6, shR: 0.4, elR: 0.7, lean: 0.06 + 0.015 * _br(c.g, c.seed), y: -2 * _br(c.g, c.seed) }),
  sleep: (t, c) => ({ ...ACTS.sit(t, c), lean: 0.22, head: 0.35 + 0.03 * _br(c.g * 0.5, c.seed), shL: 0.2, shR: 0.2, elL: 1.2, elR: 1.3 }),
  fall: (t, c) => { const a = EZ.o2(seg(t, 0, 0.15)), f = EZ.i2(seg(t, 0.15, 0.5)), b = seg(t, 0.5, 0.8);
    return { rot: -1.42 * f + 0.08 * Math.sin(b * Math.PI) * (b > 0 && b < 1 ? 1 : 0), lean: -0.2 * a, shL: 2.4 * a + 0.4 * Math.sin(t * 14) * (1 - b), elL: 0.4, shR: 2.6 * a, elR: 0.3,
      hipL: 0.5 * f, kneeL: 0.4 * f, hipR: 0.9 * f, kneeR: 0.9 * f, head: 0.2 * f, y: -10 * a }; },
  getup: (t, c) => { const u = EZ.io(seg(t, 0, 0.95)), m = Math.sin(u * Math.PI);
    return { rot: -1.42 * (1 - u), hipL: 0.5 + 0.9 * m - 0.44 * u, kneeL: 0.4 + 1.6 * m - 0.36 * u, hipR: 0.9 - 0.96 * u + 0.6 * m, kneeR: 0.9 - 0.86 * u + 1.2 * m, lean: 0.5 * m, shL: 0.8 * m + 0.12, shR: 1.1 * m - 0.1, elL: 0.6, elR: 0.6, head: 0.2 * (1 - u) }; },
  talk: (t, c) => ({ ...ACTS.idle(t, c), shR: 0.6 + 0.25 * Math.sin(t * 5.2), elR: 1.1 + 0.3 * Math.sin(t * 5.2 + 0.6), shL: 0.15 + 0.1 * Math.sin(t * 2.6), elL: 0.5, head: 0.05 * Math.sin(t * 4.1), lean: 0.04 }),
  point: (t, c) => { const w = EZ.o2(seg(t, 0, 0.18)), o = EZ.back(seg(t, 0.15, 0.45));
    return { ...ACTS.idle(t, c), shR: -0.3 * w * (1 - o) + 1.55 * o + 0.03 * Math.sin(t * 3), elR: 0.1 * o, lean: -0.04 * w + 0.1 * o, head: -0.05 * o, shL: -0.2 }; },
  wave: (t, c) => { const u = EZ.back(seg(t, 0, 0.35)); return { ...ACTS.idle(t, c), shR: 2.75 * u, elR: (0.35 + 0.45 * Math.sin(t * 11)) * u, lean: -0.03 * u, head: -0.06 * u }; },
  cheer: (t, c) => { const j = Math.abs(Math.sin(t * 6.2)), u = EZ.o3(seg(t, 0, 0.25));
    return { shL: -2.6 * u - 0.15 * j, elL: -0.3, shR: 2.6 * u + 0.15 * j, elR: 0.3, y: -48 * j * u, sq: 1 + 0.07 * (1 - j) * u, kneeL: 0.3 * (1 - j), kneeR: 0.3 * (1 - j), hipL: 0.15 * (1 - j), hipR: 0.15 * (1 - j), air: 1, head: -0.1 }; },
  jump: (t, c) => { const a = EZ.o2(seg(t, 0, 0.2)), up = Math.sin(Math.PI * seg(t, 0.2, 0.75)), l = seg(t, 0.75, 0.95), sq = a * (1 - seg(t, 0.2, 0.3)) + Math.sin(l * Math.PI);
    return { y: -110 * up + 14 * sq, sq: 1 - 0.1 * sq, hipL: 0.3 * sq + 0.5 * up, kneeL: 0.6 * sq + 0.9 * up, hipR: 0.3 * sq + 0.3 * up, kneeR: 0.6 * sq + 0.7 * up, shL: -2.4 * up - 0.3 * sq, shR: 2.4 * up + 0.3 * sq, elL: 0.2, elR: 0.2, lean: 0.15 * sq, air: 1 }; },
  hug: (t, c) => { const u = EZ.o3(seg(t, 0, 0.4)), sway = Math.sin(t * 2.4) * 0.04;
    return { ...ACTS.idle(t, c), shL: 1.25 * u, elL: 1.0 * u, shR: 1.4 * u, elR: 0.9 * u, lean: 0.14 * u + sway, head: 0.12 * u + sway, y: -2 }; },
  hands: (t, c) => { const s = Math.sin(t * 2.2); return { ...ACTS.idle(t, c), shR: 0.5 + 0.12 * s, elR: 0.1, shL: -0.1 - 0.1 * s, lean: 0.02 }; },
  cry: (t, c) => { const s = Math.sin(t * 13) * 0.04; return { shL: 1.15, elL: 2.15, shR: 1.0, elR: 2.25, lean: 0.2 + s, head: 0.3 + s, y: 2 + Math.sin(t * 13) * 3 }; },
  shrug: (t, c) => { const u = EZ.back(seg(t, 0, 0.3)) * (1 - 0.3 * EZ.io(seg(t, 1.2, 1.6))); return { ...ACTS.idle(t, c), shL: 0.55 * u, elL: 1.9 * u, shR: 0.55 * u, elR: 1.9 * u, head: 0.18 * u, y: -6 * u }; },
  think: (t, c) => ({ ...ACTS.idle(t, c), shR: 0.75, elR: 2.45, shL: 0.55, elL: 1.25, head: -0.14 + 0.03 * Math.sin(t * 1.4), lean: -0.03 }),
  show: (t, c) => { const u = EZ.back(seg(t, 0, 0.35)); return { ...ACTS.idle(t, c), shR: 2.35 * u + 0.05 * Math.sin(t * 3), elR: 0.25 * u, lean: -0.05 * u, head: -0.12 * u }; },
  scared: (t, c) => { const s = Math.sin(t * 40) * 0.025; return { shL: 1.3, elL: 1.9, shR: 1.2, elR: 2.0, lean: -0.12 + s, hipL: 0.25, kneeL: 0.5, hipR: 0.2, kneeR: 0.45, head: -0.06 + s, y: 4 }; },
  laugh: (t, c) => { const s = Math.abs(Math.sin(t * 9)); return { ...ACTS.idle(t, c), shL: 0.6, elL: 1.6, shR: 0.9, elR: 1.8, lean: -0.12 + 0.07 * s, head: -0.18 + 0.07 * s, y: -4 * s }; },
  bow: (t, c) => { const u = EZ.io(seg(t, 0, 0.5)) * (1 - EZ.io(seg(t, 1.1, 1.6))); return { ...ACTS.idle(t, c), lean: 0.6 * u, head: 0.2 * u, shL: 0.3 * u, shR: -0.2 + 0.5 * u, elR: 1.6 * u }; },
};
const _KEYS = Object.keys(P0);
function _mixPose(a, b, k) { const o = {}; for (const key of _KEYS) o[key] = lerp(a[key] ?? P0[key], b[key] ?? P0[key], k); return o; }
// timeline → pose: [[t0, name], ...]; a change blends over 0.25 s (eased) from the old act frozen at the switch time
function _actPose(act, t, c) {
  const tl = typeof act === 'string' ? [[0, act]] : act;
  let i = 0; while (i + 1 < tl.length && t >= tl[i + 1][0]) i++;
  const cur = { ...P0, ...(ACTS[tl[i][1]] || ACTS.idle)(t - tl[i][0], c) };
  if (i === 0 || t - tl[i][0] >= 0.25) return cur;
  const prev = { ...P0, ...(ACTS[tl[i - 1][1]] || ACTS.idle)(tl[i][0] - tl[i - 1][0], c) };
  return _mixPose(prev, cur, EZ.io((t - tl[i][0]) / 0.25));
}
const _pick = (v, t) => { if (!Array.isArray(v)) return v; let i = 0; while (i + 1 < v.length && t >= v[i + 1][0]) i++; return v[i][1]; };

function _seg2(x, y, a, l) { return [x + Math.sin(a) * l, y + Math.cos(a) * l]; }
// a limb as one thick rounded polyline in the current pass (rim / ink / fill)
function _limb(pts, w, col, pass) {
  const o = pass === 'fill' ? 0 : w * 0.14 + 7;   // chunky plum outline (art director 12-11: no thin limbs)
  ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.lineWidth = w + o * 2;
  ctx.strokeStyle = pass === 'fill' ? col : pass === 'rim' ? _RIM : INK;
  ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]); ctx.stroke();
  if (typeof measure === 'function' && pass === 'ink') measure(pts, w / 2 + o);
}
function _blob(fn, col, pass, ow = 8) {   // a closed shape: ink outline under the fill
  ctx.beginPath(); fn();
  if (pass === 'fill') { ctx.fillStyle = col; ctx.fill(); return; }
  ctx.lineWidth = ow * 2; ctx.lineJoin = 'round'; ctx.strokeStyle = pass === 'rim' ? _RIM : INK; ctx.stroke(); ctx.fillStyle = pass === 'rim' ? _RIM : INK; ctx.fill();
}
let _RIM = '#A8EEFF';

// ---- faces: brows, eyes (blink), mouth (emotion + visemes), tears, sweat, blush. Local head coords, r = head radius.
function _face(D, r, emo, g, talk, look, seed, t) {
  const blink = ((g + seed * 0.77) % 3.3) < 0.12 || emo === 'laugh', ex = r * 0.36, ey = -r * 0.02, lx = (look || 0) * r * 0.08;
  const wide = emo === 'surprised' || emo === 'scared' ? 1.3 : 1;
  // eyes
  for (const s of [-1, 1]) {
    const x = s * ex + r * 0.12, er = r * 0.17 * wide;
    if (blink) { ctx.strokeStyle = INK; ctx.lineWidth = r * 0.07; ctx.beginPath();
      if (emo === 'laugh' || emo === 'happy') ctx.arc(x, ey + er * 0.4, er * 0.8, Math.PI * 1.15, Math.PI * 1.85); else { ctx.moveTo(x - er, ey); ctx.lineTo(x + er, ey); } ctx.stroke(); continue; }
    ctx.fillStyle = '#FFFFFF'; ctx.strokeStyle = INK; ctx.lineWidth = r * 0.05; ctx.beginPath(); ctx.ellipse(x, ey, er, er * 1.2, 0, 0, TAU); ctx.fill(); ctx.stroke();
    const pr = er * (emo === 'scared' ? 0.38 : 0.58); ctx.fillStyle = INK; ctx.beginPath(); ctx.arc(x + lx + r * 0.03, ey + er * 0.12, pr, 0, TAU); ctx.fill();
    ctx.fillStyle = '#FFFFFF'; ctx.beginPath(); ctx.arc(x + lx - pr * 0.2, ey - pr * 0.25, pr * 0.32, 0, TAU); ctx.fill();
  }
  if (D.glasses) { ctx.strokeStyle = INK; ctx.lineWidth = r * 0.06; for (const s of [-1, 1]) { ctx.beginPath(); ctx.arc(s * ex + r * 0.12, ey, r * 0.27, 0, TAU); ctx.stroke(); } ctx.beginPath(); ctx.moveTo(-ex + r * 0.39, ey); ctx.lineTo(ex - r * 0.15, ey); ctx.stroke(); }
  // brows
  const B = { calm: [0, 0], happy: [-0.1, -0.05], sad: [0.45, 0.05], angry: [-0.5, 0.12], surprised: [0, -0.18], scared: [0.4, -0.12], laugh: [-0.1, -0.06] }[emo] || [0, 0];
  ctx.strokeStyle = D.hairStyle === 'bun' ? '#B9B0CC' : D.hair; ctx.lineWidth = r * 0.1; ctx.lineCap = 'round';
  for (const s of [-1, 1]) { const x = s * ex + r * 0.12, y = ey - r * 0.36 + B[1] * r; ctx.beginPath(); ctx.moveTo(x - r * 0.16, y + s * B[0] * r * 0.25); ctx.lineTo(x + r * 0.16, y - s * B[0] * r * 0.25); ctx.stroke(); }
  // mouth
  const mx = r * 0.14, my = r * 0.5; ctx.lineWidth = r * 0.07; ctx.strokeStyle = INK; ctx.fillStyle = '#7A1A4A';
  const vis = talk > 0 ? [0.1, 0.55, 0.3, 0.8, 0.0, 0.45][Math.floor((g * 11 + seed) % 6)] * talk : 0;
  const open = (w, h) => { ctx.beginPath(); ctx.ellipse(mx, my, w, Math.max(h, r * 0.03), 0, 0, TAU); ctx.fill(); ctx.stroke(); };
  if (emo === 'surprised') open(r * 0.13, r * 0.17 + vis * r * 0.05);
  else if (emo === 'scared') { ctx.beginPath(); for (let i = 0; i <= 8; i++) ctx.lineTo(mx - r * 0.22 + i * r * 0.055, my + Math.sin(i * 2.2 + t * 30) * r * 0.04); ctx.stroke(); }
  else if (emo === 'laugh') { ctx.beginPath(); ctx.moveTo(mx - r * 0.28, my - r * 0.06); ctx.lineTo(mx + r * 0.28, my - r * 0.06); ctx.quadraticCurveTo(mx, my + r * (0.4 + 0.08 * Math.sin(t * 18)), mx - r * 0.28, my - r * 0.06); ctx.fill(); ctx.stroke(); }
  else if (vis > 0.05) open(r * (0.16 - vis * 0.05), r * 0.2 * vis);
  else { const c = { happy: 0.16, calm: 0.06, sad: -0.13, angry: -0.06 }[emo] ?? 0.05; ctx.beginPath(); ctx.moveTo(mx - r * 0.2, my); ctx.quadraticCurveTo(mx, my + c * r * 2, mx + r * 0.2, my); ctx.stroke(); }
  if (emo === 'happy' || emo === 'laugh') { ctx.fillStyle = D.cheek; ctx.globalAlpha = 0.45; for (const s of [-1, 1]) { ctx.beginPath(); ctx.ellipse(s * r * 0.52 + r * 0.12, r * 0.3, r * 0.13, r * 0.08, 0, 0, TAU); ctx.fill(); } ctx.globalAlpha = 1; }
  if (emo === 'sad') {   // tears: two streams and drops that fall and refill
    for (const s of [-1, 1]) { const x = s * ex + r * 0.12; ctx.fillStyle = '#7FDBFF'; ctx.strokeStyle = '#FFFFFF'; ctx.lineWidth = r * 0.03;
      ctx.beginPath(); ctx.roundRect(x - r * 0.05, ey + r * 0.18, r * 0.1, r * 0.4, r * 0.05); ctx.fill();
      const k = (t * 1.6 + (s > 0 ? 0.5 : 0)) % 1; ctx.beginPath(); ctx.ellipse(x, ey + r * (0.6 + k * 0.6), r * 0.07, r * 0.1, 0, 0, TAU); ctx.fill(); ctx.stroke(); }
  }
  if (emo === 'scared' || emo === 'angry') { ctx.fillStyle = emo === 'scared' ? '#7FDBFF' : '#FF4A5E'; ctx.globalAlpha = 0.9;
    if (emo === 'scared') { ctx.beginPath(); ctx.ellipse(r * 0.85, -r * 0.4 + (t * 0.3 % 0.3) * r, r * 0.09, r * 0.14, 0, 0, TAU); ctx.fill(); }
    else { ctx.lineWidth = r * 0.07; ctx.strokeStyle = '#FF4A5E'; ctx.beginPath(); for (const [a, b] of [[-0.6, -0.95], [-0.35, -1.05]]) { ctx.moveTo(r * 0.7, r * a); ctx.lineTo(r * 0.9, r * b); } ctx.stroke(); }
    ctx.globalAlpha = 1; }
}

// ---- hair (+ follow-through swing sw: radians)
function _hair(D, r, pass, sw) {
  const col = D.hair;
  if (D.hairStyle === 'tuft') { _blob(() => { ctx.arc(0, 0, r * 1.04, Math.PI * 1.0, Math.PI * 1.98); ctx.quadraticCurveTo(r * 0.5, -r * 0.55, r * 0.1, -r * 0.62); ctx.quadraticCurveTo(-r * 0.4, -r * 0.5, -r * 1.04, -r * 0.05); ctx.closePath(); }, col, pass);
    _blob(() => { ctx.save(); ctx.rotate(sw); ctx.moveTo(-r * 0.1, -r * 0.95); ctx.quadraticCurveTo(r * 0.1, -r * 1.45, r * 0.4, -r * 1.25); ctx.quadraticCurveTo(r * 0.15, -r * 1.1, r * 0.2, -r * 0.9); ctx.closePath(); ctx.restore(); }, col, pass, 5); }
  else if (D.hairStyle === 'bun') { _blob(() => { ctx.ellipse(-r * 0.2, -r * 1.02, r * 0.42, r * 0.34, sw, 0, TAU); }, col, pass);
    _blob(() => { ctx.arc(0, 0, r * 1.05, Math.PI * 1.02, Math.PI * 1.98); ctx.quadraticCurveTo(r * 0.55, -r * 0.5, r * 0.05, -r * 0.62); ctx.quadraticCurveTo(-r * 0.5, -r * 0.5, -r * 1.05, -r * 0.05); ctx.closePath(); }, col, pass);
    _blob(() => { ctx.ellipse(-r * 0.92, r * 0.05, r * 0.2, r * 0.42, 0.1, 0, TAU); }, col, pass, 5); }
  else if (D.hairStyle === 'short') _blob(() => { ctx.arc(0, 0, r * 1.05, Math.PI * 0.95, Math.PI * 1.98); ctx.quadraticCurveTo(r * 0.6, -r * 0.6, r * 0.0, -r * 0.66); ctx.quadraticCurveTo(-r * 0.6, -r * 0.6, -r * 0.8, -r * 0.1); ctx.lineTo(-r * 1.02, r * 0.1); ctx.closePath(); }, col, pass);
  else if (D.hairStyle === 'pony') { _blob(() => { ctx.save(); ctx.translate(-r * 0.7, -r * 0.5); ctx.rotate(0.5 + sw * 2.2); ctx.ellipse(-r * 0.15, r * 0.6, r * 0.3, r * 0.75, 0.2, 0, TAU); ctx.restore(); }, col, pass);
    _blob(() => { ctx.arc(0, 0, r * 1.06, Math.PI * 0.8, Math.PI * 1.98); ctx.quadraticCurveTo(r * 0.7, -r * 0.45, r * 0.15, -r * 0.6); ctx.quadraticCurveTo(-r * 0.5, -r * 0.55, -r * 0.75, r * 0.1); ctx.lineTo(-r * 0.95, r * 0.6); ctx.closePath(); }, col, pass); }
}

// ---- props in the hand (local px of the hand, size from the figure height hh)
function _prop(pr, hx, hy, hh, pass, t) {
  if (!pr || pass === 'rim') return;
  if (pr.kind === 'card') {   // a quiz card: white plate, the band gradient frame, the item silhouette (or colour) big on it
    const cw = hh * 0.34, chh = hh * 0.42, x = hx - cw * 0.2, y = hy - chh * 0.95;
    if (pass === 'ink') { ctx.fillStyle = INK; ctx.beginPath(); ctx.roundRect(x - 8, y - 8, cw + 16, chh + 16, 26); ctx.fill(); measure([[x - 8, y - 8], [x + cw + 8, y + chh + 8]], 0); return; }
    const g = ctx.createLinearGradient(x, y, x + cw, y + chh); g.addColorStop(0, pr.g?.[0] ?? '#46E39B'); g.addColorStop(1, pr.g?.[1] ?? '#17A6D6');
    ctx.fillStyle = g; ctx.beginPath(); ctx.roundRect(x, y, cw, chh, 20); ctx.fill();
    ctx.fillStyle = '#FFFDF5'; ctx.beginPath(); ctx.roundRect(x + cw * 0.08, y + cw * 0.08, cw * 0.84, chh - cw * 0.16, 14); ctx.fill();
    const it = ITEMS[pr.item], b = itemBox(it), s = Math.min((cw * 0.7) / (b.x1 - b.x0), (chh * 0.7) / (b.y1 - b.y0));
    ctx.save(); ctx.translate(x + cw / 2, y + chh / 2); ctx.scale(s, s); ctx.translate(-(b.x0 + b.x1) / 2, -(b.y0 + b.y1) / 2); drawItem(it, t, !!pr.sil, '#2D1B7A'); ctx.restore();
  } else if (pr.kind === 'mic') {
    _limb([[hx, hy + 6], [hx + hh * 0.02, hy - hh * 0.1]], hh * 0.025, '#3A3550', pass);
    _blob(() => ctx.arc(hx + hh * 0.025, hy - hh * 0.12, hh * 0.03, 0, TAU), '#D9D4E8', pass, 5);
  } else if (pr.kind === 'letter') {
    const w = hh * 0.3, h = hh * 0.2, x = hx - w * 0.25, y = hy - h * 0.8;
    _blob(() => ctx.rect(x, y, w, h), '#FFFDF5', pass, 6);
    if (pass === 'fill') { ctx.strokeStyle = '#FF3D86'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + w / 2, y + h * 0.55); ctx.lineTo(x + w, y); ctx.stroke(); ctx.fillStyle = '#FFE14D'; ctx.beginPath(); ctx.arc(x + w / 2, y + h * 0.55, h * 0.14, 0, TAU); ctx.fill(); }
  } else if (pr.kind === 'trophy') {
    const s = hh * 0.2, x = hx, y = hy - s * 0.2;
    _blob(() => { ctx.moveTo(x - s * 0.5, y - s * 1.2); ctx.lineTo(x + s * 0.5, y - s * 1.2); ctx.quadraticCurveTo(x + s * 0.45, y - s * 0.35, x + s * 0.08, y - s * 0.3); ctx.lineTo(x + s * 0.1, y); ctx.lineTo(x + s * 0.32, y + s * 0.15); ctx.lineTo(x - s * 0.32, y + s * 0.15); ctx.lineTo(x - s * 0.1, y); ctx.lineTo(x - s * 0.08, y - s * 0.3); ctx.quadraticCurveTo(x - s * 0.45, y - s * 0.35, x - s * 0.5, y - s * 1.2); ctx.closePath(); }, '#FFD84A', pass, 6);
    if (pass === 'fill') { ctx.fillStyle = 'rgba(255,255,255,0.6)'; ctx.beginPath(); ctx.ellipse(x - s * 0.2, y - s * 0.85, s * 0.07, s * 0.22, 0.2, 0, TAU); ctx.fill(); }
  }
}

// ---- the figure: rim pass, ink pass, fill pass over the same skeleton
function person(id, o = {}) {
  const D = PEOPLE[id], hh = o.h ?? D.h, u = hh / 100, t = o.t ?? 0, g = o.g ?? TT, seed = id.length * 1.7 + (o.seed || 0);
  const c = { g, d: o.d ?? 0, stride: D.leg * 100 * u * 0.55, seed };
  const P = _actPose(o.act ?? 'idle', t, c), Pp = _actPose(o.act ?? 'idle', Math.max(0, t - 0.08), { ...c, d: (o.dPrev ?? c.d) });
  const emo = _pick(o.face ?? 'calm', t), talk = _pick(o.talk ?? 0, t), dir = o.dir ?? 1;
  const leg = D.leg * 100 * u / 2, tor = D.torso * 100 * u, r = D.head * 100 * u, arm = D.arm * 100 * u / 2, lw = D.w * 100 * u;
  const sw = clamp((P.lean - Pp.lean) * 6 - (P.y - Pp.y) * 0.004 + (o.vx ?? 0) * -0.0006, -0.5, 0.5);   // hair / scarf follow-through
  // legs from the hip; then snap the lower foot to the floor (unless airborne)
  if (o.hipSeat != null) { P.hipL = 1.5; P.hipR = 1.4; P.air = 0; P.y = Math.min(P.y, 2); }
  if (o.hipSeat != null) for (const [h, k] of [['hipL', 'kneeL'], ['hipR', 'kneeR']]) {   // seated: bend the knee so the foot finds the floor
    const need = (o.hipSeat - Math.cos(P[h]) * leg) / leg; P[k] = P[h] - Math.acos(clamp(need, -1, 1)) * (need > 1 ? 0 : 1); }
  const legP = (hip, knee) => { const k = _seg2(0, 0, hip, leg); return [[0, 0], k, _seg2(k[0], k[1], hip - knee, leg)]; };
  const LL = legP(P.hipL, P.kneeL), LR = legP(P.hipR, P.kneeR), drop = Math.max(LL[2][1], LR[2][1]) + lw * 0.12;
  const hipY = o.hipSeat != null ? -o.hipSeat + P.y : P.air ? -(leg * 2 + lw * 0.12) + P.y : -drop + P.y;
  const shake = emo === 'scared' ? Math.sin(g * 47) * 2.5 * u : emo === 'laugh' ? Math.sin(g * 19) * 1.5 * u : 0;
  const lean = P.lean + (D.stoop ?? 0), sh = [Math.sin(lean) * tor, -Math.cos(lean) * tor];
  const headA = lean * 0.6 + P.head + (Pp.lean - P.lean) * 0.8;   // the head lags the torso a little (overlap)
  const neck = [sh[0] + Math.sin(lean) * r * 0.2, sh[1] - r * 0.15];
  const hc = [neck[0] + Math.sin(headA) * r * 1.05, neck[1] - Math.cos(headA) * r * 1.05];
  const armP = (sA, eA, side) => { const s0 = [sh[0] * 0.92 + side * 0, sh[1] + r * 0.25], e = _seg2(s0[0], s0[1], sA, arm); return [s0, e, _seg2(e[0], e[1], sA + eA, arm)]; };
  const AL = armP(Pp.shL * 0.35 + P.shL * 0.65, P.elL, -1), AR = armP(P.shR, P.elR, 1);   // the back arm trails (overlap)
  if (o.partner != null && (_pick(o.act, t) === 'hands')) { const want = (o.partner - (o.x ?? 0)) * dir / 2; AR[2] = [want, AR[2][1] - 4]; AR[1] = [(AR[0][0] + want) / 2 + 6, (AR[0][1] + AR[2][1]) / 2 + 12]; }
  const box = { x0: 1e9, y0: 1e9, x1: -1e9, y1: -1e9 };
  const draw = () => {
    ctx.save(); ctx.translate((o.x ?? 540) + shake, o.y ?? 1560); ctx.scale(dir, 1);
    unmeasured(() => contactShadow(0, 4, (P.rot ? 2.2 : 1) * lw * 3.4 * (1 - clamp(-P.y / 300) * 0.5), 0.5));
    ctx.rotate(P.rot * 1); if (P.rot) ctx.translate(0, -Math.sin(-P.rot) * lw * 0.55);
    ctx.scale(1 / Math.sqrt(P.sq), P.sq);
    ctx.translate(0, hipY);
    for (const pass of o.rim ? ['rim', 'ink', 'fill'] : ['ink', 'fill']) {
      ctx.save();
      if (pass === 'rim') { const d = o.rimDir ?? [-1, -1]; ctx.translate(d[0] * 12 * dir, d[1] * 12); _RIM = o.rim; }   // a bright rim on the light side, 12 px
      const dark = (col) => _mixC(col, INK, 0.28);
      // back arm + back leg (darker), torso, front leg, front arm, head
      _limb(AL, lw * 0.62, dark(D.top), pass); if (pass === 'fill') _blob(() => ctx.arc(AL[2][0], AL[2][1], lw * 0.36, 0, TAU), dark(D.skin), pass);
      _limb(LL, lw * 0.72, dark(D.dress ? D.skin : D.bottom), pass); _blob(() => ctx.ellipse(LL[2][0] + lw * 0.22, LL[2][1], lw * 0.5, lw * 0.26, 0, 0, TAU), dark(D.shoe), pass, 5);
      // torso: a rounded tapered body (dress: a flared skirt)
      _blob(() => { ctx.save(); ctx.rotate(lean); const w0 = lw * 0.62, w1 = lw * (D.dress ? 0.95 : 0.58);
        ctx.moveTo(-w0, -tor - r * 0.05); ctx.quadraticCurveTo(-w0 * 1.1, -tor * 0.5, -w1, lw * 0.25); ctx.lineTo(w1, lw * 0.25); ctx.quadraticCurveTo(w0 * 1.15, -tor * 0.5, w0, -tor - r * 0.05); ctx.quadraticCurveTo(0, -tor - r * 0.35, -w0, -tor - r * 0.05); ctx.restore(); }, D.top, pass);
      if (pass === 'fill') { ctx.save(); ctx.rotate(lean); ctx.fillStyle = D.top2; ctx.beginPath(); ctx.roundRect(-lw * 0.12, -tor * 0.9, lw * 0.24, tor * 0.75, lw * 0.12); ctx.fill();
        if (D.dress) { ctx.fillStyle = D.bottom; ctx.beginPath(); ctx.moveTo(-lw * 0.75, -tor * 0.3); ctx.lineTo(lw * 0.75, -tor * 0.3); ctx.lineTo(lw * 0.95, lw * 0.25); ctx.lineTo(-lw * 0.95, lw * 0.25); ctx.closePath(); ctx.fill(); }
        ctx.restore(); }
      _limb(LR, lw * 0.72, D.dress ? D.skin : D.bottom, pass); _blob(() => ctx.ellipse(LR[2][0] + lw * 0.22, LR[2][1], lw * 0.5, lw * 0.26, 0, 0, TAU), D.shoe, pass, 5);
      if (D.scarf) _limb([[sh[0] - lw * 0.4, sh[1] + 4], [sh[0] + lw * 0.4, sh[1] + 4], [sh[0] + lw * 0.3 - sw * 60 * u, sh[1] + tor * 0.45]], lw * 0.28, D.scarf, pass);
      // head
      ctx.save(); ctx.translate(hc[0], hc[1]); ctx.rotate(headA * 0.6);
      _blob(() => ctx.arc(0, 0, r, 0, TAU), D.skin, pass, 9);
      if (pass === 'fill') { _blob(() => ctx.ellipse(-r * 0.9, r * 0.05, r * 0.18, r * 0.24, 0, 0, TAU), D.skin, 'fill'); }
      _hair(D, r, pass, sw);
      if (pass === 'fill') {
        if (D.beard) { ctx.fillStyle = D.hair; ctx.beginPath(); ctx.arc(r * 0.1, r * 0.25, r * 0.78, 0.15, Math.PI - 0.15); ctx.quadraticCurveTo(r * 0.1, r * 0.6, r * 0.85, r * 0.45); ctx.fill(); }
        _face(D, r, emo, g, talk, o.look, seed, t);
        if (typeof track === 'function' && o.role === 'hero') track('face', -r * 1.05, -r * 1.05, r * 1.05, r * 1.05, D.name);
      }
      ctx.restore();
      // front arm + hand + prop
      _limb(AR, lw * 0.62, D.top, pass);
      _blob(() => ctx.arc(AR[2][0], AR[2][1], lw * 0.36, 0, TAU), D.skin, pass, 5);
      _prop(o.prop, AR[2][0], AR[2][1], hh, pass, g);
      ctx.restore();
    }
    if (typeof measure === 'function') measure([[hc[0] - r * 1.3, hc[1] - r * 1.5], [hc[0] + r * 1.3, hc[1] + r]], 6);
    ctx.restore();
  };
  if (o.role === 'bg' || typeof figure !== 'function') draw();
  else { const f = figure(o.role === 'hero' ? 'hero' : 'extra', draw, D.name); Object.assign(box, f); }
  return box;
}
