// =====================================================================
//  engine/story.js: a 9:16 STORY FILM from one shot list (load last before film.js: after characters/actors.js + sets/places.js).
//  story(SHOTS, { end, words }) builds every place, puts the cast in, frames the camera, cuts, grades and writes the subtitles.
//
//  One shot = { len, set, time, mood, cast: [actor, ...], size, move, cut, sub, card, frame, zoom, fx, over }
//    len    seconds (1.4-2.2: a new picture every <= 2 s)
//    set    home · street · park · school · night · shop · bus (sets/places.js); time: morning · day · dusk · night
//    mood   grade override (day warm gold cold tense night): 'cold' for the sad beat, 'gold' for the payoff
//    cast   [{ who, x (feet x from the place centre), act, ex, talk, hold, to, move, dir, seat, partner: index, back }, ...]
//           cast[0] is the shot's MAIN character: the camera frames it and the layout guard checks it (hero); the rest are
//           'extra' (whole inside the frame). partner: the cast index a hug / hand / give reaches for.
//    size   SHOT SIZES (owner 12-11: wides carry the film, the whole character small in the place):
//           establish (main 27% of the frame height) · wide (33%) · full (38%) · medium (41%) · close (face 400 px) ·
//           xclose (face 620 px) · ots (over the shoulder: cast[1] big, from behind, soft, in the front; cast[0] at 38%)
//           Keep close + xclose to 1-3 short beats (<= 20% of the film): tools/layout-check.mjs fails a film zoomed in longer.
//    move   CAMERA: still · push (in 10%) · pull (out from 115%) · pan (slides across, ±1) · tilt (up from the feet to the sky) ·
//           tiltdown · truck (parallax track beside a walk: far layers slide slower, near faster) · shake (handheld) ·
//           focus (rack focus: the place sharpens behind the sharp cast) · panl / panr (pan direction)
//    cut    CUT INTO this shot: hard · match (keeps the main character's screen spot + size from the shot before) · whip
//           (0.3 s whip-pan, blurred) · smash (hard cut + zoom kick + shake) · flash (white flash) · dip (dips through a colour:
//           dip: '#2c3a52') · card (a time-jump card: card: 'NEXT MORNING', written on a note in the caption band)
//    sub    the line said in this shot (word subtitles are timed from it when no words JSON is given)
//    frame  'L' | 'C' | 'R': where the main character stands on screen (default: the group's centre); at: dx = centre the camera on cx + dx
//    zoom   multiplies the size's zoom (0.9 = a touch wider)
//    fx(P)          register story drawings for this shot (write()/draw() with the pen, magnets): P = { T, len, cx, F, x(dx) }
//    over(g, t, P)  draw story objects live every frame AFTER the cast (a kite, a string from a hand): P.hand(i) = cast i's
//                   front hand in board px, P.head(i), P.u (seconds into the shot)
//  words: [{ word, start, end }, ...] (Whisper / ElevenLabs alignment, seconds): the subtitles follow the real voice; the active
//         word gets a highlighter swipe. Without it each shot's sub is spread over the shot.
//  Engine hooks it sets (engine/wb.js calls them): CAM_FX (shake, kicks), FOCUS_AT (focus blur), paintOverlay (flash / dip /
//  card / subtitles). The subtitles sit in the caption band (y 285-505, x 108-918) in one fixed place, above every head.
// =====================================================================
const STORY = { shots: [], cuts: [], words: [], pages: [], F: 1600, gap: 6000, s: 0.72, endT: 1e9, end: null };
// sizes = the main character's STANDING height / frame height (a sitting, lying or falling pose keeps the scale of its standing self:
// a seated pair is never blown up to fill the frame). close / xclose = face height in px.
const SIZES = { establish: 0.27, wide: 0.31, full: 0.35, medium: 0.40, ots: 0.33, close: 'face300', xclose: 'face440' };
globalThis.SHUTTER = false;      // story films: crisp frames, no sub-frame blending (whips and pans never ghost the cast)
globalThis.WASH_STREAK = 0.3;    // fills read as broad-marker colouring with the glossy board showing through the streaks
const FEET_Y = 1560;   // feet on screen y 1560: the floor band under them is 360 px (19%), filled with floor detail

