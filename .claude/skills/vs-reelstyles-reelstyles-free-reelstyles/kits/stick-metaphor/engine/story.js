// =====================================================================
//  engine/story.js: the story engine of the stick-metaphor look. A film = one SHOT LIST; this file turns it into beats with
//  framing, camera moves, cuts, acting, word-level subtitles and sound cues. Load after characters/cast.js and sets/places.js.
//  Plain JavaScript, no tools of any one AI: Claude Code, Codex and Cursor edit the same shot list.
//
//    storyFilm(SHOTS, { words, end, dur })   register every shot as a beat, the end card, the cues; returns the length (s)
//    one shot = {
//      set: 'home' | 'street' | 'park' | 'school' | 'yard' | 'bus' | 'shop'   (sets/places.js), setOpts: { lamp, door, ... }
//      time: 'day' | 'dawn' | 'dusk' | 'evening' | 'night' | 'sad' | 'warm'   (the grade; or grade: GRADES name)
//      dur: seconds (1.6-2.6; a new picture every <= 2 s reads best)
//      cast: [{ who: 'child'|'woman'|'man'|'elder'|'pip', x: 420 | [x0, x1] (walks/runs from x0 to x1), dir: 1|-1, act: ACT name,
//               ex: 'happy' | [[0, 'scared'], [1.1, 'happy']], at: s (act start), hold: 'lantern', lit: 0..1, with: index (hug/hands),
//               says: true (mouth follows the words), move: [t0, t1] (when it walks) }]      cast[lead] is the hero the camera frames
//      lead: 0, size: 'wide' | 'full' | 'medium' | 'close' | 'ecu' | 'ots' | 'two', move: 'push' | 'pull' | 'pan' | 'tilt' |
//            'truck' | 'shake' | 'focus' | 'drift' (join two: 'push+shake'), cut: 'hard' | 'match' | 'whip' | 'smash' | 'flash' |
//            'dip' | 'time' (cut INTO this shot), card: '20 YEARS LATER' (time cut), sub: 'the words on screen', sfx: [{ t, s }],
//      props(L, gy, shot): draw the shot's key prop on the subject plane (a kite, a letter); beat: 'hook'|'build'|'turn'|'payoff'|'end'
//    }
//    SIZES   framing per shot size: the lead's height as a share of the frame + where its feet land on screen (owner 12-11: wides
//            carry the film, the whole figure at 25-45% with the place around; close-ups over 60% at most 20% of the film)
//    CAM     one-line camera moves: CAM.push(), CAM.pull(), CAM.pan(), CAM.tilt(), CAM.truck(), CAM.shake(), CAM.focus(), CAM.drift()
//    CUT     cut effects drawn over the first/last frames of a shot: hard, match, whip, smash, flash, dip, time
//    subtitles: word by word from WORDS ([{ word, start, end }] in film seconds: Whisper / ElevenLabs alignment, tools/words.mjs),
//            or spread over each shot's `sub` when there is no voice. <= 4 words on screen, the spoken word in yellow, in the band
//            above every head (y 270-500), complete from its first frame.
//    window.__cues   sound cues [{ t, s, v }] for ../../tools/sfx.mjs (one per cut, fall, jump, light, payoff; tools/story-cues.mjs)
// =====================================================================
const SIZES = {   // frac = the lead's STANDING height (never its pose) as a share of the frame: a crouch or a seat reads smaller, never zoomed in
  wide:   { frac: 0.3, feet: 1640 },    // establishing: the place is the picture, the figure whole and small
  full:   { frac: 0.34, feet: 1660 },   // full figure with room around (the default)
  two:    { frac: 0.33, feet: 1650 },   // two-shot: frames the group, not only the lead
  medium: { frac: 0.39, feet: 1680 },   // medium-wide: still head to feet, the acting reads
  ots:    { frac: 0.31, feet: 1640 },   // over the shoulder: the near character soft, back to us, in a lower corner
  close:  { frac: 0.44, feet: 1700 },   // a short beat for a face, still head to feet (fix round 12-11: 0.53 read as 60-70% on stills)
  ecu:    { frac: 0.5, feet: 1730 },    // the tightest this look goes: 1-1.5 s, at most 2 per film
};
const GRADE_OF = { day: 'day', morning: 'dawn', dawn: 'dawn', dusk: 'dusk', evening: 'ember', warm: 'ember', inside: 'ember', night: 'night', sad: 'cold', cold: 'cold', gold: 'gold', payoff: 'gold' };
const STORY = { shots: [], words: null, dur: 0, cues: [] };

