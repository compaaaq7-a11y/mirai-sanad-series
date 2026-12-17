// =====================================================================
//  characters/stick.js: the round-head stick figure ("Pip"), forward kinematics, drawn as white lines.
//
//    figure(x, ground, pose, o) → joints      draw one figure. x = hip x, ground = floor y (the lowest foot is planted on it
//                                              automatically, so bobbing and crouches need no hip maths).
//        o: { dir: 1|-1 facing, sc: scale, sq: squash (1 = none, <1 = squashed), air: px above the floor, ph: idle clock (s),
//             seed, a: alpha, far: 0..1 dims the far limbs }
//        returns { hand: [[x,y],[x,y]], head: [x,y], hip, foot: [[x,y],[x,y]], top } in logical coordinates (props attach here)
//    pose fields (degrees, 0 = hanging straight down, + = toward the way the figure faces, 180 = straight up):
//        lean (torso, 0 = upright), tilt (head), al1 al2 (near arm: upper, lower), ar1 ar2 (far arm), tl1 tl2 (near leg:
//        thigh, shin), tr1 tr2 (far leg), hx (hip x offset), look (eye shift px)
//    poseKeys(list, L) → pose                 keyframes [[t, pose, ease?], ...]: snappy eased tweens between poses (keys() is engine/safe.js's shot stepper)
//    POSES.idle/reach/cheer/slump/crouch/recoil/push   ready poses for the hero (pass to figure, or mixPose two of them)
//    figure(..., { ex })                      expression on the round head: 'calm' 'happy' 'sad' 'shock' 'firm' (none = the classic one eye)
//    figure(..., { lw })                      line width in logical px before scale (default 11); vertical heroes use 8
//    figure() calls track('hero') / track('face') (engine/safe.js layout QA) unless o.extra
//    walk(phase, o) → pose                    walk cycle (phase in cycles); o: { amp, bend, lean, arms: [a1,a2] to override }
//    sweat(x, y, L) / puff(x, y, L, t0)       small effect drawings
//    story options (characters/cast.js uses them): dims (proportions), hair(J, s, dir, ph) white hair shapes, deco(J, s, dir, ph) grey
//      props worn/held, ik { near, far } world points the hands reach (2-bone IK), plant 'all' (lying/kneeling), kind 'hero'|'extra',
//      name, back (seen from behind, no face), mouth 0..1 (talking), breath (idle amount), track false
// =====================================================================
const FIG = { head: 24, torso: 78, neck: 5, arm1: 44, arm2: 42, leg1: 62, leg2: 62, lw: 11 };
const POSE0 = { lean: 0, tilt: 0, al1: 6, al2: 12, ar1: -6, ar2: -12, tl1: 3, tl2: 0, tr1: -3, tr2: 0, hx: 0, look: 0 };
const P = (p) => Object.assign({}, POSE0, p);
const mixPose = (a, b, u) => { const o = {}; for (const k in POSE0) o[k] = a[k] + (b[k] - a[k]) * u; return o; };
function poseKeys(list, L) {
  const ks = list.map(([t, p, e]) => [t, P(p), e || EZ.o3]);
  if (L <= ks[0][0]) return ks[0][1];
  for (let i = 1; i < ks.length; i++) if (L < ks[i][0]) return mixPose(ks[i - 1][1], ks[i][1], ks[i][2]((L - ks[i - 1][0]) / (ks[i][0] - ks[i - 1][0])));
  return ks[ks.length - 1][1];
}
const POSES = {
  idle: {}, reach: { lean: 8, tilt: -22, al1: 168, al2: 176, ar1: -24, ar2: -12, tl1: 12, tl2: -6, tr1: -16, tr2: -12 },
  cheer: { lean: -3, tilt: -14, al1: 150, al2: 168, ar1: -150, ar2: -168, tl1: 12, tl2: 0, tr1: -12, tr2: 0 },
  slump: { lean: 32, tilt: 34, al1: 12, al2: 6, ar1: 6, ar2: 0, tl1: 26, tl2: -22, tr1: 14, tr2: -16 },
  crouch: { lean: 26, tilt: 30, al1: 40, al2: 70, ar1: 30, ar2: 60, tl1: 78, tl2: -62, tr1: 66, tr2: -72 },
  recoil: { lean: -22, tilt: -16, al1: 125, al2: 150, ar1: -105, ar2: -130, tl1: 26, tl2: 0, tr1: -22, tr2: -12 },
  push: { lean: 30, tilt: -12, al1: 70, al2: 100, ar1: 62, ar2: 95, tl1: 22, tl2: -10, tr1: -26, tr2: -10 },
};
function walk(ph, o = {}) {
  const A = o.amp ?? 28, bend = o.bend ?? 50, f = ph * TAU, g = f + Math.PI;
  const t1 = A * Math.sin(f), t2 = A * Math.sin(g);
  const p = { lean: o.lean ?? 5, tl1: t1, tl2: t1 - bend * (0.5 + 0.5 * Math.cos(f)), tr1: t2, tr2: t2 - bend * (0.5 + 0.5 * Math.cos(g)),
    al1: -0.8 * t1, al2: -0.8 * t1 + 14, ar1: -0.8 * t2, ar2: -0.8 * t2 + 14 };
  if (o.arms) { p.al1 = o.arms[0]; p.al2 = o.arms[1]; p.ar1 = o.arms[2] ?? o.arms[0]; p.ar2 = o.arms[3] ?? o.arms[1]; }
  return P(Object.assign(p, o.extra || {}));
}
const _rad = (d) => (d * Math.PI) / 180;
const _dv = (deg, len) => [Math.sin(_rad(deg)) * len, Math.cos(_rad(deg)) * len];   // from-down angle → x,y