function story(SH, opt = {}) {
  const F = STORY.F, built = {}, S = STORY;
  let T = 0, k = 0;
  S.shots = SH;
  for (const sh of SH) {
    sh.T = T; T += sh.len; sh.t1 = T;
    const key = sh.set + '|' + (sh.time || 'day');
    if (!built[key]) { const cx = 4000 + k++ * S.gap; (PLACES[sh.set] || PLACES.home)(cx, F, { time: sh.time, mood: sh.set === 'night' ? 'night' : TIME_MOOD[sh.time || 'day'] || 'day' }); built[key] = cx; }
    sh.cx = built[key];
  }
  S.dur = T;
  if (opt.end) { S.endT = T - (opt.endLen ?? 2); S.end = opt.end; }
  const keys = [], grades = [];
  SH.forEach((sh, i) => {
    const prev = SH[i - 1];
    // the cast: world positions, one live layer per shot (the main character tracked as the hero, the rest as extras)
    const cast = (sh.cast || []).map((c, j) => ({ name: c.who + '_' + j, track: j === 0 ? 'hero' : 'extra', s: c.s ?? S.s, ...c, x: sh.cx + (c.x ?? 0), to: c.to != null ? sh.cx + c.to : null, y: F, t0: sh.T, t1: sh.t1 }));
    if (sh.size === 'ots' && cast[1]) { cast[1].screen = true; cast[1].back = cast[1].back ?? true; cast[1].track = false; }
    cast.forEach((c) => { if (c.partner != null) c.partnerO = cast[c.partner]; });
    sh._cast = cast;
    const P = { T: sh.T, len: sh.len, cx: sh.cx, F, x: (dx) => sh.cx + dx, cast };
    anchor(sh.cx, F - 300);
    if (sh.fx) sh.fx(P);
    live(sh.T, sh.t1 + (i === SH.length - 1 ? 1 : 0), (g, t, c) => {
      P.u = t - sh.T;
      for (const a of cast) if (!a.screen) drawActor(g, t, a, a.partnerO);
      P.hand = (j) => ACTOR_HANDS[cast[j].name].r; P.handL = (j) => ACTOR_HANDS[cast[j].name].l; P.head = (j) => ACTOR_HANDS[cast[j].name].head;
      if (sh.over) { g.save(); sh.over(g, t, P); g.restore(); }
      const fg = cast.find((a) => a.screen);
      if (fg) drawOTS(g, t, fg, sh);
      if (sh.mark) drawMark(g, t, sh, c);
    });
    // the camera key of this shot
    const cam = shotCam(sh, prev);
    sh.cam = cam;
    keys.push([sh.T, cam.cx, cam.cy, cam.z0, cam.roll, cam.whip, cam.z1, cam.panX, cam.panY]);
    grades.push([sh.T, sh.mood || (sh.set === 'night' ? 'night' : TIME_MOOD[sh.time || 'day'] || 'day'), 0.001]);
  });
  shot(keys); grade(grades);
  S.words = opt.words && opt.words.length ? opt.words : autoWords(SH);
  S.pages = pagesOf(S.words, SH);
  return T;
}

