// =====================================================================
//  engine/story.js: a 9:16 STORY FILM from ONE shot list (12-11). Load after characters/actors.js + sets/places.js, before film.js.
//  story(SHOTLIST, { words, end }) builds every shot: the place, the cast acting, the camera (size + move), the cut into it, the
//  grade for the time of day, and word-by-word subtitles with the active word highlighted. Returns the film length in seconds.
//
//  One shot = { len, set, time, mood, cast, size, move, cut, sub, card, frame, zoom, mark, under, over, dip }
//    len    seconds: 1.4-2.2 (a new picture every <= 2 s; vcheck fails 3 look-alike seconds in a row)
//    set    home · street · park · school · night · shop · bus (sets/places.js)
//    time   morning · day · dusk · night        mood  cold · warm · gold · tense (overrides time: cold for the low point, gold for the payoff)
//    cast   [{ who, x, to, act, ex, talk, hold, dir, partner, s }, ...]  x / to = feet x from the place centre (world px, about -500..500)
//           cast[0] is the MAIN character: the camera frames it, the layout guard checks it (never 'lying' / 'fall' as cast[0]:
//           a body on the floor is under 25% of the frame; let the one who watches be cast[0]). partner = index for hug / hand.
//    size   SHOT SIZES, default 'wide' (owner 12-11: wides carry the film, the whole character small in the place):
//             establish 27% of the frame height · wide 31% · full 36% · medium 41% · ots (over the shoulder: cast[1] big from
//             behind at the left, soft, cast[0] at 34% on the right) · close (face 400 px) · xclose (face 540 px)
//           close + xclose at most 1-3 beats of 1.4-1.8 s (<= 20% of the film: tools/layout-check.mjs fails a film zoomed in longer)
//    move   CAMERA: still (a slow drift, never frozen) · push (in 12%) · pull (out from 115%) · pan / panl (slide right / left) ·
//           tilt (up from the floor) · tiltdown (down from the sky) · truck (rides beside a walk: far layers slide slower, the
//           near foreground faster) · shake (handheld) · focus (rack focus: the far layers come into focus behind the cast)
//    cut    CUT INTO this shot: hard · match (keeps the main character's screen spot + size from the shot before) · whip (0.22 s
//           whip-pan arriving from the side) · smash (hard cut + zoom kick + shake) · flash (a 0.15 s white flash) ·
//           dip (dips through a colour: dip: PAL.night) · card (a time-jump card in the caption band: card: 'NEXT MORNING')
//    sub    the line said in this shot (word subtitles are spread over the shot when no words JSON is given)
//    frame  'L' | 'C' | 'R': where the main character stands on screen (default: the group's centre)   zoom  x the size's zoom
//    keep   [dx0, dx1] place-x span that must stay in the frame too (a story prop on the floor)
//    at     camera centre x from the place centre (world px): frame a story object beside the cast (the leap in the hook)
//    mark   a doodle beside the main head: heart · bang · question · anger · spark · zzz · music (or [kind, dx, dy])
//    under(P) / over(P)   draw this film's own story objects behind / in front of the cast, world px. P = { u (s into the shot),
//           x(dx) (place x), F (floor y), at(name) → ACTOR_AT[name] (hand, handL, head, top, feet) }. Wrap a story prop
//           in figure('prop', () => ..., 'name') so the layout guard keeps it whole inside the frame.
//  words: [{ word, start, end }, ...] (Whisper / ElevenLabs alignment, seconds; tools/words.mjs converts them).
// =====================================================================
const STORY = { shots: [], words: [], pages: [], dur: 0, end: null, endT: 1e9 };
const SIZES = { establish: 0.27, wide: 0.31, full: 0.36, medium: 0.41, ots: 0.34, close: 'face400', xclose: 'face540' };
const SHAPE_H = { sit: 0.8, cry: 0.95, scared: 0.9, stomp: 0.95, getup: 0.75 };   // a posed body is shorter than standing: keep the size
const FEET_Y = 1560;   // screen y of the main character's feet on the wides: a 360 px floor band under them, filled with floor detail
var FOCUS_PX = 0;      // engine/look.js layer() blurs far layers by this (rack focus), 0 = sharp

