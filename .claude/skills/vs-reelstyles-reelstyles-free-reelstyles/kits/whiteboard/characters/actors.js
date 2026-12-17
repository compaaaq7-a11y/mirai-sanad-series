// =====================================================================
//  characters/actors.js: the STORY CAST of the whiteboard kit (load after characters/cast.js). Four fixed marker-drawn people in
//  Max's line (chisel ink outlines that boil 8x a second, flat marker fills, a contact shadow), each posable and acting on time:
//
//    lily   the child  (mustard tee, navy shorts, auburn pigtails with a red bow)          ~0.70 of Max's height
//    nora   the woman  (brick-red dress, dark tights, brown ponytail that swings behind her)
//    max    the man    (the kit hero: teal shirt, navy trousers, black hair; the same design as characters/cast.js)
//    gus    the elder  (olive cardigan, brown trousers, white side hair, round glasses, moustache, a cane, a slight stoop)
//    Aliases: child → lily, woman → nora, man → max, elder → gus. Add your own in DESIGNS (copy one, change colours + sizes).
//
//  actor(t0, t1, o)        one person in board space while t0 <= t < t1 (engine/story.js calls it for every shot):
//    o = { who, x, y (feet, board px), s (scale, 0.72 default = the story scale), dir (1 faces +x), act, ex, talk, hold, track,
//          to (walk/run to this x), move: [u0, u1] (seconds into the shot the walk takes), partner (another o: hug / hand) }
//    act  = one name, 'legs+upper' (e.g. 'sit+cry': legs and seat of the first, arms + head of the second), or keys
//           [[u, name], ...] (u = seconds into the shot). Changes blend in 0.32 s with OVERLAP: body first, arms 0.05 s later,
//           head 0.1 s later, arms + head overshoot and settle (follow-through). Never a hard pose jump.
//    ACTS: idle · walk · run (stride locked to the distance travelled: no sliding feet) · sit · sitground · fall · getup · lying ·
//          talk · point · wave · cheer · jump · cry · laugh · angry · stomp · scared · surprised · slump · think · reach · hug · hand
//          (holds the partner's hand) · give (hands a thing toward the partner) · shrug
//    ex   = expression or keys [[u, ex], ...]: happy · sad (tears run) · angry (anger mark) · surprised · scared (sweat, tremble) ·
//           laugh (eyes shut, mouth wide) · content (eyes shut, smile) · neutral · firm · shock. Blinks every ~3.4 s on their own.
//    talk = true or [u0, u1]: the mouth cycles A / E / O / M shapes (lip-flap at ~9 shapes a second) over the expression.
//    hold = 'cane' · 'marker' · 'bag' · 'phone' · 'paper' · 'spool' · 'coin' · 'cup' in the front hand.
//    back = true: seen from behind (hair over the face): the over-the-shoulder foreground.
//  ACTOR_HANDS[name] = { r: [x, y], l: [x, y] } world px of the hands this frame (draw a string, a held kite, a prop from them).
//  figOps(D, P, E, o) builds the marker ops of one pose (pure function of time): poseBox(...) measures a pose for the camera.
// =====================================================================
const DESIGNS = {
  max: { name: 'Max', legU: 190, legL: 178, hipW: 34, legW: 44, shX: 70, shY: -600, armU: 130, armL: 122, sleeve: 40, fore: 15, handR: 21,
    headR: 88, neck: 135, top: 112, bodyTop: 78, bodyMid: 86, bodyBot: 66, shirt: '#177f8c', pants: '#2c3a52', skin: '#fbf7ef', hair: '#20242b', hairStyle: 'cap', seed: 1 },
  lily: { name: 'Lily', legU: 112, legL: 104, hipW: 24, legW: 34, shX: 48, shY: -372, armU: 92, armL: 86, sleeve: 32, fore: 13, handR: 18,
    headR: 84, neck: 118, top: 104, bodyTop: 56, bodyMid: 62, bodyBot: 54, shirt: '#e0a63a', pants: '#2c3a52', shorts: true, skin: '#fbf7ef', hair: '#8a3d22',
    hairStyle: 'pigtails', blush: true, stripe: true, seed: 2 },
  nora: { name: 'Nora', legU: 180, legL: 170, hipW: 26, legW: 26, shX: 62, shY: -566, armU: 124, armL: 116, sleeve: 34, fore: 14, handR: 19,
    headR: 82, neck: 128, top: 100, bodyTop: 64, bodyMid: 70, bodyBot: 58, shirt: '#c8553d', dress: 150, hem: 118, pants: '#20242b', skin: '#fbf7ef', hair: '#4a2a1c',
    hairStyle: 'pony', lashes: true, seed: 3 },
  gus: { name: 'Gus', legU: 174, legL: 164, hipW: 32, legW: 40, shX: 68, shY: -548, armU: 122, armL: 116, sleeve: 40, fore: 15, handR: 20,
    headR: 84, neck: 128, top: 92, bodyTop: 76, bodyMid: 84, bodyBot: 70, shirt: '#7f8f52', pants: '#5b4636', skin: '#fbf3e6', hair: '#f1eee6',
    hairStyle: 'bald', glasses: true, moustache: true, buttons: true, lean: 0.08, head: 0.06, seed: 4 },
};
const WHO = { child: 'lily', kid: 'lily', woman: 'nora', mum: 'nora', man: 'max', elder: 'gus', grandpa: 'gus' };
const designOf = (w) => DESIGNS[WHO[w] || w] || DESIGNS.max;
const dHeight = (D) => -(D.shY - D.neck) + D.top;   // feet to head top, local px (standing)
const ACTOR_HANDS = {};

