// =====================================================================
//  characters/actors.js: the STORY CAST of the doodle film (12-11). Same pen, same marker, same round heads as Pip, but every
//  figure is a posable skeleton (hips, knees, shoulders, elbows, lean, head tilt) driven by time, so the acting is smooth and
//  eased with overlap and follow-through, never a sliding cut-out. Load after characters/pip.js (it reuses dotDraw for the cat).
//
//    actor(a, t)       draw cast member a at film time t (inside figure('hero'|'extra') so engine/safe.js measures it)
//      a = { who, x, y, to, t0, t1, dir, s, act, ex, talk, hold, partnerX, seat, back, name, track }
//        who     pip (child) · june (woman) · otto (man) · nana (elder) · dot (the cat)      fixed designs in DESIGNS
//        x, to   world feet x at t0, and where a walk / run ends at t1 (feet phase is taken from the distance: no foot slide)
//        dir     1 faces right, -1 left (a walk turns to its direction by itself)
//        act     'idle' | 'walk' | 'run' | 'sit' | 'fall' | 'lying' | 'getup' | 'talk' | 'point' | 'wave' | 'cheer' | 'hug' |
//                'hand' (hold hands with partnerX) | 'reach' | 'cry' | 'stomp' | 'laugh' | 'scared' | 'startle' | 'jump'
//                combine legs + arms with '+': 'walk+hand', 'sit+talk', 'sit+wave'. A list [[0, 'run'], [0.8, 'fall']] changes act
//                at those seconds into the shot; every change blends in 0.3 s with a springy overshoot, arms 0.06 s behind
//                the body (overlap), hair, scarf and skirt trail the body (follow-through).
//        ex      face: 'neutral' | 'happy' | 'content' | 'sad' (with tears) | 'angry' | 'surprised' | 'scared' | 'laugh'
//                or a list [[0, 'happy'], [0.6, 'surprised']]. Idle breathing and blinks always run.
//        talk    true, or [from, to] seconds into the shot: mouth shapes cycle (closed, A, O, E) and the head nods
//        hold    a prop in the front hand: 'sign:LOST CAT' · 'lantern' · 'cat' · 'cane' · 'bag' · 'cup' · 'flower' · 'balloon' · fn(face)
//    ACTOR_AT[name]    after drawing: { hand, handL, head, feet } in world px (for strings, props, marks between actors)
//    DESIGNS           the fixed look of each person: change a colour here once, never per shot.
// =====================================================================
const DESIGNS = {
  //       height  legs/torso of height  head r  skin              top (cloth)   hatch         hair                          extras
  pip:  { h: 300, legF: 0.22, torsoF: 0.28, headR: 64, skin: PAL.blush, top: PAL.coral, hc: PAL.coral, hair: 'tuft', hairC: PAL.ink, scarf: PAL.mustard, legC: PAL.ink, seed: 100 },
  june: { h: 405, legF: 0.40, torsoF: 0.27, headR: 52, skin: '#EDBFA2', top: PAL.teal, hc: PAL.mint, hair: 'bob', hairC: '#7A4B3A', dress: PAL.teal, legC: PAL.ink, seed: 200 },
  otto: { h: 430, legF: 0.40, torsoF: 0.29, headR: 55, skin: '#C98E68', top: PAL.mustard, hc: PAL.coral, hair: 'short', hairC: PAL.ink, beard: true, apron: PAL.white, legC: '#45507A', seed: 300 },
  nana: { h: 365, legF: 0.36, torsoF: 0.29, headR: 53, skin: PAL.blush, top: PAL.lilac, hc: PAL.night, hair: 'bun', hairC: '#D9D9E4', dress: PAL.lilac, glasses: true, shawl: PAL.coral, legC: PAL.ink, seed: 400 },
  dot:  { h: 190, cat: true, seed: 500 },
};
const ACTOR_AT = {};
let WINV = null;   // engine/story.js sets it to the inverse of the world transform at the start of each shot (screen → world)
const _toW = (lx, ly) => { const m = ctx.getTransform(), sx = m.a * lx + m.c * ly + m.e, sy = m.b * lx + m.d * ly + m.f; return WINV ? [WINV.a * sx + WINV.c * sy + WINV.e, WINV.b * sx + WINV.d * sy + WINV.f] : [sx, sy]; };