function story(SH, opt = {}) {
  let T = 0, k = 0; const built = {};
  STORY.shots = SH;
  for (const sh of SH) { sh.T = T; T += sh.len; sh.t1 = T; const key = sh.set; if (built[key] == null) built[key] = 20000 + 9000 * k++; sh.cx = built[key]; }
  STORY.dur = T; if (opt.end) { STORY.end = opt.end; STORY.endT = T - (opt.endLen ?? 1.8); }
  SH.forEach((sh, i) => {
    sh.grade = TIME_GRADE[sh.mood] || TIME_GRADE[sh.time || (sh.set === 'night' ? 'night' : 'day')] || 'day';
    sh._cast = (sh.cast || []).map((c, j) => ({ ...c, name: c.name || c.who, x: sh.cx + (c.x ?? 0), to: c.to != null ? sh.cx + c.to : null, t0: sh.T, t1: sh.t1, track: j === 0 ? 'hero' : 'extra' }));
    sh._cast.forEach((a, j) => { const c = sh.cast[j]; if (c.partner != null && sh._cast[c.partner]) a.partnerX = sh._cast[c.partner].x; });
    if (sh.size === 'ots' && sh._cast[1]) { sh._ots = sh._cast[1]; sh._ots.track = false; sh._ots.noMeasure = true; }
    sh.cam = shotCam(sh, SH[i - 1]);
    shot(sh.T, sh.t1, () => drawStoryShot(sh), sh.sub || sh.card || sh.set, sh.cam);
  });
  STORY.words = opt.words && opt.words.length ? opt.words : autoWords(SH);
  STORY.pages = null;   // paged on the first frame, after the font has loaded (widths need Caveat)
  trans(storyOverlay);
  return T;
}

