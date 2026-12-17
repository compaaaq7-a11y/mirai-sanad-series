// =====================================================================
//  characters/cast.js: the story cast of the stick-metaphor look + the acting library. Load after characters/stick.js.
//  Every member is the kit's white round-head stick figure (no outfits, one figure colour); they differ by proportions,
//  white hair shapes and one grey prop, so each reads at phone size. Designs are FIXED: use them as they are in every shot.
//
//    CAST.child   Mia, about 7: big head, short limbs, a small ponytail                       (175 logical px tall)
//    CAST.woman   Mia grown up (or any woman): long ponytail, slim line                         (253)
//    CAST.man     Theo: the tallest, a three-spike tuft                                         (269)
//    CAST.elder   Grandpa Abe: bent back, bald with side hair, round glasses, a grey cane       (238)
//    CAST.pip     the classic one-eyed Pip of the metaphor films (sets/metaphors*.js)          (255)
//
//    actor(c, L, d, gy, o)    draw one cast entry of a shot at local time L of a shot of length d on floor gy; returns its joints
//        c = { who, x: 400 | [x0, x1], dir, act, ex, at, hold, with, says, back, sc }   (engine/story.js builds these from the shot list)
//    ACT.<name>(L, d, c)      the acting library: returns { pose, air, plant, sq, ik, mouth, ex, hx } for local time L
//        idle walk run sit stand fall getup talk point pointup wave hug hands cry laugh scared crouch cheer jump kneel hold give lookup turn sleep
//        act may be a sequence [[0, 'walk'], [0.5, 'scared']]; c.legs: 'kneel' | 'crouch' keeps those legs; c.seat: 62 sits on a seat that high
//    acting(c, L, d)          ACT + overlap/follow-through: the arms trail the body by 0.06 s, forearms and head by 0.12 s,
//                             each eased with a small overshoot, so nothing moves as one stiff cut-out
//    exAt(ex, L)              expression keys: 'happy' or [[0, 'scared'], [1.2, 'happy']]
//    standH(who)              standing height in logical px at sc 1 (the camera frames on it)
// =====================================================================
const CAST = {
  child: { name: 'Mia', sc: 1, dims: { head: 29, torso: 46, neck: 3, arm1: 27, arm2: 25, leg1: 34, leg2: 34, lw: 9 }, base: {}, hair: 'tail-s', breath: 1.3, seed: 11 },
  woman: { name: 'Mia', sc: 1, dims: { head: 23, torso: 76, neck: 5, arm1: 42, arm2: 40, leg1: 63, leg2: 63, lw: 10 }, base: {}, hair: 'tail-l', breath: 1, seed: 21 },
  man:   { name: 'Theo', sc: 1, dims: { head: 24, torso: 84, neck: 5, arm1: 46, arm2: 44, leg1: 66, leg2: 66, lw: 11.5 }, base: {}, hair: 'tuft', breath: 1, seed: 31 },
  elder: { name: 'Abe', sc: 1, dims: { head: 23, torso: 74, neck: 5, arm1: 42, arm2: 40, leg1: 58, leg2: 58, lw: 10 }, base: { lean: 11, tilt: -9, tl1: 7, tl2: -6, tr1: 1, tr2: -6 }, hair: 'side', deco: 'glasses', cane: true, breath: 0.7, seed: 41 },
  pip:   { name: 'Pip', sc: 1, dims: {}, base: {}, hair: null, breath: 1, seed: 3, classic: true },
};
const standH = (who) => { const d = Object.assign({}, FIG, CAST[who].dims); return d.leg1 + d.leg2 + d.torso + d.neck + d.head * 2; };