// ---- acts: (t film s, u s into this act, a actor, D design) → pose. Arms: [back, front]; angles 0 = hanging down, + = forward.
const POSE0 = () => ({ th: [0.04, -0.04], kn: [0.05, 0.05], sh: [0.14, -0.1], el: [0.18, 0.2], lean: 0, lift: 0, rot: 0, tilt: 0, bob: 0, sq: 0, air: false, seat: false, finger: false, sobs: 0 });
const breath = (t, k) => Math.sin(t * 3.1 + k);
function stepPh(a, t, D, stride) {   // feet phase from the distance travelled (no sliding); in place: from time
  if (a.to == null || a.t1 == null) return t * (stride > 1 ? 12 : 7);
  const d = Math.abs(actX(a, t) - a.x) / (a.s || 1);
  return (d / (stride * D.h * D.legF)) * Math.PI;
}
const ACTS = {
  idle: (t, u, a, D) => { const P = POSE0(), b = breath(t, D.seed); P.sh = [0.14 + 0.03 * b, -0.1 - 0.03 * b]; P.tilt = 0.03 * Math.sin(t * 1.3 + D.seed); P.bob = 2 * b; return P; },
  walk: (t, u, a, D) => { const P = POSE0(), ph = stepPh(a, t, D, 0.8);
    for (let i = 0; i < 2; i++) { const p = ph + i * Math.PI; P.th[i] = 0.42 * Math.sin(p); P.kn[i] = 0.1 + 0.6 * Math.max(0, -Math.cos(p)); P.sh[i] = -0.45 * Math.sin(p); P.el[i] = 0.3; }
    P.lean = 0.05; P.tilt = 0.03 * Math.sin(ph * 2); return P; },
  run: (t, u, a, D) => { const P = POSE0(), ph = stepPh(a, t, D, 1.4);
    for (let i = 0; i < 2; i++) { const p = ph + i * Math.PI; P.th[i] = 0.78 * Math.sin(p); P.kn[i] = 0.25 + 1.25 * Math.max(0, -Math.cos(p)); P.sh[i] = -0.95 * Math.sin(p); P.el[i] = 1.45; }
    P.lean = 0.22; P.lift = 14 * Math.abs(Math.sin(ph)); P.sq = 0.03 * Math.cos(ph * 2); return P; },
  sit: (t, u, a, D) => { const P = POSE0(), b = breath(t, D.seed); P.th = [1.45, 1.38]; P.kn = [1.48, 1.4]; P.sh = [0.55, 0.45]; P.el = [0.75, 0.85]; P.lean = 0.06 + 0.01 * b; P.bob = 1.5 * b; P.seat = true; return P; },
  fall: (t, u, a, D) => { const P = POSE0(), k = EZ.i2(seg(u, 0.12, 0.55)), land = u > 0.55 ? Math.exp(-(u - 0.55) * 7) * Math.sin((u - 0.55) * 26) * 0.07 : 0;
    P.lean = 0.25 * (1 - k) * seg(u, 0, 0.12) * 4; P.rot = -1.45 * k + land; P.sh = [lerp(0.2, 2.6, k) + Math.sin(t * 22) * 0.3 * (1 - seg(u, 0.5, 0.8)), lerp(0, 2.3, k)]; P.el = [0.6, 0.8];
    P.th = [0.6 * k, 0.95 * k]; P.kn = [0.5 * k, 0.2]; P.air = true; return P; },
  lying: (t, u, a, D) => { const P = POSE0(), b = breath(t, D.seed); P.rot = -1.45; P.sh = [2.3 + 0.04 * b, 1.0]; P.el = [0.4, 0.5]; P.th = [0.3, 0.1]; P.kn = [0.6, 0.1]; P.air = true; P.bob = b * 2; return P; },
  getup: (t, u, a, D) => { const P = POSE0(), k = EZ.back(seg(u, 0.1, 0.85)), mid = Math.sin(clamp(seg(u, 0.1, 0.85)) * Math.PI);
    P.rot = -1.45 * (1 - k); P.kn = [1.1 * mid, 0.9 * mid]; P.th = [0.9 * mid, 0.6 * mid]; P.sh = [lerp(2.3, 0.2, k), lerp(1, 1.2, mid)]; P.el = [0.5, 0.6]; P.air = true; P.lean = 0.2 * mid; return P; },
  talk: (t, u, a, D) => { const P = ACTS.idle(t, u, a, D); P.sh[1] = 0.55 + 0.35 * Math.sin(t * 4.6 + D.seed); P.el[1] = 0.95 + 0.25 * Math.sin(t * 3.3); P.tilt = 0.05 * Math.sin(t * 6.5); P.talk = true; return P; },
  point: (t, u, a, D) => { const P = ACTS.idle(t, u, a, D), k = EZ.back(seg(u, 0.12, 0.42)); P.sh[1] = lerp(-0.35, 1.62, k) + 0.02 * Math.sin(t * 9); P.el[1] = lerp(0.6, 0, k); P.lean = 0.08 * k; P.finger = k > 0.5; return P; },
  wave: (t, u, a, D) => { const P = ACTS.idle(t, u, a, D), k = EZ.back(seg(u, 0, 0.3)); P.sh[1] = lerp(0, 2.75, k); P.el[1] = (0.35 + 0.55 * Math.sin(t * 11)) * k; P.tilt = 0.06 * Math.sin(t * 5.5); return P; },
  cheer: (t, u, a, D) => { const P = POSE0(), h = Math.abs(Math.sin(t * 6.5)); P.sh = [2.75 + 0.12 * Math.sin(t * 13), 2.65 + 0.12 * Math.sin(t * 13 + 1)]; P.el = [0.25, 0.3]; P.lift = 34 * h; P.kn = [0.5 * (1 - h), 0.5 * (1 - h)]; P.th = [0.25 * (1 - h), 0.2 * (1 - h)]; P.sq = 0.05 * (h - 0.5); P.air = true; return P; },
  hug: (t, u, a, D) => { const P = ACTS.idle(t, u, a, D), k = EZ.o3(seg(u, 0, 0.4)); P.sh = [1.4 * k, 1.5 * k]; P.el = [1.15 * k, 1.05 * k]; P.lean = 0.18 * k + 0.02 * Math.sin(t * 2); P.tilt = 0.18 * k; return P; },
  hand: (t, u, a, D) => { const P = ACTS.idle(t, u, a, D); P.hand = true; return P; },
  reach: (t, u, a, D) => { const P = ACTS.idle(t, u, a, D), k = EZ.back(seg(u, 0.05, 0.35)); P.sh[1] = lerp(0.2, 2.25, k) + 0.05 * Math.sin(t * 8); P.el[1] = 0.12; P.sh[0] = 0.6 * k; P.lift = 8 * k; P.lean = 0.05; P.air = true; return P; },
  cry: (t, u, a, D) => { const P = ACTS.idle(t, u, a, D), s = Math.sin(t * 9); P.lean = 0.14; P.tilt = 0.2 + 0.03 * s; P.sh = [1.15, 1.25]; P.el = [1.85, 1.75]; P.bob = 3 * s; P.sobs = 1; return P; },
  stomp: (t, u, a, D) => { const P = POSE0(); for (let i = 0; i < 2; i++) { const s = Math.max(0, Math.sin(t * 8 + i * Math.PI)); P.kn[i] = 1.1 * s; P.th[i] = 0.55 * s; } P.sh = [-0.35, -0.3]; P.el = [0.3, 0.3]; P.lean = 0.04; P.tilt = -0.05; P.sq = 0.03 * Math.sin(t * 16); return P; },
  laugh: (t, u, a, D) => { const P = POSE0(), s = Math.sin(t * 24); P.lean = -0.14 + 0.02 * s; P.tilt = -0.12; P.sh = [0.6, 0.7]; P.el = [1.55, 1.6]; P.bob = 3 * s; P.sq = 0.02 * s; return P; },
  scared: (t, u, a, D) => { const P = POSE0(), tr = Math.sin(t * 40); P.th = [0.3, 0.25]; P.kn = [0.55, 0.5]; P.sh = [1.55, 1.45]; P.el = [1.2, 1.25]; P.lean = -0.08 + 0.012 * tr; P.tilt = -0.06; P.bob = tr; return P; },
  startle: (t, u, a, D) => { const P = POSE0(), h = Math.sin(Math.PI * seg(u, 0, 0.32)); P.lift = 34 * h; P.sh = [lerp(0.2, 1.3, EZ.back(seg(u, 0, 0.25))), lerp(0.2, 1.4, EZ.back(seg(u, 0, 0.25)))]; P.el = [0.7, 0.6]; P.lean = -0.1; P.sq = 0.06 * h; P.air = true; return P; },
  jump: (t, u, a, D) => { const P = POSE0(), c = (u * 1.4) % 1, h = Math.sin(Math.PI * clamp((c - 0.15) / 0.7)), crouch = c < 0.15 ? Math.sin(c / 0.15 * Math.PI) : 0;
    P.lift = 90 * h; P.kn = [0.9 * crouch + 0.4 * h, 0.9 * crouch + 0.5 * h]; P.th = [0.5 * crouch + 0.3 * h, 0.5 * crouch + 0.2 * h]; P.sh = [lerp(-0.4, 2.6, h), lerp(-0.4, 2.5, h)]; P.sq = 0.08 * h - 0.08 * crouch; P.air = true; return P; },
};
const ARM_ONLY = ['talk', 'point', 'wave', 'hand', 'reach', 'cheer', 'hug', 'cry', 'laugh'];
function poseOne(name, t, u, a, D) {
  const [base, ...more] = name.split('+'), P = (ACTS[base] || ACTS.idle)(t, u, a, D);
  for (const m of more) { const Q = (ACTS[m] || ACTS.idle)(t, u, a, D); P.sh = Q.sh; P.el = Q.el; if (base !== 'sit') P.tilt = Q.tilt; ['talk', 'finger', 'hand', 'sobs'].forEach((k) => { if (Q[k]) P[k] = Q[k]; }); if (!ARM_ONLY.includes(m)) Object.assign(P, Q); }
  return P;
}
const atList = (v, u) => { if (!Array.isArray(v) || !Array.isArray(v[0])) return [v, 0, null, 0]; let i = 0; while (i < v.length - 1 && u >= v[i + 1][0]) i++; return [v[i][1], v[i][0], i ? v[i - 1][1] : null, i ? v[i - 1][0] : 0]; };
const BLEND = ['lean', 'lift', 'rot', 'tilt', 'bob', 'sq'];
function poseAt(a, t) {
  const D = DESIGNS[a.who] || DESIGNS.pip, u = t - (a.t0 || 0), [cur, ts, prev, tp] = atList(a.act || 'idle', u);
  const P = poseOne(cur, t, u - ts, a, D);
  if (prev && u - ts < 0.45) {   // springy blend from the previous act: body first, arms 0.06 s later (overlap), a small overshoot (follow-through)
    const Q = poseOne(prev, t, u - tp, a, D), k = EZ.back(seg(u - ts, 0, 0.3)), ka = EZ.back(seg(u - ts, 0.06, 0.36));
    if (!/fall|getup/.test(cur)) BLEND.forEach((f) => { P[f] = lerp(Q[f], P[f], k); });
    for (const f of ['th', 'kn']) P[f] = P[f].map((v, i) => lerp(Q[f][i], v, k));
    for (const f of ['sh', 'el']) P[f] = P[f].map((v, i) => lerp(Q[f][i], v, ka));
  }
  return P;
}
function actX(a, t) {   // feet x: walks and runs travel from x to `to` over [t0, t1], eased in and out
  if (a.to == null || a.t1 == null) return a.x;
  const k = seg(t, a.t0, a.t1), e = a.ease === false ? k : k * 0.8 + EZ.io(k) * 0.2;
  return lerp(a.x, a.to, e);
}
const actDir = (a) => a.dir ?? (a.to != null && a.to < a.x ? -1 : 1);