// ---- camera moves: each returns a function (u = 0..1 eased progress, L, d, sh) → { dz (zoom factor), dx, dy (world), sx, sy (screen) }
const _n = (t, a) => Math.sin(t * 1.7 + a) * 0.5 + Math.sin(t * 3.1 + a * 2) * 0.3 + Math.sin(t * 6.3 + a * 3) * 0.2;   // smooth noise
const CAM = {
  drift: (amt = 0.07) => (u) => ({ dz: 1 + amt * u, dx: -22 + 44 * u }),                                    // never fully still
  push: (from = 0.8, to = 1.05) => (u) => ({ dz: lerp(from, to, u), dx: -14 + 28 * u }),                    // move in on the face/act: starts wider than the size, ends just past it, so the two stills of a shot differ
  pull: (from = 1.08, to = 0.8) => (u) => ({ dz: lerp(from, to, u), dx: 14 - 28 * u }),                     // reveal the place
  pan: (from = 150, to = 0) => (u, L, d, sh) => ({ dz: 1.0, dx: lerp(from, to, u) * (sh._dir || 1) }),      // sweep onto the subject
  tilt: (from = -80, to = 0) => (u) => ({ dz: 0.95, dy: lerp(from, to, u) }),                               // from the sky/ceiling down
  truck: (amt = 1) => (u) => ({ dz: 1.02, follow: amt }),                                                     // travel with the walker: layers slide
  shake: (amp = 7) => (u, L) => ({ dz: 1.02, sx: amp * _n(L * 2.4, 1), sy: amp * 0.7 * _n(L * 2.1, 4) }),   // handheld
  focus: (blur = 7) => (u) => ({ dz: 1 + 0.03 * u, blur: (f) => (f < 0.9 ? blur * EZ.io(u * 1.6) * (1 - f) * 1.6 : 0) }),   // rack focus: the world behind goes soft
};
const camOf = (m) => (Array.isArray(m) ? m : typeof m === 'function' ? [m] : (m || 'drift').split('+').map((n) => (CAM[n.trim()] ? CAM[n.trim()]() : CAM.drift())));   // 'push+shake', a CAM call, or a list of them

// ---- cut effects (into a shot): in(L) draws over the first frames, out(L, d) over the last frames of the previous shot
const CUT = {
  hard: {}, match: {},
  whip: { inDur: 0.22, outDur: 0.2, cam: (L, d, side) => (side === 'in' ? -(1 - EZ.o3(L / 0.22)) : EZ.i3(1 - (d - L) / 0.2)) },   // camera slams sideways
  smash: { inDur: 0.3, zoom: (L) => 1 + 0.14 * (1 - EZ.o3(L / 0.3)), shake: (L) => 14 * (1 - seg(L, 0, 0.35)) },
  flash: { inDur: 0.16 },
  dip: { inDur: 0.22, outDur: 0.22 },
  time: { inDur: 1.0 },
};

