// =====================================================================
//  engine/story.js: the STORY engine of the guess-quiz kit (9:16): a film from one SHOT LIST, with shot sizes, camera moves,
//  cuts, parallax places, the acting cast and word-level subtitles. Classic script; load after engine/runtime.js, engine/safe.js,
//  sets/look.js, sets/items.js, sets/stage.js (BANDS), characters/cast.js, characters/people.js, sets/places.js.
//
//    storyFilm(SHOTS, opts) registers one beat per shot and returns DUR (the sum of the shot lengths). opts: { words, end }
//    A SHOT = { len, set, tod, cast: [CAST...], focus, size, move, cut, card, sub, sx, screen, confetti, fx }
//      set      a PLACES name (home, street, park, school, porch, bus, studio);  tod  day | dusk | night | show (default: the place's)
//      cast     [{ who, x, x1, y, act, face, talk, prop, dir, seat, role }]: x → x1 eased over the shot (walk/run legs follow the
//               distance); seat = sits on the place's seat; y default FLOOR. Acting: characters/people.js ACTS.
//      focus    index of the cast member the camera frames (the 'hero' the layout guard measures); the rest are 'extra'
//      size     SIZES: wide (default) | mwide | medium | close | ecu | ots (over the shoulder of cast[ots])
//      move     MOVES (one name or a list): push | pull | pan | tilt | truck | shake | focus | hold
//      cut      the cut INTO this shot: hard (default) | match | whip | smash | dip | flash | card (time-jump card, text in `card`)
//      sx       screen x of the focus (default 540; 380 / 700 frame a partner beside)
//      screen   studio ring screen { item, band, ring: [L0, L1], reveal: L };  confetti: L (studio)
//      fx(L)    extra drawing in the mid layer (world px), after the cast
//    One-line camera calls (usable in any film): camShot(size, subject, opts), MOVES[name](m, L, cam), plx(k, fn), cutFx(...)
//
//  FRAMING DEFAULTS (owner 12-11, tools/layout-check.mjs): wide shots carry the film: adults 36%, the child 27% of the height at
//  wide (feet on a visible floor at y 1700, the place around them); mwide 42 %; close and ecu (> 60%) are 1-2 s beats, at most
//  20% of the film; medium (47% on adults) counts as neither, so use it on the child or for short beats.
// =====================================================================
const SIZES = {
  wide:   { z: 1.0,  feet: 1700 },
  mwide:  { z: 1.15, feet: 1730 },
  medium: { z: 1.3,  feet: 1790 },
  close:  { z: 2.1,  head: 730, blur: 5 },
  ecu:    { z: 3.0,  head: 820, blur: 8 },
  ots:    { z: 1.15, feet: 1730, blur: 3 },
};
// a move gets m = eased 0..1 over the shot and returns changes to the camera { z, x (truck, parallax), px, py (pan/tilt: every layer), roll, blur }
const MOVES = {
  push:  (m, L, c) => { c.z *= lerp(1, 1.11, m); },
  pull:  (m, L, c) => { c.z *= lerp(1.13, 1, m); },
  pan:   (m, L, c) => { c.px += lerp(90, -90, m); },
  tilt:  (m, L, c) => { c.py += lerp(240, 0, m); },
  truck: (m, L, c) => { c.x += lerp(-120, 120, m) / c.z; },
  shake: (m, L, c) => { c.px += wob(L, 1, 9, 2.2); c.py += wob(L, 5, 7, 2.6); c.roll += wob(L, 9, 0.006, 1.7); },
  focus: (m, L, c) => { c.blur = lerp(12, 0, EZ.io(m * 1.6)); },
  hold:  (m, L, c) => { c.z *= 1 + 0.025 * m; },
};
let PAN = { x: 0, y: 0, roll: 0 };
// parallax layer k (0.35 far, 1 mid, 1.5 near) under the current CAM + PAN, optional blur (depth of field)
let _BLUR = null;
function _soft(q, fn) {   // draw fn (screen px) soft: at 1/q size, scaled back up; unmeasured
  if (!_BLUR) { _BLUR = document.createElement('canvas'); _BLUR.width = W; _BLUR.height = H; }
  const main = ctx, b = _BLUR.getContext('2d'); b.setTransform(1, 0, 0, 1, 0, 0); b.clearRect(0, 0, W, H); b.scale(1 / q, 1 / q); b.lineCap = 'round'; b.lineJoin = 'round';
  ctx = b; try { unmeasured(fn); } finally { ctx = main; }
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.imageSmoothingQuality = 'high'; ctx.drawImage(_BLUR, 0, 0, W / q, H / q, 0, 0, W, H); ctx.restore();
}
function plx(k, fn, blur = 0) {
  const z = 1 + (CAM.z - 1) * k, dx = (CAM.x - W / 2) * k, dy = (CAM.y - H / 2) * k;
  const tf = (c) => { c.translate(W / 2 + PAN.x * (0.6 + 0.4 * k), H / 2 + PAN.y * (0.6 + 0.4 * k)); c.rotate(PAN.roll); c.scale(z, z); c.translate(-W / 2 - dx, -H / 2 - dy); };
  if (blur > 0.5) {   // depth of field, cheap: the layer at 1/q size, scaled back up smooth (no ctx.filter: 10x faster)
    const q = Math.min(8, 1 + blur * 0.6), main = ctx;
    if (!_BLUR) { _BLUR = document.createElement('canvas'); _BLUR.width = W; _BLUR.height = H; }
    const b = _BLUR.getContext('2d'); b.setTransform(1, 0, 0, 1, 0, 0); b.clearRect(0, 0, W, H); b.scale(1 / q, 1 / q); tf(b); b.lineCap = 'round'; b.lineJoin = 'round';
    ctx = b; try { unmeasured(fn); } finally { ctx = main; }
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = 'high'; ctx.drawImage(_BLUR, 0, 0, W / q, H / q, 0, 0, W, H); ctx.restore();
    return;
  }
  ctx.save(); tf(ctx); fn(); ctx.restore();
}
// the camera for a shot size on a subject: subject = { x, y (feet), h (full height px) } → { z, x, y, px, py, roll, blur }
function camShot(size, sub, o = {}) {
  const S = SIZES[size] || SIZES.wide, z = S.z * (o.zk ?? 1), sx = o.sx ?? 540;
  const y = S.feet != null ? sub.y - ((o.fy ?? S.feet) - H / 2) / z : sub.y - sub.h - (S.head - H / 2) / z;
  return { z, x: sub.x - (sx - W / 2) / z, y, px: 0, py: 0, roll: 0, blur: S.blur ?? 0, fblur: 0 };
}

