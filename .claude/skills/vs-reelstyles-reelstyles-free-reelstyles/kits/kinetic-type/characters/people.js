// =====================================================================
//  characters/people.js: the STORY CAST of kinetic-type, "type people". Classic script, load after engine/look.js (LIGHT) and
//  engine/safe.js (track). This style's actors are words, so its people are built from type: a cream head (the dot of an i),
//  thick rounded strokes for limbs (the stems of an l), a body in one PAL colour with the character's initial set in Archivo
//  Black on the chest, ink outline, a rim from the scene light, contact + cast shadow on the floor. One fixed design each.
//
//    PEOPLE[id]                    the designs: pip (child) · maya (woman) · dan (man) · gran (elder). Add yours with the same keys.
//    actor(id, t, o)               draws one person standing on the floor at (o.x, o.base), height = PEOPLE[id].h * 800 px * o.sc
//      o.acts  [[u0, act, opts]...] acting over time (u = seconds since o.t0); a single o.act works too. Acts blend in 0.25 s
//              with a spring (overshoot = follow-through). ACT names: idle · walk · run · sit · fall · getup · kneel · talk ·
//              point · wave · cheer · jump · stomp · hug · hugLow · lie
//      o.emos  [[u0, emo]...] or o.emo: neutral · happy · sad (tears) · angry · surprised · scared · laughing
//      o.talk  true or [[u0, u1]...]: mouth shapes (A, O, E, M) while talking
//      o.dir   1 faces right, -1 left · o.speed px/s override · o.hold 'cake' | 'box' | 'lantern' | (s) => draw at the hands
//      o.reach {F: [wx, wy], B: [wx, wy]} world points a hand reaches (2-bone IK): hold hands, touch, give
//      o.role  'hero' (track hero + face for engine/safe.js) | 'extra' (track extra) | 'none' (over-shoulder foreground)
//      o.part  'frontArm' draws only the front arm (hug: the arm that wraps over the partner)
//    actorState(id, t, o)          the same maths without drawing: {x, base, Hh, head: {x, y, r}, box} (cameras aim with it)
//    hug(a, b, t, o) · holdHands(a, b, t, o)   two-person moves (o.x centre, o.base, o.sc, o.t0, o.acts for both)
//  Every motion is a pure function of t, eased, with anticipation before big moves and spring overshoot after them.
// =====================================================================
const ADULT_PX = 800;   // an adult at sc 1 is 800 px tall: 42% of a 9:16 frame (wide shots keep the place around them)
const PEOPLE = {
  pip:  { name: 'PIP', tag: 'P', h: 0.67, headR: 0.145, neck: 0.02, torso: 0.29, thigh: 0.2, shin: 0.2, upper: 0.17, fore: 0.16, sw: 0.21, hw: 0.17, limb: 0.072,
          body: PAL.coral, legs: PAL.blue, letter: PAL.cream, hair: 'tuft', hairCol: PAL.ink, seed: 1, speed: 1.15 },
  maya: { name: 'MAYA', tag: 'M', h: 0.97, headR: 0.088, neck: 0.035, torso: 0.32, thigh: 0.235, shin: 0.235, upper: 0.2, fore: 0.19, sw: 0.2, hw: 0.17, limb: 0.052,
          body: PAL.violet, legs: PAL.ink2, letter: PAL.amber, skirt: true, hair: 'bob', hairCol: PAL.ink, seed: 2, speed: 1 },
  dan:  { name: 'DAN', tag: 'D', h: 1.04, headR: 0.082, neck: 0.035, torso: 0.34, thigh: 0.24, shin: 0.24, upper: 0.21, fore: 0.2, sw: 0.27, hw: 0.19, limb: 0.06,
          body: PAL.blue, legs: PAL.ink2, letter: PAL.cream, hair: 'short', hairCol: PAL.ink, stubble: true, seed: 3, speed: 1 },
  gran: { name: 'GRAN', tag: 'G', h: 0.9, headR: 0.092, neck: 0.03, torso: 0.33, thigh: 0.22, shin: 0.22, upper: 0.19, fore: 0.18, sw: 0.23, hw: 0.2, limb: 0.056,
          body: PAL.mint, legs: PAL.ink2, letter: PAL.ink, skirt: true, hair: 'bun', hairCol: '#C9C3DD', glasses: true, stoop: 0.1, seed: 4, speed: 0.7 },
};
const SKIN = PAL.cream, PINK = PAL.pink, TEAR = '#8FD8FF';