// ---- faces
const EXPR = {
  neutral: { mouth: 'flat', brow: 0, bt: 0, eye: 1 },
  happy: { mouth: 'smile', brow: 0.25, bt: 0, eye: 1, cheek: 0.5 },
  content: { mouth: 'smile', brow: 0.15, bt: 0, eye: 'arc', cheek: 0.7 },
  sad: { mouth: 'sad', brow: 0.2, bt: -1, eye: 0.85, tears: true, look: [0.1, 0.7] },
  angry: { mouth: 'grit', brow: -0.2, bt: 1, eye: 0.9, flush: true, vein: true },
  surprised: { mouth: 'o', brow: 1, bt: 0, eye: 1.35, pupil: 0.8 },
  scared: { mouth: 'wavy', brow: 0.8, bt: -1, eye: 1.3, pupil: 0.55, sweat: true },
  laugh: { mouth: 'laugh', brow: 0.4, bt: 0, eye: 'arc', cheek: 0.8 },
};
function face(D, R, hy, ex, t, o) {
  const E = EXPR[ex] || EXPR.happy, k = D.seed, e = R * 0.18, ey = hy - R * 0.05, xs = [-R * 0.3, R * 0.42], look = o.look || E.look || [0.35, 0.05];
  const blink = E.eye !== 'arc' && ((t + k * 0.37) % 3.1) > 2.98;
  xs.forEach((x, i) => {
    if (E.eye === 'arc') ink(splineP([[x - e, ey + 3], [x, ey - e * 0.9], [x + e, ey + 3]]), { w: 5, seed: k + 61 + i, dbl: false });
    else if (blink) ink([[x - e, ey], [x + e, ey]], { w: 5, seed: k + 61 + i, dbl: false });
    else { const r = e * E.eye; fillLoose(ellP(x, ey, r, r * 1.15, 16), { c: PAL.white, hatch: false, off: [0, 0], a: 1, seed: k + 7 }); ink(ellP(x, ey, r, r * 1.15, 16), { w: 4, seed: k + 63 + i, dbl: false });
      ctx.fillStyle = PAL.ink; ctx.beginPath(); ctx.arc(x + look[0] * r * 0.45, ey + look[1] * r * 0.45, r * 0.52 * (E.pupil || 1), 0, TAU); ctx.fill(); }
    const s = i ? 1 : -1, by = ey - e * 1.3 - 8 - E.brow * 12;   // brow: inner end down for anger (bt 1), up for sadness / fear (bt -1)
    ink([[x - s * e * 1.1, by - (E.bt || 0) * -9], [x + s * e * 1.1, by + (E.bt || 0) * -9 * 0 - (E.bt || 0) * 4]], { w: 5, seed: k + 65 + i, dbl: false });
  });
  if (E.cheek) [xs[0] - 6, xs[1] + 8].forEach((x, i) => ink(ellP(x, ey + R * 0.4, R * 0.17, R * 0.1, 12), { c: PAL.coral, w: 7, seed: k + 58 + i, a: 0.45 * E.cheek, dbl: false }));
  if (E.flush) fillLoose(ellP(R * 0.06, hy + R * 0.12, R * 0.78, R * 0.42, 18), { c: PAL.coral, hatch: false, off: [0, 0], a: 0.28, seed: k + 3, base: false });
  if (E.vein) { const vx = -R * 0.62, vy = hy - R * 0.62, p = 1 + 0.15 * Math.sin(t * 14); [[1, 1], [-1, 1], [1, -1], [-1, -1]].forEach(([a, b], i) => ink(splineP([[vx + a * 6 * p, vy + b * 16 * p], [vx + a * 6 * p, vy + b * 6 * p], [vx + a * 16 * p, vy + b * 6 * p]]), { c: PAL.coral, w: 6, seed: k + 90 + i, dbl: false })); }
  // mouth: talking cycles 4 shapes from noise (closed · A · O · E), else the expression's mouth
  const mx = R * 0.1, my = hy + R * 0.5, mw = R * 0.32;
  let m = E.mouth; if (o.talk) { const q = Math.floor(nz(t * 9 + k) * 4.4 + Math.sin(t * 23) * 0.4); m = ['flat', 'tA', 'tO', 'tE', 'tA'][clamp(q, 0, 4)]; }
  const fillM = (pts, c = PAL.coral) => { fillLoose(pts, { c, hatch: false, off: [0, 0], a: 1, seed: k + 3 }); ink(pts, { w: 5, seed: k + 71, dbl: false }); };
  if (m === 'smile') ink(splineP([[mx - mw, my - 4], [mx, my + mw * 0.55], [mx + mw, my - 6]]), { w: 6, seed: k + 76, dbl: false });
  else if (m === 'sad') ink(splineP([[mx - mw, my + 8], [mx, my - mw * 0.35], [mx + mw, my + 8]]), { w: 6, seed: k + 75, dbl: false });
  else if (m === 'flat') ink([[mx - mw * 0.7, my + 2], [mx + mw * 0.7, my]], { w: 6, seed: k + 74, dbl: false });
  else if (m === 'o' || m === 'tO') fillM(ellP(mx, my + 4, mw * 0.45, mw * (m === 'o' ? 0.6 : 0.45), 14));
  else if (m === 'tA') fillM(ellP(mx, my + 4, mw * 0.65, mw * 0.32, 14));
  else if (m === 'tE') fillM(ellP(mx, my + 2, mw * 0.8, mw * 0.18, 14));
  else if (m === 'grit') { const r = rectP(mx - mw * 0.8, my - 6, mw * 1.6, mw * 0.55); fillM(r, PAL.white); ink([[mx - mw * 0.8, my - 6 + mw * 0.27], [mx + mw * 0.8, my - 6 + mw * 0.27]], { w: 3, seed: k + 77, dbl: false }); }
  else if (m === 'wavy') ink([[mx - mw, my + 4], [mx - mw * 0.5, my - 4], [mx, my + 4], [mx + mw * 0.5, my - 4], [mx + mw, my + 4]], { w: 5, seed: k + 78, dbl: false, amp: 1 });
  else if (m === 'laugh') fillM(splineP([[mx - mw, my - 6], [mx + mw, my - 6], [mx + mw * 0.6, my + mw * 0.7], [mx - mw * 0.6, my + mw * 0.7], [mx - mw, my - 6]], 4));
  if (E.tears) xs.forEach((x, i) => {   // tears: a wet streak and drops that run down and fall
    ink([[x + 2, ey + e], [x + 4, ey + R * 0.55]], { c: '#5FA8E0', w: 7, seed: k + 80 + i, dbl: false, a: 0.85 });
    for (let j = 0; j < 2; j++) { const v = ((t * 1.3 + j * 0.5 + i * 0.27) % 1), dy = ey + R * 0.4 + v * R * 1.1; fillLoose(splineP([[x + 4, dy - 14], [x + 12, dy + 2], [x + 4, dy + 10], [x - 4, dy + 2], [x + 4, dy - 14]], 3), { c: '#7CC0F0', hatch: false, off: [0, 0], a: 1 - v * 0.6, seed: j }); }
  });
  if (E.sweat) { const v = (t * 0.8) % 1; fillLoose(splineP([[R * 0.85, hy - R * 0.5 + v * 30], [R * 0.95, hy - R * 0.25 + v * 30], [R * 0.85, hy - R * 0.15 + v * 30], [R * 0.75, hy - R * 0.25 + v * 30], [R * 0.85, hy - R * 0.5 + v * 30]], 3), { c: '#9AD3F5', hatch: false, off: [0, 0], a: 1, seed: 5 }); }
}

