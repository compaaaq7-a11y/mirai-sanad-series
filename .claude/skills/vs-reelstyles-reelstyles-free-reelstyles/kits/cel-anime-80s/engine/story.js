// =====================================================================
//  engine/story.js: the STORY engine of the cel-anime-80s look. A film = ONE shot list (an array of plain objects); this file
//  turns it into shots with framing, parallax camera moves, cuts, acting, word-level subtitles and sound cues.
//  Load after characters/cast.js and sets/places.js. Plain JavaScript: Claude Code, Codex, Cursor or a person edit the same list.
//
//    storyFilm(SHOT_LIST, { words, end })   registers every shot (engine/runtime.js shot()), the end card and the cues; returns DUR (s)
//    one shot = {
//      set:  'street' | 'home' | 'park' | 'school' | 'shop' | 'bridge'      (sets/places.js), setOpts: { lamps, tableX, stools, ... }
//      time: 'night' | 'dusk' | 'day' | 'dawn'                               (TOD: sky, haze, window lights, rim, wet ground)
//      dur:  seconds (1.4-2.4: a new picture every <= 2 s)
//      cast: [{ who: 'child'|'woman'|'man'|'elder', x: 500 | [x0, x1] (walks/runs from x0 to x1), move: [t0, t1] (when),
//               dir: 1 | -1, act: 'idle' | [[0,'walk'],[1.1,'wave']], ex: 'calm' | [[0,'sad'],[0.9,'cry']], says: true,
//               with: index (hug / hold hands with that cast member) }]       cast[lead] (default 0) is the one the camera frames
//      size: 'wide' | 'full' | 'two' | 'medium' | 'ots' | 'close' | 'ecu'   (SIZES)      screenX: where the lead stands on screen
//      move: 'push' | 'pull' | 'pan' | 'tilt' | 'truck' | 'shake' | 'focus' | 'drift' | 'push+shake' (CAM)
//      cut:  'hard' | 'match' | 'whip' | 'smash' | 'flash' | 'dip' | 'time'  (CUT: how we cut INTO this shot), card: 'NEXT MORNING'
//      sub:  'the words on screen' (no voice) ; props(L, gy): draw the beat's key prop ; beat: 'hook'|'build'|'turn'|'payoff'|'end'
//    }
//    SIZES  owner 12-11: wides carry the film. The lead's whole STANDING height is frac of the frame (wide 0.30 ... medium 0.41),
//           feet on the ground with floor below; close/ecu frame the upper body (over 60%) and must stay under 20% of the film.
//    CAM    one-line moves, combinable with '+': push, pull, pan, tilt, truck (travel with a walker, layers slide = parallax),
//           shake (handheld), focus (rack focus: the world behind goes soft), drift (never fully still)
//    CUT    hard, match (lead keeps its screen place), whip (camera slam + speed lines), smash (zoom punch + tape tear),
//           flash (40% white pop), dip (dip to indigo), time (VHS on-screen-display card "▶ PLAY  NEXT MORNING")
//    subtitles: from WORDS ([{ word, start, end }] in film seconds: Whisper / ElevenLabs alignment) or spread over each `sub`;
//           <= 4 words on a tape plate in the band above every head, the spoken word lit cyan.
//    window.__cues: sound cues [{ t, s }] (cut whooshes, impacts, falls, the payoff chime); tools/story-audio.mjs makes them a mix.
// =====================================================================
const SIZES = {
  wide:   { frac: 0.30, feet: 1660 },   // establishing: the place is the picture, the figure whole and small
  full:   { frac: 0.35, feet: 1660 },   // full figure with room around (the default)
  two:    { frac: 0.33, feet: 1650 },   // two-shot: frames the pair
  medium: { frac: 0.41, feet: 1700 },   // medium-wide: still head to feet, the acting reads
  ots:    { frac: 0.36, feet: 1560 },   // over the shoulder: the near character big, soft, back to us, in a lower corner
  close:  { frac: 1.0, top: 560 },      // upper body + face: a 1-1.6 s beat (counts as > 60%)
  ecu:    { frac: 1.7, top: 430 },      // the face only: at most twice per film
};
const STORY = { shots: [], words: null, dur: 0, cues: [] };
const _nz = (t, a) => Math.sin(t * 1.7 + a) * 0.5 + Math.sin(t * 3.1 + a * 2) * 0.3 + Math.sin(t * 6.3 + a * 3) * 0.2;
const CAM = {
  drift: (amt = 0.05) => (u) => ({ dz: 1 + amt * u, dx: -20 + 40 * u }),
  push: (from = 0.9, to = 1.08) => (u) => ({ dz: lerp(from, to, u), dx: -10 + 20 * u }),
  pull: (from = 1.1, to = 0.9) => (u) => ({ dz: lerp(from, to, u), dx: 10 - 20 * u }),
  pan: (from = 150, to = 0) => (u, L, d, sh) => ({ dz: 1, dx: lerp(from, to, u) * (sh._dir || 1) }),
  tilt: (from = -110, to = 0) => (u) => ({ dz: 0.97, dy: lerp(from, to, u) }),
  truck: (amt = 1) => () => ({ dz: 1, follow: amt }),
  shake: (amp = 9) => (u, L) => ({ dz: 1.02, sx: amp * _nz(L * 2.6, 1), sy: amp * 0.7 * _nz(L * 2.2, 4) }),
  focus: (blur = 9) => (u) => ({ dz: 1 + 0.04 * u, blur: blur * EZ.io(clamp(u * 1.5)) }),
};
const camOf = (m) => (Array.isArray(m) ? m : typeof m === 'function' ? [m] : (m || 'drift').split('+').map((n) => (CAM[n.trim()] || CAM.drift)()));
const CUT = { hard: {}, match: {}, whip: { inDur: 0.2 }, smash: { inDur: 0.3 }, flash: { inDur: 0.14 }, dip: { inDur: 0.24, outDur: 0.2 }, time: { inDur: 1.3 } };