// ---------- poses: angles in radians, 0 = hanging straight down, + = swung forward (toward the facing side)
const P0 = { lean: 0, hipF: 0.04, kneeF: 0.06, hipB: -0.04, kneeB: 0.06, shF: 0.1, elF: 0.25, shB: -0.08, elB: 0.2, head: 0, lift: 0, dx: 0, rot: 0, air: 0, sq: 1 };
const _sin = Math.sin, _cos = Math.cos, _abs = Math.abs, _max = Math.max, _min = Math.min, PI = Math.PI;
const _spr = (u, d = 0.32) => (u <= 0 ? 0 : _min(1.12, spring(u / d * 0.42, 7, 0.5)));   // 0 → 1 with a small overshoot
// the walk / run cycle phase comes from the distance walked, so feet move with the ground (no sliding)
const ACT = {
  idle: (u, t, U) => { const b = _sin(t * 2.1 + U.seed); return { lean: 0.012 * b, shF: 0.12 + 0.03 * b, shB: -0.1 - 0.02 * b, sq: 1 + 0.014 * b, head: 0.035 * _sin(t * 1.05 + U.seed * 2), dx: 0.012 * _sin(t * 0.7 + U.seed) }; },
  walk: (u, t, U, o, ph) => { const s = _sin(ph), c = _cos(ph);
    return { lean: 0.05, hipF: 0.42 * s, hipB: -0.42 * s, kneeF: 0.1 + 0.8 * _max(0, c), kneeB: 0.1 + 0.8 * _max(0, -c), shF: -0.36 * s, shB: 0.36 * s, elF: 0.3 + 0.2 * _max(0, -s), elB: 0.3 + 0.2 * _max(0, s), head: 0.04 * _sin(ph * 2 - 0.7), sq: 1 + 0.015 * _cos(ph * 2) }; },
  run: (u, t, U, o, ph) => { const s = _sin(ph), c = _cos(ph);
    return { lean: 0.24, hipF: 0.8 * s + 0.15, hipB: -0.8 * s + 0.15, kneeF: 0.25 + 1.45 * _max(0, c), kneeB: 0.25 + 1.45 * _max(0, -c), shF: -0.9 * s + 0.2, shB: 0.9 * s + 0.2, elF: 1.5, elB: 1.5, head: -0.1 + 0.06 * _sin(ph * 2 - 0.8), lift: -0.045 * _max(0, _sin(ph * 2)), air: 1, sq: 1 + 0.03 * _cos(ph * 2) }; },
  sit: (u, t, U) => { const b = _sin(t * 2.1 + U.seed); return { hipF: PI / 2 - 0.05, kneeF: PI / 2 - 0.05, hipB: PI / 2 - 0.12, kneeB: PI / 2 - 0.2, lean: -0.04 + 0.012 * b, shF: 0.35, elF: 0.9, shB: 0.3, elB: 0.8, sq: 1 + 0.014 * b, head: 0.03 * _sin(t * 1.1) }; },
  kneel: (u, t, U) => { const k = EZ.o3(u / 0.4), b = _sin(t * 2.1 + U.seed);
    return { hipF: lerp(0.04, 1.45, k), kneeF: lerp(0.06, 1.45, k), hipB: lerp(-0.04, -0.08, k), kneeB: lerp(0.06, 1.55, k), lean: lerp(0, 0.12, k) + 0.01 * b, shF: 0.5, elF: 0.6, shB: 0.2, elB: 0.4, head: 0.1 }; },
  fall: (u, t, U) => {   // stumble (arms fly up) → tip over the feet, faster and faster → land, bounce, lie
    const st = EZ.o3(u / 0.22), tip = EZ.i3(seg(u, 0.12, 0.55)), land = u > 0.55 ? _sin((u - 0.55) * 18) * Math.exp(-(u - 0.55) * 7) : 0;
    return { lean: 0.3 * st, rot: tip * (PI / 2) - land * 0.05, hipF: lerp(0.6, 0.2, tip), kneeF: 0.3, hipB: lerp(-0.5, -0.1, tip), kneeB: lerp(0.9, 0.3, tip),
             shF: lerp(2.4, 2.9, tip), elF: 0.4, shB: lerp(2.0, 2.7, tip), elB: 0.5, head: lerp(-0.4, -0.6, tip), lift: -_sin(tip * PI / 2) * U.limb * 0.6 + _abs(land) * 0.02 }; },
  lie: (u, t, U) => ({ rot: PI / 2, hipF: 0.15, kneeF: 0.3, hipB: -0.1, kneeB: 0.4, shF: 2.8 + 0.05 * _sin(t * 3), elF: 0.3, shB: 2.7, elB: 0.4, head: -0.6 + 0.08 * _sin(t * 2.4), lift: -U.limb * 0.6, sq: 1 + 0.02 * _sin(t * 2) }),
  getup: (u, t, U) => { const k = EZ.io(u / 0.9), b = _sin(k * PI);
    return { rot: (1 - k) * PI / 2, hipF: 0.15 + 1.1 * b, kneeF: 0.3 + 1.3 * b, hipB: -0.1, kneeB: 0.4 + 0.6 * b, shF: lerp(2.8, 0.15, k), elF: lerp(0.3, 0.25, k) + 0.6 * b, shB: lerp(2.7, -0.1, k), elB: 0.4, head: lerp(-0.6, 0, k), lift: -(1 - k) * U.limb * 0.6 }; },
  talk: (u, t, U) => { const g = _sin(t * 2.8 + U.seed), b = _sin(t * 2.1 + U.seed);
    return { lean: 0.03 + 0.015 * g, shF: 0.55 + 0.3 * g, elF: 1.25 + 0.25 * _sin(t * 4.3), shB: -0.08, elB: 0.3, head: 0.06 * _sin(t * 3.1), sq: 1 + 0.012 * b }; },
  point: (u, t) => { const a = EZ.o3(u / 0.14), k = _spr(u - 0.12);   // anticipation: the arm pulls back, then springs out
    return { lean: lerp(-0.04 * a, 0.08, k), shF: lerp(-0.35 * a, PI / 2 + 0.15, k) + 0.03 * _sin(t * 5), elF: lerp(0.5, 0.02, k), shB: -0.15, elB: 0.3, head: -0.06 * k }; },
  wave: (u, t) => { const k = _spr(u); return { shF: lerp(0.1, PI * 0.84, k), elF: 0.55 + 0.5 * _sin(u * 11), lean: -0.03, head: 0.07 * _sin(u * 5.5) }; },
  cheer: (u, t) => { const k = _spr(u), hop = _abs(_sin(u * 6.5));
    return { shF: lerp(0.1, PI * 0.9, k), shB: lerp(-0.1, PI * 0.82, k), elF: 0.25 + 0.2 * _sin(u * 13), elB: 0.25 + 0.2 * _sin(u * 13 + 1), lift: -0.07 * hop * k, air: 1, kneeF: 0.1 + 0.4 * (1 - hop) * k, kneeB: 0.1 + 0.4 * (1 - hop) * k, hipF: 0.04 + 0.2 * (1 - hop) * k, lean: -0.05, sq: 1 + 0.05 * (hop - 0.5) * k }; },
  jump: (u) => {   // a surprise jump: crouch (anticipation), up, land, settle
    const c = u < 0.14 ? EZ.o3(u / 0.14) : 1 - EZ.o3(seg(u, 0.14, 0.24)), up = u > 0.14 ? _sin(PI * seg(u, 0.14, 0.52)) : 0, land = u > 0.52 ? _sin((u - 0.52) * 20) * Math.exp(-(u - 0.52) * 8) : 0;
    return { kneeF: 0.06 + 0.8 * c + _abs(land) * 0.5, kneeB: 0.06 + 0.8 * c + _abs(land) * 0.5, hipF: 0.04 + 0.5 * c, hipB: 0.1 + 0.3 * c, lift: -0.11 * up, air: 1, shF: lerp(0.1, 2.4, up + (u > 0.52 ? 0.6 : 0)), shB: lerp(-0.1, 2.1, up + (u > 0.52 ? 0.5 : 0)), elF: 0.6, elB: 0.6, sq: 1 - 0.08 * c + 0.06 * up }; },
  stomp: (u, t) => { const s = _max(0, _sin(u * 8.5)); return { hipF: 0.55 * s, kneeF: 0.06 + 1.0 * s, lean: 0.1, shF: -0.18, elF: 0.35, shB: -0.22, elB: 0.35, head: 0.08, lift: 0 }; },
  hug: (u, t) => { const k = _spr(u, 0.4), sw = _sin(u * 2.3) * 0.035 * k;
    return { shF: lerp(0.1, 1.45, k), elF: lerp(0.25, 1.15 + 0.08 * _sin(u * 4), k), shB: lerp(-0.1, 1.3, k), elB: lerp(0.2, 1.1, k), lean: 0.1 * k, rot: sw, head: 0.12 * k }; },
  hugLow: (u, t) => { const k = _spr(u, 0.45), sw = _sin(u * 2.3) * 0.03 * k;   // a tall person hugging a child: knees bend, leans down
    return { shF: lerp(0.1, 1.25, k), elF: lerp(0.25, 1.25, k), shB: lerp(-0.1, 1.15, k), elB: lerp(0.2, 1.2, k), lean: 0.3 * k, hipF: 0.7 * k, kneeF: 1.2 * k, hipB: 0.5 * k, kneeB: 1.0 * k, rot: sw, head: 0.25 * k }; },
};
const MOVING = { walk: 1, run: 1 };
// emotions: face parameters + a posture on top of the act
const EMO = {
  neutral:   { brow: 0, up: 0, smile: 0.15, open: 0, eye: 1 },
  happy:     { brow: 0.05, up: 0.12, smile: 1, open: 0.25, eye: 1, blush: 1, pose: (t) => ({ lift: -0.006 * _abs(_sin(t * 6)) }) },
  sad:       { brow: -0.9, up: 0.08, smile: -0.85, open: 0, eye: 0.75, tears: 1, pose: () => ({ head: 0.22, lean: -0.03, shF: -0.05, shB: -0.05 }) },
  angry:     { brow: 1, up: -0.05, smile: -0.5, open: 0.35, teeth: 1, eye: 0.85, red: 1, pose: (t) => ({ lean: 0.08, head: 0.08 + 0.02 * _sin(t * 20) }) },
  surprised: { brow: -0.2, up: 0.4, smile: 0, open: 0.9, round: 1, eye: 1.45, whites: 1, pose: () => ({ lean: -0.06, head: -0.08 }) },
  scared:    { brow: -0.8, up: 0.3, smile: -0.4, open: 0.4, wavy: 1, eye: 1.35, whites: 1, sweat: 1, pose: (t) => ({ dx: 0.004 * _sin(t * 63), lean: -0.05, kneeF: 0.2, kneeB: 0.2 }) },
  laughing:  { brow: 0.1, up: 0.15, smile: 1, open: 1, closed: 1, eye: 1, blush: 1, pose: (t) => ({ lift: -0.012 * _abs(_sin(t * 15)), lean: -0.07, head: -0.16 + 0.05 * _sin(t * 15) }) },
};

