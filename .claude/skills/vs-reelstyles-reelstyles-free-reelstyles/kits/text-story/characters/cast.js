// =====================================================================
//  characters/cast.js: the STORY PACK cast of the chat text story (STORY.md). The kit's chat has no people, only round
//  avatars; in story mode the contacts step out of the phone: soft-lit "avatar people" with round heads, thick rounded
//  limbs, a dark ink edge and a warm rim toward the scene's key light, each dressed in its chat-avatar colour.
//  Load after engine/look.js. Classic script, globals only. Every pose is a pure function of film time t.
//
//  CAST.DESIGNS            fixed designs: lia (child, mint), ana (woman, coral), sam (man, saffron), ben (elder, indigo)
//  CAST.pose(ch, t)        the pose of one character at film time t from its act list (blended 0.35 s between acts)
//  CAST.draw(c, ch, t, g, L)  draw it in world space (feet on y 0 at ch.x); g = grade, L = key light [x, y] in world
//  A character in a shot:  { who: 'ben', x: -120, dir: 1, hero: true, acts: [[t, 'walk', { to: 300 }], [t, 'idle']],
//                            faces: [[t, 'angry'], [t, 'happy']], talk: [[t0, t1], ...], phone: true }
//  acts: idle · walk {to, speed} · run {to, speed} · sit · stand (get up from sit) · fall · getup · point {at: x}
//        · wave · hug {with: 'ana'} · hold {with: 'lia'} (hold hands) · phone (hold + look) · type (thumbs) · cheer · slump
//  faces: neutral · happy · sad (tears) · angry · surprised · scared · laughing; talk = mouth shapes in those windows
// =====================================================================
const CAST = {};
CAST.INK = '#160F14';
// leg = thigh + shin, torso hip → shoulder, R head radius, lw limb widths; colours toned into the grade at draw time
CAST.DESIGNS = {
  lia: { name: 'Lia', role: 'child', thigh: 98, shin: 92, torso: 142, neck: 10, R: 80, legW: 40, armW: 32, armU: 82, armL: 80, tw: 104,
    skin: '#f2c4a0', shirt: '#7BE0C3', pants: '#3f5a9a', shoe: '#2a2433', hair: '#5a3424', hairStyle: 'pigtails', bounce: 1.3 },
  ana: { name: 'Ana', role: 'woman', thigh: 160, shin: 150, torso: 200, neck: 16, R: 78, legW: 44, armW: 34, armU: 118, armL: 112, tw: 118,
    skin: '#d9a07a', shirt: '#FF7A59', pants: '#2f3a5a', shoe: '#2a2433', hair: '#2a1a1a', hairStyle: 'long', skirt: true },
  sam: { name: 'Sam', role: 'man', thigh: 168, shin: 158, torso: 214, neck: 18, R: 80, legW: 50, armW: 40, armU: 124, armL: 118, tw: 138,
    skin: '#b97f5a', shirt: '#FFC857', pants: '#3a3a4a', shoe: '#22202a', hair: '#1c1414', hairStyle: 'short', beard: true },
  ben: { name: 'Ben', role: 'elder', thigh: 150, shin: 144, torso: 204, neck: 14, R: 78, legW: 46, armW: 38, armU: 118, armL: 112, tw: 132,
    skin: '#e8b994', shirt: '#4a5a9a', pants: '#5a4a3e', shoe: '#2a2026', hair: '#eceae4', hairStyle: 'cap', glasses: true, tache: true, stoop: 0.09, slow: 0.8 },
};
CAST.height = (d) => d.thigh + d.shin + d.torso + d.neck + 2 * d.R;
const _A = (a) => [Math.sin(a), Math.cos(a)];               // angle 0 = straight down, + = forward (the way the figure faces)
const _wob = (t, f, s = 0) => Math.sin(t * f + s);

// ---------- acts: u = seconds since the act started, P = params, d = design → partial pose ----------
// pose keys: lean, bob, rot (whole body about the feet, fall), sit (0-1), th [back, front] thigh, kn knee bends,
// sh shoulder angles, el elbow bends, tilt (head), squash, ik [backHand, frontHand] world-free targets in figure space or null
const BASE = () => ({ lean: 0, bob: 0, rot: 0, sit: 0, th: [0.02, -0.02], kn: [0.04, 0.04], sh: [-0.12, 0.14], el: [0.25, 0.3], tilt: 0, squash: 1, ik: [null, null], air: 0 });
const ACTS = {};
ACTS.idle = (u, P, d) => { const b = BASE(), br = _wob(u, 2.1); b.bob = 2 * br; b.squash = 1 + 0.012 * br; b.sh = [-0.1 + 0.03 * br, 0.12 - 0.03 * br]; b.tilt = 0.04 * _wob(u, 0.7, 1); b.lean = d.stoop || 0; return b; };
ACTS.walk = (u, P, d) => { const b = BASE(), f = (d.slow ? 5.2 : 6.4) * (P.speedK || 1), ph = u * f;
  b.th = [0.42 * Math.sin(ph), -0.42 * Math.sin(ph)]; b.kn = [0.1 + 0.55 * Math.max(0, Math.sin(ph - 1.2)), 0.1 + 0.55 * Math.max(0, -Math.sin(ph - 1.2))];
  b.sh = [-0.42 * Math.sin(ph - 0.25), 0.42 * Math.sin(ph - 0.25)]; b.el = [0.35 + 0.2 * Math.max(0, Math.sin(ph - 0.6)), 0.35 + 0.2 * Math.max(0, -Math.sin(ph - 0.6))];   // arms lag the legs: overlap
  b.bob = -7 * Math.abs(Math.cos(ph)); b.lean = 0.06 + (d.stoop || 0); b.tilt = 0.03 * Math.sin(ph * 2 - 0.5); return b; };