// ---- camera: framing from the fixed designs (feet on screen y 1560 on the wides, the face a fixed size on close-ups)
function _hw(a) { const D = DESIGNS[a.who] || DESIGNS.pip; return D.cat ? 100 : D.h * 0.32 + (typeof a.hold === 'string' && a.hold.startsWith('sign') ? 170 : a.hold ? 60 : 0); }
function shotCam(sh, prev) {
  const main = sh._cast[0], D = DESIGNS[main.who] || DESIGNS.pip, s = main.s || 1, size = sh.size || 'wide', tgt = SIZES[size] ?? 0.31;
  const act0 = String(atList(main.act || 'idle', 0.3)[0]).split('+')[0], hS = D.h * s * (SHAPE_H[act0] || 1);
  const inF = sh._cast.filter((a) => !a.noMeasure), xs = inF.flatMap((a) => [actX(a, sh.T), actX(a, sh.t1)].flatMap((x) => [x - _hw(a) * (a.s || 1), x + _hw(a) * (a.s || 1)]));
  if (sh.keep) xs.push(sh.cx + sh.keep[0], sh.cx + sh.keep[1]);   // story objects that must stay in the frame too
  const g0 = Math.min(...xs), g1 = Math.max(...xs), gx = (g0 + g1) / 2;
  const R = D.headR * s, headY = FLOOR - (D.h * D.legF + D.h * D.torsoF + 4 + R * 0.92) * s;
  let z, cx, cy, mx = (t) => actX(main, t);
  if (typeof tgt === 'string') {
    z = (tgt === 'face400' ? 400 : 540) / (2 * R) * (sh.zoom ?? 1);
    cx = mx(sh.T) + ((sh.frame === 'L' ? 420 : sh.frame === 'R' ? 600 : 500) - 540) * -1 / z; cy = headY - (900 - 960) / z;
  } else {
    z = tgt * 1920 / hS * (sh.zoom ?? 1);
    if (sh.move !== 'truck' && (g1 - g0) * z * (sh.move === 'push' || sh.move === 'pull' ? 1.14 : 1.03) > 1080 - 200) z = Math.max(0.258 * 1920 / hS, (1080 - 200) / (g1 - g0) / (sh.move === 'push' || sh.move === 'pull' ? 1.14 : 1.03));   // fit the whole group
    const sx = sh.frame === 'L' ? 380 : sh.frame === 'R' ? 690 : size === 'ots' ? 700 : 540;
    const tsx = sh.move === 'truck' && !sh.frame ? (actDir(main) > 0 ? 400 : 680) : sx;
    cx = sh.at != null ? sh.cx + sh.at : (sh.frame || size === 'ots' || sh.move === 'truck' ? mx(sh.T) - (tsx - 540) / z : gx - (sx - 540) / z); cy = FLOOR - (FEET_Y - 960) / z;
  }
  if (sh.cut === 'match' && prev && prev.cam) {   // same screen spot + size for the main character as the end of the shot before
    const pc = prev.cam(prev.t1 - 0.01), pm = prev._cast[0], pD = DESIGNS[pm.who] || DESIGNS.pip, ph = pD.h * (pm.s || 1) * pc[2], psx = 540 + (actX(pm, prev.t1) - pc[0]) * pc[2];
    z = ph / (D.h * s); cx = mx(sh.T) - (psx - 540) / z; cy = FLOOR - (FEET_Y - 960) / z;
  }
  if (typeof tgt !== 'string' && sh.move !== 'truck' && sh.at == null) {   // the whole group stays inside the frame (also after a match cut)
    const zm = sh.move === 'push' ? 1.12 : sh.move === 'pull' ? 1.15 : 1.03, m = (540 - 90) / (z * zm) - (/pan/.test(sh.move || '') ? 90 / z : 0);
    cx = g1 - g0 > 2 * m ? gx : clamp(cx, g1 - m, g0 + m);
  }
  const mv = sh.move || 'still', T0 = sh.T, T1 = sh.t1, dir = actDir(main), truckOff = cx - mx(T0);
  return (t) => {
    const u = t - T0, k = EZ.io(seg(t, T0, T1)) * 0.75 + seg(t, T0, T1) * 0.25;
    let X = cx, Y = cy, Z = z * (1 + 0.025 * k), r = 0;
    if (mv === 'push') Z = z * lerp(1, 1.12, k);
    if (mv === 'pull') Z = z * lerp(1.15, 1, k);
    if (mv === 'pan' || mv === 'panr' || mv === 'panl') X = cx + (mv === 'panl' ? 1 : -1) * lerp(90, -90, k) / z;
    if (mv === 'tilt') Y = cy + lerp(150, 0, k) / z;
    if (mv === 'tiltdown') Y = cy - lerp(130, 0, k) / z;
    if (mv === 'truck') X = mx(t) + truckOff + Math.sin(u * 2) * 6 / z;
    if (mv === 'shake') { X += 10 * _shk(t, 11) / Z; Y += 8 * _shk(t + 3, 13) / Z; r += 0.006 * _shk(t + 7, 9); }
    if (sh.cut === 'whip') { const w = 1 - EZ.o3(seg(u, 0, 0.22)); X -= (sh.whipDir ?? dir) * 900 * w / z; r += 0.03 * w; }
    if (sh.cut === 'smash') { const w = 1 - EZ.o3(seg(u, 0, 0.3)); Z *= 1 + 0.1 * w; X += 14 * w * _shk(t, 31) / Z; Y += 12 * w * _shk(t + 2, 37) / Z; }
    // keep the camera's world box clear of nothing: the sky / wall is drawn to y -1200, the floor to F + 1200
    return [X, Y, Z, r];
  };
}
const _shk = (t, a) => Math.sin(t * a) + 0.6 * Math.sin(t * a * 2.13 + 1.7) + 0.3 * Math.sin(t * a * 3.7 + 0.4);

