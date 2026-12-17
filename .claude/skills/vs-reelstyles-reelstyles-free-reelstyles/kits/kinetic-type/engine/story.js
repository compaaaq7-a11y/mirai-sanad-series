// =====================================================================
//  engine/story.js: shot-list films for kinetic-type (load after sets/places.js). One array of shots makes the whole film:
//  the engine frames every shot from its size, moves the camera, cuts between shots, draws the place, the cast and the
//  word-level subtitles, and reports every frame to engine/safe.js (hero, face, labels) so tools/layout-check.mjs can judge it.
//
//    storyFilm(SHOTS, {dur})   registers the film. A shot:
//      { d: 2, set: 'street', mood: 'dusk', size: 'wide', move: 'truck', cut: 'whip', hero: 'pip', sub: 'Pip runs home',
//        cast: [{ id: 'pip', x: 420, z: 0.75, dir: 1, acts: [[0, 'run'], [1.1, 'fall']], emos: [[0, 'happy'], [1.2, 'sad']], hold: 'box', talk: true }],
//        pairs: [{ hug: ['maya', 'pip'], x: 540, z: 0.75, at: 0.4 }, { hands: ['dan', 'pip'], x: 600, z: 0.7, acts: [[0, 'walk']] }],
//        props: [['bench', 300, 0.55]], over: { id: 'maya', side: -1 }, fx: ['SPLAT!', 0.9], air: 'rain', light: {kind, x, y} }
//      card shot (a time jump): { d: 1, card: ['THAT', 'NIGHT'], col: PAL.amber, cut: 'dip' }
//    SHOT SIZES (owner 12-11: wide carries the film, the whole character small in the place)
//      wide    hero whole at ~30% of the frame height, everyone in the shot fits, feet at y ~1670   (default)
//      medium  hero whole at ~40%                                 ots  medium + a blurred shoulder of shot.over in the foreground
//      close   face + shoulders (counts as a close-up: max 20% of the film)   ecu  the face fills the width (a 1 s beat)
//    MOVES (shot.move, combine with '+': 'push+shake')
//      push · pull · pan · tilt · truck (parallax) · follow (keeps a moving hero centred) · shake (handheld) · focus (background
//      soft) · rack (focus pulls from the place onto the hero) · drift (default, never a dead frame)
//    CUTS (shot.cut, how the shot comes in)
//      hard · match (keeps the hero's screen x from the last shot) · whip (the place whips in behind the hero) · smash (hard cut +
//      impact shake, pair it with fx) · flash (a 0.14 s cream flash) · dip (0.3 s from a PAL colour, shot.dipCol) · card shot = time jump
//    SUBTITLES   TIMINGS = [{word, start, end}] (Whisper / ElevenLabs alignment; story/timings.js) or, without it, each shot's sub
//                spread over the shot. 1-3 words a line in the band y 300-470 above every head, the spoken word in amber.
//                A cast member with talk: true moves the mouth while its shot's words are spoken.
// =====================================================================
const SIZES = { wide: { frac: 0.3, k: 1 }, medium: { frac: 0.4, k: 1 }, ots: { frac: 0.4, k: 1 }, close: { frac: 0.5, k: 1, solo: true }, ecu: { frac: 0.56, k: 1, solo: true } };   // close + ecu keep the WHOLE figure on its floor (editor rule: a close-up still shows the figure and the floor)
const SUB = { y: 385, size: 78, max: 800, cx: 513 };
let STORY = null;