// ---- hair shapes (white, drawn inside the figure's body pass so the rim light catches them)
const HAIR = {
  'tail-s': (J, s, dir, ph, sw) => hairTail(J, s, dir, ph, sw, 0.55),
  'tail-l': (J, s, dir, ph, sw) => hairTail(J, s, dir, ph, sw, 1),
  tuft: (J, s, dir) => { const r = J.r, h = J.head; ctx.save(); ctx.lineWidth = 5 * s; for (const [a, l] of [[-0.55, 14], [-0.2, 17], [0.15, 13]]) { const ang = -Math.PI / 2 + a * dir, x0 = h[0] + Math.cos(ang) * r * 0.9, y0 = h[1] + Math.sin(ang) * r * 0.9;
    ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x0 + Math.cos(ang - 0.3 * dir) * l * s, y0 + Math.sin(ang - 0.3 * dir) * l * s); ctx.stroke(); } ctx.restore(); },
  side: (J, s, dir) => { const r = J.r, h = J.head; ctx.save(); ctx.lineWidth = 4 * s; ctx.beginPath(); ctx.arc(h[0] - dir * r * 0.15, h[1] + 2 * s, r * 1.12, dir > 0 ? Math.PI * 0.72 : Math.PI * 0.04, dir > 0 ? Math.PI * 0.96 : Math.PI * 0.28); ctx.stroke(); ctx.restore(); },
};
// a ponytail from the back of the head that swings with motion (sw = sway from the act: running swings it more)
function hairTail(J, s, dir, ph, sw, k) {
  const r = J.r, h = J.head, bx = h[0] - dir * r * 0.78, by = h[1] - r * 0.45, len = (k > 0.7 ? 46 : 26) * s, swing = (0.18 + 0.4 * (sw || 0)) * Math.sin(ph * TAU * (sw ? 1.6 : 0.45) + 1);
  const ex = bx - dir * len * (0.55 + 0.2 * swing), ey = by + len * (0.85 - 0.35 * Math.abs(swing)) ;
  ctx.save(); ctx.lineWidth = (k > 0.7 ? 11 : 9) * s; ctx.beginPath(); ctx.moveTo(bx, by); ctx.quadraticCurveTo(bx - dir * len * 0.6, by - 4 * s, ex, ey); ctx.stroke();
  ctx.beginPath(); ctx.arc(bx - dir * 2 * s, by, 7.5 * s * (k > 0.7 ? 1 : 0.85), 0, TAU); ctx.fill(); ctx.restore();   // the tie knot
}
// grey worn/held props
const DECO = {
  glasses: (J, s, dir) => { const fs = J.r / 24 * 1, ex = J.head[0] + dir * 9 * fs, ey = J.head[1] - 3 * fs; ctx.save(); ctx.strokeStyle = '#111'; ctx.lineWidth = 2.4 * fs; ctx.beginPath(); ctx.arc(ex, ey, 8 * fs, 0, TAU); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(ex - dir * 8 * fs, ey); ctx.lineTo(J.head[0] - dir * 12 * fs, ey - 2 * fs); ctx.stroke();
    ctx.strokeStyle = PAL.g2; ctx.lineWidth = 3 * fs; ctx.beginPath(); ctx.moveTo(J.head[0] + dir * 4 * fs, J.head[1] + 9 * fs); ctx.quadraticCurveTo(J.head[0] + dir * 11 * fs, J.head[1] + 5 * fs, J.head[0] + dir * 19 * fs, J.head[1] + 9 * fs); ctx.stroke(); ctx.restore(); },   // + a grey moustache
};
function cane(hand, gy, s, dir, lean = 0) {   // a grey walking stick from the hand to the floor (hook on top)
  ctx.save(); ctx.strokeStyle = PAL.g1; ctx.lineWidth = 6 * s; ctx.lineCap = 'round';
  const fx = hand[0] + dir * (10 + lean) * s; ctx.beginPath(); ctx.moveTo(fx, gy); ctx.lineTo(hand[0] + dir * 2 * s, hand[1] + 4 * s); ctx.quadraticCurveTo(hand[0] - dir * 4 * s, hand[1] - 14 * s, hand[0] - dir * 14 * s, hand[1] - 4 * s); ctx.stroke(); ctx.restore();
}