function castState(sh, L, d) {
  for (const c of sh.cast) {
    const D = CAST[c.who], legs = D.thigh + D.shin;
    if (Array.isArray(c.x)) { const [m0, m1] = c.move || [0, d], u = seg(L, m0, m1), k = u < 0.1 ? 0.5 * u * u / 0.1 : u > 0.9 ? 1 - 0.5 * (1 - u) * (1 - u) / 0.1 - 0.05 : u - 0.05;
      c._x = lerp(c.x[0], c.x[1], clamp(k / 0.9)); const stride = (/run/.test(JSON.stringify(c.act)) ? 2.6 : 1.5) * legs; c._phase = Math.abs(c._x - c.x[0]) / stride; }
    else { c._x = c.x ?? 540; c._phase = null; }
    if (c.dir == null) c.dir = Array.isArray(c.x) ? Math.sign(c.x[1] - c.x[0]) || 1 : 1;
  }
}
function shotCam(sh, L, d) {
  const size = SIZES[sh.size] || SIZES.full, lead = sh.cast[sh.lead ?? 0], D = CAST[lead.who];
  castState(sh, L, d);
  let z = (size.frac * H) / D.h; const feetY = sh.feetY ?? (size.top != null ? size.top + size.frac * H : size.feet);
  const u = EZ.io(L / d); let dz = 1, dx = 0, dy = 0, sx = 0, sy = 0, follow = 0, blur = 0;
  for (const m of sh._moves) { const r = m(u, L, d, sh); dz *= r.dz ?? 1; dx += r.dx || 0; dy += r.dy || 0; sx += r.sx || 0; sy += r.sy || 0; follow = Math.max(follow, r.follow || 0); blur = Math.max(blur, r.blur || 0); }
  if (size.top == null) {   // a wide group always fits: every member inside x 150-930 of the screen
    if (sh._span == null) { const at = (t) => { castState(sh, t, d); return sh.cast.filter((c, i) => i !== sh._ots).map((c) => c._x); };
      const all = [...at(0), ...at(d / 2), ...at(d)]; sh._mid = (Math.min(...all) + Math.max(...all)) / 2; sh._span = Math.max(...all) - Math.min(...all);
      const a0 = at(0); sh._w0 = Math.max(...a0) - Math.min(...a0); sh._x0 = (Math.min(...a0) + Math.max(...a0)) / 2; castState(sh, L, d); }
    const sp = follow ? sh._w0 : sh._span; if (sp > 1) z = Math.min(z, 520 / sp);
  }
  z *= dz;
  const cut = CUT[sh.cut] || {};
  if (sh.cut === 'smash' && L < cut.inDur) { z *= 1 + 0.16 * (1 - EZ.o3(L / cut.inDur)); sx += 16 * (1 - L / cut.inDur) * _nz(L * 30, 2); sy += 12 * (1 - L / cut.inDur) * _nz(L * 27, 5); }
  const xs = sh.cast.filter((c, i) => i !== sh._ots).map((c) => c._x), group = (Math.min(...xs) + Math.max(...xs)) / 2;
  let fx = size.top != null ? lead._x : follow ? group : sh._mid;
  const Xs = sh.screenX ?? (sh._match ? sh._match : size.top != null ? 540 : 520);
  let cx = fx + dx - (Xs - 540) / z, cy = GY + dy - (feetY - 960) / z;
  if (sh.cut === 'whip' && L < cut.inDur) cx -= (1 - EZ.o3(L / cut.inDur)) * 420 / z * (sh._dir || 1);
  const nx = STORY.shots[sh._i + 1]; if (nx && nx.cut === 'whip' && d - L < 0.16) cx += EZ.i2(1 - (d - L) / 0.16) * 420 / z * (nx._dir || 1);
  sh._endX = (lead._x - cx) * z + 540;
  return { x: cx, y: cy, z, sx, sy, blur };
}