// ---- camera: frame the main character by its MEASURED pose (sitting, lying, close-ups use the real box)
function measure0(a, t) {   // board-px box + face of actor a at time t, without drawing
  const ps = a.partnerO ? actorState(a.partnerO, t) : null, { st, r } = buildActor(a, t, ps), b = poseBox(r.ops);
  const W_ = (p) => [st.x + p[0] * st.s * st.dir, st.y + p[1] * st.s];
  const p0 = W_([b[0], b[1]]), p1 = W_([b[2], b[3]]), f0 = W_([r.face[0], r.face[1]]), f1 = W_([r.face[2], r.face[3]]);
  return { x0: Math.min(p0[0], p1[0]), x1: Math.max(p0[0], p1[0]), y0: p0[1], y1: p1[1], fx: (f0[0] + f1[0]) / 2, fy: (f0[1] + f1[1]) / 2, fd: Math.abs(f1[1] - f0[1]) };
}
function shotCam(sh, prev) {
  const main = sh._cast[0], tm = sh.T + Math.min(0.6, sh.len * 0.4), m = measure0(main, tm), size = sh.size || 'wide', tgt = SIZES[size] ?? 0.30;
  const stand = measure0({ ...main, act: 'idle', to: null, partnerO: null, hold: null }, tm), hS = Math.max(m.y1 - m.y0, stand.y1 - stand.y0);
  const inFrame = sh._cast.filter((a) => !a.screen).flatMap((a) => [sh.T + 0.05, tm, sh.t1 - 0.05].map((tt) => measure0(a, tt)));   // the group over the whole shot (a fall, a walk)
  const gx = (Math.min(...inFrame.map((b) => b.x0)) + Math.max(...inFrame.map((b) => b.x1))) / 2;
  let z, cx, cy;
  if (typeof tgt === 'string') {   // close-ups: the face a fixed size, its top under the caption band
    const fd = tgt === 'face300' ? 300 : 440; z = fd / m.fd * (sh.zoom ?? 1);
    const fyS = tgt === 'face300' ? 860 : 900; cx = m.fx - ((sh.frame === 'L' ? 420 : sh.frame === 'R' ? 640 : 520) - 540) / z; cy = m.fy - (fyS - 960) / z;
  } else {
    z = tgt * 1920 / hS * (sh.zoom ?? 1);
    const sx = sh.frame === 'L' ? 380 : sh.frame === 'R' ? 700 : size === 'ots' ? 680 : 520;
    cx = sh.at != null ? sh.cx + sh.at : (sh.frame || size === 'ots' ? m.x0 / 2 + m.x1 / 2 : gx) - (sx - 540) / z; cy = STORY.F - (FEET_Y - 960) / z;

  }
  if (sh.cut === 'match' && prev && prev.cam) {   // keep the main character on the same screen spot, at the same size
    const pc = prev.cam, pm = measure0(prev._cast[0], prev.t1 - 0.05), ph = (pm.y1 - pm.y0) * pc.z1, psx = 540 + ((pm.x0 + pm.x1) / 2 - (pc.cx + pc.panX)) * pc.z1;
    z = ph / hS; cx = (m.x0 + m.x1) / 2 - (psx - 540) / z;
  }
  const mv = sh.move || 'still', o = { cx, cy, z0: z, z1: z * 1.03, roll: 0, whip: 0, panX: 0, panY: 0 };
  if (mv === 'push') o.z1 = z * 1.1;
  if (mv === 'pull') { o.z0 = z * 1.15; o.z1 = z; }
  if (mv === 'pan' || mv === 'panr' || mv === 'panl') { const d = mv === 'panl' ? -1 : 1, w = 220 / z; o.cx = cx - d * w / 2; o.panX = d * w; }
  if (mv === 'truck') { const a = main, dx = a.to != null ? a.to - a.x : 300; o.cx = cx - dx * 0.4; o.panX = dx * 0.8; }
  if (mv === 'tilt') { o.panY = -170 / z; }
  if (mv === 'tiltdown') { o.cy = cy - 170 / z; o.panY = 170 / z; }
  if (sh.cut === 'whip') o.whip = sh.whipDir ?? 420;
  return o;
}
// the over-the-shoulder foreground: cast member seen from behind, nearer than the main one but WHOLE above the hips (head 200 px,
// head at x 270, y 1080, only legs run off the bottom), a touch soft (not tracked: framing only). The main one stands at frame 'R'.
function drawOTS(g, t, a, sh) {
  const st = actorState(a, t), D = st.D, { r } = buildActor({ ...a, back: true, x: 0, to: null }, t), S = 200 / (2 * D.headR), dir = a.dir ?? 1;
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.filter = 'blur(1.2px)';
  g.translate(270 - r.head[0] * S * dir, 1080 - r.head[1] * S); g.scale(S * dir, S); g.lineCap = 'round'; g.lineJoin = 'round';
  paintOps(g, r.ops, t, D.seed); g.restore();
}
// camera effects per shot: handheld shake, the smash-cut kick (CAM_FX is read by engine/wb.js shotAt)
const shotAtT = (t) => { const S = STORY.shots; let i = 0; while (i < S.length - 1 && t >= S[i + 1].T) i++; return S[i]; };
const _n = (t, a) => Math.sin(t * a) + 0.6 * Math.sin(t * a * 2.13 + 1.7) + 0.3 * Math.sin(t * a * 3.7 + 0.4);
function CAM_FX(t) {
  const sh = shotAtT(t); if (!sh) return [0, 0, 1, 0];
  const u = t - sh.T; let dx = 0, dy = 0, zk = 1, r = 0;
  if (sh.move === 'shake') { dx += 9 * _n(t, 11); dy += 7 * _n(t + 3, 13); r += 0.005 * _n(t + 7, 9); }
  if (sh.cut === 'smash') { const k = 1 - EZ.o3(seg(u, 0, 0.3)); zk *= 1 + 0.09 * k; dx += 16 * k * _n(t, 31); dy += 12 * k * _n(t + 2, 37); }
  return [dx, dy, zk, r];
}
function FOCUS_AT(t) { const sh = shotAtT(t); if (!sh || sh.move !== 'focus') return 0; return 11 * (1 - EZ.io(seg(t - sh.T, 0.15, 1.0))); }