// ---- acting: every ACT returns a target pose for local time L (all pure functions of time)
const PS = {   // building-block poses (same angle convention as POSES in stick.js)
  sit: { lean: -4, tilt: -4, al1: 22, al2: 64, ar1: 14, ar2: 58, tl1: 88, tl2: 4, tr1: 82, tr2: -2 },
  lie: { lean: 86, tilt: -55, al1: 150, al2: 165, ar1: 128, ar2: 150, tl1: -84, tl2: -96, tr1: -78, tr2: -88 },   // flat on the floor, face down
  kneel: { lean: 8, tilt: -10, al1: 30, al2: 70, ar1: 20, ar2: 60, tl1: 92, tl2: 0, tr1: -2, tr2: -92 },
  crouch: { lean: 30, tilt: 18, al1: 60, al2: 120, ar1: 52, ar2: 110, tl1: 84, tl2: -70, tr1: 74, tr2: -78 },   // hugging the knees
  hold: { al1: 24, al2: 34 },                       // a lantern hanging from the near hand
  point: { lean: 4, tilt: -6, al1: 96, al2: 92, ar1: -10, ar2: -6 },
  wave: { tilt: -6, al1: 150, al2: 160 },
  cheer: { lean: -4, tilt: -16, al1: 150, al2: 168, ar1: -150, ar2: -168, tl1: 10, tr1: -10 },
  scared: { lean: -18, tilt: -10, al1: 120, al2: 175, ar1: 110, ar2: 170, tl1: 18, tl2: 0, tr1: -20, tr2: -8 },
  laugh: { lean: -12, tilt: -22, al1: 40, al2: 100, ar1: 34, ar2: 96 },
  cry: { lean: 22, tilt: 30, al1: 120, al2: 205, ar1: 110, ar2: 200, tl1: 8, tr1: -6 },   // hands up to the face
  lookup: { lean: -6, tilt: -32, al1: 10, al2: 18 },
  give: { lean: 8, tilt: 6, al1: 70, al2: 84 },
  hug: { lean: 7, tilt: 10 },   // a small lean: the heads stay apart on either side, the arms do the hugging
  sleep: { lean: -4, tilt: 26, al1: 22, al2: 64, ar1: 14, ar2: 58, tl1: 88, tl2: 4, tr1: 82, tr2: -2 },
};
const _mix = (a, b, u) => mixPose(P(a), P(b), u);
const _keys = (L, list) => poseKeys(list, L);
const _ease = EZ.io;
const _st = (c) => c.at ?? 0;   // when the act starts inside the shot