// ---- subtitles: chunks of <= 4 words on a tape plate, the spoken word lit, in the band above every head
function storyWords() {
  if (STORY.words) return STORY.words;
  const out = [];
  for (const sh of STORY.shots) { if (!sh.sub) continue; const ws = sh.sub.split(/\s+/).filter(Boolean), t0 = sh.t0 + (sh.cut === 'time' ? CUT.time.inDur : 0.02), t1 = sh.t1 - 0.1, dt = (t1 - t0) / ws.length;
    const per = Math.ceil(ws.length / Math.ceil(ws.length / 4));
    ws.forEach((w, i) => out.push({ word: w, start: t0 + i * dt, end: t0 + (i + 0.9) * dt, shot: sh._i, brk: i > 0 && i % per === 0 })); }
  return (STORY.words = out);
}
function chunks() {
  if (STORY._chunks) return STORY._chunks;
  const ws = storyWords(), out = []; let cur = [];
  const shotOf = (w) => (w.shot != null ? w.shot : STORY.shots.findIndex((s) => w.start >= s.t0 && w.start < s.t1));
  ws.forEach((w, i) => { const pv = ws[i - 1]; if (cur.length && (w.brk || (w.brk == null && cur.length >= 4) || shotOf(w) !== shotOf(pv) || w.start - pv.end > 0.45 || /[.!?]$/.test(pv.word))) { out.push(cur); cur = []; } cur.push(w); });
  if (cur.length) out.push(cur);
  const endOf = (c) => { const k = shotOf(c[0]); return k >= 0 && STORY.shots[k] ? STORY.shots[k].t1 : 1e9; };
  return (STORY._chunks = out.map((c, i) => ({ words: c, t0: c[0].start, t1: Math.min(endOf(c), out[i + 1] ? Math.min(out[i + 1][0].start, c[c.length - 1].end + 0.6) : c[c.length - 1].end + 0.6) })));
}
function storySubs(t) {
  const ch = chunks().find((c) => t >= c.t0 && t < c.t1); if (!ch) return;
  const heads = LAYOUT.filter((b) => b.kind === 'face' || b.kind === 'hero' || b.kind === 'extra'), top = Math.min(1e9, ...heads.map((b) => b.y0));
  const c = ctx; c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1;
  let sz = 80; const words = ch.words.map((w) => String(w.word).toUpperCase());
  const setf = () => { c.font = `${sz}px ${FONT}`; }; setf();
  const sp = () => c.measureText(' ').width;
  const lay = () => { const lines = [[]]; let w = 0; words.forEach((wd, i) => { const ww = c.measureText(wd).width; if (lines[lines.length - 1].length && w + sp() + ww > 700) { lines.push([]); w = 0; } lines[lines.length - 1].push(i); w += (w ? sp() : 0) + ww; }); return lines; };
  let lines = lay(); while (sz > 64 && (lines.length > 2 || lines.some((ln) => ln.reduce((a, i) => a + c.measureText(words[i]).width, 0) > 700))) { sz -= 4; setf(); lines = lay(); }
  const lh = sz * 1.18, bh = lines.length * lh + 34, cx = 513;
  const cy = clamp(Math.min(VSAFE.ly1 - bh / 2 + 40, top - 36 - bh / 2), VSAFE.ly0 + bh / 2, 1e9);
  const wmax = Math.max(...lines.map((ln) => ln.reduce((a, i) => a + c.measureText(words[i]).width, 0) + sp() * (ln.length - 1)));
  c.fillStyle = 'rgba(14,8,40,0.82)'; c.strokeStyle = PAL.cyan; c.lineWidth = 4; c.beginPath(); c.roundRect(cx - wmax / 2 - 34, cy - bh / 2, wmax + 68, bh, 14); c.fill(); c.stroke();
  c.textBaseline = 'middle'; c.textAlign = 'left'; c.lineJoin = 'round';
  lines.forEach((ln, j) => {
    const lw = ln.reduce((a, i) => a + c.measureText(words[i]).width, 0) + sp() * (ln.length - 1); let x = cx - lw / 2; const y = cy - bh / 2 + 17 + lh * (j + 0.5) + 3;
    for (const i of ln) { const w = ch.words[i], on = t >= w.start && t < (ch.words[i + 1] ? ch.words[i + 1].start : ch.t1), ww = c.measureText(words[i]).width;
      c.lineWidth = 10; c.strokeStyle = '#150a2e'; c.strokeText(words[i], x, y); c.fillStyle = on ? PAL.cyan : '#fff0b8'; c.fillText(words[i], x, y);
      if (on) { c.fillStyle = PAL.magenta; c.fillRect(x, y + sz * 0.52, ww, 7); }
      x += ww + sp(); }
  });
  c.restore();
  LAYOUT.push({ kind: 'label', name: words.join(' '), x0: cx - wmax / 2 - 34, y0: cy - bh / 2, x1: cx + wmax / 2 + 34, y1: cy + bh / 2 });
}
// the time-jump card: a VHS on-screen display in the label band ("▶ PLAY" + the words), hard in and out
function timeCard(str, L) {
  const c = ctx; c.save(); c.setTransform(1, 0, 0, 1, 0, 0); let sz = 88; c.font = `${sz}px ${FONT}`;
  while (c.measureText(str).width > 720 && sz > 64) { sz -= 4; c.font = `${sz}px ${FONT}`; }
  const w = c.measureText(str).width, cy = 420;
  c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineJoin = 'round';
  c.fillStyle = 'rgba(10,30,80,0.7)'; c.fillRect(513 - w / 2 - 40, cy - 150, w + 80, 260);
  c.font = `64px ${FONT}`; c.lineWidth = 8; c.strokeStyle = '#0a1030'; c.strokeText('▶ PLAY', 513, cy - 80); c.fillStyle = '#7fff7a'; c.fillText('▶ PLAY', 513, cy - 80);
  c.font = `${sz}px ${FONT}`; c.strokeText(str, 513, cy + 30); c.fillStyle = '#f4fff0'; c.fillText(str, 513, cy + 30);
  c.restore();
  LAYOUT.push({ kind: 'label', name: str, x0: 513 - w / 2 - 40, y0: cy - 150, x1: 513 + w / 2 + 40, y1: cy + 110 });
}
// overlays after the tape grade (engine/post.js calls storyOverlay): cut pops, the time card, subtitles
function storyOverlay(t) {
  const sh = STORY.shots.find((s) => t >= s.t0 && t < s.t1); if (!sh) return;
  const L = t - sh.t0, d = sh.dur, cut = CUT[sh.cut] || {}, nx = STORY.shots[sh._i + 1], c = ctx;
  c.save(); c.setTransform(1, 0, 0, 1, 0, 0);
  if (sh.cut === 'flash' && L < cut.inDur) { c.fillStyle = `rgba(255,248,235,${0.4 * (1 - L / cut.inDur)})`; c.fillRect(0, 0, W, H); }
  const dip = (a) => { c.fillStyle = `rgba(36,16,82,${a})`; c.fillRect(0, 0, W, H); };
  if (sh.cut === 'dip' && L < cut.inDur) dip(0.85 * (1 - EZ.o2(L / cut.inDur)));
  if (nx && nx.cut === 'dip' && d - L < CUT.dip.outDur) dip(0.85 * EZ.i2(1 - (d - L) / CUT.dip.outDur));
  const whipIn = sh.cut === 'whip' && L < cut.inDur, whipOut = nx && nx.cut === 'whip' && d - L < 0.16;
  if (whipIn || whipOut) { const k = whipIn ? 1 - L / cut.inDur : 1 - (d - L) / 0.16, r = RNG(Math.floor(t * 30)); c.globalCompositeOperation = 'lighter'; c.strokeStyle = `rgba(201,246,255,${0.35 * k})`; c.lineWidth = 7;
    for (let i = 0; i < 16; i++) { const y = 220 + r() * 1500, x = r() * W; c.beginPath(); c.moveTo(x - 300 * k, y); c.lineTo(x + 300 * k, y); c.stroke(); } }
  c.restore();
  if (sh.cut === 'time' && L < cut.inDur && sh.card) timeCard(String(sh.card).toUpperCase(), L); else storySubs(t);
}