// ---- cast helpers
const _castX = (c, L, len) => c.x1 == null ? c.x : lerp(c.x, c.x1, (c.ease ?? EZ.io)(clamp((L - (c.at ?? 0)) / ((c.dur ?? len) || 1))));
function _subject(S, L) {
  const c = S.cast[S.focus ?? 0], D = PEOPLE[c.who], h = c.h ?? D.h;
  return { x: S.follow ? _castX(c, L, S.len) : c.x, y: c.y ?? FLOOR, h: c.seat ? h * 0.83 : h };
}
function _drawCast(S, L, T) {
  const list = S.cast.map((c, i) => ({ c, i })).sort((a, b) => (a.c.y ?? FLOOR) - (b.c.y ?? FLOOR) || (a.c.front ? 1 : 0) - (b.c.front ? 1 : 0));
  for (const { c, i } of list) {
    if (S.size === 'ots' && i === S.ots) continue;
    const x = _castX(c, L, S.len), xp = _castX(c, Math.max(0, L - 0.05), S.len), y = c.y ?? FLOOR;
    person(c.who, { ...c, x, y: c.seat ? y : y, seat: undefined, hipSeat: c.seat ? (y - PLACES[S.set].seat) : undefined, t: L + (c.t0 ?? 0), d: Math.abs(x - c.x), dPrev: Math.abs(xp - c.x), vx: (x - xp) * 20,
      role: c.role ?? (i === (S.focus ?? 0) ? 'hero' : 'extra'), rim: c.rim ?? T.rim, dir: c.dir ?? 1 });
  }
}