const ACT = {
  idle: (L) => ({ pose: P({ hx: 3 * Math.sin(L * 0.9), tilt: 3 * Math.sin(L * 0.6 + 1) }) }),
  // walk / run: the phase comes from the distance travelled, so feet never slide (engine/story.js gives c._dist)
  walk: (L, d, c) => ({ pose: walk(c._phase ?? L * 1.2, { amp: c.who === 'elder' ? 20 : 28, lean: c.who === 'elder' ? 13 : 5, extra: c.hold ? { al1: 24 + 4 * Math.sin((c._phase || 0) * TAU), al2: 34 } : {} }), sway: 0.4 }),
  run: (L, d, c) => { const ph = c._phase ?? L * 2.2, f = ph * TAU; const p = walk(ph, { amp: 42, bend: 85, lean: 17 });
    Object.assign(p, { al1: 55 * Math.sin(f + Math.PI) + 15, al2: 55 * Math.sin(f + Math.PI) + 95, ar1: 55 * Math.sin(f) + 15, ar2: 55 * Math.sin(f) + 95, tilt: -8 });
    if (c.hold) Object.assign(p, { al1: 40 + 10 * Math.sin(f), al2: 50 });
    return { pose: p, air: 10 * Math.abs(Math.sin(f)), sway: 1 }; },
  sit: (L, d, c) => { const u = _ease(seg(L, _st(c), _st(c) + 0.55)); return { pose: _mix({}, PS.sit, u), sq: land(L, _st(c) + 0.55, 0.06) }; },
  stand: (L, d, c) => { const t = _st(c); return { pose: _keys(L, [[t, PS.sit], [t + 0.3, { lean: 34, tilt: 10, tl1: 70, tl2: -20, tr1: 60, tr2: -24, al1: 40, al2: 50 }, EZ.o2], [t + 0.75, {}, EZ.back]]) }; },
  // fall: a trip (arms fly up), gravity (ease-in), the landing squash, then lying still with a small breath
  fall: (L, d, c) => { const t = _st(c); const pose = _keys(L, [[t, {}], [t + 0.18, { lean: 30, tilt: -20, al1: 140, al2: 150, ar1: 120, ar2: 140, tl1: 30, tl2: -40, tr1: -20, tr2: -10 }, EZ.o2], [t + 0.5, PS.lie, EZ.i2]]);
    return { pose, plant: L > t + 0.32 ? 'all' : 'feet', sq: land(L, t + 0.5, 0.14) }; },
  getup: (L, d, c) => { const t = _st(c); return { pose: _keys(L, [[t, PS.lie], [t + 0.45, PS.kneel, EZ.io], [t + 0.9, { lean: 10 }, EZ.io], [t + 1.1, {}, EZ.back]]), plant: L < t + 0.3 ? 'all' : 'feet' }; },
  kneel: (L, d, c) => { const u = _ease(seg(L, _st(c), _st(c) + 0.5)); return { pose: _mix({}, PS.kneel, u), sq: land(L, _st(c) + 0.5, 0.05) }; },
  talk: (L, d, c) => { const b = Math.sin(L * 5.1) * 0.5 + Math.sin(L * 2.3 + 1) * 0.5;   // beat gestures on the near forearm + small head nods
    return { pose: P({ al1: 26 + 18 * Math.max(0, b), al2: 70 + 40 * Math.max(0, b), tilt: -4 + 5 * Math.sin(L * 4.2), hx: 2 * Math.sin(L * 1.3) }), talk: true }; },
  point: (L, d, c) => { const t = _st(c); return { pose: _keys(L, [[t, {}], [t + 0.18, { lean: -4, al1: 40, al2: 120 }, EZ.o2], [t + 0.5, PS.point, EZ.back]]) }; },
  wave: (L, d, c) => { const t = _st(c), u = _ease(seg(L, t, t + 0.3)); const p = _mix({}, PS.wave, u); p.al2 += u * 26 * Math.sin((L - t) * 11); p.tilt += 4 * Math.sin((L - t) * 5.5); return { pose: p }; },
  hug: (L, d, c) => ({ pose: _mix({}, PS.hug, _ease(seg(L, _st(c), _st(c) + 0.45))), hug: _ease(seg(L, _st(c), _st(c) + 0.45)) }),
  hands: (L, d, c) => ({ pose: c._phase != null && c._moving ? walk(c._phase, { amp: c.who === 'elder' ? 20 : 26, lean: c.who === 'elder' ? 12 : 4 }) : P({ tilt: -3 }), hands: 1 }),
  pointup: (L, d, c) => { const t = _st(c); return { pose: _keys(L, [[t, {}], [t + 0.18, { lean: 4, al1: 60, al2: 90 }, EZ.o2], [t + 0.55, { lean: -6, tilt: -26, al1: 152, al2: 160 }, EZ.back]]) }; },   // hold hands with c.with (walks too: { act: 'hands', x: [a, b] } swings the legs)
  cry: (L, d, c) => { const p = P(PS.cry); p.lean += 3 * Math.abs(Math.sin(L * 9)); p.tilt += 3 * Math.sin(L * 9); return { pose: p, ex: 'cry' }; },   // sobs shake the shoulders
  laugh: (L) => { const p = P(PS.laugh); p.lean += 5 * Math.abs(Math.sin(L * 12)); return { pose: p, ex: 'laugh', sq: 1 - 0.03 * Math.abs(Math.sin(L * 12)) }; },
  scared: (L, d, c) => { const t = _st(c), u = EZ.back(seg(L, t, t + 0.25)); const p = _mix({}, PS.scared, u); p.hx += 2.2 * Math.sin(L * 60) * u; return { pose: p, ex: 'scared', air: 18 * Math.sin(Math.PI * seg(L, t, t + 0.3)) }; },
  crouch: (L, d, c) => { const u = _ease(seg(L, _st(c), _st(c) + 0.4)); const p = _mix({}, PS.crouch, u); p.lean += 2 * Math.sin(L * 7) * u; return { pose: p }; },   // curled up, rocking
  cheer: (L, d, c) => { const t = _st(c); return { pose: _keys(L, [[t, {}], [t + 0.2, { lean: 18, tilt: 10, tl1: 40, tl2: -50, tr1: 30, tr2: -55, al1: -20, ar1: -30 }, EZ.o2], [t + 0.45, PS.cheer, EZ.back]]), air: 40 * Math.sin(Math.PI * seg(L, t + 0.2, t + 0.7)), sq: land(L, t + 0.7, 0.12) }; },
  jump: (L, d, c) => ACT.cheer(L, d, c),
  hold: (L) => ({ pose: P({ ...PS.hold, hx: 3 * Math.sin(L * 0.9) }) }),
  give: (L, d, c) => { const u = EZ.back(seg(L, _st(c), _st(c) + 0.5)); return { pose: _mix(PS.hold, PS.give, u) }; },
  lookup: (L, d, c) => ({ pose: _mix({}, PS.lookup, _ease(seg(L, _st(c), _st(c) + 0.5))) }),
  sleep: (L) => { const p = P(PS.sleep); p.tilt += 3 * Math.sin(L * 1.6); return { pose: p, ex: 'calm', closed: true }; },
  turn: (L, d, c) => ({ pose: P({}), turn: EZ.io(seg(L, _st(c), _st(c) + 0.3)) }),   // turns around: dir flips through a squeeze
};
// acting with overlap + follow-through: core joints now, upper arms 0.06 s late, forearms / head 0.12 s late, then overshoot
const LAG1 = ['al1', 'ar1'], LAG2 = ['al2', 'ar2', 'tilt'];
function acting(c, L, d) {
  if (Array.isArray(c.act)) {   // a sequence: [[0, 'walk'], [0.4, 'scared']] blends 0.2 s from one act into the next
    const seq = c.act; let i = 0; for (let k = 0; k < seq.length; k++) if (L >= seq[k][0]) i = k;
    const one = (k) => acting(Object.assign({}, c, { act: seq[k][1], at: seq[k][0] + (seq[k][2] || 0) }), L, d), cur = one(i);
    const u = i > 0 ? EZ.io(seg(L, seq[i][0], seq[i][0] + 0.2)) : 1; if (u >= 1) return cur;
    const prev = one(i - 1); return Object.assign({}, cur, { pose: mixPose(prev.pose, cur.pose, u), air: lerp(prev.air || 0, cur.air || 0, u) });
  }
  const f = ACT[c.act] || ACT.idle, now = f(L, d, c), a = f(L - 0.06, d, c).pose, b = f(L - 0.12, d, c).pose, base = CAST[c.who].base || {};
  const p = Object.assign({}, now.pose);
  for (const k of LAG1) p[k] = a[k];   // the arms follow the body a beat late (overlap); keys ease with EZ.back, so they overshoot and settle
  for (const k of LAG2) p[k] = b[k];
  for (const k in base) if (!(c.act === 'sit' || c.act === 'sleep' || c.act === 'fall' || c.act === 'kneel') || k === 'tilt') p[k] = (p[k] || 0) + base[k];
  if (c.legs && PS[c.legs]) { const q = PS[c.legs]; for (const k of ['tl1', 'tl2', 'tr1', 'tr2']) p[k] = q[k] ?? 0; p.lean = (p.lean || 0) * 0.5 + (q.lean || 0) * 0.5; now.air = 0; }   // keep the legs of a pose (kneel, crouch) under any upper-body act
  if (c.seat != null) {   // sitting on a seat c.seat px high: thighs level, shins hang (a child's feet dangle and swing)
    const D = CAST[c.who], dims = Object.assign({}, FIG, D.dims), s = (c.sc ?? 1) * D.sc, lift = c.seat - dims.leg2 * s, sw = lift > 8 ? 14 * Math.sin(L * 3.2) : 0;
    Object.assign(p, { tl1: 86, tl2: (lift > 8 ? 16 : 2) + sw, tr1: 80, tr2: (lift > 8 ? 8 : -2) - sw, hx: 0 }); now.air = Math.max(0, lift); now.plant = 'feet'; now.sq = 1;
  }
  if (c.hold === 'phone') { p.tilt += 6; }   // the phone at the ear: the near arm reaches it by IK in actor() (never a fixed angle through the head)
  else if (c.hold && (c.holdHand || 0) === 0 && ['idle', 'talk', 'lookup', 'sit', 'stand', 'turn', 'cry', 'laugh', 'scared'].includes(c.act || 'idle')) { p.al1 = PS.hold.al1 + 3 * Math.sin(L * 1.3); p.al2 = PS.hold.al2 + 4 * Math.sin(L * 1.3 - 0.4); }   // the held lantern sways a little
  return Object.assign({}, now, { pose: p });
}
const exAt = (ex, L) => (Array.isArray(ex) ? ex.reduce((cur, [t, e]) => (L >= t ? e : cur), ex[0][1]) : ex || 'calm');