// ---- one shot: place → light → story objects behind → cast → story objects in front → near foreground → marks → OTS figure
function drawStoryShot(sh) {
  WINV = ctx.getTransform().inverse();
  const u = TT - sh.T, main = sh._cast[0], D = DESIGNS[main.who] || DESIGNS.pip, mx = actX(main, TT);
  FOCUS_PX = sh.move === 'focus' ? 9 * (1 - EZ.io(seg(u, 0.1, 0.9))) : 0;
  NEAR_KEEP = sh._cast.map((c) => actX(c, TT));
  const pl = (PLACES[sh.set] || PLACES.home)(sh.cx, { grade: sh.grade, hero: mx });
  if (LOOK) LOOK.hero = [mx, FLOOR - D.h * 0.55 * (main.s || 1)];
  if (LOOK && typeof lightPass === 'function') { lightPass(); LOOK.lit = true; }   // light the set first: the cast stays solid on top
  halo(mx, FLOOR - D.h * 0.5 * (main.s || 1), D.h * 0.75, 0.38);
  const P = { u, F: FLOOR, x: (dx) => sh.cx + dx, at: (n) => ACTOR_AT[n] || { hand: [mx, FLOOR - 200], handL: [mx, FLOOR - 200], head: [mx, FLOOR - 300], top: [mx, FLOOR - 360], feet: [mx, FLOOR] }, shot: sh };
  if (sh.under) sh.under(P);
  for (let j = sh._cast.length - 1; j >= 0; j--) if (!sh._cast[j].noMeasure) actor(sh._cast[j], TT);   // main drawn last (in front)
  if (sh.over) sh.over(P);
  pl.fg(); NEAR_KEEP = [];
  FOCUS_PX = 0;
  if (sh.mark) drawMarkD(sh, u);
  if (sh._ots) drawOTS(sh._ots);
}
function drawOTS(a) {   // over the shoulder: the listener seen from behind at the lower left (head x 120-350, top y ~1315, below any held sign), only legs past the bottom edge
  const D = DESIGNS[a.who] || DESIGNS.pip, k = 230 / (2 * D.headR), headLocal = D.h * D.legF + D.h * D.torsoF + 4 + D.headR * 0.92;
  const m = ctx.getTransform(); ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.translate(235, 1430 + headLocal * k); ctx.scale(k, k);
  const W0 = WINV; WINV = null; actor({ ...a, x: 0, y: 0, to: null, back: true, noMeasure: true, dir: 1 }, TT); WINV = W0; ctx.restore(); ctx.setTransform(m);
}
const MARKS_D = {
  heart: (x, y, p) => heart(x, y, 3.2 * p, PAL.coral, 7), bang: (x, y, p) => { ink([[x, y - 70 * p], [x + 4, y + 20 * p]], { c: PAL.coral, w: 14, seed: 3, dbl: false }); ink(ellP(x + 6, y + 54 * p, 9, 9, 10), { c: PAL.coral, w: 12, seed: 4, dbl: false }); },
  question: (x, y, p) => { ink(splineP([[x - 34 * p, y - 40 * p], [x - 10, y - 80 * p], [x + 30 * p, y - 50 * p], [x, y], [x, y + 26 * p]]), { c: PAL.teal, w: 12, seed: 5, dbl: false }); ink(ellP(x, y + 58 * p, 8, 8, 10), { c: PAL.teal, w: 12, seed: 6, dbl: false }); },
  anger: (x, y, p) => [[1, 1], [-1, 1], [1, -1], [-1, -1]].forEach(([a, b], i) => ink(splineP([[x + a * 12 * p, y + b * 36 * p], [x + a * 12 * p, y + b * 12 * p], [x + a * 36 * p, y + b * 12 * p]]), { c: PAL.coral, w: 10, seed: 8 + i, dbl: false })),
  spark: (x, y, p) => { spark(x, y, 44 * p, TT, { glowA: 0.5 }); sparkle(x + 70, y - 50, 22 * p, { c: PAL.mustard, w: 7 }); },
  zzz: (x, y, p) => [0, 1, 2].forEach((i) => ink([[x + i * 30 - 14, y - i * 46 - 14], [x + i * 30 + 14, y - i * 46 - 14], [x + i * 30 - 14, y - i * 46 + 14], [x + i * 30 + 14, y - i * 46 + 14]], { w: 7, seed: 20 + i, dbl: false })),
  music: (x, y, p) => { note(x, y, 1.8 * p, 1); note(x + 70, y - 50, 1.4 * p, 2); },
};
function drawMarkD(sh, u) {   // a doodle beside the main head, popped in with a spring, bobbing, never on the face
  const [kind, dx = 150, dy = -90] = Array.isArray(sh.mark) ? sh.mark : [sh.mark], a = ACTOR_AT[sh._cast[0].name]; if (!a || !MARKS_D[kind]) return;
  const p = clamp(spring(u - 0.1, 9, 0.4), 0, 1.3); if (u < 0.1) return;
  const [hx, hy] = a.head, z = CAM[2], d = actDir(sh._cast[0]);
  let [sx, sy] = toScreen(hx + d * dx / z * 2.2, hy + dy / z * 2.2); sx = clamp(sx, 170, 880); sy = clamp(sy, 560, 1400);
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.translate(sx, sy + Math.sin(TT * 4) * 6); unmeasured(() => MARKS_D[kind](0, 0, p)); ctx.restore();
}