// ---- cuts: the outgoing shot's last frames and the incoming shot's first frames
const CUT_IN = { whip: 0.16, smash: 0.35, dip: 0.24, flash: 0.22, card: 1.3, match: 0, hard: 0 };
const CUT_OUT = { whip: 0.16, dip: 0.18 };
function _dipIris(k, cx, cy, band) {   // k 1 = fully closed (band colour with LED stripes, never a flat frame)
  if (k <= 0) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  const R = Math.hypot(W, H) * (1 - EZ.io(k)); ctx.beginPath(); ctx.rect(0, 0, W, H); ctx.arc(cx, cy, Math.max(0, R), 0, TAU, true);
  const g = ctx.createLinearGradient(0, 0, W, H); g.addColorStop(0, band.g[0]); g.addColorStop(1, band.g[1]); ctx.fillStyle = g; ctx.fill('evenodd');
  ctx.restore();
}
const CARD_HOLD = 1.25;   // the time-jump card holds this long; subtitles wait until it is gone (never two labels stacked)
function _card(L, txt) {   // time-jump card: a pill in the top band that springs in and out (the scene stays under it)
  if (L >= CARD_HOLD) return;   // hard on, hard off (art director 12-11: a shrinking pill left a stray bar)
  const k = 1;
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.translate(540, 318); ctx.scale(k, k);
  ctx.font = `900 64px ${FONT}`; const w = Math.min(800, ctx.measureText(txt).width + 90);
  plate(0, 0, w, 96, '#FFE14D'); ctx.restore();
  text(txt, 540 + 0, 318, { size: 64, color: '#2D1B7A', maxW: 720, scale: k, shadow: false, label: 'card' });
}

// ---- word-level subtitles: words = [{ word, start, end }] (Whisper / ElevenLabs alignment → tools/words.mjs → words.js)
// chunks of up to 3 words (a new chunk at punctuation or a pause > 0.35 s); the active word sits on the accent plate and pops
function subChunks(words) {
  const out = []; let cur = [];
  words.forEach((w, i) => { const gap = i ? w.start - words[i - 1].end : 0;
    const chars = cur.reduce((a, x) => a + x.word.length + 1, 0) + w.word.length;   // ~14 letters a line keeps the words >= 64 px
    if (cur.length && (cur.length >= 3 || chars > 15 || gap > 0.35 || /[.!?,…]$/.test(words[i - 1].word))) { out.push(cur); cur = []; } cur.push(w); });
  if (cur.length) out.push(cur);
  return out.map((c, i) => ({ words: c, t0: c[0].start, t1: Math.min(c[c.length - 1].end + 0.5, out[i + 1] ? out[i + 1][0].start : 1e9) }));
}
function subtitles(chunks, t, o = {}) {
  const ch = chunks.find((c) => t >= c.t0 && t < c.t1); if (!ch) return;
  const size = o.size ?? 82, y = o.y ?? 430, gap = size * 0.44;
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.font = `900 ${size}px ${FONT}`; ctx.textBaseline = 'middle';
  let ws = ch.words.map((w) => ({ ...w, w: ctx.measureText(w.word.toUpperCase()).width })), tot = ws.reduce((a, w) => a + w.w, 0) + gap * (ws.length - 1);
  const k = Math.min(1, 720 / tot), sz = size * k; ctx.font = `900 ${sz}px ${FONT}`; ws = ws.map((w) => ({ ...w, w: w.w * k })); tot *= k;
  let x = 540 - tot / 2; const pop = clamp((t - ch.t0) / 0.12);
  ctx.globalAlpha = 1;
  for (const w of ws) {
    const act = ws.filter((x) => t >= x.start).pop(), on = act === w && t < w.end + 0.25, s = on ? 1 + 0.1 * (1 - EZ.o3(clamp((t - w.start) / 0.16))) : 1, cx = x + w.w / 2;
    ctx.save(); ctx.translate(cx, y); ctx.scale(s * (0.85 + 0.15 * EZ.back(pop)), s * (0.85 + 0.15 * EZ.back(pop)));
    const tx = w.word.toUpperCase(); ctx.lineJoin = 'round';
    if (on) { ctx.fillStyle = '#2B1150'; ctx.beginPath(); ctx.roundRect(-w.w / 2 - 20, -sz * 0.66 + 8, w.w + 40, sz * 1.32, sz * 0.32); ctx.fill();   // plum drop under the plate
      ctx.fillStyle = '#FFE14D'; ctx.strokeStyle = '#2B1150'; ctx.lineWidth = 7; ctx.beginPath(); ctx.roundRect(-w.w / 2 - 20, -sz * 0.66, w.w + 40, sz * 1.32, sz * 0.32); ctx.fill(); ctx.stroke(); }
    // chunky type (STYLE.md Type): a plum drop, a thick plum outline, then a same-colour stroke that fattens the letters
    const fg = on ? '#2B1150' : '#FFFFFF';
    if (!on) { ctx.strokeStyle = '#2B1150'; ctx.lineWidth = sz * 0.34; ctx.strokeText(tx, -w.w / 2, 7); ctx.fillStyle = '#2B1150'; ctx.fillText(tx, -w.w / 2, 7); ctx.strokeText(tx, -w.w / 2, 0); }
    ctx.strokeStyle = fg; ctx.lineWidth = sz * 0.07; ctx.strokeText(tx, -w.w / 2, 0); ctx.fillStyle = fg; ctx.fillText(tx, -w.w / 2, 0); ctx.restore();
    x += w.w + gap;
  }
  if (typeof track === 'function') track('label', 540 - tot / 2 - 14, y - sz * 0.62, 540 + tot / 2 + 14, y + sz * 0.62, ch.words.map((w) => w.word).join(' '));
  ctx.restore();
}