ACTS.run = (u, P, d) => { const b = BASE(), ph = u * 10.5;
  b.th = [0.85 * Math.sin(ph), -0.85 * Math.sin(ph)]; b.kn = [0.3 + 1.2 * Math.max(0, Math.sin(ph - 1.3)), 0.3 + 1.2 * Math.max(0, -Math.sin(ph - 1.3))];
  b.sh = [-0.9 * Math.sin(ph - 0.3), 0.9 * Math.sin(ph - 0.3)]; b.el = [1.5, 1.5]; b.air = 16 * Math.abs(Math.sin(ph)); b.lean = 0.22; b.tilt = -0.08; return b; };
ACTS.sit = (u, P, d) => { const b = BASE(), k = EZ.o3(u / 0.45);                                          // lowers onto a seat at shin height
  b.sit = k; b.th = [lerp(0.02, 1.5, k), lerp(-0.02, 1.42, k)]; b.kn = [lerp(0.04, 1.5, k), lerp(0.04, 1.42, k)];
  b.lean = lerp(0, -0.05, k) + (d.stoop || 0) + 0.015 * _wob(u, 2.1); b.sh = [0.15, 0.3]; b.el = [0.9, 0.8]; b.bob = 1.5 * _wob(u, 2.1); return b; };
ACTS.stand = (u, P, d) => { const s = ACTS.sit(0.45, P, d), i = ACTS.idle(u, P, d), k = EZ.io(u / 0.6), b = _mixP(s, i, k);
  b.lean += 0.35 * Math.sin(Math.PI * clamp(u / 0.6)); return b; };                                          // lean forward to rise: anticipation
ACTS.fall = (u, P, d) => { const b = BASE(), a = clamp(u / 0.18), k = EZ.o4(seg(u, 0.12, 0.55));            // stumble back, then down with a bounce
  b.rot = -0.25 * a + (-1.35 + 0.25) * k + 0.06 * Math.sin(seg(u, 0.55, 1.1) * Math.PI) * (u > 0.55 ? 1 : 0);
  b.squash = u > 0.5 && u < 0.7 ? 0.9 : 1; b.sh = [lerp(-0.1, -2.4, EZ.o3(u / 0.3)), lerp(0.1, 2.2, EZ.o3(u / 0.35))]; b.el = [0.3, 0.4];
  b.th = [0.3 * k, -0.6 * k]; b.kn = [0.6 * k, 0.2]; b.tilt = 0.3 * k; return b; };
ACTS.getup = (u, P, d) => { const f = ACTS.fall(1.2, P, d), i = ACTS.idle(u, P, d), k = EZ.io(seg(u, 0.1, 0.9)), b = _mixP(f, i, k);
  b.kn[1] += 1.2 * Math.sin(Math.PI * k); b.th[1] += 1.0 * Math.sin(Math.PI * k); return b; };               // a knee step on the way up
ACTS.point = (u, P, d) => { const b = ACTS.idle(u, P, d), a = clamp(u / 0.15), k = spring(u - 0.12, 8, 0.45);  // a small wind-up, then the arm overshoots
  b.sh[1] = lerp(0.14 - 0.25 * a, 1.75, clamp(k, 0, 1.15)); b.el[1] = lerp(0.3, 0.05, clamp(k)); b.lean += 0.05 * k; b.tilt = -0.05; return b; };
ACTS.wave = (u, P, d) => { const b = ACTS.idle(u, P, d), k = clamp(spring(u, 7, 0.5), 0, 1.1);
  b.sh[1] = lerp(0.14, 2.3, k); b.el[1] = lerp(0.3, 0.5 + 0.55 * Math.sin(u * 9 - 0.4), clamp(u / 0.3)); b.tilt = 0.08 * Math.sin(u * 4.5); return b; };
ACTS.cheer = (u, P, d) => { const b = ACTS.idle(u, P, d), k = clamp(spring(u, 7, 0.45), 0, 1.12), j = Math.max(0, Math.sin(u * 7));
  b.sh = [lerp(-0.1, -2.7, k), lerp(0.1, 2.7, k)]; b.el = [0.2, 0.2]; b.air = 34 * j * clamp(u / 0.3); b.squash = 1 + 0.05 * j - 0.04 * (1 - j); b.tilt = -0.1; return b; };
ACTS.slump = (u, P, d) => { const b = ACTS.idle(u, P, d), k = EZ.o3(u / 0.7);
  b.lean += 0.22 * k; b.tilt = 0.32 * k; b.sh = [0.05, 0.08]; b.el = [0.05, 0.05]; b.bob += 10 * k; b.squash -= 0.03 * k; return b; };
ACTS.phone = (u, P, d) => { const b = ACTS.idle(u, P, d), k = EZ.o3(u / 0.35);
  b.sh[1] = lerp(0.14, 0.55, k); b.el[1] = lerp(0.3, 1.75, k); b.sh[0] = lerp(-0.1, 0.35, k); b.el[0] = lerp(0.25, 1.55, k); b.tilt = 0.2 * k; b.phone = k; return b; };