// ---- the lead's size in world px (measured on an invisible pass, cached per shot) and where things stand at time L
function castState(sh, L, d) {
  for (const c of sh.cast) {
    const D = CAST[c.who], s = (c.sc ?? 1) * D.sc, dims = Object.assign({}, FIG, D.dims), legs = (dims.leg1 + dims.leg2) / 124;
    if (Array.isArray(c.x)) { const [m0, m1] = c.move || [0, d], u = seg(L, m0, m1), k = c.ease === false ? u : (u < 0.12 ? 0.5 * u * u / 0.12 : u > 0.88 ? 1 - 0.5 * (1 - u) * (1 - u) / 0.12 - 0.06 : u - 0.06) / 0.88;
      c._x = lerp(c.x[0], c.x[1], clamp(k)); const cyc = (c.act === 'run' ? 330 : 232) * legs * s; c._phase = Math.abs(c._x - c.x[0]) / cyc + (c.ph0 || 0); c._moving = L > m0 && L < m1; }
    else { c._x = c.x ?? 500; c._phase = null; }
    if (c.dir == null && Array.isArray(c.x)) c.dir = c.x[1] >= c.x[0] ? 1 : -1;
  }
}
function leadBox(sh, d) {
  if (sh._box) return sh._box;
  const c = sh.cast[sh.lead ?? 0]; let y0 = 1e9, y1 = -1e9, x0 = 1e9, x1 = -1e9;
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  let off = 0, hs = 0; for (const t of [0.05, d * 0.5, d - 0.05]) { castState(sh, t, d); const J = actor(c, t, d, 800, { a: 0, extra: true, rim: false, shadow: false });
    const r = J.r; const ya = Math.min(J.top, J.hand[0][1], J.hand[1][1]), yb = Math.max(J.foot[0][1], J.foot[1][1], J.head[1] + r); hs += (yb - ya) / 3; y0 = Math.min(y0, ya); y1 = Math.max(y1, yb); x0 = Math.min(x0, J.head[0] - r, J.foot[0][0], J.hand[0][0]); x1 = Math.max(x1, J.head[0] + r, J.foot[1][0], J.hand[1][0]);
    const xs = [J.head[0] - r, J.head[0] + r, ...J.foot.map((q) => q[0]), ...J.hand.map((q) => q[0]), ...J.knee.map((q) => q[0])]; off += ((Math.min(...xs) + Math.max(...xs)) / 2 - c._x) / 3; }
  ctx.restore();
  const st = standH(c.who) * (c.sc ?? 1) * CAST[c.who].sc;   // frame on the standing height: a crouch, a seat or a fall never zooms the camera in
  return (sh._box = { h: Math.max(60, hs, 0.75 * st), w: x1 - x0, off });   // the mean pose height: a fall or a jump does not throw the framing
}
// the camera of one shot at local time L → { z, x, y, sx, sy } for engine/runtime.js
function shotCam(sh, L, d) {
  const size = SIZES[sh.size] || SIZES.full, lead = sh.cast[sh.lead ?? 0], box = leadBox(sh, d), gy = 800;
  castState(sh, L, d);
  const frac = sh.frac ?? size.frac, feetY = sh.feetY ?? size.feet;   // a match cut keeps the subject's screen x, the size stays its own
  let z = (frac * H) / (box.h * S);
  const u = EZ.io(L / d); let dz = 1, dx = 0, dy = 0, sx = 0, sy = 0, follow = 0, blur = null;
  for (const m of sh._moves) { const r = m(u, L, d, sh); dz *= r.dz ?? 1; dx += r.dx || 0; dy += r.dy || 0; sx += r.sx || 0; sy += r.sy || 0; follow = Math.max(follow, r.follow || 0); if (r.blur) blur = r.blur; }
  z *= dz;
  const cut = CUT[sh.cut] || {}; if (cut.zoom && L < cut.inDur) z *= cut.zoom(L); if (cut.shake && L < 0.4) { sx += cut.shake(L) * _n(L * 30, 2); sy += cut.shake(L) * _n(L * 27, 5); }
  // focus x: the group (two-shot / static) or the lead live (truck)
  const xs = sh.cast.filter((c, i) => !(sh.size === 'ots' && i === sh._ots)).map((c) => c._x), group = (Math.min(...xs) + Math.max(...xs)) / 2;
  if (sh._x0 == null) {   // the group's centre at the first frame, and the span it covers over the whole shot (deterministic for any seek order)
    const at = (t) => { castState(sh, t, d); return sh.cast.filter((c, i) => !(sh.size === 'ots' && i === sh._ots)).map((c) => c._x); };
    const x0 = at(0), xm = at(d / 2), x1 = at(d), all = [...x0, ...xm, ...x1], w = (a) => Math.max(...a) - Math.min(...a); sh._x0 = (Math.min(...x0) + Math.max(...x0)) / 2;
    sh._mid = (Math.min(...all) + Math.max(...all)) / 2; sh._span = w(all); sh._width = Math.max(w(x0), w(xm), w(x1)); castState(sh, L, d); }
  // fix round 12-11: a static camera frames the whole path (a walk that starts at one edge never leaves through the other), and
  // the group always fits: every hip inside x 65+190 .. 940-190 (room for heads, arms, a cane), else the camera pulls back
  { const sp = follow ? sh._width : sh._span; if (sp > 1) z = Math.min(z, dz * (VSAFE.fx1 - VSAFE.fx0 - 380) / (sp * S)); }   // a truck travels with the group: only its width counts
  const x0s = follow ? sh._x0 : sh._mid;
  let fx = follow ? lerp(x0s, group, follow) : x0s;   // truck: the camera travels with the group
  fx += box.off * (xs.length > 1 ? 0.5 : 1);           // centre the pose (a crouch leans forward of the hip), not the hip
  let Xs = sh.screenX ?? (sh._match ? sh._match.x : sh.size === 'ots' ? (sh._otsSide > 0 ? 430 : 640) : 520);
  const k = S * z; let cx = fx + dx - (Xs - CX) / k, cy = gy + dy - (feetY - CY) / k;
  const nxt = STORY.shots[sh._i + 1], ncut = nxt && CUT[nxt.cut];
  if (cut.cam && L < cut.inDur) cx += cut.cam(L, d, 'in') * 170 / k;   // a short slam (170 px) + speed lines: the cast stays whole            // whip in: arrive from the side
  if (ncut && ncut.cam && d - L < ncut.outDur) cx += ncut.cam(L, d, 'out') * 170 / k;   // whip out of this shot
  sh._end = { frac, feet: feetY, x: Xs };
  LOOK.blur = blur ? (f) => blur(f) : null;
  return { z, x: cx, y: cy, sx: sx / S, sy: sy / S };
}