// ---- the shot: camera (size + moves + cut effects), the place in 3 layers, the cast, finish, cuts, card, subtitles
function _camAt(S, L, prev) {
  let size = S.size || 'wide', sx = S.sx;
  if (S.cut === 'match' && prev) { size = prev.size || 'wide'; sx = sx ?? prev.sx; }
  const c = camShot(size, _subject(S, L), { sx, zk: S.zk, fy: S.fy });   // fy: screen y of the feet (seated heroes: 1600 keeps the face above y 1470)
  const m = EZ.io(clamp(L / S.len));
  for (const mv of [].concat(S.move || 'hold')) (MOVES[mv] || MOVES.hold)(m, L, c);
  return c;
}
function shotFrame(S, L, i, SH, chunks) {
  const prev = SH[i - 1], next = SH[i + 1], T = TOD[S.tod || PLACES[S.set].tod], P = PLACES[S.set];
  const c = _camAt(S, L, prev), band = BANDS[S.band || 'medium'];
  const ci = S.cut || 'hard', ink = L < (CUT_IN[ci] || 0) ? L / CUT_IN[ci] : 1;
  if (ci === 'whip') c.px += 520 * (1 - EZ.o3(ink));
  if (ci === 'smash') { c.z *= 1 + 0.14 * (1 - EZ.o3(ink)); c.px += (1 - ink) * wob(L, 3, 22, 5); c.py += (1 - ink) * wob(L, 7, 18, 5); }
  const co = next && CUT_OUT[next.cut] ? next.cut : null, outk = co ? clamp((L - (S.len - CUT_OUT[co])) / CUT_OUT[co]) : 0;
  if (co === 'whip') c.px -= 520 * EZ.i3(outk);
  CAM = { z: c.z, x: c.x, y: c.y }; PAN = { x: c.px, y: c.py, roll: c.roll };
  const t = TT;
  plx(0.35, () => P.far(t, T, S, L), c.blur);
  plx(1, () => P.mid(t, T, S, L, () => { unmeasured(() => lightBehind(P, T, t)); _drawCast(S, L, T); if (S.fx) S.fx(L, T); }));
  plx(1.5, () => P.near(t, T, S, L), 3);
  if (S.size === 'ots' && S.ots != null) {   // the over-the-shoulder figure: big, soft, at the bottom corner (unmeasured: it may bleed)
    const o = S.cast[S.ots], side = o.side ?? -1;
    _soft(4, () => { ctx.save(); person(o.who, { ...o, x: 540 + side * 285, y: 2520, h: (o.h ?? PEOPLE[o.who].h) * 1.9, t: L, role: 'bg', dir: -side, face: 'calm', rim: T.rim }); ctx.restore(); });
  }
  lightOver(P, T, t);   // shafts, bloom, far-side shade, horizon haze (sets/places.js)
  finish({ tint: T.tint, vig: T.vig }, t, 0.07);
  if (ci === 'flash') { ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalCompositeOperation = 'screen'; ctx.globalAlpha = 0.55 * (1 - EZ.o2(ink)); ctx.fillStyle = band.accent; ctx.fillRect(0, 0, W, H); ctx.restore(); }
  const fs = toScreen(_subject(S, L).x, (_subject(S, L).y - _subject(S, L).h * 0.6), 1);
  if (ci === 'dip' && ink < 1) _dipIris(1 - ink, fs[0], fs[1], band);
  if (co === 'dip') _dipIris(outk, fs[0], fs[1], BANDS[next.band || 'medium']);
  if (S.cut === 'card' && S.card) _card(L, S.card);
  if (chunks && !(S.cut === 'card' && S.card && L < CARD_HOLD)) subtitles(chunks, TT, S.subOpts);
}
function storyFilm(SH, o = {}) {
  const chunks = o.words ? subChunks(o.words) : null;
  SH.forEach((S, i) => beat(S.len, (L) => shotFrame(S, L, i, SH, chunks), { cam: () => ({ z: 1 }) }));
  return Math.round(_t * 100) / 100;
}