ACTS.type = (u, P, d) => { const b = ACTS.phone(u + 0.35, P, d); b.el[1] += 0.06 * Math.sin(u * 23); b.el[0] += 0.06 * Math.sin(u * 19 + 1); b.tilt = 0.24; return b; };
ACTS.hug = (u, P, d) => { const b = ACTS.idle(u, P, d), k = clamp(spring(u, 6, 0.55), 0, 1.08);             // both arms forward and around the partner
  b.sh = [lerp(-0.1, 1.35, k), lerp(0.14, 1.2, k)]; b.el = [lerp(0.25, 1.6, k), lerp(0.3, 1.7, k)]; b.lean += 0.1 * k; b.tilt = 0.15 * k; b.squash = 1 + 0.01 * Math.sin(u * 3); return b; };
ACTS.hold = (u, P, d) => { const b = ACTS.idle(u, P, d), k = EZ.o3(u / 0.4); b.sh[1] = lerp(0.14, 0.42, k); b.el[1] = lerp(0.3, 0.1, k); return b; };
CAST.ACTS = ACTS;
function _mixP(a, b, k) { const r = {}; for (const key in b) { const x = a[key], y = b[key];
  r[key] = Array.isArray(y) ? y.map((v, i) => (v == null || x == null || x[i] == null ? (k < 0.5 && x ? x[i] : v) : lerp(x[i], v, k))) : typeof y === 'number' ? lerp(x ?? y, y, k) : y; } return r; }

// x position over time: walk/run acts move from where the character is to P.to at P.speed (eased start and stop)
CAST.xAt = (ch, t) => { let x = ch.x, dir = ch.dir || 1;
  for (const [t0, name, P = {}] of ch.acts || []) { if (t < t0) break;
    if ((name === 'walk' || name === 'run') && P.to != null) { const sp = P.speed || (name === 'run' ? 520 : 210) * (CAST.DESIGNS[ch.who].slow || 1), dist = P.to - x, T = Math.abs(dist) / sp + 0.3;
      if (Math.abs(dist) > 1) dir = Math.sign(dist); const u = clamp((t - t0) / T); x = lerp(x, P.to, u * u * (3 - 2 * u) * 0.35 + u * 0.65); } }
  return { x, dir: ch.facing || dir };   // ch.facing forces a side (-1 | 1) while walking backwards
};
CAST.actAt = (ch, t) => { const A = ch.acts && ch.acts.length ? ch.acts : [[-99, 'idle']]; let i = -1; for (let k = 0; k < A.length; k++) if (t >= A[k][0]) i = k; return i < 0 ? [A[0], null] : [A[i], A[i - 1] || null]; };
CAST.pose = (ch, t) => {
  const d = CAST.DESIGNS[ch.who], [cur, prev] = CAST.actAt(ch, t), [t0, name, P = {}] = cur, u = Math.max(0, t - t0), f = ACTS[name] || ACTS.idle;
  let p = f(u, P, d);
  if (prev && u < 0.35) { const pf = ACTS[prev[1]] || ACTS.idle, q = pf(t0 - prev[0], prev[2] || {}, d); p = _mixP(q, p, EZ.io(u / 0.35)); }   // blend from the last act
  let sitAt = null; for (const [a, n] of ch.acts || []) { if (a > t) break; if (n === 'sit') sitAt = a; else if (['stand', 'walk', 'run', 'getup', 'fall'].includes(n)) sitAt = null; }
  if (sitAt != null && name !== 'sit') { const q = ACTS.sit(t - sitAt, {}, d); p.sit = q.sit; p.th = q.th; p.kn = q.kn; p.lean = Math.min(p.lean, 0.12); }   // phone, type, point, wave, hug on a seat
  return p;
};
CAST.faceAt = (ch, t) => { let f = ch.mood || 'neutral', t0 = -9; for (const [ft, e] of ch.faces || []) if (t >= ft) { f = e; t0 = ft; } return [f, t - t0]; };
CAST.talking = (ch, t) => (ch.talk || []).some(([a, b]) => t >= a && t < b);

// ---------- drawing ----------
let _RIM = 0, _RIMX = 0;   // > 0 while drawing the rim pass: the stroke moves toward the light by a third of its width
function _limb(c, pts, w, col) { if (_RIM) { c.save(); c.translate(_RIM * w * 1.6, -w * 0.15); w *= 0.24; } c.lineWidth = w; c.strokeStyle = col; c.beginPath(); c.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) c.lineTo(pts[i][0], pts[i][1]); c.stroke(); if (_RIM) c.restore(); }
// a mitten hand with a thumb, pointing along the forearm (from e to h); ink mode draws it bigger by extra
function _hand(c, e, h, r, fill, extra) { const a = Math.atan2(h[1] - e[1], h[0] - e[0]); c.save(); c.translate(h[0], h[1]); c.rotate(a);
  const g = extra / 2; c.fillStyle = fill; c.beginPath(); c.ellipse(r * 0.35, 0, r * 1.05 + g, r * 0.82 + g, 0, 0, TAU); c.fill();
  c.beginPath(); c.ellipse(r * 0.2, -r * 0.78, r * 0.36 + g, r * 0.5 + g, -0.7, 0, TAU); c.fill(); c.restore(); }