// ---------- timeline helpers
const _acts = (o) => (o.acts || [[0, o.act || 'idle', o.actOpt || {}]]);
const _at = (list, u) => { let i = 0; for (let k = 0; k < list.length; k++) if (u >= list[k][0]) i = k; return i; };
function _speed(id, name, o) { const U = PEOPLE[id], Hh = U.h * ADULT_PX * (o.sc ?? 1); return o.speed ?? (name === 'run' ? 0.95 : 0.36) * Hh * U.speed; }   // o.speed: px/s exactly (two people walking together)
// distance walked by time u (sum over walk/run acts), so x(t) and the stride phase agree
function _dist(id, o, u) {
  const A = _acts(o); let d = 0;
  for (let i = 0; i < A.length; i++) { const a = A[i], b = A[i + 1], e = _min(u, b ? b[0] : 1e9); if (MOVING[a[1]] && e > a[0]) d += (e - a[0]) * _speed(id, a[1], { ...o, ...(a[2] || {}) }); }
  return d;
}
function _mix(a, b, k) { const r = {}; for (const key in P0) r[key] = lerp(a[key] ?? P0[key], b[key] ?? P0[key], k); return r; }
function _poseAt(id, t, o) {
  const U = PEOPLE[id], u = t - (o.t0 ?? 0), A = _acts(o), i = _at(A, u), Hh = U.h * ADULT_PX * (o.sc ?? 1);
  const ph = (_dist(id, o, u) / (Hh * 0.55)) * PI + U.seed;
  const one = (k, uu) => ({ ...P0, ...ACT[A[k][1]](uu, t, U, { ...o, ...(A[k][2] || {}) }, ph) });
  let P = one(i, u - A[i][0]);
  if (i > 0 && A[i][1] !== 'fall' && A[i][1] !== 'getup') { const k = _spr(u - A[i][0], 0.25); if (k < 1.11) P = _mix(one(i - 1, u - A[i - 1][0]), P, k); }
  // emotion posture, blended
  const E = _emoAt(o, u);
  for (const [e, w] of E.w) if (EMO[e].pose && w > 0) { const q = EMO[e].pose(t); for (const key in q) P[key] = (P[key] ?? P0[key]) + q[key] * w * (key === 'kneeF' || key === 'kneeB' ? 1 : 1); }
  if (U.stoop) { P.lean += U.stoop; P.head -= U.stoop * 0.6; P.kneeF += 0.08; P.kneeB += 0.08; }
  return { P, ph, U, Hh, u, E, act: A[i][1] };
}
function _emoAt(o, u) {
  const L = o.emos || [[0, o.emo || 'neutral']], i = _at(L, u), k = i > 0 ? EZ.o3((u - L[i][0]) / 0.25) : 1;
  const w = [[L[i][1], k]]; if (i > 0 && k < 1) w.push([L[i - 1][1], 1 - k]);
  return { w, cur: L[i][1], k, u: u - L[i][0] };
}
function _talking(o, u) { if (o.talk === true) return 1; if (!o.talk) return 0; return o.talk.some(([a, b]) => u >= a && u < b) ? 1 : 0; }