function storyFilm(list, o = {}) {
  let t = 0;
  const S = list.map((s, i) => { const r = { ...s, i, t0: t, t1: t + s.d }; t += s.d; return r; });
  const dur = o.dur ?? t;
  if (S.length) S[S.length - 1].t1 = Math.max(S[S.length - 1].t1, dur);
  const words = (typeof TIMINGS !== 'undefined' && TIMINGS && TIMINGS.length) ? TIMINGS : autoTimings(S);
  STORY = { S, words, phrases: _phrases(words, S), dur };
  shot(0, dur, (tt) => {
    const sh = S.find((s) => tt >= s.t0 && tt < s.t1) || S[S.length - 1];
    if (sh.card) _card(sh, tt); else _drawShot(sh, tt);
    _cutIn(sh, tt);
    gradePost(tt); grain(tt, { amt: 0.1, vig: 0.5 });
    drawSubs(tt);
  });
  return STORY;
}
// subtitles without a voice file: the shot's sub spread over the shot (0.12 s in, ends 0.15 s before the cut)
function autoTimings(S) {
  const out = [];
  for (const s of S) { if (!s.sub) continue; const w = s.sub.split(/\s+/), a = s.t0 + 0.12, b = s.t1 - 0.15, d = (b - a) / w.length;
    w.forEach((x, i) => out.push({ word: x, start: +(a + i * d).toFixed(2), end: +(a + (i + 1) * d - 0.04).toFixed(2) })); }
  return out;
}
function _phrases(words, S) {   // 1-3 words a phrase; a new phrase at a pause, after punctuation or at a cut
  const P = []; let cur = null;
  const shotOf = (t) => (S.find((s) => t >= s.t0 && t < s.t1) || {}).i;
  for (const w of words) {
    const brk = !cur || cur.w.length >= 3 || w.start - cur.end > 0.4 || /[.!?,]$/.test(cur.w[cur.w.length - 1].word) || shotOf(w.start) !== cur.shot;
    if (brk) { cur = { w: [], start: w.start, end: w.end, shot: shotOf(w.start) }; P.push(cur); }
    cur.w.push(w); cur.end = w.end;
  }
  P.forEach((p, i) => { const nx = P[i + 1]; p.show = nx ? Math.min(p.end + 0.6, nx.start) : p.end + 0.6; });
  return P;
}
function drawSubs(t) {
  if (!STORY || (typeof END !== 'undefined' && END && t >= END.t0)) return;
  const p = STORY.phrases.find((q) => t >= q.start - 0.05 && t < q.show); if (!p) return;
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.textBaseline = 'middle'; ctx.textAlign = 'left';
  let px = SUB.size; const sp = () => px * 0.5;   // the ink stroke eats ~0.2 px of each gap: keep the words visibly apart
  const meas = (ws) => ws.reduce((a, w) => a + (ctx.font = `${px}px ${DISPLAY}`, ctx.measureText(w.word.toUpperCase()).width) + sp(), -sp());
  let lines = [p.w]; if (meas(p.w) > SUB.max && p.w.length > 1) lines = [p.w.slice(0, Math.ceil(p.w.length / 2)), p.w.slice(Math.ceil(p.w.length / 2))];
  while (px > 64 && Math.max(...lines.map(meas)) > SUB.max) px -= 2;
  const lh = px * 1.12, y0 = SUB.y - (lines.length * lh) / 2, box = { x0: 1e9, x1: -1e9, y0: y0 - 8, y1: y0 + lines.length * lh + 8 };
  const k = EZ.back(seg(t, p.start - 0.05, p.start + 0.15));
  lines.forEach((L, j) => {
    let x = SUB.cx - meas(L) / 2; const y = y0 + lh * (j + 0.5);
    box.x0 = Math.min(box.x0, x); box.x1 = Math.max(box.x1, x + meas(L));
    for (const w of L) {
      const s = w.word.toUpperCase(); ctx.font = `${px}px ${DISPLAY}`; const ww = ctx.measureText(s).width, on = t >= w.start && t < w.end + 0.08;
      const pop = on ? 1 + 0.1 * (1 - EZ.o3(seg(t, w.start, w.start + 0.18))) : 1, sc = (0.85 + 0.15 * k) * pop;
      ctx.save(); ctx.translate(x + ww / 2, y); ctx.scale(sc, sc);
      ctx.lineJoin = 'round'; ctx.lineWidth = px * 0.2; ctx.strokeStyle = PAL.ink; ctx.strokeText(s, -ww / 2, 0);
      ctx.fillStyle = 'rgba(12,11,22,0.55)'; ctx.fillText(s, -ww / 2 + px * 0.05, px * 0.07);
      ctx.fillStyle = on ? PAL.amber : t > w.end ? PAL.cream : _rgba(PAL.cream, 0.82); ctx.fillText(s, -ww / 2, 0);
      ctx.restore(); x += ww + sp();
    }
  });
  ctx.restore();
  if (typeof LAYOUT !== 'undefined') LAYOUT.push({ kind: 'label', name: p.w.map((w) => w.word).join(' '), ...box });
}