// the torso: a shaped shirt (shoulders wider than the waist, rounded), not a capsule
function _torsoPath(c, d, S) { const ax = [S.sh[0] - S.hip[0], S.sh[1] - S.hip[1]], L = Math.hypot(ax[0], ax[1]) || 1, u = [ax[0] / L, ax[1] / L], n = [-u[1], u[0]];
  const P = (a, b) => [S.hip[0] + u[0] * a + n[0] * b, S.hip[1] + u[1] * a + n[1] * b], sw = d.tw * 0.62, ww = d.tw * 0.47, hw = d.tw * 0.52, R0 = d.tw * 0.3;
  const p = [P(-d.legW * 0.55, -hw), P(L * 0.45, -ww), P(L - R0, -sw), P(L + R0 * 0.35, -sw + R0), P(L + R0 * 0.35, sw - R0), P(L - R0, sw), P(L * 0.45, ww), P(-d.legW * 0.55, hw)];
  c.beginPath(); c.moveTo(...p[0]); c.lineTo(...p[1]); c.quadraticCurveTo(...P(L * 0.8, -sw * 1.02), ...p[2]); c.quadraticCurveTo(...P(L + R0 * 0.35, -sw), ...p[3]);
  c.lineTo(...p[4]); c.quadraticCurveTo(...P(L + R0 * 0.35, sw), ...p[5]); c.quadraticCurveTo(...P(L * 0.8, sw * 1.02), ...p[6]); c.lineTo(...p[7]);
  c.quadraticCurveTo(...P(-d.legW * 0.75, 0), ...p[0]); c.closePath(); return { u, n, L, P }; }