// ---- the END CARD in the kit's look (art director 12-11: the shared plain overlay read as unfinished). Replaces safe.js drawEnd()
// for story films (same gate, same layout box): a plum scrim, a candy band-gradient plate with a thick plum outline, chunky type,
// confetti falling behind it. Call endCard(DUR - 2, DUR, [line1, line2]) as usual.
function drawEnd() {
  if (!END || TT < END.t0 || TT > END.t1 + 0.1) return;
  const L = TT - END.t0, k = Math.min(1, 0.6 + 0.4 * EZ.back(clamp(L / 0.3))), cy = H * 0.45;
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1;
  ctx.fillStyle = 'rgba(30,8,60,0.42)'; ctx.fillRect(0, 0, W, H);
  const r = rng(77), cols = ['#FFE14D', '#FFFFFF', '#FF5FA2', '#5CE1FF', '#8DFF7A'];
  for (let i = 0; i < 46; i++) { const x = 110 + r() * 860, y = ((r() * 1900 + L * (260 + r() * 200)) % 1700) + 120, a = L * 4 + i; ctx.save(); ctx.translate(x, y); ctx.rotate(a); ctx.fillStyle = cols[i % 5]; ctx.fillRect(-14, -8, 28, 16); ctx.restore(); }
  ctx.translate(W / 2, cy); ctx.scale(k, k); ctx.rotate(-0.03);
  const pw = 860, ph = 420;
  ctx.fillStyle = '#2B1150'; ctx.beginPath(); ctx.roundRect(-pw / 2, -ph / 2 + 18, pw, ph, 60); ctx.fill();
  const g = ctx.createLinearGradient(-pw / 2, -ph / 2, pw / 2, ph / 2); g.addColorStop(0, '#FFA63D'); g.addColorStop(1, '#FF3D86');
  ctx.fillStyle = g; ctx.strokeStyle = '#2B1150'; ctx.lineWidth = 14; ctx.beginPath(); ctx.roundRect(-pw / 2, -ph / 2, pw, ph, 60); ctx.fill(); ctx.stroke();
  ctx.strokeStyle = 'rgba(255,240,160,0.9)'; ctx.lineWidth = 8; ctx.setLineDash([2, 34]); ctx.beginPath(); ctx.roundRect(-pw / 2 + 30, -ph / 2 + 30, pw - 60, ph - 60, 40); ctx.stroke(); ctx.setLineDash([]);
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  const line = (tx, px, y, fg) => { ctx.font = `900 ${px}px ${FONT}`; const w = ctx.measureText(tx).width; if (w > 720) ctx.font = `900 ${Math.floor(px * 720 / w)}px ${FONT}`;
    ctx.strokeStyle = '#2B1150'; ctx.lineWidth = px * 0.3; ctx.strokeText(tx, 0, y + 6); ctx.strokeText(tx, 0, y); ctx.fillStyle = fg; ctx.strokeStyle = fg; ctx.lineWidth = px * 0.06; ctx.strokeText(tx, 0, y); ctx.fillText(tx, 0, y); };
  line((END.lines[0] || '').toUpperCase(), 72, -78, '#FFFFFF');
  line((END.lines[1] || '').toUpperCase(), 92, 70, '#FFE14D');
  ctx.restore();
  LAYOUT.push({ kind: 'end', x0: W / 2 - 400, y0: H * 0.45 - 160, x1: W / 2 + 320, y1: H * 0.45 + 160 });
}