// ---- props a hand can hold (drawn at the hand, upright; text never mirrors)
function heldProp(kind, face, t, push = 0) {   // push: extra forward offset so a sheet clears the head (bodyDraw computes it)
  if (typeof kind === 'function') return kind(face, t);
  ctx.save(); ctx.scale(face, 1);   // undo the figure's mirror so signs read
  if (kind.startsWith('sign:')) {   // a sheet held up beside the head: one big word, a doodle of the thing
    const txt = kind.slice(5), w = 170, h = 210, sw = Math.sin(t * 3) * 0.04; ctx.rotate((-0.06 + sw) * face); ctx.translate(face * (w / 2 - 24 + push), 0);   // held at its lower corner, the sheet on the front side: never over the face
    shape(rectP(-w / 2, -h + 40, w, h), { c: PAL.white, hatch: false, seed: 701, w: 6, off: [5, 5] }); ctx.translate(-10 * face, 50);
    ctx.font = `700 ${txt.length > 6 ? 46 : 58}px ${HAND}`; ctx.fillStyle = PAL.coral; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    txt.split(' ').slice(0, 2).forEach((l, i, A) => ctx.fillText(l, 10 * face, -h + 40 + i * 48 + (A.length === 1 ? 20 : 0)));
    ctx.save(); ctx.translate(10 * face, -46); ctx.scale(0.42, 0.42); dotDraw({ x: -10, y: 50, s: 1, face: 1, sit: true }); ctx.restore();
  } else if (kind === 'lantern') {
    const sw = Math.sin(t * 2.4) * 0.12; ctx.rotate(sw); glow(0, 70, 120 + Math.sin(t * 7) * 6, '255,214,140', 0.45);   // 12-13: a big bright glow drawn over the holder made Nana a ghost; the set light does the rest
    ink([[0, 0], [0, 26]], { w: 5, seed: 711, dbl: false }); shape(rectP(-30, 26, 60, 86), { c: PAL.glow, seed: 712, hc: PAL.mustard, w: 6 });
    shape(rectP(-38, 18, 76, 14), { c: PAL.ink, seed: 713, hatch: false, w: 4 }); fillLoose(ellP(0, 70, 12, 20, 12), { c: PAL.mustard, hatch: false, off: [0, 0], a: 1, seed: 714 });
  } else if (kind === 'cat') { ctx.save(); ctx.translate(-20, 60); ctx.scale(0.62, 0.62); dotDraw({ x: 0, y: 0, s: 1, face: 1, look: [0.6, -0.2], mouth: true }); ctx.restore(); }
  else if (kind === 'cane') { ink(splineP([[0, -6], [0, 200]]), { w: 10, seed: 721, dbl: false, c: '#8B5A3C' }); ink(splineP([[0, -6], [-10, -26], [-30, -22], [-34, -8]]), { w: 10, seed: 722, dbl: false, c: '#8B5A3C' }); }
  else if (kind === 'bag') { shape(rectP(-44, 30, 88, 96), { c: '#D9A473', seed: 731, hc: '#9C6A44', w: 5 }); ink(splineP([[-24, 30], [0, 0], [24, 30]]), { w: 5, seed: 732, dbl: false }); fillLoose(ellP(-10, 24, 26, 16, 12), { c: '#E8B36A', hatch: true, seed: 733 }); }
  else if (kind === 'cup') { shape(rectP(-22, -34, 44, 46), { c: PAL.white, seed: 741, hatch: false, w: 5 }); ink(ellP(28, -12, 12, 12, 12), { w: 5, seed: 742, dbl: false }); ink(splineP([[-6, -44], [0, -64 + Math.sin(t * 4) * 4], [6, -80]]), { c: PAL.faint, w: 4, seed: 743, dbl: false }); }
  else if (kind === 'flower') { ink([[0, 10], [0, -90]], { w: 5, seed: 751, dbl: false, c: PAL.teal }); for (let i = 0; i < 5; i++) { const q = i / 5 * TAU + t * 0.5; fillLoose(ellP(Math.cos(q) * 16, -90 + Math.sin(q) * 16, 12, 12, 10), { c: PAL.coral, hatch: false, off: [2, 2], seed: i }); } }
  else if (kind === 'balloon') { const bx = Math.sin(t * 1.7) * 14; ink(splineP([[0, 0], [bx * 0.5, -120], [bx, -230]]), { w: 3, seed: 761, dbl: false }); shape(ellP(bx, -300, 58, 72, 24), { c: PAL.coral, seed: 762, hc: PAL.mustard, w: 6 }); }
  ctx.restore();
}