CAST.skeleton = (d, p) => {
  const leg = d.thigh + d.shin, sitDrop = p.sit * (d.thigh * 0.95), hip = [0, -leg + sitDrop * 1.0 + p.bob - p.air];
  const L = p.lean, sh = [hip[0] + Math.sin(L) * d.torso, hip[1] - Math.cos(L) * d.torso * p.squash];
  const legs = [0, 1].map((i) => { const k = _A(p.th[i]), kp = [hip[0] + k[0] * d.thigh, hip[1] + k[1] * d.thigh], s = _A(p.th[i] - p.kn[i]), f = [kp[0] + s[0] * d.shin, kp[1] + s[1] * d.shin]; return [hip, kp, f]; });
  const arms = [0, 1].map((i) => { const a = _A(p.sh[i] + L * 0.5), e = [sh[0] + a[0] * d.armU, sh[1] + a[1] * d.armU], b = _A(p.sh[i] + p.el[i] + L * 0.5), h = [e[0] + b[0] * d.armL, e[1] + b[1] * d.armL]; return [sh, e, h]; });
  const ha = L + p.tilt, head = [sh[0] + Math.sin(ha) * (d.neck + d.R * 0.92), sh[1] - Math.cos(ha) * (d.neck + d.R * 0.92)];
  return { hip, sh, legs, arms, head, ha };
};
// eyes, brows, mouth for a face kind; k = seconds since the face started (reaction pop), talk = mouth shape index
CAST.face = (c, d, kind, k, t, talk, blink, seed) => {
  const R = d.R, ex = R * 0.34, ey = -R * 0.06, fx = R * 0.2, ink = CAST.INK;
  const big = kind === 'surprised' || kind === 'scared' ? 1.35 : 1, closed = kind === 'laughing' || blink;
  c.fillStyle = ink; c.strokeStyle = ink; c.lineCap = 'round'; c.lineWidth = R * 0.07;
  for (const s of [-1, 1]) {                                                       // eyes
    const x = fx + s * ex, y = ey;
    if (closed) { c.beginPath(); if (kind === 'laughing') c.arc(x, y + R * 0.04, R * 0.12, Math.PI * 1.1, Math.PI * 1.9); else { c.moveTo(x - R * 0.11, y); c.lineTo(x + R * 0.11, y); } c.stroke(); continue; }
    c.fillStyle = '#fffaf0'; c.beginPath(); c.ellipse(x, y, R * 0.13 * big, R * 0.16 * big * (kind === 'sad' ? 0.8 : 1), 0, 0, TAU); c.fill();
    c.fillStyle = ink; c.beginPath(); c.arc(x + R * 0.03, y + R * 0.01, R * (kind === 'scared' ? 0.055 : 0.09), 0, TAU); c.fill();
    c.fillStyle = '#ffffff'; c.beginPath(); c.arc(x + R * 0.06, y - R * 0.04, R * 0.03, 0, TAU); c.fill();
  }
  const br = { neutral: [0, 0], happy: [-0.04, 0], sad: [0.0, -0.32], angry: [0.06, 0.42], surprised: [-0.16, 0], scared: [-0.12, -0.3], laughing: [-0.06, 0] }[kind] || [0, 0];
  c.lineWidth = R * 0.075; for (const s of [-1, 1]) {                              // brows: inner end up (sad, scared) or down (angry)
    const x = fx + s * ex, y = ey - R * 0.27 + br[0] * R; c.beginPath(); c.moveTo(x - s * R * 0.14, y + br[1] * R * 0.3); c.lineTo(x + s * R * 0.14, y - br[1] * R * 0.12); c.stroke(); }
  const my = R * 0.36, mx = fx; c.lineWidth = R * 0.07;
  if (talk >= 0) { const sh = [[0.16, 0.14], [0.1, 0.2], [0.2, 0.08], [0.12, 0.03]][talk];   // A O E M
    c.fillStyle = '#5a1a24'; c.beginPath(); c.ellipse(mx, my, R * sh[0], R * sh[1], 0, 0, TAU); c.fill(); c.stroke(); }
  else if (kind === 'happy') { c.beginPath(); c.arc(mx, my - R * 0.1, R * 0.2, 0.25 * Math.PI, 0.75 * Math.PI); c.stroke(); }
  else if (kind === 'laughing') { c.fillStyle = '#5a1a24'; c.beginPath(); c.moveTo(mx - R * 0.24, my - R * 0.06); c.quadraticCurveTo(mx, my + R * 0.42, mx + R * 0.24, my - R * 0.06); c.closePath(); c.fill(); c.stroke();
    c.fillStyle = '#e86a6a'; c.beginPath(); c.ellipse(mx, my + R * 0.13, R * 0.1, R * 0.05, 0, 0, TAU); c.fill(); }
  else if (kind === 'sad') { c.beginPath(); c.arc(mx, my + R * 0.16, R * 0.17, 1.2 * Math.PI, 1.8 * Math.PI); c.stroke(); }
  else if (kind === 'angry') { c.beginPath(); c.moveTo(mx - R * 0.17, my + R * 0.04); c.quadraticCurveTo(mx, my - R * 0.06, mx + R * 0.17, my + R * 0.04); c.stroke(); }
  else if (kind === 'surprised') { c.fillStyle = '#5a1a24'; c.beginPath(); c.ellipse(mx, my + R * 0.02, R * 0.1, R * 0.14 * Math.min(1, 0.4 + k * 4), 0, 0, TAU); c.fill(); c.stroke(); }
  else if (kind === 'scared') { c.beginPath(); c.moveTo(mx - R * 0.2, my); for (let i = 1; i <= 4; i++) c.lineTo(mx - R * 0.2 + i * R * 0.1, my + (i % 2 ? -1 : 1) * R * 0.05); c.stroke(); }
  else { c.beginPath(); c.moveTo(mx - R * 0.1, my); c.lineTo(mx + R * 0.1, my); c.stroke(); }
  if (kind === 'happy' || kind === 'laughing') { c.fillStyle = 'rgba(255,110,110,0.35)'; for (const s of [-1, 1]) { c.beginPath(); c.ellipse(fx + s * ex * 1.25, R * 0.2, R * 0.12, R * 0.07, 0, 0, TAU); c.fill(); } }
  if (kind === 'sad') for (let i = 0; i < 2; i++) { const u = (t * 0.9 + i * 0.5 + seed) % 1, x = fx + ex * (i ? 1 : -1) + R * 0.02, y = ey + R * 0.12 + u * R * 0.9;   // tears roll down and drop
    c.fillStyle = `rgba(150,210,255,${0.95 - 0.5 * u})`; c.beginPath(); c.moveTo(x, y - R * 0.1); c.quadraticCurveTo(x + R * 0.07, y + R * 0.02, x, y + R * 0.05); c.quadraticCurveTo(x - R * 0.07, y + R * 0.02, x, y - R * 0.1); c.fill();
    c.strokeStyle = 'rgba(150,210,255,0.6)'; c.lineWidth = R * 0.035; c.beginPath(); c.moveTo(x, ey + R * 0.12); c.lineTo(x, y - R * 0.08); c.stroke(); }
  if (kind === 'scared') { c.fillStyle = 'rgba(170,220,255,0.9)'; const y = -R * 0.5 + ((t * 0.6) % 1) * R * 0.5; c.beginPath(); c.moveTo(-R * 0.55, y - R * 0.12); c.quadraticCurveTo(-R * 0.45, y + R * 0.04, -R * 0.55, y + R * 0.06); c.quadraticCurveTo(-R * 0.65, y + R * 0.04, -R * 0.55, y - R * 0.12); c.fill(); }
  if (kind === 'angry') { c.fillStyle = 'rgba(220,60,50,0.18)'; c.beginPath(); c.arc(0, 0, R * 0.98, 0, TAU); c.fill(); }
};
// the phone in a hand: the kit's lit phone, small; its screen spill lights the face
CAST.phoneInHand = (c, x, y, s, g, t) => { c.save(); c.translate(x, y); c.rotate(-0.25); c.fillStyle = CAST.INK; c.beginPath(); c.roundRect(-30 * s, -52 * s, 60 * s, 104 * s, 12 * s); c.fill();
  c.fillStyle = '#121629'; c.beginPath(); c.roundRect(-25 * s, -46 * s, 50 * s, 92 * s, 8 * s); c.fill();
  c.fillStyle = '#323C66'; c.beginPath(); c.roundRect(-20 * s, -36 * s, 30 * s, 12 * s, 5 * s); c.fill(); c.fillStyle = '#FF7A59'; c.beginPath(); c.roundRect(-6 * s, -18 * s, 26 * s, 12 * s, 5 * s); c.fill();
  c.restore(); };