// ---------- forward kinematics in local px (facing +x, origin = between the feet on the floor, y down)
function _fk(U, P, Hh) {
  const L = (k) => U[k] * Hh, seg2 = (p, a, l) => [p[0] + _sin(a) * l, p[1] + _cos(a) * l];
  const hip = [P.dx * Hh, -(L('thigh') + L('shin'))];
  const kF = seg2(hip, P.hipF, L('thigh')), fF = seg2(kF, P.hipF - P.kneeF, L('shin'));
  const kB = seg2(hip, P.hipB, L('thigh')), fB = seg2(kB, P.hipB - P.kneeB, L('shin'));
  const tl = L('torso') * P.sq, top = [hip[0] + _sin(P.lean) * tl, hip[1] - _cos(P.lean) * tl];
  const sh = [lerp(hip[0], top[0], 0.9), lerp(hip[1], top[1], 0.9)];
  const ha = P.lean + P.head, nk = [top[0] + _sin(P.lean + P.head * 0.5) * L('neck'), top[1] - _cos(P.lean + P.head * 0.5) * L('neck')];
  const hc = [nk[0] + _sin(ha) * L('headR') * 0.92, nk[1] - _cos(ha) * L('headR') * 0.92];
  const J = { hip, kF, fF, kB, fB, top, sh, nk, hc, ha };
  _arms(U, P, Hh, J);
  // the lowest foot stands on the floor (unless airborne: then the stance foot leaves it by P.lift)
  const g = P.rot ? 0 : _max(fF[1], fB[1]), dy = -g + P.lift * Hh;
  if (!P.rot || true) for (const k of ['hip', 'kF', 'fF', 'kB', 'fB', 'top', 'sh', 'nk', 'hc', 'eF', 'hF', 'eB', 'hB']) J[k] = [J[k][0], J[k][1] + dy];
  return J;
}
function _arms(U, P, Hh, J) {
  const L = (k) => U[k] * Hh, seg2 = (p, a, l) => [p[0] + _sin(a) * l, p[1] + _cos(a) * l];
  J.eF = seg2(J.sh, P.shF, L('upper')); J.hF = seg2(J.eF, P.shF + P.elF, L('fore'));
  J.eB = seg2(J.sh, P.shB, L('upper')); J.hB = seg2(J.eB, P.shB + P.elB, L('fore'));
}
// 2-bone IK: the angles that put the hand on the target (local px); the elbow bends down and out
function _ik(S, T, l1, l2) {
  const dx = T[0] - S[0], dy = T[1] - S[1], d = clamp(Math.hypot(dx, dy), _abs(l1 - l2) + 1, l1 + l2 - 0.5), at = Math.atan2(dx, dy);
  const al = Math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1));
  const a1 = at + al, e = [S[0] + _sin(a1) * l1, S[1] + _cos(a1) * l1], a2 = Math.atan2(T[0] - e[0], T[1] - e[1]);
  return [a1, a2 - a1];
}

// ---------- drawing
const _ink = PAL.ink;
function _cap(a, b, w, col, lw) {
  ctx.lineCap = 'round'; ctx.strokeStyle = _ink; ctx.lineWidth = w + lw * 2; ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke();
  ctx.strokeStyle = col; ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke();
}
function _limb(a, b, c, w, col, lw) {   // two segments drawn as one bent stroke
  ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  for (const [cw, cc] of [[w + lw * 2, _ink], [w, col]]) { ctx.strokeStyle = cc; ctx.lineWidth = cw; ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.lineTo(c[0], c[1]); ctx.stroke(); }
}
const _dark = (c, k = 0.28) => _mixHex(c, '#0C0B16', k);

function actorState(id, t, o = {}) {
  const S = _poseAt(id, t, o), J = _fk(S.U, S.P, S.Hh), dir = o.dir ?? 1, x = (o.x ?? W / 2) + dir * _dist(id, o, t - (o.t0 ?? 0)), base = o.base ?? H * 0.86;
  const r = S.U.headR * S.Hh, rot = S.P.rot, rp = (p) => [p[0] * _cos(rot) - p[1] * _sin(rot), p[0] * _sin(rot) + p[1] * _cos(rot)];
  const hc = rp(J.hc), head = { x: x + dir * hc[0], y: base + hc[1], r };
  const pts = ['hip', 'kF', 'fF', 'kB', 'fB', 'top', 'hc', 'hF', 'hB', 'eF', 'eB'].map((k) => rp(J[k]));
  const xs = pts.map((p) => x + dir * p[0]), ys = pts.map((p) => base + p[1]), pad = S.U.limb * S.Hh;
  return { ...S, J, x, base, dir, head, box: { x0: _min(...xs) - pad, x1: _max(...xs) + pad, y0: _min(...ys, head.y - r * 1.25) - pad * 0.3, y1: _max(...ys) + pad * 0.6 } };
}