// ---- words → subtitle pages (2 lines max in the caption band), the active word highlighted
function autoWords(SH) {
  const out = [];
  for (const sh of SH) {
    if (!sh.sub) continue;
    const ws = sh.sub.split(/\s+/).filter(Boolean), a = sh.T + (sh.card ? 1.3 : 0.06), b = Math.min(sh.t1, STORY.endT - 0.05) - 0.12, tot = ws.reduce((s, w) => s + w.length + 2, 0);
    let x = a; for (const w of ws) { const d = (b - a) * (w.length + 2) / tot; out.push({ word: w, start: x, end: x + d * 0.92, shot: sh }); x += d; }
  }
  return out;
}
const SUB = { size: 78, maxW: 720, cx: 513, cy: 395 };
function pagesOf(words, SH) {
  const pages = []; let cur = null;
  const fits = (ws, size) => layoutPage(ws, size).lines <= 2;
  for (const w of words) {
    const brk = !cur || w.start - cur.words[cur.words.length - 1].end > 0.45 || (w.shot && cur.shot !== w.shot) || /[.!?]$/.test(cur.words[cur.words.length - 1].word) && w.start - cur.words[cur.words.length - 1].end > 0.12 || !fits([...cur.words, w], SUB.size);
    if (brk) { cur = { words: [], shot: w.shot }; pages.push(cur); }
    cur.words.push(w);
  }
  pages.forEach((p, i) => { p.t0 = i === 0 ? Math.min(0, p.words[0].start) : p.words[0].start - 0.05; p.t1 = Math.min(pages[i + 1] ? pages[i + 1].words[0].start - 0.05 : 1e9, p.words[p.words.length - 1].end + 0.6); if (p.shot) p.t1 = Math.min(p.t1, p.shot.t1); p.L = layoutPage(p.words, SUB.size); });
  return pages;
}
function layoutPage(ws, size) {
  for (let sz = size; sz >= 58; sz -= 4) {
    const gap = sz * 0.34, lines = [[]]; let x = 0;
    for (const w of ws) { const tw = textWidth(w.word, sz); if (x > 0 && x + gap + tw > SUB.maxW) { lines.push([]); x = 0; } lines[lines.length - 1].push({ w, tw, x: x ? x + gap : 0 }); x = (x ? x + gap : 0) + tw; }
    if (lines.length <= 2 || sz <= 58) return { size: sz, lines: lines.length, rows: lines.map((l) => ({ items: l, w: l.length ? l[l.length - 1].x + l[l.length - 1].tw : 0 })) };
  }
}
const _subCache = new Map();
function subStrokes(text, size, seed) {
  const key = text + '|' + size; if (_subCache.has(key)) return _subCache.get(key);
  const w = Math.max(8, size * 0.1), R = mulberry32(seed), { strokes } = glyphStrokes(text, 0, 0, size, 'l', seed);
  const S = strokes.map((p) => ({ ...resample(p, Math.max(3, w * 0.55), w * 0.5, R), w }));
  _subCache.set(key, S); return S;
}
// ---- WHITEBOARD IDENTITY (every story film inherits it): the glossy board, the tray with its markers + eraser, magnets that pin
// the notes, subtitles WRITTEN word by word by the floating marker, marker marks the felt eraser wipes.
function tipAt(S, k) { const P = S.P, n = P.length - 1, f = clamp(k) * n, i = Math.min(n - 1, Math.floor(f)), r = f - i; return [lerp(P[i][0], P[i + 1][0], r), lerp(P[i][1], P[i + 1][1], r)]; }
function writeStrokes(g, S, k, col) {   // S strokes in the current transform, k 0-1 written; returns the nib (current transform) or null
  const tot = S.reduce((a, q) => a + Math.max(q.L, 30), 0); let acc = 0, tip = null;
  for (const q of S) { const a = acc / tot, b = (acc += Math.max(q.L, 30)) / tot; if (k > a) { const kk = clamp((k - a) / (b - a)); tracePath(g, q, kk, col, 1); if (kk < 1) tip = tipAt(q, kk); } }
  return k < 1 ? tip : null;
}
function penAt(g, x, y, t, col) { const m = g.getTransform(); g.save(); g.setTransform(1, 0, 0, 1, 0, 0); drawMarker(g, m.a * x + m.c * y + m.e, m.b * x + m.d * y + m.f, 0.75, 0, col || PAL.ink, Math.sin(t * 9) * 0.03); g.restore(); }
function pin(g, x, y, r, lift = 0, col = PAL.hot) {   // a round board magnet in screen px (lift 1 = in the air, 0 = clacked on)
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); const R = r * (1 + lift * 0.15);
  g.fillStyle = `rgba(20,25,35,${0.3 - lift * 0.12})`; g.filter = `blur(${3 + lift * 8}px)`; g.beginPath(); g.ellipse(x + 5 + lift * 18, y + 8 + lift * 24, R, R * 0.94, 0, 0, TAU); g.fill(); g.filter = 'none';
  const y0 = y - lift * 14, gr = g.createRadialGradient(x - R * 0.35, y0 - R * 0.4, R * 0.1, x, y0, R); gr.addColorStop(0, '#fff'); gr.addColorStop(0.18, col); gr.addColorStop(1, '#00000055');
  g.fillStyle = col; g.beginPath(); g.arc(x, y0, R, 0, TAU); g.fill(); g.fillStyle = gr; g.beginPath(); g.arc(x, y0, R, 0, TAU); g.fill();
  g.fillStyle = 'rgba(255,255,255,0.8)'; g.beginPath(); g.ellipse(x - R * 0.35, y0 - R * 0.42, R * 0.3, R * 0.16, -0.6, 0, TAU); g.fill(); g.restore();
}
function felt(g, x, y, lift = 0, ang = 0) {   // the felt eraser in screen px
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.translate(x, y); g.rotate(ang);
  g.fillStyle = 'rgba(20,25,35,0.22)'; g.filter = `blur(${5 + lift * 9}px)`; g.beginPath(); g.roundRect(-70 + 8 + lift * 20, -34 + 12 + lift * 24, 140, 70, 12); g.fill(); g.filter = 'none';
  g.translate(0, -lift * 14);
  g.fillStyle = '#2c3a52'; g.beginPath(); g.roundRect(-70, -34, 140, 44, 10); g.fill();
  g.fillStyle = '#4a4f58'; g.beginPath(); g.roundRect(-70, -4, 140, 36, [0, 0, 10, 10]); g.fill();
  g.fillStyle = 'rgba(255,255,255,0.28)'; g.beginPath(); g.roundRect(-60, -30, 120, 6, 3); g.fill(); g.restore();
}
// MARKS: shot.mark = 'heart' | 'tears' | 'bang' | 'question' | 'anger' | 'spark' | 'speed' | 'shock' (or [kind, dx, dy]); written live
// by the marker beside the main character's head in the first 0.55 s; shot.erase = true: the felt eraser wipes it in the last 0.4 s.
const MARKS = {
  heart: () => [[0, 40, -50, -10, -60, -60, -30, -90, 0, -60, 30, -90, 60, -60, 50, -10, 0, 40]],
  tears: () => [[-30, -40, -48, -2, -30, 14, -12, -2, -30, -40], [30, 0, 12, 38, 30, 54, 48, 38, 30, 0]],
  bang: () => [[0, -90, 4, 20], [-30, -80, -24, 4], [30, -80, 24, 4], [0, 56, 2, 60]],
  question: () => [[-40, -60, -20, -100, 30, -100, 46, -60, 0, -20, 0, 20], [0, 60, 2, 64]],
  anger: () => [[-60, -20, -20, -60, 20, -20, -20, 20, -60, -20, -20, -60, 30, -70, 60, -30, 20, 10, -30, 20, -60, -20]],
  spark: () => [[-70, -40, -70, 20], [-100, -10, -40, -10], [30, -100, 30, -40], [0, -70, 60, -70], [60, 20, 60, 70], [36, 45, 84, 45]],
  speed: () => [[-120, -40, -20, -40], [-150, 10, -30, 10], [-120, 60, -40, 60]],
  shock: () => [[-60, -40, -100, -80], [0, -60, 0, -110], [60, -40, 100, -80]],
};
const MARK_COL = { heart: 'hot', tears: 'sig', bang: 'hot', question: 'sig', anger: 'hot', spark: 'sig', speed: 'ink', shock: 'hot' };
const _markCache = new Map();
function drawMark(g, t, sh, c) {
  const [kind, dx = 150, dy = -60] = Array.isArray(sh.mark) ? sh.mark : [sh.mark], col = colOf(MARK_COL[kind] || 'ink');
  if (!_markCache.has(sh)) { const R = mulberry32(77 + sh.T * 100 | 0); _markCache.set(sh, (MARKS[kind] || MARKS.bang)().map((p) => ({ ...resample(p, 6, 13, R), w: 13 }))); }
  const S = _markCache.get(sh), hd = ACTOR_HANDS[sh._cast[0].name].head, [hx, hy] = toScreen(c, hd[0], hd[1]);
  const x = clamp(hx + dx * (sh._cast[0].dir === -1 ? -1 : 1), 180, 900), y = clamp(hy + dy, 640, 1420), u = t - sh.T;
  const k = hand(seg(u, 0.1, 0.65)); if (k <= 0) return;
  let ex = null;
  if (sh.erase) { const e = seg(u, sh.len - 0.45, sh.len - 0.08); if (e > 0) ex = lerp(x + 190, x - 190, EZ.io(e)); }
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0);
  if (ex != null) { g.beginPath(); g.rect(0, 0, ex - 60, H); g.clip(); }
  g.translate(x, y); g.lineCap = 'round'; g.lineJoin = 'round';
  const tip = writeStrokes(g, S, k, col); g.restore();
  if (tip) { g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.translate(x, y); penAt(g, tip[0], tip[1], t, col); g.restore(); }
  if (ex != null) felt(g, ex, y - 10, seg(u, sh.len - 0.1, sh.len) + (1 - seg(u, sh.len - 0.45, sh.len - 0.38)) * 0.8, -0.12);
  LAYOUT.push({ kind: 'prop', name: 'mark ' + kind, x0: x - 110, y0: y - 120, x1: x + 110, y1: y + 80 });
}
function paintGloss(g, t) {   // the dry-erase board's shine: two narrow glare streaks that slide slower than the board (parallax 0.3)
  const c = camAt(t), off = (((c[0] * c[2] * -0.3) % 2400) + 2400) % 2400 / 2400;
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'screen';
  for (const [o, a, w] of [[0, 0.2, 0.05], [0.13, 0.1, 0.025]]) {
    const x0 = (off + o) % 1 * 1.6 - 0.3, gr = g.createLinearGradient(0, 0, W, H * 0.6);
    gr.addColorStop(clamp(x0 - w), 'rgba(255,255,255,0)'); gr.addColorStop(clamp(x0), `rgba(255,255,255,${a})`); gr.addColorStop(clamp(x0 + w), 'rgba(255,255,255,0)');
    g.fillStyle = gr; g.fillRect(0, 0, W, H);
  }
  g.restore();
}
function paintTray(g, t, erasing) {   // the board's aluminium tray along the bottom edge: two markers resting, the eraser parked (unless in use)
  const y = 1846; g.save(); g.setTransform(1, 0, 0, 1, 0, 0);
  const sh = g.createLinearGradient(0, y - 26, 0, y); sh.addColorStop(0, 'rgba(20,25,35,0)'); sh.addColorStop(1, 'rgba(20,25,35,0.28)'); g.fillStyle = sh; g.fillRect(0, y - 26, W, 26);
  const al = g.createLinearGradient(0, y, 0, H); al.addColorStop(0, '#eef0f3'); al.addColorStop(0.18, '#b9bec6'); al.addColorStop(0.6, '#d5d9df'); al.addColorStop(1, '#8e949d');
  g.fillStyle = al; g.fillRect(0, y, W, H - y); g.fillStyle = 'rgba(255,255,255,0.7)'; g.fillRect(0, y + 3, W, 3); g.fillStyle = 'rgba(40,45,55,0.35)'; g.fillRect(0, y + 22, W, 2);
  for (const [x, col] of [[300, PAL.ink], [520, PAL.hot]]) {   // markers lying in the tray
    g.fillStyle = 'rgba(20,25,35,0.25)'; g.beginPath(); g.roundRect(x + 4, y + 30, 190, 30, 12); g.fill();
    g.fillStyle = '#fbfbf8'; g.beginPath(); g.roundRect(x, y + 22, 190, 30, 12); g.fill(); g.strokeStyle = 'rgba(40,45,55,0.4)'; g.lineWidth = 1.5; g.stroke();
    g.fillStyle = col; g.beginPath(); g.roundRect(x + 140, y + 21, 52, 32, 12); g.fill(); g.fillRect(x + 60, y + 22, 30, 30);
    g.fillStyle = 'rgba(255,255,255,0.5)'; g.fillRect(x + 12, y + 27, 120, 4);
  }
  g.restore();
  if (!erasing) felt(g, 820, y + 6, 0, 0);
}
function paintSubs(g, t) {   // the line said now, on a note the magnet pins, each word WRITTEN by the marker as it is spoken
  const sh = shotAtT(t); if (sh && sh.card && t < sh.T + 1.3) return;
  if (STORY.end && t >= STORY.endT) return;
  const p = STORY.pages.find((q) => t >= q.t0 && t < q.t1); if (!p) return;
  const L = p.L, lh = L.size * 1.32, h = L.lines * lh + L.size * 0.5, bw = Math.max(...L.rows.map((r) => r.w)) + 90, x0 = SUB.cx - bw / 2, y0 = SUB.cy - h / 2;
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0);
  g.fillStyle = 'rgba(32,36,43,0.2)'; g.beginPath(); g.roundRect(x0 + 6, y0 + 10, bw, h, 20); g.fill();
  g.fillStyle = '#fdfcf7'; g.beginPath(); g.roundRect(x0, y0, bw, h, 20); g.fill(); g.strokeStyle = 'rgba(32,36,43,0.25)'; g.lineWidth = 2; g.stroke();
  let nib = null;
  L.rows.forEach((row, ri) => {
    const bx = SUB.cx - row.w / 2 + 10, by = y0 + L.size * 0.25 + lh * ri + L.size * 1.02;
    row.items.forEach((it, wi) => {
      const w0 = it.w.start, w1 = w0 + Math.min(0.3, Math.max(0.12, (it.w.end - it.w.start) * 0.7)), k = seg(t, w0, w1);
      if (k <= 0) return;
      const on = t < it.w.end + 0.08;
      if (on) { g.save(); g.globalAlpha = 0.9; g.fillStyle = PAL.hi; g.translate(bx + it.x, by - L.size * 0.42); g.rotate(-0.025); g.beginPath(); g.roundRect(-12, -L.size * 0.62, (it.tw + 24) * EZ.o2(k), L.size * 1.2, 10); g.fill(); g.restore(); }
      g.save(); g.translate(bx + it.x, by); const tip = writeStrokes(g, subStrokes(it.w.word, L.size, 991 + ri * 31 + wi * 7), hand(k), PAL.ink);
      if (tip) nib = [bx + it.x + tip[0], by + tip[1]]; g.restore();
    });
  });
  g.restore();
  pin(g, x0 + 26, y0 + 20, 24, 1 - EZ.o3(seg(t, p.t0, p.t0 + 0.14)));
  if (nib) penAt(g, nib[0], nib[1], t, PAL.ink);
  LAYOUT.push({ kind: 'label', name: p.words.map((w) => w.word).join(' '), x0, y0, x1: x0 + bw, y1: y0 + h });
}
function paintCard(g, t) {   // the time-jump card: a yellow note a magnet clacks into the caption band, the words written on it
  const sh = shotAtT(t); if (!sh || !sh.card || t >= sh.T + 1.3) return;
  const u = t - sh.T, size = Math.min(96, 700 / (textWidth(sh.card, 1) || 1)), S = subStrokes(sh.card, size, 4711), tw = textWidth(sh.card, size), bw = tw + 110, h = size * 1.9;
  const k = backOut(seg(u, 0, 0.18), 2), wk = hand(seg(u, 0.12, 0.7));
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.translate(SUB.cx, SUB.cy); g.rotate(-0.035); g.scale(k, k);
  g.fillStyle = 'rgba(32,36,43,0.22)'; g.fillRect(-bw / 2 + 8, -h / 2 + 12, bw, h);
  g.fillStyle = '#ffe27a'; g.fillRect(-bw / 2, -h / 2, bw, h);
  g.translate(-tw / 2, size * 0.36); const tip = writeStrokes(g, S, wk, PAL.ink); if (tip) penAt(g, tip[0], tip[1], t, PAL.ink);
  g.restore();
  pin(g, SUB.cx, SUB.cy - h / 2 + 6, 30, 1 - EZ.o3(seg(u, 0.05, 0.2)));
  LAYOUT.push({ kind: 'label', name: sh.card, x0: SUB.cx - bw / 2, y0: SUB.cy - h / 2 - 22, x1: SUB.cx + bw / 2, y1: SUB.cy + h / 2 });
}
function paintEndNote(g, t) {   // story(…, { end: [l1, l2] }): the last 2 s a white note pinned by two magnets, both lines written live, the
  if (!STORY.end || t < STORY.endT) return;   // film keeps playing at full contrast behind it (no dimmed end card)
  const u = t - STORY.endT, lines = STORY.end.slice(0, 2), size = Math.min(70, 620 / Math.max(...lines.map((l) => textWidth(l, 1)))), tws = lines.map((l) => textWidth(l, size)), bw = Math.max(...tws) + 110, lh = size * 1.35, h = lines.length * lh + size * 0.6;
  const x0 = SUB.cx - bw / 2, y0 = SUB.cy - h / 2;
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0);
  g.fillStyle = 'rgba(32,36,43,0.22)'; g.beginPath(); g.roundRect(x0 + 6, y0 + 10, bw, h, 18); g.fill();
  g.fillStyle = '#fdfcf7'; g.beginPath(); g.roundRect(x0, y0, bw, h, 18); g.fill(); g.strokeStyle = 'rgba(32,36,43,0.25)'; g.lineWidth = 2; g.stroke();
  let nib = null;
  lines.forEach((l, i) => { g.save(); g.translate(SUB.cx - tws[i] / 2, y0 + size * 0.3 + lh * i + size); const tip = writeStrokes(g, subStrokes(l, size, 5000 + i), hand(seg(u, 0.1 + i * 0.55, 0.6 + i * 0.55)), i ? PAL.hot : PAL.ink); if (tip) nib = [SUB.cx - tws[i] / 2 + tip[0], y0 + size * 0.3 + lh * i + size + tip[1]]; g.restore(); });
  g.restore();
  pin(g, x0 + 28, y0 + 22, 24, 1 - EZ.o3(seg(u, 0, 0.14))); pin(g, x0 + bw - 28, y0 + 22, 24, 1 - EZ.o3(seg(u, 0.05, 0.19)), PAL.sig);
  if (nib) penAt(g, nib[0], nib[1], t, PAL.ink);
  LAYOUT.push({ kind: 'label', name: lines.join(' '), x0, y0, x1: x0 + bw, y1: y0 + h });
}
function paintOverlay(g, t) {
  const S = STORY.shots, sh = shotAtT(t); if (!sh) return;
  const i = S.indexOf(sh), u = t - sh.T, nx = S[i + 1];
  paintGloss(g, t);
  paintTray(g, t, sh.erase && u > sh.len - 0.5);
  let col = null, a = 0;
  if (sh.cut === 'flash') { col = '#fffdf6'; a = 0.85 * (1 - EZ.o2(seg(u, 0, 0.12))); }
  if (sh.cut === 'dip') { col = sh.dip || '#2c3a52'; a = 0.92 * (1 - EZ.io(seg(u, 0, 0.22))); }
  if (nx && nx.cut === 'dip' && t > nx.T - 0.18) { col = nx.dip || '#2c3a52'; a = 0.92 * EZ.io(seg(t, nx.T - 0.18, nx.T)); }
  if (col && a > 0.01) { g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = a; g.fillStyle = col; g.fillRect(0, 0, W, H); g.restore(); }
  paintCard(g, t); paintSubs(g, t); paintEndNote(g, t);
}