// ---- expressions
const EXS = {
  neutral: { brow: 0, mouth: 'flat', eye: 1 },
  happy: { brow: -0.12, mouth: 'smile', eye: 1, blush: 1 },
  content: { brow: -0.15, mouth: 'smile', eye: 1, shut: 'arc', blush: 1 },
  sad: { brow: 0.42, by: 2, mouth: 'frown', eye: 0.8, tears: 1 },
  angry: { brow: -0.5, by: 7, mouth: 'grit', eye: 0.85, mark: 1 },
  surprised: { brow: -0.08, by: -16, mouth: 'o', eye: 1.35, big: 1 },
  scared: { brow: 0.46, by: -12, mouth: 'wavy', eye: 1.3, big: 1, tiny: 1, sweat: 1 },
  laugh: { brow: -0.16, by: -8, mouth: 'D', eye: 1, shut: 'hat', blush: 1 },
  firm: { brow: 0.22, mouth: 'flat', eye: 0.95 },
};
EXS.shock = EXS.surprised; EXS.cry = EXS.sad; EXS.joy = EXS.laugh;

// ---- acting: every pose is a function of u (seconds into the act) and A (the actor's live state)
const _P = (o) => ({ ra: [0.16, 0.12], la: [0.16, 0.12], rl: [0.05, 0], ll: [0.05, 0], lean: 0, head: 0, bob: 0, tip: 0, ...o });
const backOut = (x, c = 1.25) => { x = clamp(x); return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2; };
function walkP(p) { const s = Math.sin(p); return _P({ ra: [0.42 * s, 0.25], la: [0.42 * s, 0.25], rl: [-0.36 * s, 0.32 * Math.max(0, s)], ll: [-0.36 * s, 0.32 * Math.max(0, -s)], lean: 0.06, bob: 12 * Math.abs(Math.cos(p)) }); }
function runP(p) { const s = Math.sin(p), c = Math.cos(p); return _P({ ra: [0.75 * s + 0.2, 1.5], la: [0.75 * s - 0.2, 1.5], rl: [-0.62 * s, 0.25 + 1.0 * Math.max(0, s)], ll: [-0.62 * s, 0.25 + 1.0 * Math.max(0, -s)], lean: 0.22, head: -0.1, bob: 34 * Math.abs(c) - 8 }); }
const ACTS = {
  idle: (u) => _P({ ra: [0.16 + 0.03 * Math.sin(u * 2.1), 0.14], la: [0.16 + 0.03 * Math.sin(u * 2.1 + 1), 0.14], head: 0.03 * Math.sin(u * 1.3) }),
  walk: (u, A) => walkP(A.phase ?? u * TAU / 1.1),
  run: (u, A) => runP(A.phase ?? u * TAU / 0.62),
  sit: (u, A) => _P({ ra: [0.32, 0.95], la: [0.26, 0.95], rl: [1.45, 1.45], ll: [-1.45, 1.45], lean: -0.04, seat: A.seat ?? 190, head: 0.03 * Math.sin(u * 1.4) }),
  sitground: (u) => _P({ ra: [0.5, 0.4], la: [0.45, 0.4], rl: [1.5, 0.15], ll: [-1.42, 0.3], lean: 0.05, seat: 22 }),
  fall: (u) => {   // stumble back with arms flailing, topple (gravity ease), bounce, settle flat
    const st = seg(u, 0, 0.2), tp = EZ.i2(seg(u, 0.2, 0.58)), bo = u > 0.58 ? 0.08 * Math.sin((u - 0.58) * 16) * Math.exp(-(u - 0.58) * 6) : 0;
    return _P({ ra: [2.3 - 0.9 * tp, 0.4 + 0.5 * Math.sin(u * 30) * (1 - tp)], la: [1.9 - 0.6 * tp, 0.6], rl: [0.3 * tp + 0.1, 0.15], ll: [0.15, 0.2 + 0.2 * tp], lean: -0.25 * st, head: -0.2 * st, bob: 8 * st * (1 - tp), tip: -1.47 * tp + bo });
  },
  lying: (u) => _P({ ra: [1.5 + 0.08 * Math.sin(u * 3), 0.5], la: [1.2, 0.4], rl: [0.25, 0.25], ll: [0.1, 0.35], tip: -1.47, head: -0.05 }),
  getup: (u) => {   // roll up to sitting, knees in, push up, rise, settle
    const a = EZ.io(seg(u, 0, 0.4)), b = EZ.io(seg(u, 0.4, 0.95));
    return _P({ ra: [lerp(1.5, 0.3, a), 0.6], la: [lerp(1.2, 0.5, a), 0.4], rl: [lerp(0.25, 0.55, a) * (1 - b), lerp(0.25, 1.1, a) * (1 - b)], ll: [0.15 * (1 - b), lerp(0.35, 1.0, a) * (1 - b)],
      tip: lerp(-1.47, -0.7, a) * (1 - b), lean: 0.3 * a * (1 - b), bob: -50 * a * (1 - b), head: 0.1 * (1 - b) });
  },
  talk: (u) => _P({ ra: [0.42 + 0.2 * Math.sin(u * 2.7), 0.9 + 0.35 * Math.sin(u * 3.9)], la: [0.2, 0.22 + 0.1 * Math.sin(u * 2)], head: 0.05 * Math.sin(u * 3.3) }),
  point: (u) => { const w = seg(u, 0, 0.14), s = backOut(seg(u, 0.14, 0.4)); return _P({ ra: [lerp(lerp(0.2, 0.7, w), 1.5, s), lerp(lerp(0.1, 1.3, w), 0.05, s)], la: [0.2, 0.3], lean: 0.04 * s, head: -0.05 }); },
  wave: (u) => _P({ ra: [2.6, 0.35 + 0.5 * Math.sin(u * 11)], la: [0.16, 0.12], lean: -0.03, head: -0.06 + 0.03 * Math.sin(u * 5.5) }),
  cheer: (u) => { const j = Math.abs(Math.sin(u * 6.5)); return _P({ ra: [2.55 + 0.12 * Math.sin(u * 13), 0.25], la: [2.5 - 0.12 * Math.sin(u * 13), 0.25], rl: [0.12, 0.3 * (1 - j)], ll: [0.12, 0.3 * (1 - j)], lean: -0.04, head: -0.1, bob: 10 + 46 * j }); },
  jump: (u) => { const c = seg(u, 0, 0.16), up = Math.sin(Math.PI * seg(u, 0.16, 0.6)); return _P({ ra: [0.4 + 2.0 * up, 0.3], la: [0.4 + 2.0 * up, 0.3], rl: [0.2, 0.6 * c * (1 - up)], ll: [0.1, 0.6 * c * (1 - up)], bob: -30 * c * (1 - up) + 90 * up, lean: 0.1 * c - 0.05 * up }); },
  cry: (u) => _P({ rT: 'face', lT: 'face2', lean: 0.12, head: 0.28, bob: -8 + 5 * Math.sin(u * 15) }),
  laugh: (u) => { const h = Math.sin(u * 15); return _P({ rT: 'belly', lT: 'belly2', lean: -0.14 + 0.04 * h, head: -0.2 + 0.06 * h, bob: 4 * Math.abs(h) }); },
  angry: (u) => _P({ ra: [0.32, 0.55], la: [0.3, 0.55], lean: 0.14, head: 0.1 + 0.03 * Math.sin(u * 9) }),
  stomp: (u) => { const s = Math.max(0, Math.sin(u * 9)); return _P({ ra: [0.36 + 0.1 * s, 0.6], la: [0.32, 0.6], rl: [0.38 * s, 0.75 * s], ll: [0.05, 0], lean: 0.16, head: 0.1, bob: 6 * s }); },
  scared: (u) => { const tr = 0.03 * Math.sin(u * 45); return _P({ ra: [1.5 + tr, 2.1], la: [1.3 - tr, 2.0], rl: [0.18, 0.5], ll: [0.12, 0.45], lean: -0.14 + tr, head: 0.1, bob: -26 }); },
  surprised: (u) => { const c = seg(u, 0, 0.08), p = backOut(seg(u, 0.08, 0.36), 2); return _P({ ra: [1.15 * p, 0.5], la: [1.0 * p, 0.5], lean: -0.1 * p, head: -0.12 * p, bob: -14 * c * (1 - p) + 12 * p }); },
  slump: () => _P({ ra: [0.02, 0.05], la: [-0.06, 0.05], rl: [0.14, 0.32], ll: [0.04, 0.3], lean: 0.24, head: 0.32, bob: -22 }),
  think: (u) => _P({ ra: [0.42, 2.45], la: [0.15, 0.6], lean: 0.02, head: 0.12 + 0.03 * Math.sin(u * 1.7) }),
  shrug: () => _P({ ra: [0.62, 1.35], la: [0.62, 1.35], head: 0.16, bob: 4 }),
  reach: (u, A) => _P(A.target ? { rT: A.target, lean: 0.06, head: -0.12 } : { ra: [2.05, 0.15], la: [0.28, 0.2], lean: 0.06, head: -0.12, bob: 6 }),
  give: (u, A) => _P({ rT: A.partnerHand || [260, -420], lean: 0.08, head: 0.06 }),
  hug: (u, A) => _P({ rT: A.hugT && A.hugT[0], lT: A.hugT && A.hugT[1], lean: 0.14, head: 0.12, bob: 2 * Math.sin(u * 3) }),
  hand: (u, A) => { const w = walkP(A.phase ?? u * TAU / 1.1), st = !A.moving; return _P({ ...(st ? ACTS.idle(u) : w), [A.handSide === 'l' ? 'lT' : 'rT']: A.handT }); },
};
const LEGS = ['rl', 'll', 'lean', 'bob', 'tip', 'seat'];
function actPose(name, u, A) {
  if (name.includes('+')) { const [a, b] = name.split('+'), L = actPose(a, u, A), U = actPose(b, u, A); const o = { ...U }; for (const k of LEGS) if (L[k] !== undefined) o[k] = L[k]; else delete o[k]; o.lean = (L.lean || 0) + (U.lean || 0) * 0.4; return o; }
  const f = ACTS[name] || (POSES[name] && (() => _P(POSES[name]))) || ACTS.idle; return f(u, A);
}
const mixN = (a, b, k) => lerp(a ?? 0, b ?? 0, k);
function mixStag(a, b, du) {   // the switch from pose a to b, du s after it began: body, then arms, then head (overlap + follow-through)
  const TR = 0.32, kb = EZ.io(du / TR), ka = backOut((du - 0.05) / TR), kh = backOut((du - 0.1) / TR), o = {};
  for (const k of ['rl', 'll']) o[k] = [mixN(a[k][0], b[k][0], kb), mixN(a[k][1], b[k][1], kb)];
  for (const k of ['lean', 'bob', 'tip']) o[k] = mixN(a[k], b[k], kb);
  if (a.seat != null || b.seat != null) o.seatMix = [a.seat, b.seat, kb];
  o.head = mixN(a.head, b.head, kh);
  for (const s of ['r', 'l']) o[s + 'mix'] = [armSpec(a, s), armSpec(b, s), ka];
  return o;
}
const armSpec = (P, s) => (P[s + 'T'] ? { T: P[s + 'T'] } : { a: P[s + 'a'] || [0.16, 0.12] });