// ---------- cast of a shot: single people and pairs, each with its actor options (o.t0 = shot start)
function _cast(sh, P) {
  const E = [], close = sh.size === 'close' || sh.size === 'ecu', heroId = sh.hero || (sh.cast && sh.cast[0] && sh.cast[0].id) || (sh.pairs && sh.pairs[0] && (sh.pairs[0].hug || sh.pairs[0].hands)[0]);
  const roleOf = (id) => (id === heroId ? 'hero' : close ? 'none' : 'extra');
  for (const c of sh.cast || []) {
    const talk = c.talk === true ? STORY.words.filter((w) => w.start >= sh.t0 && w.start < sh.t1).map((w) => [w.start - sh.t0, w.end - sh.t0]) : c.talk;
    E.push({ id: c.id, z: c.z ?? 0.75, o: { ...c, talk, t0: sh.t0, base: P.base(c.z ?? 0.75), sc: P.sc(c.z ?? 0.75) * (c.scale ?? 1), role: c.role ?? roleOf(c.id) } });
  }
  for (const p of sh.pairs || []) {
    const ids = p.hug || p.hands, base = P.base(p.z ?? 0.75), sc = P.sc(p.z ?? 0.75), q = { ...p, t0: sh.t0, base, sc, roleA: roleOf(ids[0]), roleB: roleOf(ids[1]) };
    const [A, B] = p.hug ? hugOpts(ids[0], ids[1], q) : handsOpts(ids[0], ids[1], q);
    E.push({ id: ids[0], z: p.z ?? 0.75, o: A, pair: p.hug ? 'hug' : 'hands', ids, q }, { id: ids[1], z: (p.z ?? 0.75) - 0.001, o: B, partOf: true });
  }
  return { E, heroId };
}
function _stateSmooth(e, t) {
  const a = actorState(e.id, t - 0.12, e.o), b = actorState(e.id, t, e.o), c = actorState(e.id, t + 0.12, e.o);
  return { ...b, head: { ...b.head, x: (a.head.x + b.head.x + c.head.x) / 3, y: (a.head.y + b.head.y + c.head.y) / 3 } };
}
// the camera of shot sh at time t: {x, y, z, r, sx, sy, blur, bgx}
function storyCam(sh, t, cast, P) {
  const Z = SIZES[sh.size || 'wide'] || SIZES.wide, u = clamp((t - sh.t0) / sh.d), mv = (sh.move || 'drift').split('+');
  const hero = cast.E.find((e) => e.id === cast.heroId && !e.partOf) || cast.E.find((e) => e.id === cast.heroId) || cast.E[0];
  let c = { x: W / 2, y: H / 2, z: 1, r: 0, sx: 0, sy: 0, blur: 0, bgx: 0 };
  if (hero && Z.head) {
    const st = _stateSmooth(hero, t), z = Z.head / (2 * st.head.r);
    c = { ...c, z, x: st.head.x - (530 - W / 2) / z, y: st.head.y - (Z.y - H / 2) / z };
  } else if (hero) {
    const follow = mv.includes('follow'), ts = follow ? [t] : [sh.t0, sh.t0 + sh.d * 0.5, sh.t1 - 0.02];
    const box = { x0: 1e9, x1: -1e9, y0: 1e9, y1: -1e9 }; let ground = 0;
    for (const e of cast.E) if (e.o.role !== 'none') for (const tt of ts) { const s = actorState(e.id, tt, e.o);
      box.x0 = Math.min(box.x0, s.box.x0); box.x1 = Math.max(box.x1, s.box.x1); box.y0 = Math.min(box.y0, s.box.y0); box.y1 = Math.max(box.y1, s.box.y1); ground = Math.max(ground, s.base); }
    const hs = actorState(hero.id, t, hero.o), hh = hs.Hh;
    let z = (sh.frac ?? Z.frac) * H / hh; const roam = mv.includes('truck') ? 240 : mv.includes('pan') ? 170 : 0;   // room for the move itself
    z = Math.min(z, (W - 2 * 150 - roam) / Math.max(1, box.x1 - box.x0), (H * 0.58) / Math.max(1, ground - box.y0)); z = Math.max(0.78, z);
    const gx = follow ? hs.x + (hs.dir * 120) : (box.x0 + box.x1) / 2;
    c = { ...c, z, x: sh.size === 'medium' && !follow ? lerp(gx, hs.x, 0.35) : gx, y: ground - (H * 0.86 - H / 2) / z };
  }
  if (sh.cam) Object.assign(c, typeof sh.cam === 'function' ? sh.cam(c, u, t) : sh.cam);
  const k = EZ.io(u);
  for (const m of mv) {
    if (m === 'push') c.z *= lerp(1, Z.head ? 1.08 : 1.12, k);
    if (m === 'pull') c.z *= lerp(Z.head ? 1.1 : 1.16, 1, k);
    if (m === 'pan') c.sx += lerp(80, -80, k);
    if (m === 'tilt') c.sy += lerp(180, 0, EZ.o3(u * 1.2));
    if (m === 'truck') c.x += lerp(-110, 110, k) / c.z;
    if (m === 'shake') { c.sx += 7 * Math.sin(t * 13.1) + 4 * Math.sin(t * 23.7); c.sy += 6 * Math.sin(t * 11.3 + 1) + 3 * Math.sin(t * 19.1); c.r += 0.004 * Math.sin(t * 7.3); }
    if (m === 'focus') c.blur = Math.max(c.blur, 0.6);
    if (m === 'rack') c.blur = Math.max(c.blur, 0.7 * EZ.io(seg(u, 0.1, 0.6)));
    if (m === 'drift') { c.sx += Math.sin(t * 0.8) * 14; c.z *= 1 + 0.02 * k; }
  }
  if (sh.cut === 'whip') c.bgx += (sh.whipDir ?? 1) * 1500 * (1 - EZ.o5(seg(t, sh.t0, sh.t0 + 0.32)));
  if (sh.cut === 'smash') { const e = shake(t, sh.t0 + (sh.fx ? sh.fx[1] : 0), 26, 7); c.sx += e[0]; c.sy += e[1]; }
  if (sh.fx && sh.cut !== 'smash') { const e = shake(t, sh.t0 + sh.fx[1], 18, 8); c.sx += e[0]; c.sy += e[1]; }
  if (sh.cut === 'match' && sh.i > 0) {   // keep the hero where the eye already is
    const pv = STORY.S[sh.i - 1]; if (!pv.card) { const pc = _camOf(pv, pv.t1 - 0.01), cs = _castCache(pv), ph = cs.E.find((e) => e.id === cs.heroId);
      if (ph && hero) { const px = W / 2 + (actorState(ph.id, pv.t1 - 0.01, ph.o).x - pc.x) * pc.z, hx = actorState(hero.id, t, hero.o).x; c.x = hx - (px - W / 2) / c.z; } }
  }
  return c;
}
const _CC = new Map();
function _castCache(sh) { const P = { base: (z) => _P.base((PLACES[sh.set] || PLACES.street).hy, z), sc: _P.sc }; return _cast(sh, P); }
function _camOf(sh, t) { return storyCam(sh, t, _castCache(sh), null); }