function actor(id, t, o = {}) {
  const st = actorState(id, t, o), { U, P, Hh, J, x, base, dir } = st, lw = _max(3, Hh * 0.0105), u = t - (o.t0 ?? 0);
  // reaching hands (IK) and holding props override the arms
  const toLocal = (w) => { const lx = (w[0] - x) * dir, ly = w[1] - base; const c = _cos(-P.rot), s = _sin(-P.rot); return [lx * c - ly * s, lx * s + ly * c]; };
  if (o.hold && o.holdUntil != null && u >= o.holdUntil) o = { ...o, hold: null };   // drops what it carried (a fall)
  const holdW = o.hold ? Hh * (o.hold === 'lantern' ? 0.12 : 0.34) * (U.h < 0.8 ? 1.15 : 0.8) : 0;
  const holdC = o.hold && o.hold !== 'lantern' ? [J.sh[0] + Hh * 0.2, J.sh[1] + Hh * 0.17] : null;
  if (holdC && !['fall', 'lie', 'getup'].includes(st.act)) {
    const wob = _sin(t * 9) * Hh * 0.006 * (st.act === 'run' ? 3 : 1); holdC[1] += wob;
    [P.shF, P.elF] = _ik(J.sh, [holdC[0] + holdW * 0.45, holdC[1] - Hh * 0.01], U.upper * Hh, U.fore * Hh);
    [P.shB, P.elB] = _ik(J.sh, [holdC[0] - holdW * 0.42, holdC[1] - Hh * 0.01], U.upper * Hh, U.fore * Hh); _arms(U, P, Hh, J);
  }
  if (o.reach) { if (o.reach.F) [P.shF, P.elF] = _ik(J.sh, toLocal(o.reach.F), U.upper * Hh, U.fore * Hh); if (o.reach.B) [P.shB, P.elB] = _ik(J.sh, toLocal(o.reach.B), U.upper * Hh, U.fore * Hh); _arms(U, P, Hh, J); }

  ctx.save(); ctx.translate(x, base);
  if (o.part !== 'frontArm' && o.shadow !== false) _shadows(st, lw);
  ctx.scale(dir, 1); ctx.rotate(P.rot);
  if (o.part === 'frontArm') { _limb(J.sh, J.eF, J.hF, U.limb * Hh, U.body, lw); _hand(J.hF, U, Hh, lw); ctx.restore(); return st; }
  const flat = (c) => (o.flat ? o.flat : c);
  // rim: a flat copy pushed toward the light, the figure over it leaves a lit edge (the kit's litWord rim, for people)
  if (!o.flat && o.rim !== false) {
    const side = Math.sign((LIGHT.x - x) * dir) || 1, rd = _max(4, Hh * 0.013);   // a visible rim from the one scene light
    ctx.save(); ctx.translate(side * rd, -rd * 0.7); _body(st, lw, o, u, LIGHT.col, holdC, holdW); ctx.restore();
  }
  _body(st, lw, o, u, o.flat || null, holdC, holdW);
  if (o.role !== 'none' && typeof track === 'function') {
    const b = st.box; ctx.restore(); ctx.save();
    track(o.role === 'hero' ? 'hero' : 'extra', b.x0, b.y0, b.x1, b.y1, U.name);
    if (o.role === 'hero') track('face', st.head.x - st.head.r * 1.15, st.head.y - st.head.r * 1.2, st.head.x + st.head.r * 1.15, st.head.y + st.head.r * 1.1, U.name);
  }
  ctx.restore();
  return st;
}
function _shadows(st, lw) {
  const { Hh, P, dir, x } = st, w = Hh * (P.rot > 0.6 ? 0.55 : 0.26), side = Math.sign(LIGHT.x - x) || 1;
  ctx.save();
  // cast shadow on the floor, away from the light (a flat dark skew, no blur filter: fast)
  ctx.globalAlpha = 0.42; ctx.fillStyle = '#000';
  ctx.beginPath(); ctx.ellipse(-side * Hh * 0.22, 0, Hh * 0.32, Hh * 0.04, 0, 0, TAU); ctx.fill();
  const g = ctx.createRadialGradient(0, 0, 0, 0, 0, w); g.addColorStop(0, 'rgba(0,0,0,0.6)'); g.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.globalAlpha = 1; ctx.fillStyle = g; ctx.save(); ctx.scale(1, 0.16); ctx.beginPath(); ctx.arc(P.rot > 0.6 ? dir * Hh * 0.4 : 0, 0, w, 0, TAU); ctx.fill(); ctx.restore();
  ctx.restore();
}
function _hand(p, U, Hh, lw, col) { ctx.fillStyle = col || SKIN; ctx.strokeStyle = _ink; ctx.lineWidth = lw; ctx.beginPath(); ctx.arc(p[0], p[1], U.limb * Hh * 0.62, 0, TAU); ctx.fill(); if (!col) ctx.stroke(); }
function _body(st, lw, o, u, flat, holdC, holdW) {
  const { U, P, Hh, J } = st, L = U.limb * Hh, F = (c) => flat || c;
  const back = (c) => F(_dark(c, 0.3));
  // back arm, back leg
  _limb(J.sh, J.eB, J.hB, L, back(U.body), lw); _hand(J.hB, U, Hh, lw, flat);
  _limb(J.hip, J.kB, J.fB, L * 1.08, back(U.legs), lw); _shoe(J.fB, J.kB, U, Hh, lw, flat);
  _limb(J.hip, J.kF, J.fF, L * 1.08, F(U.legs), lw); _shoe(J.fF, J.kF, U, Hh, lw, flat);
  // torso = the character's INITIAL, a giant Archivo Black glyph standing on the hips along the spine (type is the body:
  // P for Pip, M for Maya, D for Dan, G for Gran). Never mirrored; thick ink outline; the rim pass (flat) uses the same glyph.
  const sp = P.lean, tl = U.torso * Hh * P.sq, fs = (tl + L * 0.9) / 0.72, tw = U.sw * Hh * (U.tag === 'M' ? 1.75 : 1.5);
  const hb = [J.hip[0] - _sin(sp) * L * 0.35, J.hip[1] + _cos(sp) * L * 0.35];
  ctx.save(); ctx.translate(hb[0], hb[1]); ctx.rotate(sp); ctx.scale(st.dir || 1, 1);
  ctx.font = `${Math.round(fs)}px ${DISPLAY}`; ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic';
  const gw = ctx.measureText(U.tag).width || 1; ctx.scale(tw / gw, 1);
  ctx.lineJoin = 'round'; ctx.strokeStyle = _ink; ctx.lineWidth = lw * 2.6 * gw / tw;
  if (!flat) ctx.strokeText(U.tag, 0, 0);
  ctx.fillStyle = F(U.body); ctx.fillText(U.tag, 0, 0);
  if (!flat) {   // a lit face on the glyph: the same letter, lighter, clipped to its top half (reads as volume, not a flat cut-out)
    ctx.save(); ctx.beginPath(); ctx.rect(-fs, -fs, fs * 2, fs * 0.42); ctx.clip(); ctx.fillStyle = _mixHex(U.body, '#FFFFFF', 0.18); ctx.fillText(U.tag, 0, 0); ctx.restore();
    if (U.skirt) { ctx.fillStyle = _ink; ctx.fillRect(-gw * 0.5, -fs * 0.06, gw, Math.max(2, fs * 0.035)); }   // a belt line
  }
  ctx.restore();
  // neck + head
  _cap(J.top, J.nk, L * 0.7, F(SKIN), lw);
  _head(st, lw, o, u, flat);
  // held prop between the hands, then the front arm over it
  if (holdC && !flat) _prop(o.hold, holdC, holdW, Hh, lw, u, st);
  _limb(J.sh, J.eF, J.hF, L, F(U.body), lw); _hand(J.hF, U, Hh, lw, flat);
  if (o.hold === 'lantern' && !flat) _prop('lantern', [J.hF[0], J.hF[1]], holdW, Hh, lw, u, st);
}
function _shoe(f, k, U, Hh, lw, flat) {
  const L = U.limb * Hh; ctx.fillStyle = flat || _ink; ctx.beginPath(); ctx.ellipse(f[0] + L * 0.45, f[1] - L * 0.05, L * 0.95, L * 0.5, 0, 0, TAU); ctx.fill();
}
function _head(st, lw, o, u, flat) {
  const { U, P, Hh, J } = st, r = U.headR * Hh, [cx, cy] = J.hc;
  ctx.save(); ctx.translate(cx, cy); ctx.rotate(J.ha);
  const hs = _sin(u * 4.5 + U.seed) * 0.05 * (st.act === 'run' ? 2 : st.act === 'walk' ? 1 : 0.4);   // hair follow-through
  if (!flat) _hairBack(U, r, lw, hs);
  ctx.fillStyle = flat || SKIN; ctx.strokeStyle = _ink; ctx.lineWidth = lw * 1.6; ctx.beginPath(); ctx.arc(0, 0, r, 0, TAU); if (!flat) ctx.stroke(); ctx.fill();
  if (!flat) { _face(st, r, lw, o, u); _hairFront(U, r, lw, hs); }
  ctx.restore();
}
function _hairBack(U, r, lw, hs) {
  ctx.fillStyle = U.hairCol; ctx.strokeStyle = _ink; ctx.lineWidth = lw * 1.6;
  if (U.hair === 'bob') { ctx.beginPath(); ctx.ellipse(-r * 0.12, -r * 0.05, r * 1.2, r * 1.18, hs, 0, TAU); ctx.fill(); ctx.beginPath(); ctx.roundRect(-r * 1.3 + hs * r, -r * 0.2, r * 1.9, r * 1.25, r * 0.35); ctx.fill(); }
  if (U.hair === 'bun') { ctx.beginPath(); ctx.arc(-r * 0.75 + hs * r, -r * 0.8, r * 0.48, 0, TAU); ctx.stroke(); ctx.fill(); }
}
function _hairFront(U, r, lw, hs) {
  ctx.fillStyle = U.hairCol; ctx.strokeStyle = _ink; ctx.lineWidth = lw * 1.4;
  ctx.beginPath();
  if (U.hair === 'tuft') { ctx.moveTo(-r * 0.95, -r * 0.2); ctx.quadraticCurveTo(-r * 0.9, -r * 1.05, 0, -r * 1.02); ctx.lineTo(r * 0.2 + hs * r, -r * 1.45); ctx.lineTo(r * 0.35, -r * 1.0); ctx.lineTo(r * 0.75 + hs * r, -r * 1.25);
    ctx.lineTo(r * 0.7, -r * 0.82); ctx.quadraticCurveTo(r * 0.3, -r * 0.62, -r * 0.2, -r * 0.7); ctx.quadraticCurveTo(-r * 0.55, -r * 0.55, -r * 0.6, -r * 0.15); ctx.closePath(); }
  else if (U.hair === 'bob') { ctx.moveTo(-r * 1.05, r * 0.1); ctx.quadraticCurveTo(-r * 1.1, -r * 1.2, r * 0.15, -r * 1.12); ctx.quadraticCurveTo(r * 1.05, -r * 1.0, r * 1.0, -r * 0.3);
    ctx.quadraticCurveTo(r * 0.5, -r * 0.65, r * 0.05, -r * 0.55); ctx.quadraticCurveTo(-r * 0.45, -r * 0.5, -r * 0.6, r * 0.15); ctx.closePath(); }
  else if (U.hair === 'short') { ctx.moveTo(-r * 1.0, -r * 0.05); ctx.quadraticCurveTo(-r * 1.0, -r * 1.1, r * 0.15, -r * 1.06); ctx.quadraticCurveTo(r * 0.95, -r * 0.95, r * 0.92, -r * 0.45);
    ctx.quadraticCurveTo(r * 0.3, -r * 0.62, -r * 0.55, -r * 0.5); ctx.lineTo(-r * 0.62, -r * 0.02); ctx.closePath(); }
  else if (U.hair === 'bun') { ctx.moveTo(-r * 1.0, -r * 0.05); ctx.quadraticCurveTo(-r * 0.95, -r * 1.12, r * 0.2, -r * 1.06); ctx.quadraticCurveTo(r * 0.95, -r * 0.92, r * 0.88, -r * 0.4);
    ctx.quadraticCurveTo(r * 0.3, -r * 0.7, -r * 0.5, -r * 0.6); ctx.lineTo(-r * 0.66, -r * 0.0); ctx.closePath(); }
  ctx.stroke(); ctx.fill();
}
function _face(st, r, lw, o, u) {
  const { U, E, P } = st, t = TT, f = r * 0.2;   // 3/4 view: features shifted toward the facing side
  let F = { brow: 0, up: 0, smile: 0, open: 0, eye: 0, blush: 0, tears: 0, red: 0, round: 0, whites: 0, closed: 0, teeth: 0, wavy: 0, sweat: 0 };
  for (const [e, w] of E.w) for (const k in F) F[k] += (EMO[e][k] ?? 0) * w;
  const talk = _talking(o, u);
  if (talk) { const s = Math.floor(t * 9 + U.seed * 3), sh = 'AOEMAEOM'[s % 8], sy = 0.5 + 0.5 * _sin(t * 18 + U.seed); F.open = _max(F.open, sh === 'M' ? 0.05 : (sh === 'A' ? 0.75 : 0.5) * (0.5 + sy * 0.5)); F.round = sh === 'O' ? 1 : F.round * 0.5; }
  if (F.red > 0.05) { ctx.fillStyle = _rgba(PAL.coral, 0.35 * F.red); ctx.beginPath(); ctx.arc(0, 0, r * 0.97, 0, TAU); ctx.fill(); }
  // eyes (blink every ~3 s, per character)
  const bl = ((t + U.seed * 0.77) % 3.1) < 0.12 ? 0.1 : 1, ey = -r * 0.08 - F.up * r * 0.08, ex = r * 0.36, er = r * 0.12 * F.eye;
  for (const s of [-1, 1]) {
    const x = f + s * ex * (s > 0 ? 0.85 : 1.05);
    if (F.closed > 0.5) { ctx.strokeStyle = _ink; ctx.lineWidth = lw * 1.6; ctx.lineCap = 'round'; ctx.beginPath(); ctx.arc(x, ey + er * 0.5, er * 1.1, PI * 1.15, PI * 1.85); ctx.stroke(); continue; }
    if (F.whites > 0.3) { ctx.fillStyle = '#FFFFFF'; ctx.strokeStyle = _ink; ctx.lineWidth = lw; ctx.beginPath(); ctx.ellipse(x, ey, er * 1.35, er * 1.5 * bl, 0, 0, TAU); ctx.fill(); ctx.stroke(); }
    ctx.fillStyle = _ink; ctx.beginPath(); ctx.ellipse(x + r * 0.03, ey, er * (F.whites > 0.3 ? 0.6 : 0.85), er * (F.whites > 0.3 ? 0.7 : 1.15) * bl, 0, 0, TAU); ctx.fill();
    ctx.fillStyle = '#FFFFFF'; ctx.beginPath(); ctx.arc(x + r * 0.06, ey - er * 0.35, er * 0.28 * bl, 0, TAU); ctx.fill();
  }
  // brows: + angry (inner ends down), - sad / scared (inner ends up)
  ctx.strokeStyle = U.hair === 'bun' ? '#8C86A8' : _ink; ctx.lineWidth = r * 0.1; ctx.lineCap = 'round';
  for (const s of [-1, 1]) { const x = f + s * ex, by = ey - r * 0.3 - F.up * r * 0.25, inner = F.brow * r * 0.13;
    ctx.beginPath(); ctx.moveTo(x - s * r * 0.17, by + inner); ctx.lineTo(x + s * r * 0.17, by - inner * 0.6); ctx.stroke(); }
  if (U.glasses) { ctx.strokeStyle = _ink; ctx.lineWidth = lw * 1.2; for (const s of [-1, 1]) { ctx.beginPath(); ctx.arc(f + s * ex * (s > 0 ? 0.85 : 1.05), ey, r * 0.24, 0, TAU); ctx.stroke(); }
    ctx.beginPath(); ctx.moveTo(f - ex * 0.78, ey); ctx.lineTo(f + ex * 0.6, ey); ctx.stroke(); }
  if (F.blush > 0.2) { ctx.fillStyle = _rgba(PINK, 0.45 * F.blush); for (const s of [-1, 1]) { ctx.beginPath(); ctx.ellipse(f + s * r * 0.55, r * 0.28, r * 0.17, r * 0.1, 0, 0, TAU); ctx.fill(); } }
  if (U.stubble) { ctx.fillStyle = 'rgba(12,11,22,0.16)'; ctx.beginPath(); ctx.arc(f * 0.5, r * 0.15, r * 0.82, 0.15 * PI, 0.85 * PI); ctx.fill(); }
  // mouth
  const mx = f, my = r * 0.45, mw = r * 0.3 * (1 + F.open * 0.3);
  ctx.strokeStyle = _ink; ctx.lineWidth = lw * 1.5; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  if (F.round > 0.5 && F.open > 0.2) { ctx.fillStyle = _ink; ctx.beginPath(); ctx.ellipse(mx, my, mw * 0.55, mw * 0.75 * F.open, 0, 0, TAU); ctx.fill(); }
  else if (F.wavy > 0.5) { ctx.beginPath(); for (let i = 0; i <= 8; i++) { const x = mx - mw + (2 * mw * i) / 8, y = my + _sin(i * 2.4 + t * 20) * r * 0.04; i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); } ctx.stroke(); }
  else if (F.open > 0.12) {
    const top = my - F.smile * mw * 0.1, bot = my + mw * (0.25 + F.open * 0.9) + F.smile * mw * 0.35;
    ctx.fillStyle = _ink; ctx.beginPath(); ctx.moveTo(mx - mw, my - F.smile * mw * 0.3); ctx.quadraticCurveTo(mx, top, mx + mw, my - F.smile * mw * 0.3);
    ctx.quadraticCurveTo(mx, bot + (F.smile < 0 ? -mw * 0.6 : 0), mx - mw, my - F.smile * mw * 0.3); ctx.fill();
    ctx.fillStyle = PINK; ctx.beginPath(); ctx.ellipse(mx, (my + bot) / 2 + mw * 0.15, mw * 0.45, _max(1, (bot - my) * 0.25), 0, 0, TAU); ctx.fill();
    if (F.teeth > 0.5 || F.smile > 0.6) { ctx.fillStyle = '#FFFFFF'; ctx.fillRect(mx - mw * 0.62, my - F.smile * mw * 0.22, mw * 1.24, mw * 0.2); }
  } else { ctx.beginPath(); ctx.moveTo(mx - mw, my - F.smile * mw * 0.25); ctx.quadraticCurveTo(mx, my + F.smile * mw * 0.7, mx + mw, my - F.smile * mw * 0.25); ctx.stroke(); }
  // tears: drops run from both eyes down the cheeks, pooling and falling (sad)
  if (F.tears > 0.3) for (const s of [-1, 1]) for (let k = 0; k < 3; k++) {
    const p = ((t * 0.9 + k / 3 + (s > 0 ? 0.17 : 0)) % 1), x = f + s * ex * (s > 0 ? 0.85 : 1.05) + s * r * 0.08, y = ey + er + p * r * 1.25, sz = r * (0.09 + 0.04 * (1 - p));
    ctx.globalAlpha = F.tears * (1 - p * 0.6); ctx.fillStyle = TEAR; ctx.strokeStyle = _ink; ctx.lineWidth = lw * 0.8;
    ctx.beginPath(); ctx.moveTo(x, y - sz * 1.6); ctx.quadraticCurveTo(x + sz, y, x, y + sz); ctx.quadraticCurveTo(x - sz, y, x, y - sz * 1.6); ctx.fill(); ctx.stroke(); ctx.globalAlpha = 1;
    ctx.strokeStyle = _rgba(TEAR, 0.7 * F.tears); ctx.lineWidth = r * 0.05; ctx.beginPath(); ctx.moveTo(x, ey + er); ctx.lineTo(x, y - sz); ctx.stroke();
  }
  if (F.sweat > 0.3) { const y = -r * 0.5 + ((t * 0.7) % 1) * r * 0.5, x = -r * 0.85; ctx.fillStyle = TEAR; ctx.strokeStyle = _ink; ctx.lineWidth = lw;
    ctx.beginPath(); ctx.moveTo(x, y - r * 0.22); ctx.quadraticCurveTo(x + r * 0.13, y, x, y + r * 0.1); ctx.quadraticCurveTo(x - r * 0.13, y, x, y - r * 0.22); ctx.fill(); ctx.stroke(); }
}
// held props, drawn at c (local px) w wide
function _prop(kind, c, w, Hh, lw, u, st) {
  if (typeof kind === 'function') { ctx.save(); ctx.translate(c[0], c[1]); kind(w, lw, u); ctx.restore(); return; }
  ctx.save(); ctx.translate(c[0], c[1]); ctx.scale(Math.sign(ctx.getTransform().a) || 1, 1);
  if (kind === 'cake' || kind === 'box') ktCake(0, w * 0.32, w, TT, { box: kind === 'box', lw });
  if (kind === 'lantern') { const s = w; ctx.strokeStyle = _ink; ctx.lineWidth = lw; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, s * 0.6); ctx.stroke();
    lightDraw({ kind: 'lamp', x: 0, y: s * 1.2, r: s * 0.32, level: 0.9 }, TT); ctx.fillStyle = PAL.amber; ctx.strokeStyle = _ink; ctx.beginPath(); ctx.roundRect(-s * 0.4, s * 0.6, s * 0.8, s * 1.1, s * 0.15); ctx.stroke();
    ctx.globalAlpha = 0.85; ctx.fill(); ctx.globalAlpha = 1; }
  ctx.restore();
}
// a birthday cake (or its box) standing on (x, base), w wide: cream sponge, pink icing drips, amber candle with a live flame
function ktCake(x, base, w, t, o = {}) {
  const lw = o.lw ?? _max(3, w * 0.025), h = w * 0.55;
  ctx.save(); ctx.translate(x, base); ctx.lineJoin = 'round'; ctx.strokeStyle = _ink; ctx.lineWidth = lw * 1.6;
  if (o.squashed) { const k = o.squashed;   // a ruined cake on the floor: flattened, icing splashed out
    ctx.fillStyle = PINK; ctx.beginPath(); for (let i = 0; i < 12; i++) { const a = (i / 12) * TAU, rr = w * (0.55 + 0.18 * _sin(i * 2.7)) * k; ctx.lineTo(_cos(a) * rr, _sin(a) * rr * 0.28 - h * 0.08); } ctx.closePath(); ctx.stroke(); ctx.fill();
    ctx.fillStyle = PAL.cream; ctx.beginPath(); ctx.ellipse(0, -h * 0.15, w * 0.42, h * 0.2, 0.08, 0, TAU); ctx.stroke(); ctx.fill();
    ctx.fillStyle = PAL.amber; ctx.save(); ctx.translate(w * 0.25, -h * 0.25); ctx.rotate(1.2); ctx.fillRect(-lw * 1.5, -w * 0.18, lw * 3, w * 0.18); ctx.restore(); ctx.restore(); return;
  }
  if (o.box) { ctx.fillStyle = PAL.amber; ctx.beginPath(); ctx.roundRect(-w / 2, -h * 1.1, w, h * 1.1, lw * 2); ctx.stroke(); ctx.fill();
    ctx.fillStyle = PAL.pink; ctx.fillRect(-w * 0.07, -h * 1.1, w * 0.14, h * 1.1); ctx.fillRect(-w / 2, -h * 0.62, w, h * 0.14);
    ctx.beginPath(); ctx.ellipse(-w * 0.12, -h * 1.15, w * 0.13, h * 0.12, -0.5, 0, TAU); ctx.ellipse(w * 0.12, -h * 1.15, w * 0.13, h * 0.12, 0.5, 0, TAU); ctx.stroke(); ctx.fill(); ctx.restore(); return; }
  ctx.fillStyle = PAL.cream; ctx.beginPath(); ctx.roundRect(-w / 2, -h * 0.75, w, h * 0.75, lw * 2); ctx.stroke(); ctx.fill();
  ctx.fillStyle = PINK; ctx.beginPath(); ctx.moveTo(-w / 2, -h * 0.5);
  for (let i = 0; i <= 6; i++) { const xx = -w / 2 + (w * i) / 6; ctx.lineTo(xx, -h * (i % 2 ? 0.3 : 0.48)); } ctx.lineTo(w / 2, -h * 0.82); ctx.lineTo(-w / 2, -h * 0.82); ctx.closePath(); ctx.stroke(); ctx.fill();
  ctx.fillStyle = PAL.mint; for (let i = 0; i < 5; i++) { ctx.beginPath(); ctx.arc(-w * 0.36 + i * w * 0.18, -h * 0.66, w * 0.03, 0, TAU); ctx.fill(); }
  if (o.candle !== false) { ctx.fillStyle = PAL.amber; ctx.beginPath(); ctx.roundRect(-w * 0.04, -h * 1.35, w * 0.08, h * 0.55, lw); ctx.stroke(); ctx.fill();
    if (o.lit !== false) { const fl = 1 + 0.15 * _sin(t * 17) + 0.08 * _sin(t * 29); lightDraw({ kind: 'lamp', x: 0, y: -h * 1.5, r: w * 0.05 * fl, level: 0.8 }, t);
      ctx.fillStyle = PAL.amber; ctx.beginPath(); ctx.ellipse(0, -h * 1.5, w * 0.045, w * 0.09 * fl, 0.08 * _sin(t * 11), 0, TAU); ctx.fill(); } }
  ctx.restore();
}