// ---- marker ops for one pose (local px: feet centre at 0,0, facing +x)
function ik2(s0, T, a, b) {   // 2-bone arm: shoulder → elbow → hand reaching T; the elbow hangs low (natural)
  const dx = T[0] - s0[0], dy = T[1] - s0[1], d = clamp(Math.hypot(dx, dy), Math.abs(a - b) + 1, a + b - 0.5), th = Math.atan2(dx, dy);
  const al = Math.acos(clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1));
  const E = [th + al, th - al].map((u) => [s0[0] + Math.sin(u) * a, s0[1] + Math.cos(u) * a]), e = E[0][1] >= E[1][1] ? E[0] : E[1];
  const f = Math.atan2(s0[0] + Math.sin(th) * d - e[0], s0[1] + Math.cos(th) * d - e[1]);
  return [Math.atan2(e[0] - s0[0], e[1] - s0[1]), f];
}
function figOps(D, P, E, o = {}) {
  const ops = [], INK = PAL.ink, k = (D.legU + D.legL) / 368, f = D.headR / 88, t = o.t || 0;
  const hipStand = -(D.legU + D.legL - 8);
  let seat = P.seat;
  if (P.seatMix) { const [a, b, kk] = P.seatMix; seat = lerp(a ?? -hipStand + (P.bob || 0) * k, b ?? -hipStand + (P.bob || 0) * k, kk); }
  const hipY = seat != null ? -seat : hipStand - (P.bob || 0) * k, HIP = [0, hipY], lean = (P.lean || 0) + (D.lean || 0), up = hipY - hipStand;
  const R = (p) => rot([p[0], p[1] + up], HIP, lean);
  const hipP = (side) => [side * D.hipW, hipY];
  const leg = (side, [h, kk]) => limb(hipP(side), h * side, D.legU, h * side - kk, D.legL);
  // shadow (flat, not rotated by a fall), legs
  ops.push({ pts: ellipsePts(P.tip ? -dHeight(D) * 0.45 * Math.min(1, Math.abs(P.tip)) : 0, 4, 150 * k * (1 + Math.abs(P.tip || 0) * 1.6), 22 * k, 20), w: 0, fill: 'rgba(32,36,43,0.32)', flat: true });
  const shoe = (q) => ops.push({ pts: ellipsePts(q[0] + 16 * k, q[1] - 8 * k, (D.dress ? 30 : 40) * k, (D.dress ? 15 : 19) * k, 16), w: 8, col: INK, fill: INK });
  for (const side of [-1, 1]) {
    const L = leg(side, side < 0 ? P.ll : P.rl);
    if (D.shorts) { ops.push({ pts: [L[1], L[2]], w: D.legW * 0.62 + 9, col: INK }); ops.push({ pts: [L[1], L[2]], w: D.legW * 0.62, col: D.skin }); ops.push({ pts: [[L[2][0], L[2][1] - 34 * k], L[2]], w: D.legW * 0.62, col: '#f3f1ea' }); ops.push({ pts: [L[0], L[1]], w: D.legW, col: D.pants }); }
    else ops.push({ pts: L, w: D.legW, col: D.pants });
    shoe(L[2]);
  }
  // back arm (behind the body), resolved FK angles or IK to a target, eased between the two specs
  const sh = (side) => R([side * D.shX, D.shY]);
  const armPts = (side) => {
    const s0 = sh(side), key = side > 0 ? 'r' : 'l', mx = P[key + 'mix'];
    const SYM = { face: () => hp(92, 34), face2: () => hp(-78, 40), belly: () => R([D.bodyMid * 0.7, hipStand - 70]), belly2: () => R([D.bodyMid * 0.2, hipStand - 40]) };
    const ang = (sp) => (sp.T ? ik2(s0, typeof sp.T === 'string' ? SYM[sp.T]() : sp.T, D.armU, D.armL) : (() => { const u = sp.a[0] * side + lean; return [u, u + sp.a[1] * side]; })());
    let u, fa;
    if (mx) { const A0 = ang(mx[0]), A1 = ang(mx[1]); u = lerp(A0[0], A1[0], mx[2]); fa = lerp(A0[1], A1[1], mx[2]); }
    else [u, fa] = ang(armSpec(P, key));
    return limb(s0, u, D.armU, fa, D.armL);
  };
  const drawArm = (A) => { ops.push({ pts: [A[0], A[1]], w: D.sleeve, col: D.shirt }); ops.push({ pts: [A[1], A[2]], w: D.fore, col: INK }); ops.push({ pts: ellipsePts(A[2][0], A[2][1], D.handR, D.handR, 14), w: 7, col: INK, fill: D.skin }); };
  const NECK = R([0, D.shY - 18]), HC = rot(R([0, D.shY - D.neck]), NECK, (P.head || 0) * 0.6 + (D.head || 0)), hr = D.headR, hA = (P.head || 0) * 0.6 + (D.head || 0) + lean * 0.3;
  const hp = (x, y) => rot([HC[0] + x * f, HC[1] + y * f], HC, hA);
  const la = armPts(-1), ra = armPts(1);
  drawArm(la);
  // body: shirt or dress, rounded trapezoid, ink outline
  const top = D.shY - 12, mid = D.shY + 48, wst = hipStand - 6;
  const body = D.dress ? [[-D.bodyTop, top], [D.bodyTop, top], [D.bodyMid, mid], [D.bodyBot - 4, wst - 40], [D.hem, hipStand + D.dress], [-D.hem, hipStand + D.dress], [-D.bodyBot + 4, wst - 40], [-D.bodyMid, mid], [-D.bodyTop, top]]
    : [[-D.bodyTop, top], [D.bodyTop, top], [D.bodyMid, mid], [D.bodyBot, wst], [-D.bodyBot, wst], [-D.bodyMid, mid], [-D.bodyTop, top]];
  ops.push({ pts: body.map(R), w: 10, col: INK, fill: D.shirt });
  ops.push({ pts: [[-26 * f, top], [0, top + 40 * f], [26 * f, top]].map(R), w: 8, col: INK });
  if (D.dress) ops.push({ pts: [[-D.bodyBot + 2, wst - 40], [D.bodyBot - 2, wst - 40]].map(R), w: 12, col: '#8e2f22' });
  else ops.push({ pts: [[-D.bodyBot + 2, wst - 14], [D.bodyBot - 2, wst - 14]].map(R), w: 14, col: D.pants });
  if (D.stripe) ops.push({ pts: [[-D.bodyMid + 6, mid + 34], [D.bodyMid - 6, mid + 34]].map(R), w: 12, col: '#fbf7ef' });
  if (D.buttons) { ops.push({ pts: [[8, top + 40], [10, wst - 20]].map(R), w: 5, col: INK }); for (let i = 0; i < 3; i++) { const b = R([22, top + 70 + i * 50]); ops.push({ pts: ellipsePts(b[0], b[1], 6, 6, 8), w: 3, col: INK, fill: '#e8dcc2' }); } }
  // head: neck, hair behind, face circle, hair in front, features
  ops.push({ pts: [NECK, R([0, D.shY - 60])], w: 26 * f, col: INK });
  const sw = clamp(-(o.vel || 0) / 700, -0.6, 0.6) + 0.07 * Math.sin(t * 2.3 + D.seed) + lean * 0.8;   // ponytail swing: lags the motion (follow-through)
  if (D.hairStyle === 'pony' && !o.back) {
    const B = hp(-70, -64), p1 = rot([B[0] - 40 * f, B[1] + 50 * f], B, sw * 0.6), p2 = rot([B[0] - 60 * f, B[1] + 140 * f], B, sw * 1.2), p3 = rot([B[0] - 44 * f, B[1] + 196 * f], B, sw * 1.6);
    ops.push({ pts: [B, p1, p2, p3], w: 44 * f + 10, col: INK }); ops.push({ pts: [B, p1, p2, p3], w: 44 * f, col: D.hair });
    ops.push({ pts: ellipsePts(B[0] - 6 * f, B[1] + 8 * f, 14 * f, 14 * f, 10), w: 5, col: INK, fill: PAL.hot });
  }
  if (D.hairStyle === 'pigtails') for (const [x, y, r] of [[-104, 6, 40], [86, 18, 24]]) {
    const c = hp(x, y + 6 * Math.sin(t * 2.6 + x)); ops.push({ pts: ellipsePts(c[0], c[1], r * f, r * 1.2 * f, 14), w: 8, col: INK, fill: D.hair });
  }
  ops.push({ pts: ellipsePts(HC[0], HC[1], hr, hr * 1.02, 30), w: 10, col: INK, fill: o.back && D.hairStyle !== 'bald' ? D.hair : D.skin });
  const cap = [hp(-90, -8), hp(-84, -58), hp(-50, -96), hp(0, -108), hp(48, -100), hp(84, -66), hp(92, -24), hp(60, -46), hp(18, -40), hp(-30, -52), hp(-62, -30), hp(-90, -8)];
  if (D.hairStyle === 'cap' || D.hairStyle === 'pigtails') ops.push({ pts: cap, w: 8, col: INK, fill: D.hair });
  if (D.hairStyle === 'cap') ops.push({ pts: [hp(10, -104), hp(30, -142), hp(46, -104)], w: 9, col: INK });
  if (D.hairStyle === 'pigtails') ops.push({ pts: ellipsePts(hp(-80, -46)[0], hp(-80, -46)[1], 18 * f, 12 * f, 10), w: 5, col: INK, fill: PAL.hot });
  if (D.hairStyle === 'pony') ops.push({ pts: [hp(-94, 10), hp(-88, -58), hp(-50, -98), hp(0, -110), hp(50, -100), hp(86, -62), hp(94, -14), hp(70, -40), hp(34, -50), hp(-6, -34), hp(-40, -40), hp(-64, -8), hp(-74, 30), hp(-94, 10)], w: 8, col: INK, fill: D.hair });
  if (D.hairStyle === 'bald') {
    for (const [x, y, rx, ry] of [[-84, -4, 28, 40], [84, -16, 16, 26]]) { const c = hp(x, y); ops.push({ pts: ellipsePts(c[0], c[1], rx * f, ry * f, 14), w: 6, col: INK, fill: D.hair }); }
    ops.push({ pts: [hp(-30, -92), hp(0, -104), hp(26, -96)], w: 5, col: '#8a8a86' });
    ops.push({ pts: ellipsePts(hp(-30, -66)[0], hp(-30, -66)[1], 18 * f, 8 * f, 10), w: 0, fill: 'rgba(255,255,255,0.7)', flat2: true });
  }
  if (o.back) {   // seen from behind: no face, an ear
    const ear = hp(84, 12); ops.push({ pts: ellipsePts(ear[0], ear[1], 14 * f, 22 * f, 12), w: 6, col: INK, fill: D.skin });
    return finish(ops, P, D, HC, hr, ra, la, o);
  }
  // face (towards +x a little)
  const fx = 16, eye = (side) => hp(fx + side * 30, -4);
  const blink = !E.shut && ((t + D.seed * 1.37) % 3.4) < 0.12;
  for (const side of [-1, 1]) {
    const c = eye(side);
    if (E.shut === 'hat' || (E.shut === 'arc')) ops.push({ pts: E.shut === 'hat' ? [[c[0] - 13 * f, c[1] + 5 * f], [c[0], c[1] - 9 * f], [c[0] + 13 * f, c[1] + 5 * f]] : [[c[0] - 13 * f, c[1] - 2 * f], [c[0], c[1] + 7 * f], [c[0] + 13 * f, c[1] - 2 * f]], w: 7, col: INK });
    else if (blink) ops.push({ pts: [[c[0] - 11 * f, c[1] + 2], [c[0] + 11 * f, c[1] + 2]], w: 7, col: INK });
    else if (E.big) { ops.push({ pts: ellipsePts(c[0], c[1], 17 * f, 21 * f, 16), w: 6, col: INK, fill: '#fff' }); const pr = E.tiny ? 5 : 8; ops.push({ pts: ellipsePts(c[0] + 3 * f, c[1] + 2 * f, pr * f, (pr + 1) * f, 10), w: 4, col: INK, fill: INK }); }
    else ops.push({ pts: ellipsePts(c[0], c[1], 8.5 * f, 12 * E.eye * f, 12), w: 4, col: INK, fill: INK });
    if (D.lashes && !blink && !E.shut) ops.push({ pts: [[c[0] + side * 6 * f, c[1] - 12 * f], [c[0] + side * 16 * f, c[1] - 20 * f]], w: 4, col: INK });
    const b = hp(fx + side * 30, -36 + (E.by || 0) + (E.brow > 0 ? 4 : 0)), ba = E.brow * side, bl = (D.hairStyle === 'bald' ? 22 : 18) * f;
    ops.push({ pts: [[b[0] - bl * Math.cos(ba), b[1] - bl * Math.sin(ba)], [b[0] + bl * Math.cos(ba), b[1] + bl * Math.sin(ba)]], w: D.hairStyle === 'bald' ? 10 : 8, col: D.hairStyle === 'bald' ? '#9a968c' : INK });
    if (D.glasses) ops.push({ pts: ellipsePts(c[0], c[1], 22 * f, 20 * f, 16), w: 5, col: INK });
  }
  if (D.glasses) { const a = eye(-1), b = eye(1); ops.push({ pts: [[a[0] + 22 * f, a[1]], [b[0] - 22 * f, b[1]]], w: 5, col: INK }); ops.push({ pts: [[a[0] - 22 * f, a[1]], hp(-70, -12)], w: 5, col: INK }); }
  if (E.blush || D.blush) for (const side of [-1, 1]) { const c = hp(fx + side * 40, 24); ops.push({ pts: ellipsePts(c[0], c[1], 13 * f, 8 * f, 10), w: 0, fill: 'rgba(224,82,59,0.32)', flat2: true }); }
  // mouth: the expression, or lip-flap shapes while talking
  const m = hp(fx, 40), sz = f;
  let mouth = E.mouth;
  if (o.talking) { const h = Math.sin(Math.floor(t * 9) * 12.9898 + D.seed * 7.1) * 43758.5453; mouth = ['tA', 'tE', 'tO', 'tM', 'tA', 'tE'][Math.floor((h - Math.floor(h)) * 6)]; }
  const MO = {
    smile: () => ({ pts: [[m[0] - 32 * sz, m[1] - 8 * sz], [m[0] - 16 * sz, m[1] + 12 * sz], [m[0], m[1] + 17 * sz], [m[0] + 16 * sz, m[1] + 12 * sz], [m[0] + 32 * sz, m[1] - 8 * sz], [m[0] - 32 * sz, m[1] - 8 * sz]], w: 7, col: INK, fill: '#7a2a22' }),
    frown: () => ({ pts: [[m[0] - 26 * sz, m[1] + 14 * sz], [m[0] - 12 * sz, m[1] + 1 * sz], [m[0] + 12 * sz, m[1] + 1 * sz], [m[0] + 26 * sz, m[1] + 14 * sz]], w: 8, col: INK }),
    o: () => ({ pts: ellipsePts(m[0], m[1] + 4 * sz, 14 * sz, 20 * sz, 14), w: 7, col: INK, fill: '#7a2a22' }),
    flat: () => ({ pts: [[m[0] - 24 * sz, m[1] + 4 * sz], [m[0] + 24 * sz, m[1] - 2 * sz]], w: 8, col: INK }),
    grit: () => ({ pts: [[m[0] - 28 * sz, m[1]], [m[0] + 28 * sz, m[1] - 4 * sz], [m[0] + 26 * sz, m[1] + 16 * sz], [m[0] - 26 * sz, m[1] + 18 * sz], [m[0] - 28 * sz, m[1]]], w: 7, col: INK, fill: '#fff' }),
    wavy: () => ({ pts: [[m[0] - 28 * sz, m[1] + 8 * sz], [m[0] - 14 * sz, m[1]], [m[0], m[1] + 8 * sz], [m[0] + 14 * sz, m[1]], [m[0] + 28 * sz, m[1] + 8 * sz]], w: 7, col: INK }),
    D: () => ({ pts: [[m[0] - 36 * sz, m[1] - 10 * sz], [m[0] + 36 * sz, m[1] - 10 * sz], [m[0] + 26 * sz, m[1] + 18 * sz], [m[0], m[1] + 30 * sz], [m[0] - 26 * sz, m[1] + 18 * sz], [m[0] - 36 * sz, m[1] - 10 * sz]], w: 7, col: INK, fill: '#7a2a22' }),
    tA: () => ({ pts: ellipsePts(m[0], m[1] + 6 * sz, 16 * sz, 19 * sz, 14), w: 7, col: INK, fill: '#7a2a22' }),
    tE: () => ({ pts: ellipsePts(m[0], m[1] + 4 * sz, 25 * sz, 10 * sz, 14), w: 7, col: INK, fill: '#7a2a22' }),
    tO: () => ({ pts: ellipsePts(m[0], m[1] + 4 * sz, 11 * sz, 13 * sz, 12), w: 7, col: INK, fill: '#7a2a22' }),
    tM: () => ({ pts: [[m[0] - 20 * sz, m[1] + 4 * sz], [m[0] + 20 * sz, m[1] + 2 * sz]], w: 8, col: INK }),
  };
  ops.push((MO[mouth] || MO.flat)());
  if (mouth === 'grit') ops.push({ pts: [[m[0] - 26 * sz, m[1] + 8 * sz], [m[0] + 26 * sz, m[1] + 6 * sz]], w: 4, col: INK });
  if (mouth === 'D') ops.push({ pts: ellipsePts(m[0], m[1] + 18 * sz, 14 * sz, 7 * sz, 10), w: 0, fill: '#e8857a', flat2: true });
  if (D.moustache) ops.push({ pts: [hp(fx - 34, 30), hp(fx - 12, 18), hp(fx, 24), hp(fx + 12, 18), hp(fx + 34, 30), hp(fx + 20, 38), hp(fx, 32), hp(fx - 20, 38), hp(fx - 34, 30)], w: 6, col: INK, fill: D.hair });
  // feeling marks: tears run down, a sweat drop slides, the anger mark pulses
  if (E.tears) for (const side of [-1, 1]) for (let i = 0; i < 2; i++) {
    const ph = ((t * 1.15 + side * 0.31 + i * 0.5 + D.seed * 0.13) % 1 + 1) % 1, c = hp(fx + side * 30 + side * 6, 14 + ph * 70);
    ops.push({ pts: [[c[0], c[1] - 14 * f], [c[0] + 8 * f, c[1]], [c[0], c[1] + 8 * f], [c[0] - 8 * f, c[1]], [c[0], c[1] - 14 * f]], w: 4, col: PAL.sig, fill: '#9fdbe6' });
    if (i === 0) ops.push({ pts: [hp(fx + side * 36, 10), hp(fx + side * 37, 10 + ph * 60)], w: 5, col: '#9fdbe6' });
  }
  if (E.sweat) { const ph = (t * 0.8) % 1, c = hp(-64, -60 + ph * 40); ops.push({ pts: [[c[0], c[1] - 16 * f], [c[0] + 9 * f, c[1] + 2], [c[0], c[1] + 9 * f], [c[0] - 9 * f, c[1] + 2], [c[0], c[1] - 16 * f]], w: 4, col: PAL.sig, fill: '#c9eef4' });
    for (let i = 0; i < 3; i++) ops.push({ pts: [hp(118, -40 + i * 30), hp(140, -46 + i * 30 + 6 * Math.sin(t * 30 + i))], w: 5, col: INK }); }
  if (E.mark) { const pu = 1 + 0.15 * Math.sin(t * 12), c = hp(78, -96); for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2 + 0.6; ops.push({ pts: [[c[0] + Math.cos(a) * 8 * pu, c[1] + Math.sin(a) * 8 * pu], [c[0] + Math.cos(a + 0.4) * 24 * pu, c[1] + Math.sin(a + 0.4) * 24 * pu], [c[0] + Math.cos(a - 0.4) * 24 * pu, c[1] + Math.sin(a - 0.4) * 24 * pu]], w: 6, col: PAL.hot }); } }
  return finish(ops, P, D, HC, hr, ra, la, o);
}
function finish(ops, P, D, HC, hr, ra, la, o) {
  const INK = PAL.ink, k = (D.legU + D.legL) / 368, hand = ra[2], hd = o.hold;
  // front arm over the body, a held thing
  if (hd === 'cane') ops.push({ pts: [[hand[0] - 4, hand[1] - 24], [hand[0] + 8, hand[1]], [hand[0] + 34 * k, 0]], w: 11, col: '#6b4a2e' });
  ops.push({ pts: [ra[0], ra[1]], w: D.sleeve, col: D.shirt }); ops.push({ pts: [ra[1], ra[2]], w: D.fore, col: INK });
  ops.push({ pts: ellipsePts(hand[0], hand[1], D.handR, D.handR, 14), w: 7, col: INK, fill: D.skin });
  const x = hand[0], y = hand[1];
  if (hd === 'cane') ops.push({ pts: [[x - 30, y - 18], [x - 10, y - 30], [x + 10, y - 22]], w: 11, col: '#6b4a2e' });
  if (hd === 'marker') { ops.push({ pts: [[x - 8, y + 6], [x + 50, y - 60]], w: 20, col: INK }); ops.push({ pts: [[x + 6, y - 10], [x + 46, y - 56]], w: 12, col: '#fbfbf8' }); ops.push({ pts: [[x + 46, y - 56], [x + 58, y - 70]], w: 10, col: PAL.hot }); }
  if (hd === 'bag') { ops.push({ pts: [[x - 52, y + 40], [x + 52, y + 40], [x + 62, y + 170], [x - 62, y + 170], [x - 52, y + 40]], w: 9, col: INK, fill: PAL.hot }); ops.push({ pts: [[x - 26, y + 40], [x - 18, y], [x + 18, y], [x + 26, y + 40]], w: 8, col: INK }); }
  if (hd === 'phone') { ops.push({ pts: [[x - 36, y - 96], [x + 36, y - 96], [x + 36, y + 30], [x - 36, y + 30], [x - 36, y - 96]], w: 9, col: INK, fill: INK }); ops.push({ pts: [[x - 24, y - 84], [x + 24, y - 84], [x + 24, y + 12], [x - 24, y + 12], [x - 24, y - 84]], w: 0, fill: '#d7eef2' }); }
  if (hd === 'paper') ops.push({ pts: [[x - 20, y - 160], [x + 130, y - 170], [x + 140, y + 20], [x - 10, y + 30], [x - 20, y - 160]], w: 8, col: INK, fill: PAL.hot });
  if (hd === 'spool') { ops.push({ pts: [[x - 14, y - 40], [x - 14, y + 40]], w: 30, col: '#b07a4a' }); ops.push({ pts: [[x - 34, y - 46], [x + 6, y - 46]], w: 10, col: INK }); ops.push({ pts: [[x - 34, y + 46], [x + 6, y + 46]], w: 10, col: INK }); }
  if (hd === 'coin') { ops.push({ pts: ellipsePts(x + 6, y - 34, 34, 34, 20), w: 8, col: INK, fill: PAL.hi }); ops.push({ pts: [[x + 6, y - 52], [x + 6, y - 16]], w: 7, col: INK }); }
  if (hd === 'cup') { ops.push({ pts: [[x - 30, y - 70], [x + 30, y - 70], [x + 24, y + 10], [x - 24, y + 10], [x - 30, y - 70]], w: 8, col: INK, fill: '#fbf7ef' }); ops.push({ pts: [[x - 10, y - 90], [x - 4, y - 120], [x - 12, y - 150]], w: 5, col: PAL.ghost }); }
  // a fall rotates the whole person round the feet and lifts them so they lie ON the floor
  if (P.tip) {
    const a = P.tip, rise = 52 * k * Math.abs(Math.sin(a)), r = (p) => { const q = rot(p, [0, 0], a); return [q[0], q[1] - rise]; };
    for (const op of ops) if (!op.flat) op.pts = op.pts.map(r);
    HC = r(HC); ra = ra.map(r); la = la.map(r);
  }
  return { ops, face: [HC[0] - hr, HC[1] - hr, HC[0] + hr, HC[1] + hr], hands: { r: ra[2], l: la[2] }, head: HC };
}
function poseBox(ops) {
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
  for (const op of ops) { if (op.flat || op.flat2) continue; const p = (op.w || 0) / 2; for (const [x, y] of op.pts) { x0 = Math.min(x0, x - p); x1 = Math.max(x1, x + p); y0 = Math.min(y0, y - p); y1 = Math.max(y1, y + p); } }
  return [x0, y0, x1, y1];
}