function _drawShot(sh, t) {
  const pl = PLACES[sh.set] || PLACES.street, P0 = { base: (z) => _P.base(pl.hy, z), sc: _P.sc }, cast = _cast(sh, P0), c = storyCam(sh, t, cast, P0);
  place(sh.set, t, c, { mood: sh.mood, props: sh.props, air: sh.air, light: sh.light, near: sh.near }, (S) => {
    const list = cast.E.filter((e) => !e.partOf).sort((a, b) => a.z - b.z);
    for (const e of list) {
      if (e.pair === 'hug') hug(e.ids[0], e.ids[1], t, e.q);
      else if (e.pair === 'hands') holdHands(e.ids[0], e.ids[1], t, e.q);
      else actor(e.id, t, e.o);
    }
    if (sh.world) sh.world(t, S, c);   // your own extra drawing in the subject plane (props that move, a falling cake)
  });
  if (sh.over) {   // over-the-shoulder: the listener's shoulder and head, big and soft, at the frame edge (never tracked)
    const ov = sh.over, side = ov.side ?? -1;
    // drawn in screen space, WHOLE and inside the frame (editor rule: nobody cut at an edge), a little bigger and soft: nearer the lens
    const U = PEOPLE[ov.id], sc = (H * 0.5) / (U.h * ADULT_PX), wHalf = U.sw * U.h * ADULT_PX * sc * 1.2;
    blurred(0.3, () => actor(ov.id, t, { x: side < 0 ? 90 + wHalf : W - 90 - wHalf, base: H - 40, sc, dir: -side, act: ov.act || 'idle', emo: ov.emo, t0: sh.t0, role: 'none' }));   // blurred() already maps screen px
  }
  if (sh.fx && !(typeof END !== 'undefined' && END && t >= END.t0 - 0.3)) { const [s, u0, x, y] = sh.fx;   // the end card never sits on a sound word   // a sound word slams in (the kit's type doing the sound)
    if (t >= sh.t0 + u0) word(s, x ?? 540, y ?? 1160, sh.fxSize ?? 230, t, { anim: 'slam', t0: sh.t0 + u0, col: PAL.amber, shadow: PAL.ink, stroke: PAL.ink, cond: 0.9, free: true, maxW: 820, stagger: 0.03 }); }
}
// time-jump card: a colour field of the kit with a ghost word and the stacked words slamming in (tracked as the key object)
function _card(sh, t) {
  const col = sh.col ?? PAL.amber, ink = [PAL.amber, PAL.mint, PAL.coral, PAL.cream].includes(col) ? PAL.ink : PAL.cream;
  drawStage(t, { base: col, blobs: [['#FFFFFF', 0.2, 0.15, 900], [PAL.ink, 0.85, 0.9, 900], [PAL.pink, 0.9, 0.2, 500]] });
  const L = sh.card, n = L.length, size = sh.size ?? 250, y0 = H * 0.5 - ((n - 1) * size * 1.05) / 2;
  ctx.save(); ctx.globalAlpha = 0.2; word(L[0], 540, y0 - 120, 560, t, { outline: 5, col: ink, anim: 'fade', t0: sh.t0 - 1, free: true, maxW: 2000, cond: 0.82 }); ctx.restore();
  const box = { x0: 1e9, x1: -1e9, y0: 1e9, y1: -1e9 };
  L.forEach((s, i) => { const r = word(s, 540, y0 + i * size * 1.05, size, t, { anim: i % 2 ? 'drop' : 'slam', t0: sh.t0 - 0.12 + i * 0.12, col: i === n - 1 ? (ink === PAL.ink ? PAL.ink : PAL.amber) : ink, shadow: 'rgba(0,0,0,0.3)', cond: 0.86, maxW: 820, stagger: 0.04 });
    box.x0 = Math.min(box.x0, r.x0); box.x1 = Math.max(box.x1, r.x1); box.y0 = Math.min(box.y0, r.y0); box.y1 = Math.max(box.y1, r.y1); });
  if (typeof track === 'function') track('key', box.x0, box.y0, box.x1, box.y1, L.join(' '));
  const k = seg(t, sh.t0, sh.t1); ctx.fillStyle = ink; ctx.fillRect(140, H * 0.5 + n * size * 0.62, 800 * k, 14);   // a time bar fills: time passing
}
function _cutIn(sh, t) {
  const u = t - sh.t0; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (sh.cut === 'flash' && u < 0.14) { ctx.fillStyle = _rgba(PAL.cream, 0.7 * (1 - u / 0.14)); ctx.fillRect(0, 0, W, H); }
  if (sh.cut === 'dip' && u < 0.3) { ctx.fillStyle = _rgba(sh.dipCol ?? PAL.violet, 0.85 * (1 - EZ.o3(u / 0.3))); ctx.fillRect(0, 0, W, H); }
  ctx.restore();
}
// seat height (px) for a person sitting at depth z of a place: give it to a bench / chair prop as its arg
function seatFor(id, set, z) { return PEOPLE[id].shin * ADULT_PX * _P.sc(z); }