// ---- cuts drawn over the frame (flash, dip, card) + the subtitles + the end plate, all in screen space
function storyOverlay() {
  const S = STORY.shots; let i = 0; while (i < S.length - 1 && TT >= S[i + 1].T) i++; const sh = S[i]; if (!sh) return;
  const u = TT - sh.T, nx = S[i + 1]; let col = null, a = 0;
  if (sh.cut === 'flash') { col = '#FFFCF4'; a = 0.7 * (1 - EZ.o2(seg(u, 0, 0.15))); }
  if (sh.cut === 'dip') { col = sh.dip || PAL.night; a = 0.9 * (1 - EZ.io(seg(u, 0, 0.25))); }
  if (nx && nx.cut === 'dip' && TT > nx.T - 0.2) { col = nx.dip || PAL.night; a = 0.9 * EZ.io(seg(TT, nx.T - 0.2, nx.T)); }
  if (col && a > 0.01) { ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = a; ctx.fillStyle = col; ctx.fillRect(0, 0, W, H); ctx.restore(); }
  if (!STORY.pages) STORY.pages = pagesOf(STORY.words);
  if (STORY.end && TT >= STORY.endT) return plateD(STORY.end.join(' '), { size: 96, plate: PAL.night, color: PAL.glow, pop: EZ.back(seg(TT, STORY.endT, STORY.endT + 0.25)) });
  if (sh.card && u < 1.2) return plateD(sh.card, { size: 92, plate: PAL.mustard, color: PAL.ink, pop: EZ.back(seg(u, 0, 0.2)), rot: -0.03 });
  const p = STORY.pages.find((q) => TT >= q.t0 && TT < q.t1); if (p) subPage(p);
}
const SUB = { size: 74, maxW: 700, cx: 513, cy: 388 };
function plateD(txt, o) {   // one paper plate in the caption band (cards, the end plate): complete from its first frame
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.font = `700 ${o.size}px ${HAND}`;
  let size = o.size; while (ctx.measureText(txt).width > SUB.maxW && size > 64) { size -= 4; ctx.font = `700 ${size}px ${HAND}`; }
  const tw = ctx.measureText(txt).width, bw = tw + 70, bh = size * 1.45, x0 = SUB.cx - bw / 2, y0 = SUB.cy - bh / 2;
  LAYOUT.push({ kind: 'label', name: txt, x0, y0, x1: x0 + bw, y1: y0 + bh });
  const k = 0.85 + 0.15 * clamp(o.pop ?? 1, 0, 1.2); ctx.translate(SUB.cx, SUB.cy); ctx.rotate(o.rot || 0.01); ctx.scale(k, k);
  unmeasured(() => { const r = rectP(-bw / 2, -bh / 2, bw, bh); fillLoose(r, { c: o.plate, seed: 4, hatch: false, off: [8, 7], a: 1, mult: false }); ink(r, { w: 5, seed: 5, amp: 1.8 }); });
  ctx.fillStyle = o.color; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(txt, 0, 4); ctx.restore();
}
function autoWords(SH) {
  const out = [];
  for (const sh of SH) { if (!sh.sub) continue;
    const ws = sh.sub.split(/\s+/).filter(Boolean), a = sh.T + (sh.card ? 1.2 : 0.05), b = Math.min(sh.t1, STORY.endT) - 0.1, tot = ws.reduce((s, w) => s + w.length + 2, 0);
    let x = a; for (const w of ws) { const d = (b - a) * (w.length + 2) / tot; out.push({ word: w, start: x, end: x + d * 0.92 }); x += d; } }
  return out;
}
function pagesOf(words) {   // pages of at most 2 lines; a new page on a pause > 0.45 s, after a full stop, or when it would not fit
  const pages = []; let cur = null;
  for (const w of words) {
    const last = cur && cur.words[cur.words.length - 1];
    if (!cur || w.start - last.end > 0.45 || (/[.!?]["')]*$/.test(last.word) && w.start - last.end > 0.08) || layoutSub([...cur.words, w]).rows.length > 2) { cur = { words: [] }; pages.push(cur); }
    cur.words.push(w);
  }
  pages.forEach((p, i) => { p.t0 = i === 0 ? Math.min(0, p.words[0].start) : p.words[0].start - 0.04; p.t1 = Math.min(pages[i + 1] ? pages[i + 1].words[0].start - 0.04 : 1e9, p.words[p.words.length - 1].end + 0.7); p.L = layoutSub(p.words); });
  return pages;
}
function layoutSub(ws) {
  const c = document.getElementById('c').getContext('2d'); c.save(); c.font = `700 ${SUB.size}px ${HAND}`;
  const gap = SUB.size * 0.3, rows = [[]]; let x = 0;
  for (const w of ws) { const tw = c.measureText(w.word).width; if (x > 0 && x + gap + tw > SUB.maxW) { rows.push([]); x = 0; } rows[rows.length - 1].push({ w, tw, x: x ? x + gap : 0 }); x = (x ? x + gap : 0) + tw; }
  c.restore(); return { rows: rows.map((r) => ({ items: r, w: r.length ? r[r.length - 1].x + r[r.length - 1].tw : 0 })) };
}
function subPage(p) {   // the said line on one paper plate; every word is there from the page's first frame, the spoken one lit
  const L = p.L, lh = SUB.size * 1.12, bw = Math.max(...L.rows.map((r) => r.w)) + 64, bh = L.rows.length * lh + 30, x0 = SUB.cx - bw / 2, y0 = SUB.cy - bh / 2;
  LAYOUT.push({ kind: 'label', name: p.words.map((w) => w.word).join(' '), x0, y0, x1: x0 + bw, y1: y0 + bh });
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  unmeasured(() => { const r = rectP(x0, y0, bw, bh); fillLoose(r, { c: PAL.white, seed: 4, hatch: false, off: [8, 7], a: 1, mult: false }); ink(r, { w: 4, seed: 5, amp: 1.6 }); });
  ctx.font = `700 ${SUB.size}px ${HAND}`; ctx.textBaseline = 'middle'; ctx.textAlign = 'left';
  L.rows.forEach((row, ri) => { const bx = SUB.cx - row.w / 2, by = y0 + 15 + lh * (ri + 0.5);
    row.items.forEach((it) => { const on = TT >= it.w.start - 0.02 && TT < it.w.end + 0.06, said = TT >= it.w.start - 0.02;
      if (on) { const k = EZ.o2(seg(TT, it.w.start - 0.02, it.w.start + 0.12)); unmeasured(() => fillLoose(rectP(bx + it.x - 8, by - SUB.size * 0.42, (it.tw + 16) * k, SUB.size * 0.86), { c: PAL.mustard, seed: 9, hatch: false, off: [3, 3], a: 0.85, base: false })); }
      ctx.fillStyle = on ? PAL.coral : said ? PAL.ink : PAL.pencil; ctx.fillText(it.w.word, bx + it.x, by + 3); }); });
  ctx.restore();
}