// ---- the actor: its place and pose at film time t (pure), then the marker drawing
function actorState(o, t) {
  const D = designOf(o.who), u = t - (o.t0 ?? 0), s = o.s ?? 0.72, x0 = o.x ?? 0;
  const keys = Array.isArray(o.act) ? o.act : [[0, o.act || 'idle']];
  let x = x0, vel = 0, moving = false, dir = o.dir ?? 1;
  if (o.to != null && o.to !== x0) {
    const [m0, m1] = o.move || [0, (o.t1 ?? 2) - (o.t0 ?? 0)], q = seg(u, m0, m1), e = 0.12 / Math.max(0.3, m1 - m0);
    const ease = (v) => (v < e ? v * v / (2 * e) : v > 1 - e ? 1 - (1 - v) * (1 - v) / (2 * e) : v - e / 2) / (1 - e);   // ramps in/out, steady middle
    x = lerp(x0, o.to, ease(q)); const xa = lerp(x0, o.to, ease(seg(u - 1 / 30, m0, m1)));
    vel = (x - xa) * 30; moving = u > m0 && u < m1; if (o.dir == null) dir = o.to > x0 ? 1 : -1;
  }
  const y = o.y ?? 0, run = keys.some((k) => k[1].includes('run')), stride = (run ? 830 : 520) * ((D.legU + D.legL) / 368) * s;
  const phase = Math.abs(x - x0) / stride * TAU;
  return { D, u, s, x, y, dir, vel, moving, phase: moving || o.to != null ? phase : null, keys };
}
function actorPose(o, t, st, extra = {}) {
  const { u, keys } = st;
  let i = 0; while (i < keys.length - 1 && u >= keys[i + 1][0]) i++;
  const A = { ...extra, phase: st.phase, moving: st.moving, seat: o.seat != null ? o.seat / st.s : undefined };
  const cur = actPose(keys[i][1], u - keys[i][0], A);
  if (i === 0) return cur;
  return mixStag(actPose(keys[i - 1][1], u - keys[i - 1][0], A), cur, u - keys[i][0]);
}
const exAt = (o, u) => { const e = o.ex || 'happy'; if (!Array.isArray(e)) return EXS[e] || EXS.happy; let i = 0; while (i < e.length - 1 && u >= e[i + 1][0]) i++; return EXS[e[i][1]] || EXS.happy; };
const talkAt = (o, u) => (o.talk === true ? true : Array.isArray(o.talk) ? u >= o.talk[0] && u < o.talk[1] : false);
// world → actor-local px (feet origin, facing +x)
const toLocal = (st, wx, wy) => [(wx - st.x) / (st.s * st.dir), (wy - st.y) / st.s];
function buildActor(o, t, partnerSt) {
  const st = actorState(o, t), D = st.D, E = exAt(o, st.u);
  const extra = {};
  // targets that need the body: face (cry), belly (laugh), a partner (hug, hand, give)
  if (o.target) extra.target = toLocal(st, o.target[0], o.target[1]);
  if (partnerSt) {
    const P = partnerSt, Dp = P.D;
    const chestY = P.y - P.s * (-(Dp.shY) - 60), waistY = P.y - P.s * (Dp.legU + Dp.legL - 40);
    const hy = Math.max(chestY, Math.min(waistY, st.y - st.s * (-(D.shY) - 40)));
    const side = Math.sign(P.x - st.x) || 1;
    extra.hugT = [toLocal(st, P.x + side * P.s * 40, hy), toLocal(st, P.x + side * P.s * 70, hy + 30 * st.s)];
    const meet = [(st.x + P.x) / 2, Math.min(st.y - st.s * (-(D.shY) - D.armU - D.armL + 24), P.y - P.s * (-(Dp.shY) - Dp.armU - Dp.armL + 24))];   // the higher of the two lowest reaches
    extra.handT = toLocal(st, meet[0], meet[1]); extra.handSide = side === st.dir ? 'r' : 'l';
    extra.partnerHand = toLocal(st, P.x - side * 40 * P.s, P.y - P.s * 330);
  }
  const P = actorPose(o, t, st, extra);
  const r = figOps(D, P, E, { t, talking: talkAt(o, st.u), hold: o.hold, vel: st.vel * st.dir, back: o.back });
  return { st, r };
}
function paintOps(g, ops, t, seed, alpha = 1) {
  const B = Math.floor(t * 8);
  ops.forEach((op, i) => {
    const pts = op.flat || op.flat2 ? op.pts : boil(op.pts, B, i + seed * 61);
    if (op.fill) { g.fillStyle = op.fill; opPath(g, pts); g.fill(); }
    if (op.w > 0) { g.strokeStyle = op.col; g.lineWidth = op.w; opPath(g, pts); g.stroke(); }
  });
}
function drawActor(g, t, o, partner) {
  const ps = partner ? actorState(partner, t) : null, { st, r } = buildActor(o, t, ps);
  g.save(); g.translate(st.x, st.y); g.scale(st.s * st.dir, st.s); g.lineCap = 'round'; g.lineJoin = 'round';
  const Lr = typeof lightAt === 'function' && !o.screen ? lightAt(camAt(t)) : null;
  if (Lr) {   // rim light from the scene's one light, as on Max
    const m0 = g.getTransform(), hx = m0.e + m0.c * -450, hy = m0.f + m0.d * -450, dx = Lr.sx - hx, dy = Lr.sy - hy, dl = Math.hypot(dx, dy) || 1;
    g.save(); g.translate((dx / dl) * 9 / Math.abs(m0.a || 1) * st.dir, (dy / dl) * 9 / Math.abs(m0.d || 1)); g.strokeStyle = Lr.col; g.globalAlpha = 0.9;
    r.ops.forEach((op, i) => { if (op.flat || op.flat2 || !op.w) return; g.lineWidth = op.w + 6; opPath(g, boil(op.pts, Math.floor(t * 8), i + st.D.seed * 61)); if (op.fill) { g.fillStyle = Lr.col; g.fill(); } g.stroke(); });
    g.restore();
  }
  paintOps(g, r.ops, t, st.D.seed);
  if (o.track !== false && typeof track === 'function') {
    const b = poseBox(r.ops); ctx.setTransform(g.getTransform());
    track(o.track || 'hero', b[0], b[1], b[2], b[3], st.D.name);
    if ((o.track || 'hero') === 'hero') track('face', r.face[0], r.face[1], r.face[2], r.face[3]);
    ctx.setTransform(1, 0, 0, 1, 0, 0);
  }
  g.restore();
  const w = (p) => [st.x + p[0] * st.s * st.dir, st.y + p[1] * st.s];
  ACTOR_HANDS[o.name || o.who] = { r: w(r.hands.r), l: w(r.hands.l), head: w(r.head), st };
  return st;
}
function actor(t0, t1, o) { live(t0, t1, (g, t) => drawActor(g, t, { t0, t1, ...o }, o.partner && { t0, t1, ...o.partner })); }