function figure(x, ground, pose, o = {}) {
  const F = o.dims ? Object.assign({}, FIG, o.dims) : FIG;   // per-character proportions (characters/cast.js), default = Pip
  const p = Object.assign({}, POSE0, pose), s = o.sc || 1, dir = o.dir || 1, ph = o.ph || 0, sd = o.seed || 0, br0 = o.breath ?? 1;
  const br = br0 * Math.sin(ph * TAU / 2.3 + sd), sw = br0 * Math.sin(ph * TAU / 3.1 + sd * 1.7);   // idle: never fully still
  const lean = p.lean + 1.3 * br, tilt = p.tilt + 2 * sw;
  let al1 = p.al1 + 2.4 * br, ar1 = p.ar1 - 2.4 * br, al2 = p.al2 + 3 * sw, ar2 = p.ar2 - 3 * sw;
  // local joints, hip at origin, y down, facing +x
  const up = [Math.sin(_rad(lean)), -Math.cos(_rad(lean))];
  const neck = [up[0] * F.torso, up[1] * F.torso];
  const hd = [Math.sin(_rad(lean + tilt)), -Math.cos(_rad(lean + tilt))];
  const head = [neck[0] + hd[0] * (F.head + F.neck), neck[1] + hd[1] * (F.head + F.neck)];
  const sh = [up[0] * (F.torso - 6), up[1] * (F.torso - 6)];
  const leg = (a1, a2) => { const k = _dv(a1, F.leg1), f = _dv(a2, F.leg2); return [k, [k[0] + f[0], k[1] + f[1]]]; };
  const lN = leg(p.tl1, p.tl2), lF = leg(p.tr1, p.tr2);
  const sq = o.sq || 1, air = o.air || 0, hx = p.hx;
  // o.ik = { near: [wx, wy], far: [wx, wy] }: world points the hands reach for (hand holding, hugs, taking a prop); 2-bone IK
  if (o.ik) {
    const low0 = Math.max(lN[1][1], lF[1][1]);
    const toL = (q) => [(q[0] - x) / (dir * s / Math.sqrt(sq)) - hx, (q[1] - ground + air) / (s * sq) + low0];
    const solve = (q) => { const t = toL(q), dx = t[0] - sh[0], dy = t[1] - sh[1], a = F.arm1, b = F.arm2, d = clamp(Math.hypot(dx, dy), Math.abs(a - b) + 1, a + b - 0.5);
      const base = Math.atan2(dx, dy) * 180 / Math.PI, k = Math.acos(clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1)) * 180 / Math.PI;   // from-down angle to target, shoulder bend
      const u = base - k; const e = _dv(u, a); const v = Math.atan2(dx - e[0], dy - e[1]) * 180 / Math.PI; return [u, v]; };   // elbow bends down and back
    if (o.ik.near) [al1, al2] = solve(o.ik.near);
    if (o.ik.far) [ar1, ar2] = solve(o.ik.far);
  }
  const arm = (a1, a2) => { const e = _dv(a1, F.arm1), h = _dv(a2, F.arm2); return [[sh[0] + e[0], sh[1] + e[1]], [sh[0] + e[0] + h[0], sh[1] + e[1] + h[1]]]; };
  const aN = arm(al1, al2), aF = arm(ar1, ar2);
  // o.plant: 'feet' (default: the lowest foot is on the ground) or 'all' (the lowest joint or the head: lying, kneeling, falling)
  const low = o.plant === 'all' ? Math.max(lN[1][1], lF[1][1], lN[0][1], lF[0][1], head[1] + F.head, aN[1][1], aF[1][1], 0) : Math.max(lN[1][1], lF[1][1]);
  const T = (q) => [x + dir * (q[0] + hx) * s / Math.sqrt(sq), ground - air + (q[1] - low) * s * sq];   // squash widens by 1/sqrt(sq)
  const pt = (q) => T(q);
  const J = { hip: pt([0, 0]), neck: pt(neck), head: pt(head), sh: pt(sh), hand: [pt(aN[1]), pt(aF[1])], elbow: [pt(aN[0]), pt(aF[0])], knee: [pt(lN[0]), pt(lF[0])], foot: [pt(lN[1]), pt(lF[1])], s, dir, r: F.head * s, F };
  J.top = J.head[1] - F.head * s;
  // engine/look.js: contact + cast shadow on the floor, then a rim in the light's colour on the side that faces the light
  const lit = typeof LOOK !== 'undefined' && (o.a ?? 1) > 0 && o.rim !== false, Lt = lit ? mainLight() : null;
  const lowY = Math.max(J.foot[0][1], J.foot[1][1], J.head[1] + J.r);
  if (lit && o.shadow !== false && air < 30) castShadow(o.plant === 'all' ? (J.hip[0] + J.head[0]) / 2 : x, ground, (lowY - J.top), (o.plant === 'all' ? 46 + Math.abs(J.head[0] - J.foot[0][0]) / s * 0.4 : 46) * s);
  ctx.save();
  alpha(o.a ?? 1);
  const lw0 = o.lw ?? F.lw;
  ctx.strokeStyle = PAL.white; ctx.lineWidth = lw0 * s; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  const line = (pts, dim) => { ctx.save(); if (dim) ctx.globalAlpha *= (o.far ?? 0.62); ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]); ctx.stroke(); ctx.restore(); };
  const body = () => {
    line([J.sh, J.elbow[1], J.hand[1]], true);
    line([J.hip, J.knee[1], J.foot[1]], true);
    if (o.hair) o.hair(J, s, dir, ph);   // white hair shapes on the head (ponytail, tuft): drawn in the rim pass too
    line([J.hip, J.neck]);
    line([J.hip, J.knee[0], J.foot[0]]);
    line([J.sh, J.elbow[0], J.hand[0]]);
    ctx.beginPath(); ctx.arc(J.head[0], J.head[1], F.head * s, 0, TAU); ctx.fill();
  };
  if (Lt) {
    const m = ctx.getTransform(), lx = (Lt.sx - m.e) / m.a, ly = (Lt.sy - m.f) / m.d, dx = lx - J.neck[0], dy = ly - J.neck[1], dl = Math.hypot(dx, dy) || 1, off = 3 * s;
    ctx.save(); ctx.translate((dx / dl) * off, (dy / dl) * off); ctx.strokeStyle = ctx.fillStyle = Lt.color; ctx.shadowColor = rgba(Lt.color, 0.45); ctx.shadowBlur = 12; ctx.globalAlpha *= 0.85;
    ctx.lineWidth = (lw0 + 1) * s; body(); ctx.restore();
  }
  if (o.gap) {   // a keyline in the ground colour around the figure: two touching figures (hug, hands, a crowd) stay two, never one white blob
    ctx.save(); ctx.strokeStyle = ctx.fillStyle = typeof o.gap === 'string' ? o.gap : (typeof LOOK !== 'undefined' && LOOK.g ? mixHex(LOOK.g.back, '#000000', 0.55) : '#000');
    ctx.lineWidth = (lw0 + 9) * s; const r0 = F.head; F.head = r0 + 4.5; body(); F.head = r0; ctx.restore();
  }
  ctx.fillStyle = PAL.white; body();
  const fs = s * F.head / 24;   // face features scale with the head (a child's big head gets big features)
  if (o.back) { /* seen from behind (over-the-shoulder): no features */ }
  else if (o.ex) face(J.head, fs, dir, o.ex, o.ph || 0, o);
  else { ctx.fillStyle = '#000'; ctx.beginPath(); ctx.arc(J.head[0] + dir * (9 + p.look) * fs, J.head[1] - 2 * fs, 4.4 * fs, 0, TAU); ctx.fill(); }   // one eye, looks where the figure faces
  if (o.deco) o.deco(J, s, dir, ph);   // grey props worn or held (glasses, a cane), over the white figure
  ctx.restore();
  const kind = o.kind || 'hero';
  if (typeof track === 'function' && !o.extra && o.track !== false) {   // engine/safe.js layout QA: the whole figure (hands included) and the head
    const xs = [J.head[0] - F.head * s, J.head[0] + F.head * s, J.hand[0][0], J.hand[1][0], J.foot[0][0], J.foot[1][0], J.elbow[0][0], J.elbow[1][0], J.knee[0][0], J.knee[1][0]], ys = [J.top, J.hand[0][1], J.hand[1][1], J.foot[0][1], J.foot[1][1]];
    const pad = lw0 * s / 2 + (o.padX || 0);
    track(kind, Math.min(...xs) - pad, Math.min(...ys) - pad, Math.max(...xs) + pad, Math.max(...ys) + pad, o.name || '');
    if (!o.back) track('face', J.head[0] - F.head * s, J.head[1] - F.head * s, J.head[0] + F.head * s, J.head[1] + F.head * s, o.name || '');
  }
  return J;
}
// the round head's features (black on white): eye, brow, mouth; s = feature scale, dir = facing
//   ex: 'calm' 'happy' 'sad' (a tear) 'cry' (tears stream) 'shock'/'surprised' 'firm' 'angry' 'scared' (trembles) 'laugh' (eyes shut, open mouth)
//   o.mouth 0..1 (talking: the mouth opens by that much over the expression's mouth), o.look (eye shift px), o.blink false = never blinks
function face(h, s, dir, ex, ph, o = {}) {
  if (ex === 'surprised') ex = 'shock';
  const tr = ex === 'scared' ? Math.sin(ph * 70) * 0.8 * s : 0;   // scared: the head trembles
  const ex0 = h[0] + dir * (9 + (o.look || 0)) * s + tr, ey = h[1] - 3 * s, blink = o.blink !== false && ex !== 'laugh' && (Math.floor(ph * 8 + (o.seed || 0) * 5) % 31 === 4);
  ctx.save(); ctx.fillStyle = '#000'; ctx.strokeStyle = '#000'; ctx.lineCap = 'round'; ctx.lineWidth = 3.2 * s;
  const line = (x0, y0, x1, y1) => { ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke(); };
  if (blink) line(ex0 - 4 * s, ey, ex0 + 4 * s, ey);
  else if (ex === 'happy') { ctx.beginPath(); ctx.arc(ex0, ey + 2 * s, 5 * s, Math.PI * 1.1, Math.PI * 1.9); ctx.stroke(); }
  else if (ex === 'laugh') { ctx.beginPath(); ctx.moveTo(ex0 - 5 * s, ey - 2 * s); ctx.lineTo(ex0 + dir * 1 * s, ey + 1 * s); ctx.lineTo(ex0 - 5 * s, ey + 4 * s); ctx.stroke(); }
  else if (ex === 'shock' || ex === 'scared') { ctx.beginPath(); ctx.arc(ex0, ey - 1 * s, 6.5 * s, 0, TAU); ctx.stroke(); ctx.beginPath(); ctx.arc(ex0 + dir * 1.2 * s, ey - 1 * s, (ex === 'scared' ? 1.8 : 2.6) * s, 0, TAU); ctx.fill(); }
  else { ctx.beginPath(); ctx.arc(ex0, ey + (ex === 'sad' || ex === 'cry' ? 1.5 * s : 0), 4.6 * s, 0, TAU); ctx.fill(); }
  const by = ey - 9 * s;   // brow: the inner end is toward the back of the head
  if (ex === 'sad' || ex === 'cry' || ex === 'scared') line(ex0 - dir * 6 * s, by - 3 * s, ex0 + dir * 5 * s, by + 1 * s);
  else if (ex === 'firm') line(ex0 - dir * 6 * s, by + 2 * s, ex0 + dir * 6 * s, by - 2 * s);
  else if (ex === 'angry') { ctx.lineWidth = 4.2 * s; line(ex0 - dir * 6 * s, by - 3 * s, ex0 + dir * 7 * s, by + 4 * s); ctx.lineWidth = 3.2 * s; }
  else if (ex === 'shock') line(ex0 - dir * 6 * s, by - 4 * s, ex0 + dir * 6 * s, by - 4 * s);
  const mx = h[0] + dir * 11 * s + tr, my = h[1] + 10 * s, mo = clamp(o.mouth || 0);
  if (mo > 0.05) { ctx.beginPath(); ctx.ellipse(mx, my + 1 * s, (3 + 2.5 * (1 - mo)) * s, (1.2 + 5 * mo) * s, 0, 0, TAU); ctx.fill(); }   // talking: open by mo
  else if (ex === 'happy') { ctx.beginPath(); ctx.moveTo(mx - 6 * s, my - 2 * s); ctx.quadraticCurveTo(mx, my + 7 * s, mx + 6 * s, my - 2 * s); ctx.closePath(); ctx.fill(); }
  else if (ex === 'laugh') { const op = 1 + 0.35 * Math.abs(Math.sin(ph * 14)); ctx.beginPath(); ctx.moveTo(mx - 7 * s, my - 3 * s); ctx.quadraticCurveTo(mx, my + 10 * s * op, mx + 7 * s, my - 3 * s); ctx.closePath(); ctx.fill(); }
  else if (ex === 'shock') { ctx.beginPath(); ctx.ellipse(mx, my + 1 * s, 3.4 * s, 4.6 * s, 0, 0, TAU); ctx.fill(); }
  else if (ex === 'scared') { ctx.beginPath(); for (let i = 0; i <= 4; i++) { const xx = mx - 6 * s + i * 3 * s, yy = my + (i % 2 ? -1.5 : 1.5) * s; i ? ctx.lineTo(xx, yy) : ctx.moveTo(xx, yy); } ctx.stroke(); }   // wobbly mouth
  else if (ex === 'angry') { ctx.beginPath(); ctx.moveTo(mx - 6 * s, my + 3 * s); ctx.lineTo(mx - 2 * s, my); ctx.lineTo(mx + 5 * s, my + 2 * s); ctx.stroke(); }
  else if (ex === 'sad' || ex === 'cry') { ctx.beginPath(); ctx.moveTo(mx - 5 * s, my + 3 * s); ctx.quadraticCurveTo(mx, my - 2 * s, mx + 5 * s, my + 3 * s); ctx.stroke(); }
  else line(mx - 5 * s, my, mx + 5 * s, my - (ex === 'firm' ? 0.5 : -1) * s);
  if (ex === 'sad') { ctx.fillStyle = PAL.g1; ctx.beginPath(); ctx.ellipse(ex0 - dir * 2 * s, ey + 8 * s + (Math.floor(ph * 6) % 3) * 2 * s, 2 * s, 3.4 * s, 0, 0, TAU); ctx.fill(); }
  if (ex === 'cry') {   // tears: a stream down the cheek + drops falling off the chin, in the light's colour so they catch the light
    const tc = typeof LOOK !== 'undefined' ? LOOK.g.light : PAL.g1; ctx.strokeStyle = tc; ctx.fillStyle = tc; ctx.lineWidth = 2.6 * s;
    ctx.beginPath(); ctx.moveTo(ex0 - dir * 1 * s, ey + 5 * s); ctx.quadraticCurveTo(ex0 - dir * 3 * s, ey + 12 * s, ex0 - dir * 1.5 * s, ey + 19 * s); ctx.stroke();
    for (let i = 0; i < 2; i++) { const u = (ph * 1.6 + i * 0.5) % 1; ctx.globalAlpha *= 1; ctx.beginPath(); ctx.ellipse(ex0 - dir * 1.5 * s, ey + 20 * s + u * 26 * s, 2.2 * s, 3.4 * s, 0, 0, TAU); ctx.fill(); }
  }
  if (ex === 'angry') { ctx.strokeStyle = PAL.g1; ctx.lineWidth = 2.6 * s; const vx = h[0] - dir * 14 * s, vy = h[1] - 22 * s; for (const a of [0, 1]) { ctx.beginPath(); ctx.arc(vx + a * 7 * s, vy - a * 5 * s, 4 * s, 0, Math.PI * 0.8); ctx.stroke(); } }   // anger mark
  ctx.restore();
}
// effects --------------------------------------------------------------
function sweat(x, y, L, n = 3) {                            // drops that bead, fall and fade, staggered
  ctx.save(); ctx.fillStyle = PAL.g1;
  for (let i = 0; i < n; i++) {
    const u = (((L * 1.4 + i / n) % 1) + 1) % 1, a = Math.sin(u * Math.PI);
    ctx.globalAlpha = GA * a * 0.9; ctx.beginPath(); ctx.ellipse(x + i * 15 - 14 + 6 * u, y - 20 + u * 62, 5, 8, 0, 0, TAU); ctx.fill();
  }
  ctx.restore();
}
function puff(x, y, L, t0, n = 5, r = 16) {                 // dust ring: grey dots drift out and fade
  if (L < t0 || L > t0 + 0.8) return;
  const u = (L - t0) / 0.8; ctx.save(); ctx.fillStyle = PAL.g1;
  for (let i = 0; i < n; i++) {
    const a = Math.PI + (i / (n - 1)) * Math.PI * 0.9 + (i % 2 ? 0.05 : 0), d = 12 + 60 * EZ.o3(u);
    ctx.globalAlpha = GA * (1 - u) * 0.8; ctx.beginPath(); ctx.arc(x + Math.cos(a) * d * (i % 2 ? 1 : -1), y - 6 + Math.sin(a) * d * 0.5, r * (1 - u * 0.5) * (0.6 + 0.1 * (i % 3)), 0, TAU); ctx.fill();
  }
  ctx.restore();
}