// ---------- two-person moves
// hug: a stands left facing right, b right facing left; the taller one bends down to a child (hugLow); a's front arm wraps over b
function hugOpts(a, b, o = {}) {
  const sc = o.sc ?? 1, x = o.x ?? W / 2, ha = PEOPLE[a].h, hb = PEOPLE[b].h, gap = ADULT_PX * sc * (o.gap ?? 0.15);
  const actA = ha > hb + 0.15 ? 'hugLow' : 'hug', actB = hb > ha + 0.15 ? 'hugLow' : 'hug', t0 = o.t0 ?? 0, at = o.at ?? 0, walk = o.walkIn ?? 0;
  const pre = (d) => (walk ? [[0, 'walk', { speed: walk }], [at, o.before || 'idle']] : [[0, o.before || 'idle']]);
  return [{ ...o.A, x: x - gap - walk * at, base: o.base, sc, dir: 1, t0, acts: [...pre(), [at, actA]], role: o.roleA ?? 'hero' },
          { ...o.B, x: x + gap, base: o.base, sc, dir: -1, t0, acts: [[0, o.before || 'idle'], [at, actB]], role: o.roleB ?? 'extra' }];
}
function hug(a, b, t, o = {}) { const [A, B] = hugOpts(a, b, o); actor(b, t, B); actor(a, t, A); if (A.role !== 'none') actor(a, t, { ...A, part: 'frontArm' }); }
// hold hands: both face o.dir and walk or stand side by side; b a step behind; a reaches back, b forward, the hands meet between them
function handsOpts(a, b, o = {}) {
  const sc = o.sc ?? 1, dir = o.dir ?? 1, x = o.x ?? W / 2, sep = ADULT_PX * sc * (o.sep ?? 0.32), t0 = o.t0 ?? 0;
  return [{ ...o.A, x, base: o.base, sc, dir, t0, acts: o.acts, role: o.roleA ?? 'hero' }, { ...o.B, x: x - dir * sep, base: o.base, sc, dir, t0, acts: o.acts, role: o.roleB ?? 'extra' }];
}
function holdHands(a, b, t, o = {}) {
  const [A, B] = handsOpts(a, b, o), sa = actorState(a, t, A), sb = actorState(b, t, B), sc = o.sc ?? 1;
  const hy = _min(sa.base - PEOPLE[a].h * ADULT_PX * sc * 0.4, sb.base - PEOPLE[b].h * ADULT_PX * sc * 0.4) + _sin(t * 6) * 4, mid = [(sa.x + sb.x) / 2, hy];
  actor(b, t, { ...B, reach: { F: mid } }); actor(a, t, { ...A, reach: { B: mid } });
}