// talking mouth: from the word timings (engine/story.js sets c._words = [{start, end}] in shot time) or a syllable rhythm
function mouthAt(c, L) {
  if (c._words && c._words.length) { const w = c._words.find((w) => L >= w.start && L < w.end); if (!w) return 0; const u = (L - w.start) / Math.max(0.08, w.end - w.start); return 0.25 + 0.75 * Math.abs(Math.sin(u * Math.PI * Math.max(1, Math.round((w.end - w.start) / 0.18)))); }
  return Math.max(0, Math.sin(L * 13) * 0.6 + Math.sin(L * 5.3) * 0.4);
}

// draw one cast entry. o: { kind 'hero'|'extra', track false, partner joints for hug/hands (o.with = {J, x}) }
function actor(c, L, d, gy, o = {}) {
  const D = CAST[c.who], s = (c.sc ?? 1) * D.sc, st = acting(c, L, d), x = c._x ?? (Array.isArray(c.x) ? c.x[0] : c.x ?? 500);
  let dir = c.dir ?? 1;
  if (st.turn != null) dir = dir * Math.cos(Math.PI * st.turn) || 0.04 * dir;
  const ex = st.ex || exAt(c.ex, L), talking = st.talk || c.says;
  const opt = { sc: s, dir, ph: TT + (D.seed || 0) * 0.37, seed: D.seed, dims: D.dims, breath: D.breath, ex: D.classic && !c.ex ? undefined : ex, far: 0.7, sq: st.sq, air: st.air, plant: st.plant,
    hair: D.hair ? (J, s2, dir2, ph) => HAIR[D.hair](J, s2, dir2, ph, st.sway) : null, deco: D.deco ? DECO[D.deco] : null, back: c.back, kind: o.kind || 'hero', name: D.name, track: o.track,
    mouth: talking ? mouthAt(c, L) : 0, a: o.a, extra: o.extra, rim: o.rim, shadow: o.shadow, blink: !st.closed };
  if (st.closed) opt.ex = 'laugh';   // asleep: eyes shut (the laugh eyes), mouth calm below
  // hug / hold hands: IK the near (and far) hand to the partner
  if (o.with && (st.hug || st.hands)) {
    const P2 = o.with, k = st.hug ?? 1;
    if (st.hug) { const tx = P2.J.neck[0] + (P2.J.hip[0] - P2.J.neck[0]) * 0.35 - dir * 6 * s, ty = P2.J.neck[1] + (P2.J.hip[1] - P2.J.neck[1]) * 0.3;
      const rest = figure(x, gy, st.pose, { ...opt, a: 0, extra: true, ik: null });
      opt.ik = { near: [lerp(rest.hand[0][0], tx - dir * 4 * s, k), lerp(rest.hand[0][1], ty, k)], far: [lerp(rest.hand[1][0], tx + dir * 10 * s, k), lerp(rest.hand[1][1], ty - 10 * s, k)] }; }
    else opt.ik = { near: [(x + P2.x) / 2, P2.handY] };   // the meeting point between the two hands (engine/story.js)
    opt.gap = true;   // the keyline keeps the two figures apart where they touch
  }
  if (c.hold === 'phone') {   // the hand at the cheek, the elbow out in front: measured on the current pose, so it works walking, scared or still
    const rest = figure(x, gy, st.pose, { ...opt, a: 0, extra: true, ik: null });
    opt.ik = Object.assign({}, opt.ik, { near: [rest.head[0] + dir * rest.r * 0.95, rest.head[1] + rest.r * 0.55] });
  }
  if (c.gap) opt.gap = c.gap;
  const J = figure(x, gy, st.pose, opt);
  if (D.cane && !c.noCane && !c.hold && !st.hands && st.plant !== 'all' && c.act !== 'sit' && c.act !== 'sleep' && c.act !== 'hug' && c.act !== 'kneel') cane(J.hand[0], gy, s, dir, c.act === 'walk' ? 6 * Math.sin((c._phase || 0) * TAU) : 0);
  const hh = J.hand[c.holdHand || 0];
  if (c.hold === 'lantern') { const lk = lanternK(c, s); ctx.save(); ctx.translate(hh[0], hh[1]); ctx.scale(lk, lk); lantern(0, 0, c.lit ?? 1, { light: false }); ctx.restore(); }
  if (c.hold === 'phone') {   // a phone pressed to the cheek, tilted along the jaw, its screen glowing on the face side
    ctx.save(); ctx.translate(hh[0], hh[1]); ctx.rotate(dir * 0.35); pstyle(4); rrect(-8 * s, -20 * s, 16 * s, 32 * s, 4 * s); ctx.fillStyle = '#1a1a1a'; ctx.fill(); ctx.stroke();
    ctx.fillStyle = rgba(LOOK.g.light, 0.85); ctx.fillRect(-5 * s, -16 * s, 10 * s, 22 * s); ctx.restore(); }
  return J;
}
// the world point a held lantern's light comes from, before anything is drawn (so figures get the rim from it)
function lanternLight(c, L, d, gy) { const J = actor(c, L, d, gy, { a: 0, extra: true, rim: false, shadow: false }), h = J.hand[c.holdHand || 0]; return [h[0], h[1] + 44 * lanternK(c, J.s)]; }
// a held lantern is sized to the hand that holds it (a child's is smaller), never one fixed size for everyone
function lanternK(c, s) { return (c.who === 'child' ? 0.62 : 0.8) * s; }