// ---- one shot
let CAST_NOTRACK = false;
function drawShot(sh, L, d) {
  castState(sh, L, d);
  const T = TOD[sh.time] || TOD.night, cam = shotCam(sh, L, d), lead = sh.lead ?? 0;
  CAMV = cam;
  for (const c of sh.cast) if (c.says) c._words = storyWords().filter((w) => w.start < sh.t1 && w.end > sh.t0).map((w) => ({ start: w.start - sh.t0, end: w.end - sh.t0 }));
  const drawCast = (gy, track) => {
    const order = sh.cast.map((c, i) => i).filter((i) => i !== sh._ots).sort((a, b) => (sh.cast[a].z ?? 0) - (sh.cast[b].z ?? 0) || (a === lead) - (b === lead));
    for (const i of order) { const c = sh.cast[i], pw = c.with != null ? sh.cast[c.with] : null;
      person(c.who, c._x, gy, c.sc || 1, L - (c.at || 0), { act: c.act, ex: c.ex, dir: c.dir, phase: c._phase, says: c._words, kind: i === lead ? 'hero' : 'extra', track, rim: T.rim, seat: c.seat,
        with: pw ? { x: pw._x, who: pw.who } : null }); }
  };
  const subject = (gy) => {
    if (sh.props) sh.props(L, gy, sh);
    if ((T.wet && (sh.set === 'street' || sh.set === 'bridge')) || (sh.setOpts && sh.setOpts.reflect)) {   // the cast mirrored in the wet ground
      ctx.save(); ctx.translate(0, 2 * gy); ctx.scale(1, -1); ctx.globalAlpha = 0.3; drawCast(gy, false); ctx.restore(); }
    drawCast(gy, true);
  };
  (PLACE[sh.set] || PLACE.street)(L, sh.setOpts || {}, subject, T);
  if (T.wash) { ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = T.wash; ctx.fillRect(0, 0, W, H); ctx.restore(); }
  // over the shoulder: the near character in front of the lens, back to us, soft, feet below the frame
  if (sh._ots != null) { const c = sh.cast[sh._ots], D = CAST[c.who], k = (H * 0.62) / D.h;
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.filter = 'blur(4px)'; person(c.who, sh._otsSide > 0 ? 900 : 180, H + D.h * k * 0.42, k, L, { act: c.act || 'idle', ex: c.ex, dir: -sh._otsSide, track: false }); ctx.restore(); }
}