// ---- the body
function limb(p0, a, b, L1, L2, w, c, seed) {   // two-segment limb: angle a from straight down (+ forward), bend b at the middle joint
  const j = [p0[0] + Math.sin(a) * L1, p0[1] + Math.cos(a) * L1], e = [j[0] + Math.sin(a + b) * L2, j[1] + Math.cos(a + b) * L2];
  ink(splineP([p0, [(p0[0] + j[0]) / 2, (p0[1] + j[1]) / 2], j, [(j[0] + e[0]) / 2, (j[1] + e[1]) / 2], e], 3), { w, seed, dbl: false, c });
  return [j, e];
}
function legEnds(D, P) {   // feet y for the ground lock, from the hip at y 0
  const L = D.h * D.legF / 2;
  return [0, 1].map((i) => Math.cos(P.th[i]) * L + Math.cos(P.th[i] - P.kn[i]) * L);
}
function actor(a, t = TT) {
  const D = DESIGNS[a.who] || DESIGNS.pip, kind = a.track === false ? null : a.track || 'hero';
  const draw = () => (D.cat ? catDraw(a, t, D) : bodyDraw(a, t, D));
  if (a.noMeasure || !kind) unmeasured(draw); else pipFig(kind, draw, a.name || a.who);
}
function bodyDraw(a, t, D) {
  const P = poseAt(a, t), Pl = poseAt(a, t - 0.12), dir = actDir(a), s = a.s || 1, x = actX(a, t), y = a.y ?? FLOOR;
  const legL = D.h * D.legF, L = legL / 2, T = D.h * D.torsoF, R = D.headR, sw = R * 0.62, A = D.h * (D.legF > 0.3 ? 0.15 : 0.13);
  const lag = (P.lean - Pl.lean) * 2 + (P.lift - Pl.lift) * 0.02 + (actX(a, t) - actX(a, t - 0.12)) * -0.01 * dir;   // follow-through for hair / scarf / skirt
  const ends = legEnds(D, P), hipY = -(P.seat ? Math.max(...ends) : Math.max(...ends)) - P.lift + P.bob * 0.3;
  const name = a.name || a.who;
  ctx.save(); ctx.translate(x, y); ctx.scale(dir * s, s);
  // contact shadow, always on the ground (smaller in the air, stretched when lying)
  const lieK = clamp(-P.rot / 1.45);
  unmeasured(() => fillLoose(ellP(-lieK * D.h * 0.5, 4, (D.h * 0.24 + lieK * D.h * 0.32) * (1 - P.lift / 400), 13, 20), { c: PAL.pencil, seed: D.seed + 3, hatch: false, off: [0, 0], a: 0.42, base: false }));
  if (P.seat) shape(rectP(-L * 0.9, hipY + 6, L * 1.6, -hipY - 6), { c: '#C98F5E', seed: D.seed + 4, hatch: true, hc: '#9C6A44', w: 5 });   // a stool under the seat
  ctx.translate(0, lieK * 34); ctx.rotate(P.rot);
  ctx.scale(1 - P.sq * 0.5, 1 + P.sq);
  const hip = [0, hipY];
  // back arm first (behind the body)
  ctx.save(); ctx.translate(hip[0], hip[1]); ctx.rotate(P.lean);
  const shL = [-sw * 0.6, -T + 12], shR = [sw * 0.75, -T + 12];
  const armAng = (i) => {
    if (P.hand && i === 1 && a.partnerX != null) {   // hold hands: reach for the point between the two figures, at hip height
      const tx = ((a.partnerX + x) / 2 - x) * dir / s, v = [tx - shR[0], -T * 0.2 - shR[1]];
      return [Math.atan2(v[0], v[1]), 0.12, 1];
    }
    return [P.sh[i], P.el[i], i];
  };
  const [aL, eL] = armAng(0), [aR, eR, which] = armAng(1);
  ctx.restore();
  // legs
  for (let i = 0; i < 2; i++) {
    const hp = [hip[0] + (i ? 1 : -1) * R * 0.25, hip[1]], [, ft] = limb(hp, P.th[i], -P.kn[i], L, L, D.legF > 0.3 ? 12 : 9, D.legC || PAL.ink, D.seed + 11 + i);
    shape(ellP(ft[0] + 12, ft[1] - 3, 16, 9, 14), { c: PAL.ink, hatch: false, off: [0, 0], seed: D.seed + 13 + i, w: 5 });
  }
  ctx.save(); ctx.translate(hip[0], hip[1]); ctx.rotate(P.lean);
  const hand = (p, i) => { ink(ellP(p[0], p[1], 9, 9, 12), { w: 5, seed: D.seed + 33 + i, dbl: false }); };
  const armBack = () => { const [, h] = limb(shL, aL, eL, A, A, 9, PAL.ink, D.seed + 31); hand(h, 0); return h; };
  const hL = which === 0 ? null : armBack();
  // skirt / dress (trails the legs), torso bean, apron, shawl
  if (D.dress) { const sk = lag * 20; shape(splineP([[-sw * 0.9, -T * 0.45], [sw * 0.9, -T * 0.45], [sw * 1.25 + sk, L * 0.9], [-sw * 1.2 + sk, L * 0.95], [-sw * 0.9, -T * 0.45]], 4), { c: D.dress, seed: D.seed + 20, hc: D.hc, w: 6 }); }
  const bw = sw * 1.15, body = splineP([[-bw * 0.85, -T], [bw * 0.85, -T - 2], [bw * 1.1, -T * 0.5], [bw * 0.8, 0], [-bw * 0.8, 0], [-bw * 1.1, -T * 0.5], [-bw * 0.85, -T]], 6);
  shape(body, { c: D.top, seed: D.seed + 21, hc: D.hc, w: 6 });
  if (D.apron) shape(splineP([[-bw * 0.5, -T * 0.62], [bw * 0.55, -T * 0.62], [bw * 0.75, L * 0.6], [-bw * 0.7, L * 0.6], [-bw * 0.5, -T * 0.62]], 3), { c: D.apron, seed: D.seed + 22, hatch: false, w: 5 });
  else if (!D.dress) ink([[-bw, -T * 0.45], [bw, -T * 0.45]], { c: PAL.white, w: 6, seed: D.seed + 23, a: 0.8, dbl: false });
  if (D.shawl) shape(splineP([[-bw * 0.95, -T + 4], [bw * 0.95, -T + 2], [bw * 0.4, -T * 0.55], [0, -T * 0.42], [-bw * 0.5, -T * 0.6], [-bw * 0.95, -T + 4]], 4), { c: D.shawl, seed: D.seed + 24, hc: PAL.mustard, w: 5 });
  if (D.scarf) { const fl = Math.sin(t * 5) * 8 + lag * 40, tail = splineP([[-R * 0.4, -T - 8], [-R * 0.95, -T + fl * 0.4], [-R * 1.45, -T + 18 + fl], [-R * 1.9, -T + 8 + fl * 0.5]], 6);
    ink(tail, { c: D.scarf, w: 16, seed: D.seed + 41, dbl: false }); ink(tail, { w: 3.5, seed: D.seed + 42, dbl: false, a: 0.8 }); shape(rectP(-R * 0.62, -T - 18, R * 1.25, 24), { c: D.scarf, seed: D.seed + 43, hc: PAL.coral, w: 5 }); }
  // head (tilts on the neck; hair trails the motion)
  ctx.save(); ctx.translate(0, -T - 4); ctx.rotate(P.tilt + (P.talk ? 0.04 * Math.sin(t * 7) : 0));
  const hy = -R * 0.92, ex = atList(a.ex || 'happy', t - (a.t0 || 0))[0], talking = a.talk === true || (Array.isArray(a.talk) && t - a.t0 >= a.talk[0] && t - a.t0 < a.talk[1]) || P.talk;
  if (typeof track === 'function' && !a.noMeasure && (a.track || 'hero') === 'hero') track('face', -R - 4, hy - R - 6, R + 4, hy + R + 4);
  ACTOR_AT[name] = ACTOR_AT[name] || {}; ACTOR_AT[name].head = _toW(0, hy); ACTOR_AT[name].top = _toW(0, hy - R - 30);
  const hs = lag * 30;
  if (D.hair === 'bob' && !a.back) shape(splineP([[-R * 1.12, hy + R * 0.7 + hs * 0.3], [-R * 1.15, hy - R * 0.4], [0, hy - R * 1.2], [R * 1.1, hy - R * 0.4], [R * 1.05 + hs * 0.2, hy + R * (D.hair === 'bob' ? 0.55 : 0.2)], [-R * 1.12, hy + R * 0.7 + hs * 0.3]], 5), { c: D.hairC, seed: D.seed + 50, hatch: true, hc: PAL.ink, w: 5 });
  if (D.hair === 'bun') shape(ellP(-R * 0.55 + hs * 0.2, hy - R * 0.95, R * 0.42, R * 0.38, 18), { c: D.hairC, seed: D.seed + 49, hatch: true, hc: PAL.faint, w: 5 });
  if (!a.back) {
    shape(ellP(0, hy, R, R * 0.95, 34), { c: D.skin, seed: D.seed + 51, w: 6, off: [5, 4], hatch: false });
    if (D.hair === 'tuft') for (let k = 0; k < 3; k++) ink(splineP([[-6 + k * 14, hy - R * 0.92], [-12 + k * 20 + Math.sin(t * 4 + k) * 4 + hs, hy - R * 1.37 - k * 2], [-2 + k * 22 + hs * 1.4, hy - R * 1.5 + (k === 1 ? -8 : 0)]]), { w: 6, seed: D.seed + 55 + k, dbl: false });
    if (D.hair === 'short') shape(splineP([[-R * 1.02, hy - R * 0.05], [-R * 0.9, hy - R * 0.75], [0, hy - R * 1.05], [R * 0.85, hy - R * 0.7], [R * 0.7, hy - R * 0.45], [0, hy - R * 0.6], [-R * 0.6, hy - R * 0.35], [-R * 1.02, hy - R * 0.05]], 4), { c: D.hairC, seed: D.seed + 52, hatch: false, w: 5 });
    if (D.hair === 'bob') shape(splineP([[-R * 1.0, hy - R * 0.15], [-R * 0.7, hy - R * 0.9], [R * 0.2, hy - R * 1.02], [R * 0.95, hy - R * 0.5], [R * 0.6, hy - R * 0.55], [-R * 0.2, hy - R * 0.5], [-R * 1.0, hy - R * 0.15]], 4), { c: D.hairC, seed: D.seed + 53, hatch: false, w: 5 });
    if (D.hair === 'bun') shape(splineP([[-R * 1.0, hy - R * 0.1], [-R * 0.75, hy - R * 0.85], [R * 0.25, hy - R * 1.0], [R * 0.95, hy - R * 0.45], [R * 0.3, hy - R * 0.6], [-R * 0.5, hy - R * 0.5], [-R * 1.0, hy - R * 0.1]], 4), { c: D.hairC, seed: D.seed + 54, hatch: false, w: 5 });
    if (D.beard) shape(splineP([[-R * 0.85, hy + R * 0.15], [-R * 0.55, hy + R * 0.85], [R * 0.1, hy + R * 1.05], [R * 0.8, hy + R * 0.7], [R * 0.95, hy + R * 0.15], [R * 0.45, hy + R * 0.72], [-R * 0.3, hy + R * 0.75], [-R * 0.85, hy + R * 0.15]], 4), { c: '#5A3A2A', seed: D.seed + 56, hatch: true, hc: PAL.ink, w: 5 });
    face(D, R, hy, ex, t, { talk: talking, look: a.look });
    if (D.glasses) { [-R * 0.3, R * 0.42].forEach((gx, i) => ink(ellP(gx, hy - R * 0.05, R * 0.27, R * 0.25, 16), { w: 4, seed: D.seed + 66 + i, dbl: false })); ink([[-R * 0.03, hy - R * 0.08], [R * 0.15, hy - R * 0.08]], { w: 4, seed: D.seed + 68, dbl: false }); }
  } else backHead(D, R, hy, hs, t);   // 12-11 art director: a back view keeps the real head (skin, ears, hair strands), never a black dome
  ctx.restore();
  // front arm last (over the body: hugs, pointing, hands to the face)
  const armFront = () => { const [, h] = limb(shR, aR, eR, A, A, 9, PAL.ink, D.seed + 32); hand(h, 1);
    if (P.finger) ink([[h[0], h[1]], [h[0] + Math.sin(aR + eR) * 26, h[1] + Math.cos(aR + eR) * 26]], { w: 7, seed: D.seed + 35, dbl: false });
    return h; };
  const hR = armFront(), hL2 = hL || (which === 0 ? (() => { const [, h] = limb(shL, aR, eR, A, A, 9, PAL.ink, D.seed + 31); hand(h, 0); return h; })() : null);
  ACTOR_AT[name].hand = _toW(hR[0], hR[1]); ACTOR_AT[name].handL = hL2 ? _toW(hL2[0], hL2[1]) : ACTOR_AT[name].hand;
  if (a.hold) { ctx.save(); ctx.translate(hR[0], hR[1]); ctx.rotate(-P.lean); heldProp(a.hold, dir, t, typeof a.hold === 'string' && a.hold.startsWith('sign:') ? Math.max(0, R + 14 - (hR[0] - 24)) : 0); ctx.restore(); }   // a low hand (walk) pushes the sheet past the face (12-13: LOST CAT covered Pip's face at dusk)
  ctx.restore(); ctx.restore();
  ACTOR_AT[name].feet = [x, y];
}
// back view of a head (over-the-shoulder listeners): the same skin, the same hair design seen from behind, hatched like the front,
// so the character reads as the same person in every shot. Only the face is hidden.
function backHead(D, R, hy, hs, t) {
  [-1, 1].forEach((sd, i) => shape(ellP(sd * R * 0.98, hy + R * 0.08, R * 0.2, R * 0.27, 12), { c: D.skin, seed: D.seed + 70 + i, hatch: false, w: 5 }));   // ears
  shape(ellP(0, hy, R, R * 0.95, 34), { c: D.skin, seed: D.seed + 51, w: 6, off: [5, 4], hatch: true, hc: PAL.coral });
  if (D.hair === 'tuft') {
    for (let k = 0; k < 3; k++) ink(splineP([[-6 + k * 14, hy - R * 0.92], [-12 + k * 20 + Math.sin(t * 4 + k) * 4 + hs, hy - R * 1.37 - k * 2], [-2 + k * 22 + hs * 1.4, hy - R * 1.5 + (k === 1 ? -8 : 0)]]), { w: 6, seed: D.seed + 55 + k, dbl: false });
    ink(splineP([[-R * 0.25, hy - R * 0.55], [0, hy - R * 0.3], [R * 0.2, hy - R * 0.5]]), { w: 4, seed: D.seed + 75, dbl: false, a: 0.7 });   // crown whorl
  } else if (D.hair === 'short') {
    // short hair from behind: a cap over the crown only (the skin of the neck and the ears stay visible below a ragged hairline),
    // dark brown marker with light strands, so it reads as hair on a head, never a flat black dome
    shape(splineP([[-R * 0.98, hy - R * 0.12], [-R * 0.92, hy - R * 0.72], [0, hy - R * 1.03], [R * 0.92, hy - R * 0.72], [R * 0.98, hy - R * 0.12], [R * 0.55, hy - R * 0.02], [R * 0.25, hy - R * 0.16], [-R * 0.1, hy - R * 0.02], [-R * 0.45, hy - R * 0.16], [-R * 0.98, hy - R * 0.12]], 4), { c: D.hairC === PAL.ink ? '#4A3328' : D.hairC, seed: D.seed + 52, hatch: true, hc: PAL.faint, w: 5 });
    ink(splineP([[-R * 0.3, hy + R * 0.55], [0, hy + R * 0.62], [R * 0.3, hy + R * 0.55]]), { w: 3.5, seed: D.seed + 74, dbl: false, a: 0.55 });   // nape crease
  } else if (D.hair === 'bob' || D.hair === 'bun') {
    if (D.hair === 'bun') shape(ellP(hs * 0.2, hy - R * 0.95, R * 0.42, R * 0.36, 18), { c: D.hairC, seed: D.seed + 49, hatch: true, hc: PAL.pencil, w: 5 });
    shape(splineP([[-R * 1.1, hy + R * 0.6 + hs * 0.3], [-R * 1.08, hy - R * 0.5], [0, hy - R * 1.08], [R * 1.08, hy - R * 0.5], [R * 1.08 + hs * 0.2, hy + R * (D.hair === 'bob' ? 0.6 : 0.15)], [0, hy + R * (D.hair === 'bob' ? 0.72 : 0.3)], [-R * 1.1, hy + R * 0.6 + hs * 0.3]], 5), { c: D.hairC, seed: D.seed + 53, hatch: true, hc: PAL.faint, w: 5 });
  }
  const strandEnd = D.hair === 'short' ? -0.1 : 0.25;
  for (let k = 0; k < 4; k++) if (D.hair !== 'tuft') ink(splineP([[-R * 0.5 + k * R * 0.33, hy - R * 0.85], [-R * 0.55 + k * R * 0.36, hy - R * 0.45], [-R * 0.6 + k * R * 0.4, hy + R * strandEnd]]), { c: D.hairC === PAL.ink ? PAL.faint : PAL.pencil, w: 3, seed: D.seed + 76 + k, dbl: false, a: 0.6 });   // hair strands
}
// the cat as an actor: sit · walk · run · jump (an arc with squash and stretch) · sleep (curled, breathing, a z rising)
function catDraw(a, t, D) {
  const u = t - (a.t0 || 0), act = atList(a.act || 'sit', u)[0], dir = actDir(a), s = (a.s || 1) * 0.9, x = actX(a, t), y = a.y ?? FLOOR, name = a.name || 'dot';
  ACTOR_AT[name] = { feet: [x, y], head: [x + dir * 60 * s, y - 92 * s], hand: [x, y - 60 * s], handL: [x, y - 60 * s], top: [x, y - 160 * s] };
  if (act === 'sleep') {
    ctx.save(); ctx.translate(x, y); ctx.scale(dir * s, s); const b = Math.sin(t * 2.4) * 3;
    unmeasured(() => fillLoose(ellP(0, 4, 90, 13, 20), { c: PAL.pencil, hatch: false, off: [0, 0], a: 0.42, base: false, seed: 3 }));
    shape(splineP([[-80, -4], [-78, -60 - b], [0, -84 - b], [70, -56 - b], [80, -4], [-80, -4]], 5), { c: PAL.white, seed: D.seed + 1, hc: PAL.paperD, w: 5 });
    ink(splineP([[-80, -10], [-40, 8], [40, 6], [70, -14]]), { w: 9, seed: D.seed + 2, dbl: false });   // tail around
    shape(ellP(46, -40 - b, 34, 28, 20), { c: PAL.white, seed: D.seed + 3, hatch: false, w: 5 });
    ink([[22, -60 - b], [26, -88 - b], [40, -66 - b]], { w: 5, seed: D.seed + 4, dbl: false }); ink([[52, -66 - b], [66, -90 - b], [72, -58 - b]], { w: 5, seed: D.seed + 5, dbl: false });
    ink(splineP([[34, -40 - b], [40, -35 - b], [46, -40 - b]]), { w: 4, seed: D.seed + 6, dbl: false }); ink(splineP([[54, -40 - b], [60, -35 - b], [66, -40 - b]]), { w: 4, seed: D.seed + 7, dbl: false });
    ctx.restore();
    const zk = (t * 0.7) % 1; ctx.save(); ctx.translate(x + 60 * s * dir + zk * 40, y - 140 * s - zk * 90); ctx.scale(0.8 + zk * 0.5, 0.8 + zk * 0.5);
    unmeasured(() => ink([[-14, -14], [14, -14], [-14, 14], [14, 14]], { w: 6, seed: 9, dbl: false, a: 1 - zk })); ctx.restore();
    return;
  }
  let lift = 0, rot = 0, sq = 0, ph = 0;
  if (act === 'walk') ph = a.to != null ? Math.abs(x - a.x) / 30 : t * 9;
  if (act === 'run') { ph = a.to != null ? Math.abs(x - a.x) / 26 : t * 16; lift = 14 * Math.abs(Math.sin(ph)); sq = 0.06 * Math.sin(ph * 2); }
  if (act === 'jump') { const k = seg(u, a.jt || 0, (a.jt || 0) + (a.jd || 0.7)); lift = (a.jh || 220) * Math.sin(Math.PI * k); rot = -0.5 * Math.cos(Math.PI * k) * (k > 0 && k < 1 ? 1 : 0); sq = k <= 0 ? -0.12 * Math.sin(Math.PI * seg(u, 0, a.jt || 0)) : k < 1 ? 0.14 * Math.sin(Math.PI * k) : -0.1 * Math.exp(-(u - (a.jt || 0) - (a.jd || 0.7)) * 9); }
  unmeasured(() => { ctx.save(); ctx.translate(x, y); fillLoose(ellP(0, 4, 70 * s * (1 - lift / 600), 12, 20), { c: PAL.pencil, hatch: false, off: [0, 0], a: 0.42, base: false, seed: 3 }); ctx.restore(); });
  ctx.save(); ctx.translate(x, y - lift); ctx.rotate(rot * dir); ctx.scale(1 - sq * 0.6, 1 + sq); ctx.translate(-x, -(y));
  dotDraw({ x, y, s, face: dir, ph, look: a.look || [0.5, -0.1], mouth: /laugh|happy/.test(a.ex || '') });
  ctx.restore();
}