// draw one character (ch.seat = world y of a seat top for sit/stand; ch.s = scale; ch.y = stand on a step): ch = shot cast entry, t = film time, g = grade, L = light [x, y] world; returns its world box
CAST.draw = (c, ch, t, g, L) => {
  const d = CAST.DESIGNS[ch.who], p = CAST.pose(ch, t), { x, dir } = CAST.xAt(ch, t), S = CAST.skeleton(d, p), sc = ch.s || 1;
  const [fk, fu] = CAST.faceAt(ch, t), shake = fk === 'scared' ? 2.5 * Math.sin(t * 60) : fk === 'angry' ? 1.5 * Math.sin(t * 45) : 0;
  const tone = (col, k = 0.18) => rgb(LOOK.tone(col, g, k)), ink = CAST.INK, ldir = Math.sign((L ? L[0] : 0) - x) * dir || 1;
  const yS = ch.seat != null ? p.sit * (ch.seat + d.shin + 0.05 * d.thigh) * sc : 0;   // seat: world y of the seat top, the hips land on it
  c.save(); c.translate(x + shake, (ch.y || 0) + yS); c.scale(dir * sc, sc);
  // contact shadow on the floor (stays on the ground when he jumps or falls)
  c.save(); c.scale(1, 0.16); const sw = d.tw * (p.rot ? 2.2 : 1.1) * (1 - p.air / 200); const sg = c.createRadialGradient(p.rot ? -d.torso * 0.6 : 0, 0, 0, p.rot ? -d.torso * 0.6 : 0, 0, sw);
  sg.addColorStop(0, rgb(g.shade, 0.6)); sg.addColorStop(1, rgb(g.shade, 0)); c.fillStyle = sg; c.beginPath(); c.arc(p.rot ? -d.torso * 0.6 : 0, 0, sw, 0, TAU); c.fill(); c.restore();
  if (p.rot) { c.rotate(p.rot); }
  c.lineCap = 'round'; c.lineJoin = 'round';
  const parts = [], [bl, fl] = S.legs, [ba, fa] = S.arms;
  const skirtPath = () => { const h = S.hip, w = d.tw * 0.62; c.beginPath(); c.moveTo(h[0] - w * 0.55, h[1] - 30); c.lineTo(h[0] + w * 0.55, h[1] - 30); c.lineTo(h[0] + w * 1.05, h[1] + d.thigh * 0.85); c.lineTo(h[0] - w * 1.05, h[1] + d.thigh * 0.85); c.closePath(); };
  const passes = [['ink', 14], ['col', 0], ['rim', 0]];
  // body parts back to front; ink outlines for all first, then each part's colour + its rim light (a rim drawn after a later
  // part's fill would glow through it: 12-11 "see-through limbs" fix, figures stay solid)
  const PARTS = [
    (col, W2, mode, extra) => { _limb(c, ba.slice(0, 2), W2(d.armW), col(tone(d.shirt, 0.42))); _limb(c, ba.slice(1), W2(d.armW * 0.92), col(tone(d.shirt, 0.46)));
      if (mode !== 'rim') _hand(c, ba[1], ba[2], d.armW * 0.62, col(tone(d.skin, 0.4)), mode === 'ink' ? extra : 0); },        // back arm, darker (away)
    (col, W2, mode) => { _limb(c, bl.slice(0, 2), W2(d.legW), col(tone(d.pants, 0.38))); _limb(c, bl.slice(1), W2(d.legW * 0.9), col(tone(d.pants, 0.38)));
      if (mode !== 'rim') { c.lineWidth = W2(d.legW * 0.9); c.strokeStyle = col(tone(d.shoe, 0.2)); c.beginPath(); c.moveTo(bl[2][0], bl[2][1]); c.lineTo(bl[2][0] + 26, bl[2][1]); c.stroke(); } },
    (col, W2, mode) => { _limb(c, fl.slice(0, 2), W2(d.legW), col(tone(d.pants))); _limb(c, fl.slice(1), W2(d.legW * 0.9), col(tone(d.pants)));
      if (mode !== 'rim') { c.lineWidth = W2(d.legW * 0.9); c.strokeStyle = col(tone(d.shoe, 0.1)); c.beginPath(); c.moveTo(fl[2][0], fl[2][1]); c.lineTo(fl[2][0] + 28, fl[2][1]); c.stroke(); } },
    (col, W2, mode, extra) => { _RIM = 0;                                                                                   // shaped torso: ink edge, colour with a soft top light + weave, rim on the lit side
      if (mode === 'ink') { _torsoPath(c, d, S); c.fillStyle = ink; c.fill(); c.lineWidth = extra * 2; c.strokeStyle = ink; c.stroke(); }
      else if (mode === 'col') { const T = _torsoPath(c, d, S); c.fillStyle = tone(d.shirt); c.fill(); c.save(); c.clip();
        const tg = c.createLinearGradient(...T.P(T.L, 0), ...T.P(0, 0)); tg.addColorStop(0, 'rgba(255,255,255,0.16)'); tg.addColorStop(1, 'rgba(0,0,0,0.12)'); c.fillStyle = tg; c.fillRect(-400, -1200, 800, 1600);
        c.strokeStyle = 'rgba(0,0,0,0.07)'; c.lineWidth = 3; for (let k = -20; k < 20; k++) { const a = T.P(-60, k * 14), b = T.P(T.L + 80, k * 14 + 60); c.beginPath(); c.moveTo(...a); c.lineTo(...b); c.stroke(); }
        c.strokeStyle = rgb(LOOK.tone('#000000', g, 0.6), 0.35); c.lineWidth = 6; c.beginPath(); c.moveTo(...T.P(T.L, -d.tw * 0.22)); c.lineTo(...T.P(T.L - d.tw * 0.32, 0)); c.lineTo(...T.P(T.L, d.tw * 0.22)); c.stroke();   // collar V
        c.strokeStyle = 'rgba(0,0,0,0.18)'; c.lineWidth = 5; c.beginPath(); c.moveTo(...T.P(d.legW * 0.2, -d.tw * 0.45)); c.lineTo(...T.P(d.legW * 0.2, d.tw * 0.45)); c.stroke(); c.restore(); }   // hem
      else { const T = _torsoPath(c, d, S); c.save(); c.clip(); c.translate(-_RIMX * 10, 0); _torsoPath(c, d, S); c.lineWidth = 20; c.strokeStyle = rgb(g.rim, 0.55); c.stroke(); c.restore(); }
      if (d.skirt && mode !== 'rim') { skirtPath(); if (mode === 'ink') { c.lineWidth = extra; c.strokeStyle = ink; c.stroke(); } c.fillStyle = col(tone(d.shirt, 0.28)); c.fill(); } },
  ];
  const runPart = (fn, mode, extra) => { const col = (k) => (mode === 'ink' ? ink : mode === 'rim' ? rgb(g.rim, 0.55) : k), W2 = (w) => (mode === 'ink' ? w + extra : w);
    c.save(); _RIM = 0; if (mode === 'rim') { _RIM = ldir * 0.25; _RIMX = ldir; c.globalCompositeOperation = 'screen'; } fn(col, W2, mode, extra); _RIM = 0; c.restore(); };
  for (const fn of PARTS) runPart(fn, 'ink', 14);
  for (const fn of PARTS) { runPart(fn, 'col', 0); runPart(fn, 'rim', 0); }
  // shirt shading toward the side away from the light + a collar
  
  if (d.role === 'elder') { c.strokeStyle = rgb(LOOK.tone('#e8e0c8', g, 0.2)); c.lineWidth = 6; c.beginPath(); c.moveTo(S.sh[0] + 6, S.sh[1] + 10); c.lineTo(S.hip[0] + 8, S.hip[1] - 10); c.stroke();   // cardigan buttons line
    for (let i = 1; i < 4; i++) { const u = i / 4; c.fillStyle = rgb(LOOK.tone('#f0e8d0', g, 0.2)); c.beginPath(); c.arc(lerp(S.sh[0] + 6, S.hip[0] + 8, u) + 10, lerp(S.sh[1] + 10, S.hip[1] - 10, u), 6, 0, TAU); c.fill(); } }
  // head with hair (hair lags the head: follow-through)
  const [hx, hy] = S.head, R = d.R, lag = Math.sin(t * 7) * 0.08 + (p.air ? -0.2 : 0) - p.lean * 0.6;
  c.save(); c.translate(hx, hy); c.rotate(S.ha);
  const hairC = tone(d.hair, 0.15);
  if (d.hairStyle === 'long') { c.fillStyle = ink; c.beginPath(); c.ellipse(-R * 0.25, R * 0.45, R * 0.95, R * 1.25, lag, 0, TAU); c.fill(); c.fillStyle = hairC; c.beginPath(); c.ellipse(-R * 0.25, R * 0.45, R * 0.88, R * 1.18, lag, 0, TAU); c.fill(); }
  if (d.hairStyle === 'pigtails') for (const s of [-1, 1]) { c.save(); c.translate(s * R * 0.92 - R * 0.1, -R * 0.2); c.rotate(s * 0.5 + lag * 2.5); c.fillStyle = ink; c.beginPath(); c.ellipse(0, R * 0.38, R * 0.3, R * 0.5, 0, 0, TAU); c.fill(); c.fillStyle = hairC; c.beginPath(); c.ellipse(0, R * 0.38, R * 0.24, R * 0.44, 0, 0, TAU); c.fill();
    c.fillStyle = rgb(LOOK.tone('#FF7A59', g, 0.1)); c.beginPath(); c.arc(0, 0, R * 0.12, 0, TAU); c.fill(); c.restore(); }
  c.fillStyle = ink; c.beginPath(); c.arc(0, 0, R + 7, 0, TAU); c.fill();
  c.fillStyle = tone(d.skin, 0.12); c.beginPath(); c.arc(0, 0, R, 0, TAU); c.fill();
  c.save(); c.beginPath(); c.arc(0, 0, R, 0, TAU); c.clip(); c.fillStyle = rgb(g.shade, 0.22); c.beginPath(); c.arc(-ldir * R * 0.55, R * 0.2, R, 0, TAU); c.fill();   // shade away from the light
  c.fillStyle = rgb(g.rim, 0.55); c.beginPath(); c.arc(ldir * R * 1.02, -R * 0.1, R * 0.22, 0, TAU); c.fill();                                                          // warm rim toward it
  if (d.hairStyle === 'short' || d.hairStyle === 'long' || d.hairStyle === 'pigtails') { c.fillStyle = hairC; c.beginPath(); c.ellipse(-R * 0.15, -R * 0.82, R * 1.05, R * 0.55, -0.15, 0, TAU); c.fill(); }
  
  if (d.beard) { c.fillStyle = rgb(LOOK.tone(d.hair, g, 0.1), 0.35); c.beginPath(); c.arc(R * 0.15, R * 0.35, R * 0.62, 0.05 * Math.PI, 0.95 * Math.PI); c.fill(); }
  c.restore();
  if (d.hairStyle === 'cap') for (const [a, r] of [[2.35, 0.24], [2.75, 0.27], [3.15, 0.24]]) { const x = Math.cos(a) * R * 0.98, y = Math.sin(a) * R * 0.98 - R * 0.05;   // white tufts under the cap, crisp ink edge
    c.fillStyle = ink; c.beginPath(); c.arc(x, y, R * r + 5, 0, TAU); c.fill(); c.fillStyle = hairC; c.beginPath(); c.arc(x, y, R * r, 0, TAU); c.fill(); }
  c.fillStyle = ink; c.beginPath(); c.arc(-R * 0.12, R * 0.08, R * 0.2 + 5, 0, TAU); c.fill(); c.fillStyle = tone(d.skin, 0.2); c.beginPath(); c.arc(-R * 0.12, R * 0.08, R * 0.2, 0, TAU); c.fill();   // ear
  c.strokeStyle = rgb(g.shade, 0.35); c.lineWidth = R * 0.05; c.beginPath(); c.arc(-R * 0.12, R * 0.08, R * 0.1, -1, 2); c.stroke();
  c.fillStyle = rgb(LOOK.tone('#c97a5a', g, 0.15)); c.beginPath(); c.arc(R * 0.95, R * 0.05, R * 0.14, 0, TAU); c.fill();                                         // nose
  if (d.hairStyle === 'cap') { c.fillStyle = ink; c.beginPath(); c.ellipse(-R * 0.05, -R * 0.62, R * 1.05, R * 0.42, -0.08, Math.PI, TAU); c.fill(); c.fillStyle = tone('#6a5a4a', 0.15); c.beginPath(); c.ellipse(-R * 0.05, -R * 0.6, R * 0.98, R * 0.36, -0.08, Math.PI, TAU); c.fill();
    c.fillStyle = ink; c.beginPath(); c.ellipse(R * 0.75, -R * 0.62, R * 0.55, R * 0.12, 0.1, 0, TAU); c.fill(); }
  const blink = (t + hash(d.R * 7, 3)) % 3.1 < 0.12, talk = CAST.talking(ch, t) ? Math.floor(hash(Math.floor(t * 9), d.R, 5) * 4) : -1;
  const kind = fk, pop = 1 + 0.08 * Math.exp(-fu * 9) * Math.sin(fu * 30);                                                                                          // a reaction pop when the face changes
  c.save(); c.scale(pop, pop); CAST.face(c, d, kind, fu, t, talk, blink && kind !== 'laughing', d.R * 0.01);
  if (d.glasses) { c.strokeStyle = ink; c.lineWidth = R * 0.06; for (const s of [-1, 1]) { c.beginPath(); c.arc(R * 0.2 + s * R * 0.34, -R * 0.06, R * 0.2, 0, TAU); c.stroke(); } c.beginPath(); c.moveTo(R * 0.06, -R * 0.08); c.lineTo(R * 0.34, -R * 0.08); c.stroke(); }
  if (d.tache) { c.fillStyle = tone(d.hair, 0.1); c.beginPath(); c.ellipse(R * 0.26, R * 0.22, R * 0.3, R * 0.1, 0, 0, TAU); c.fill(); }
  c.restore(); c.restore();
  // front arm last (over the body), with the phone in hand when acting on it
  for (const [mode, extra] of passes) {
    const col = (k) => (mode === 'ink' ? ink : mode === 'rim' ? rgb(g.rim, 0.55) : k), W2 = (w) => (mode === 'ink' ? w + extra : w);
    c.save(); _RIM = 0; if (mode === 'rim') { _RIM = ldir * 0.25; c.globalCompositeOperation = 'screen'; }
    _limb(c, fa.slice(0, 2), W2(d.armW), col(tone(d.shirt))); _limb(c, fa.slice(1), W2(d.armW * 0.92), col(tone(d.shirt, 0.06))); _RIM = 0; c.restore();
    if (mode !== 'rim') _hand(c, fa[1], fa[2], d.armW * 0.66, col(tone(d.skin, 0.12)), mode === 'ink' ? extra : 0);
  }
  if (p.phone > 0.3 || ch.phone) { const h = fa[2]; CAST.phoneInHand(c, h[0] + 6, h[1] - 18, d.R / 70, g, t);
    if (p.phone > 0.3) { c.save(); c.globalCompositeOperation = 'screen'; const sp = c.createRadialGradient(h[0], h[1] - 40, 0, h[0], h[1] - 40, d.R * 2.2); sp.addColorStop(0, rgb(g.screen, 0.35)); sp.addColorStop(1, rgb(g.screen, 0)); c.fillStyle = sp; c.fillRect(h[0] - d.R * 2.2, h[1] - 40 - d.R * 2.2, d.R * 4.4, d.R * 4.4); c.restore(); } }
  c.restore();
  // world box for the layout guard (local box → world): the whole figure, and the head
  const H0 = CAST.height(d), top = -H0 + (p.sit ? d.thigh * 0.95 * p.sit : 0) - p.air - (p.sh[1] > 2 ? d.armU : 0);
  const fallen = Math.abs(p.rot) > 0.6;
  return { x0: x - (fallen ? (dir > 0 ? H0 * 0.95 : d.tw) : d.tw * 1.0 + (Math.abs(Math.sin(p.sh[1])) > 0.8 ? d.armU + d.armL : 0) * (dir > 0 ? 0 : 1)), x1: x + (fallen ? (dir > 0 ? d.tw : H0 * 0.95) : d.tw * 1.0 + (Math.abs(Math.sin(p.sh[1])) > 0.8 ? d.armU + d.armL : 0) * (dir > 0 ? 1 : 0)),
    y0: (fallen ? -d.tw * 1.6 : top) * sc + (ch.y || 0) + yS, y1: (ch.y || 0) + Math.max(0, yS + (p.sit ? 0 : 0)), head: [x + dir * S.head[0] * sc, S.head[1] * sc + (ch.y || 0) + yS], R: d.R * sc, hand: [x + dir * fa[2][0] * sc, fa[2][1] * sc + yS], H: H0 * sc };
};