function storyFilm(SHOT_LIST, o = {}) {
  if (o.words) STORY.words = o.words.map((w) => ({ word: w.word ?? w.text, start: +w.start, end: +w.end }));
  let t = 0;
  SHOT_LIST.forEach((sh, i) => {
    sh._i = i; sh.dur = sh.dur ?? 2; sh.t0 = t; sh.t1 = t + sh.dur; t += sh.dur;
    sh.cast = (sh.cast || []).map((c) => Object.assign({}, c)); sh._moves = camOf(sh.move);
    if (sh.size === 'ots' && sh.cast.length > 1) { sh._ots = sh.ots ?? sh.cast.findIndex((c, k) => k !== (sh.lead ?? 0)); const n = sh.cast[sh._ots], ld = sh.cast[sh.lead ?? 0]; sh._otsSide = (Array.isArray(n.x) ? n.x[0] : n.x) > (Array.isArray(ld.x) ? ld.x[0] : ld.x) ? 1 : -1; }
    const ld = sh.cast[sh.lead ?? 0]; sh._dir = ld.dir ?? (Array.isArray(ld.x) ? Math.sign(ld.x[1] - ld.x[0]) || 1 : 1);
    STORY.shots.push(sh);
    shot(sh.t0, sh.t1, (L) => { if (sh.cut === 'match' && i > 0 && sh._match == null) { const p = STORY.shots[i - 1]; shotCam(p, p.dur - 0.01, p.dur); sh._match = p._endX; } drawShot(sh, L, sh.dur); }, () => [W / 2, H / 2, 1]);
    if (sh.cut === 'smash' || sh.cut === 'time') glitch(sh.t0 + 0.04, 0.24);
  });
  STORY.dur = t;
  if (o.end !== false) endCard(t - 2, t, o.end || ['Made with', 'ReelStyles']);
  const cues = [];
  for (const sh of STORY.shots) {
    const ad = (dt, s, v = 0.6) => cues.push({ t: +(sh.t0 + dt).toFixed(2), s, v });
    if (sh._i > 0) ({ whip: () => ad(-0.1, 'whoosh', 0.7), smash: () => ad(0, 'impact', 0.85), flash: () => ad(0, 'shimmer', 0.6), dip: () => ad(-0.1, 'swish', 0.4), time: () => ad(0, 'tape', 0.7), match: () => ad(0, 'swish', 0.3) }[sh.cut || 'hard'] || (() => {}))();
    for (const c of sh.cast) { const acts = Array.isArray(c.act) ? c.act : [[0, c.act]]; for (const [a, n] of acts) { if (n === 'fall') ad(a + 0.5, 'thud', 0.8); if (n === 'run' || n === 'walk') ad(a, 'steps', 0.35); if (n === 'surprised' || n === 'scared') ad(a, 'sting', 0.5); } }
    if (sh.beat === 'payoff') ad(0.15, 'chime', 0.6);
    for (const s of sh.sfx || []) ad(s.t, s.s, s.v ?? 0.6);
  }
  window.__cues = STORY.cues = cues.filter((c) => c.t >= 0).sort((a, b) => a.t - b.t);
  return t;
}