// ---- subtitles: chunks of <= 4 words, the spoken word in the accent, in the band above every head
function storyWords() {
  if (STORY.words) return STORY.words;
  const out = [];
  for (const sh of STORY.shots) { if (!sh.sub) continue; const ws = sh.sub.split(/\s+/).filter(Boolean), t0 = sh.t0 + (sh.cut === 'time' ? CUT.time.inDur : 0.02), t1 = sh.t1 - 0.12, dt = (t1 - t0) / ws.length;
    const per = Math.ceil(ws.length / Math.ceil(ws.length / 4));   // 6 words = 3 + 3, never 4 + 2
    ws.forEach((w, i) => out.push({ word: w, start: t0 + i * dt, end: t0 + (i + 0.92) * dt, shot: sh._i, brk: i > 0 && i % per === 0 })); }
  return (STORY.words = out);
}
function chunks() {
  if (STORY._chunks) return STORY._chunks;
  const ws = storyWords(), out = []; let cur = [];
  const shotOf = (w) => (w.shot != null ? w.shot : STORY.shots.findIndex((s) => w.start >= s.t0 && w.start < s.t1));
  ws.forEach((w, i) => { const prev = ws[i - 1];
    if (cur.length && (w.brk || (w.brk == null && cur.length >= 4) || shotOf(w) !== shotOf(prev) || w.start - prev.end > 0.45 || /[.!?]$/.test(prev.word))) { out.push(cur); cur = []; }
    cur.push(w); });
  if (cur.length) out.push(cur);
  const endOf = (c) => { const k = shotOf(c[0]); return k >= 0 && STORY.shots[k] ? STORY.shots[k].t1 : 1e9; };   // a chunk never runs into the next shot (its face may sit there)
  return (STORY._chunks = out.map((c, i) => ({ words: c, t0: i === 0 ? Math.min(0, c[0].start) : c[0].start, t1: Math.min(endOf(c), out[i + 1] ? Math.min(out[i + 1][0].start, c[c.length - 1].end + 0.6) : c[c.length - 1].end + 0.6) })));
}
function subtitles(t) {
  const ch = chunks().find((c) => t >= c.t0 && t < c.t1); if (!ch) return;
  const heads = LAYOUT.filter((b) => b.kind === 'face' || b.kind === 'hero' || b.kind === 'extra'), top = Math.min(1e9, ...heads.map((b) => b.y0));
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1;
  let sz = 84; const words = ch.words.map((w) => String(w.word).toUpperCase().replace(/[^A-Z0-9'?!.,\-]/g, ''));
  const setf = () => { ctx.font = `800 ${sz}px ${FONT}`; ctx.letterSpacing = `${sz * 0.04}px`; }; setf();
  const space = () => ctx.measureText(' ').width;
  const lay = () => { const lines = [[]]; let w = 0; words.forEach((wd, i) => { const ww = ctx.measureText(wd).width; if (lines[lines.length - 1].length && w + space() + ww > 760) { lines.push([]); w = 0; } lines[lines.length - 1].push(i); w += (w ? space() : 0) + ww; }); return lines; };
  let lines = lay(); while (sz > 64 && lines.length > 2) { sz -= 4; setf(); lines = lay(); }
  const lh = sz * 1.12, bh = lines.length * lh + 26, cx = 513;
  const cy = clamp(Math.min(VSAFE.ly1 - bh / 2, top - 34 - bh / 2), VSAFE.ly0 + bh / 2, 1e9);
  let wmax = 0; ctx.textBaseline = 'middle'; ctx.textAlign = 'left'; ctx.lineJoin = 'round';
  lines.forEach((ln, j) => {
    const lw = ln.reduce((a, i) => a + ctx.measureText(words[i]).width, 0) + space() * (ln.length - 1); wmax = Math.max(wmax, lw); let x = cx - lw / 2; const y = cy - bh / 2 + 13 + lh * (j + 0.5);
    for (const i of ln) { const w = ch.words[i], on = t >= w.start && t < (ch.words[i + 1] ? Math.max(w.end, ch.words[i + 1].start) : ch.t1), said = t >= w.start;
      ctx.lineWidth = sz * 0.16; ctx.strokeStyle = 'rgba(0,0,0,0.85)'; ctx.strokeText(words[i], x, y);
      ctx.fillStyle = on ? PAL.accent : said ? PAL.white : 'rgba(244,244,240,0.78)'; ctx.fillText(words[i], x, y);
      if (on) { ctx.fillStyle = PAL.accent; ctx.fillRect(x, y + sz * 0.5, ctx.measureText(words[i]).width, 7); }
      x += ctx.measureText(words[i]).width + space(); }
  });
  ctx.restore();
  LAYOUT.push({ kind: 'label', name: words.join(' '), x0: cx - wmax / 2, y0: cy - bh / 2, x1: cx + wmax / 2, y1: cy + bh / 2 });
}
// the time-jump card ("20 YEARS LATER"): big caps in the label band over the new shot, hard in and out
function timeCard(str) {
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); let sz = 96; ctx.font = `800 ${sz}px ${FONT}`; ctx.letterSpacing = `${sz * 0.06}px`;
  while (ctx.measureText(str).width > 760 && sz > 64) { sz -= 4; ctx.font = `800 ${sz}px ${FONT}`; }
  const w = ctx.measureText(str).width, cy = 380; ctx.fillStyle = 'rgba(0,0,0,0.55)'; ctx.fillRect(513 - w / 2 - 34, cy - sz * 0.8, w + 68, sz * 1.7);
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = PAL.white; ctx.fillText(str, 513 + sz * 0.03, cy); ctx.fillStyle = PAL.accent; ctx.fillRect(513 - 70, cy + sz * 0.62, 140, 10); ctx.restore();
  LAYOUT.push({ kind: 'label', name: str, x0: 513 - w / 2, y0: cy - sz * 0.8, x1: 513 + w / 2, y1: cy + sz * 0.8 });
}

// ---- draw one shot
function drawShot(sh, L, d) {
  castState(sh, L, d);
  const gy0 = 800, lead = sh.lead ?? 0;
  // talking mouths follow the words inside this shot
  for (const c of sh.cast) if (c.says) c._words = storyWords().filter((w) => w.start < sh.t1 && w.end > sh.t0).map((w) => ({ start: w.start - sh.t0, end: w.end - sh.t0 }));
  const subject = (gy) => {
    // lantern light first: figures drawn after it get the rim + shadow from it
    for (const c of sh.cast) if (c.hold === 'lantern' && (c.lit ?? 1) > 0.05 && !(sh.size === 'ots' && sh.cast.indexOf(c) === sh._ots)) { const [lx, ly] = lanternLight(c, L, d, gy); const on = c.lit ?? 1;
      lightAt(lx, ly, { r: 420, a: on, color: '#ffc65a', key: true }); pool(lx, gy, 300, on * 0.85, '#ffc65a'); }
    if (sh.props) sh.props(L, gy, sh);
    const Js = {};
    const dry = (i) => { const c = sh.cast[i]; return actor(c, L, d, gy, { a: 0, extra: true, rim: false, shadow: false }); };
    const order = sh.cast.map((c, i) => i).filter((i) => !(sh.size === 'ots' && i === sh._ots)).sort((a, b) => (sh.cast[a].z ?? 0) - (sh.cast[b].z ?? 0) || (a === lead) - (b === lead));
    for (const i of order) {
      const c = sh.cast[i]; let w = null;
      if (c.with != null && sh.cast[c.with]) { const pc = sh.cast[c.with], pJ = Js[c.with] || dry(c.with), myJ = dry(i); w = { J: pJ, x: pc._x, handY: (pJ.hand[0][1] + myJ.hand[0][1]) / 2 + 6 }; }
      Js[i] = actor(c, L, d, gy, { kind: i === lead ? 'hero' : 'extra', with: w });
    }
  };
  const place = PLACE[sh.set] || PLACE.home;
  place(L, sh.setOpts || {}, subject);
  // over the shoulder: the near character in front of the lens, big, back to us, soft (depth of field), feet below the frame
  if (sh.size === 'ots' && sh._ots != null) {
    const c = Object.assign({}, sh.cast[sh._ots], { back: true, says: false }), hpx = H * 0.36, k2 = hpx / standH(c.who), X = sh._otsSide > 0 ? 840 : 240;   // 36%, half under the frame: a shoulder, never a wall
    ctx.save(); ctx.setTransform(k2, 0, 0, k2, X, H + 70); ctx.filter = 'blur(3px)'; c._x = 0;
    actor(c, L, d, 0, { kind: 'extra', track: false }); ctx.restore();
  }
  // cut overlays
  const cut = CUT[sh.cut] || {}, nxt = STORY.shots[sh._i + 1];
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (sh.cut === 'flash' && L < cut.inDur) { ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = rgba(LOOK.g.light, 0.55 * (1 - EZ.o2(L / cut.inDur))); ctx.fillRect(0, 0, W, H); }
  if (sh.cut === 'dip' && L < cut.inDur) { ctx.fillStyle = rgba(mixHex(LOOK.g.glow, '#000000', 0.55), 0.8 * (1 - EZ.o2(L / cut.inDur))); ctx.fillRect(0, 0, W, H); }
  if (nxt && nxt.cut === 'dip' && d - L < CUT.dip.outDur) { ctx.fillStyle = rgba(mixHex(LOOK.g.glow, '#000000', 0.55), 0.8 * EZ.i2(1 - (d - L) / CUT.dip.outDur)); ctx.fillRect(0, 0, W, H); }
  const whipIn = cut.cam && L < cut.inDur, whipOut = nxt && CUT[nxt.cut] && CUT[nxt.cut].cam && d - L < CUT[nxt.cut].outDur;
  if (whipIn || whipOut) { const k = whipIn ? 1 - L / cut.inDur : 1 - (d - L) / CUT[nxt.cut].outDur, r = rng(Math.floor(TT * 30)); ctx.globalCompositeOperation = 'lighter'; ctx.strokeStyle = rgba(LOOK.g.light, 0.22 * k); ctx.lineWidth = 6;
    for (let i = 0; i < 14; i++) { const y = 200 + r() * 1500, x = r() * W; ctx.beginPath(); ctx.moveTo(x - 260 * k, y); ctx.lineTo(x + 260 * k, y); ctx.stroke(); } }   // speed lines
  ctx.restore();
  if (sh.cut === 'time' && L < cut.inDur && sh.card) timeCard(String(sh.card).toUpperCase());
  else subtitles(TT);
}

// ---- the film
function storyFilm(SHOTS, o = {}) {
  if (o.words) STORY.words = o.words.map((w) => ({ word: w.word ?? w.text, start: +w.start, end: +w.end }));
  let t = 0;
  SHOTS.forEach((sh, i) => {
    sh._i = i; sh.t0 = t; sh.dur = sh.dur ?? 2; sh.t1 = t + sh.dur; t += sh.dur;
    sh.cast = (sh.cast || []).map((c) => Object.assign({}, c));
    sh._moves = camOf(sh.move);
    if (sh.size === 'ots') { sh._ots = sh.ots ?? sh.cast.findIndex((c, k) => k !== (sh.lead ?? 0)); const near = sh.cast[sh._ots], ld = sh.cast[sh.lead ?? 0]; sh._otsSide = near && ld && (Array.isArray(near.x) ? near.x[0] : near.x) > (Array.isArray(ld.x) ? ld.x[0] : ld.x) ? 1 : -1; }
    { const ld = sh.cast[sh.lead ?? 0]; sh._dir = ld ? ld.dir ?? (Array.isArray(ld.x) ? Math.sign(ld.x[1] - ld.x[0]) || 1 : 1) : 1; }   // a walker's direction before castState sets it (pan sweeps the right way)
    if (sh.cut === 'match' && i > 0) sh._match = true;   // resolved at draw time from the previous shot's framing
    STORY.shots.push(sh);
    beat(sh.dur, (L, d) => { LOOK.blur = null; drawShot(sh, L, d); }, {
      grade: sh.grade || GRADE_OF[sh.time] || 'night', stage: false, pop: false,
      cam: (L, d) => { if (sh._match === true) { const p = STORY.shots[i - 1]; leadBox(p, p.dur); shotCam(p, p.dur - 0.01, p.dur); sh._match = p._end; } return shotCam(sh, L, d); } });
  });
  STORY.dur = t;
  if (o.end !== false) endCard(t - 2, t, o.end || ['The End']);
  // sound cues (tools/story-cues.mjs writes them to cues.json for ../../tools/sfx.mjs)
  const cues = [];
  for (const sh of STORY.shots) {
    const add = (dt, s, v = 0.6) => cues.push({ t: +(sh.t0 + dt).toFixed(2), s, v });
    if (sh._i > 0) ({ whip: () => add(-0.12, 'whoosh', 0.7), smash: () => add(0, 'impact', 0.8), flash: () => add(0, 'shimmer', 0.6), dip: () => add(-0.1, 'swish', 0.4), time: () => { add(0, 'paper', 0.6); add(0.5, 'tick', 0.4); }, match: () => add(0, 'swish', 0.35) }[sh.cut || 'hard'] || (() => {}))();
    for (const c of sh.cast) { const at = c.at ?? 0; if (c.act === 'fall') add(at + 0.5, 'thud', 0.8); if (c.act === 'cheer' || c.act === 'jump') add(at + 0.7, 'pop', 0.5); if (c.act === 'scared') add(at, 'error', 0.4); }
    if (sh.beat === 'payoff') add(0.2, 'chime', 0.6);
    for (const s of sh.sfx || []) add(s.t, s.s, s.v ?? 0.6);
  }
  window.__cues = STORY.cues = cues.filter((c) => c.t >= 0).sort((a, b) => a.t - b.t);
  return t;
}
