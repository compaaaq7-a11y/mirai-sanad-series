// =====================================================================
//  engine/story.js: the STORY PACK engine (STORY.md). One SHOT LIST drives a 9:16 story film: per shot a place, the cast
//  and what they do, the emotion, the shot size, the camera move, the cut into it and the spoken line (word-level subtitles).
//  Load order (templates/story.html): gsap, runtime, safe, look, props, scenes, places, cast, chat, story, film.js.
//  STORYE.mount(STORY) computes the times and mounts the film. Every frame is a pure function of t.
//
//  Shot sizes (FRAMING, owner 12-11: wide shots carry the film, the whole character small in the place):
//    wide 34% of the frame height · full 40% · medium 45% (the knees-up feel, still whole) · close 60% (a beat, <= 20% of the film)
//    · ecu the face fills the middle (one beat) · ots over the shoulder of another cast member (wide behind)
//  Moves (join with '+'): push · pull · pan · tilt · truck (parallax slide) · follow (keeps a walker in frame) · shake
//    (handheld) · focus (rack: the background goes soft) · still is never used: every shot moves.
//  Cuts into a shot: hard · match (same screen place and size as the last shot's hero) · whip (0.2 s fast pan) · smash
//    (punch-in + kick) · flash (0.15 s white) · dip (0.25 s to a colour) · a card shot { card: {...} } is the time-jump card.
// =====================================================================
const STORYE = {};
STORYE.SIZES = { wide: { h: 0.34, feet: 1560 }, full: { h: 0.4, feet: 1580 }, medium: { h: 0.45, feet: 1600 }, close: { h: 0.6, feet: 1790 }, ots: { h: 0.36, feet: 1540 } };
STORYE.LAYERS = { far: 0.3, back: 0.65, mid: 1, front: 1, near: 1.45 };
// screen offsets (pan, tilt, shake, whip) on top of LOOK.view: the places use LOOK.view / LOOK.toScreen, so both learn them here
const _OFF = { ox: 0, oy: 0, rot: 0 }; STORYE.off = _OFF;
(() => { const v = LOOK.view, s = LOOK.toScreen;
  LOOK.view = (c, cam, p) => { const z = v(c, cam, p); if (_OFF.ox || _OFF.oy || _OFF.rot) { const m = c.getTransform(); c.setTransform(1, 0, 0, 1, 0, 0); c.translate(W / 2 + _OFF.ox, H / 2 + _OFF.oy); c.rotate(_OFF.rot); c.translate(-W / 2, -H / 2); c.transform(m.a, m.b, m.c, m.d, m.e, m.f); } return z; };
  LOOK.toScreen = (cam, x, y, p = 1) => { const r = s(cam, x, y, p); return [r[0] + _OFF.ox, r[1] + _OFF.oy]; }; })();

// ---- times: shots carry d (seconds); t0/t1 are filled in; cast act/face/talk times are shot-local, made absolute here
STORYE.prepare = (S) => {
  let t = 0; S.shots.forEach((s, i) => { s.i = i; s.t0 = s.t0 ?? t; s.t1 = s.t0 + s.d; t = s.t1; s.prev = S.shots[i - 1] || null; s.next = null; if (s.prev) s.prev.next = s;
    s.P = s.card ? null : PLACES[s.set]({ ...(s.opts || {}) }); s.cast = (s.cast || []).map((ch) => STORYE.castOf(ch, s.t0));
    s.heroCh = s.cast.find((c) => c.who === s.hero) || s.cast[0]; });
  S.dur = S.dur || t; S.words = S.words && S.words.length ? S.words : STORYE.autoWords(S); S.chunks = STORYE.chunks(S.words);
  return S;
};
STORYE.castOf = (ch, t0) => { const acts = typeof ch.do === 'string' ? [[0, ch.do, ch.with || {}]] : ch.do || [[0, 'idle']];
  const faces = typeof ch.face === 'string' ? [[0, ch.face]] : ch.face || [[0, 'neutral']];
  const talk = ch.talk === true ? [[0, 99]] : ch.talk || [];
  return { ...ch, acts: acts.map(([a, n, P]) => [t0 + a, n, P || {}]), faces: faces.map(([a, f]) => [t0 + a, f]), talk: talk.map(([a, b]) => [t0 + a, t0 + b]) };
};
// subtitles from the shot lines when no word timings are given: the words spread over the shot (Whisper/ElevenLabs timings replace it)
STORYE.autoWords = (S) => { const out = []; for (const s of S.shots) { if (!s.sub) continue; const w = s.sub.split(/\s+/).filter(Boolean), a = s.t0 + 0.08, b = s.t1 - 0.1, dt = (b - a) / w.length;
  w.forEach((word, i) => out.push({ word, start: a + i * dt, end: a + (i + 0.85) * dt, shot: s.i })); } return out; };
STORYE.chunks = (words) => { const out = []; let cur = [];
  const flush = () => { if (cur.length) out.push(cur); cur = []; };
  words.forEach((w, i) => { const prev = words[i - 1];
    if (cur.length && (cur.length >= 3 || cur.map((x) => x.word).join(' ').length + w.word.length > 18 || (prev && (w.start - prev.end > 0.35 || w.shot !== prev.shot)) || /[.!?,:]$/.test(prev.word))) flush();
    cur.push(w); }); flush();
  out.forEach((ch, i) => { ch.t0 = ch[0].start - 0.04; ch.t1 = out[i + 1] ? Math.min(out[i + 1][0].start - 0.04, ch[ch.length - 1].end + 0.5) : ch[ch.length - 1].end + 0.5; });
  return out;
};

// ---- camera: base framing from the shot size and the hero, then the moves; returns [x, y, z] and sets the screen offsets
STORYE.base = (s, t) => {
  const ch = s.heroCh, d = CAST.DESIGNS[ch.who], H0 = CAST.height(d) * (ch.s || 1), sz = STORYE.SIZES[s.size || 'wide'];
  const sx = s.frame === 'l' ? 420 : s.frame === 'r' ? 660 : typeof s.frame === 'number' ? s.frame : 540;
  if (s.size === 'ecu') { const tm = (s.t0 + s.t1) / 2, xd = CAST.xAt(ch, tm), sk = CAST.skeleton(d, CAST.pose(ch, tm)), z = 560 / (2 * d.R * (ch.s || 1)), hx = xd.x + xd.dir * sk.head[0] * (ch.s || 1), hy = sk.head[1] * (ch.s || 1); return [hx - (sx - 540) / z, hy - (1000 - 960) / z, z]; }   // ecu frames the real head
  let z = (sz.h * H) / H0; if (s.zoom) z *= s.zoom;
  let hx = 0; for (let k = 0; k <= 4; k++) hx += CAST.xAt(ch, lerp(s.t0, s.t1, k / 4)).x / 5;
  if (/follow/.test(s.move || '')) hx = CAST.xAt(ch, Math.max(s.t0, t - 0.25)).x;                                   // the camera trails the walker a little
  return [hx - (sx - 540) / z, -(sz.feet - 960) / z, z];
};
STORYE.cam = (s, t) => {
  const u = clamp((t - s.t0) / (s.t1 - s.t0)), e = ss(u), mv = s.move || 'push', ch = s.heroCh;
  let pf = null;
  if (s.cut === 'match' && s.prev && !s.prev.card) {   // the last frame of the previous shot, computed (pure: no state between frames)
    const q = s.prev, qc = STORYE.cam(q, q.t1), qh = q.heroCh; pf = { x: W / 2 + (CAST.xAt(qh, q.t1).x - qc[0]) * qc[2], feet: H / 2 - qc[1] * qc[2], h: CAST.height(CAST.DESIGNS[qh.who]) * (qh.s || 1) * qc[2] }; }
  let [x, y, z] = STORYE.base(s, t); _OFF.ox = 0; _OFF.oy = 0; _OFF.rot = 0;
  const H0 = CAST.height(CAST.DESIGNS[ch.who]) * (ch.s || 1), ax = CAST.xAt(ch, t).x, ay = -H0 * 0.55;
  const zoomAt = (k) => { const sx = W / 2 + (ax - x) * z, sy = H / 2 + (ay - y) * z; z *= k; x = ax - (sx - W / 2) / z; y = ay - (sy - H / 2) / z; };   // zoom about the hero's chest
  if (/push/.test(mv)) zoomAt(1 + (s.amt || 0.1) * e);
  if (/pull/.test(mv)) zoomAt(1 + (s.amt || 0.12) * (1 - e));
  if (/truck/.test(mv)) x += (s.amt2 || 150) * (e - 0.5) * (s.way || 1);
  if (/pan/.test(mv)) _OFF.ox = (s.amt2 || 110) * (0.5 - e) * (s.way || 1);
  if (/tilt/.test(mv)) _OFF.oy = (s.amt2 || 240) * (1 - e);
  if (/shake/.test(mv)) { _OFF.ox += 7 * Math.sin(t * 13.1) + 4 * Math.sin(t * 29.7); _OFF.oy += 6 * Math.sin(t * 11.3 + 1) + 3 * Math.sin(t * 31.1); _OFF.rot = 0.006 * Math.sin(t * 7.7); }
  if (pf) { z = pf.h / H0; x = ax - (pf.x - W / 2) / z; y = -(pf.feet - H / 2) / z; if (/push/.test(mv)) zoomAt(1 + (s.amt || 0.1) * e); }   // match: same screen place + size as the last hero, then the move
  [x, y, z] = STORYE.clear(s, t, x, y, z);   // heads stay under the chat glass and the end card (art director 12-11)
  const k = t - s.t0;
  if (s.cut === 'whip' && k < 0.2) { const w = 1 - EZ.o3(k / 0.2); _OFF.ox += 260 * w * (s.way || 1); }
  if (s.cut === 'smash' && k < 0.3) { zoomAt(1 + 0.12 * (1 - EZ.o3(k / 0.3))); _OFF.ox += 14 * Math.sin(k * 80) * (1 - k / 0.3); }
  if (s.next && s.next.cut === 'whip' && s.t1 - t < 0.15) _OFF.ox -= 260 * EZ.io(1 - (s.t1 - t) / 0.15) * (s.next.way || 1);
  return [x, y, z];
};

// ---- HEADROOM: nothing covers a face. A shot with a chat slab keeps every head top below the slab bottom + 30 px (the end card
// places itself clear of faces: safe.js endSpot). The camera zooms OUT about the feet line
// (the cast gets smaller, the place shows more: owner 12-11 framing), never in. Pure function of t.
STORYE.headTop = (ch, t) => { const d = CAST.DESIGNS[ch.who], p = CAST.pose(ch, t), S = CAST.skeleton(d, p), sc = ch.s || 1, xd = CAST.xAt(ch, t);
  const yS = ch.seat != null ? p.sit * (ch.seat + d.shin + 0.05 * d.thigh) * sc : 0;
  return { x: xd.x + xd.dir * S.head[0] * sc, r: d.R * sc * 1.3, top: Math.min(S.head[1] * sc + (ch.y || 0) + yS - d.R * sc * 1.15, (ch.y || 0) - CAST.height(d) * sc * 0.25) }; };
const _MC = document.createElement('canvas').getContext('2d');
STORYE.slabH = (C) => { if (!C) return 0; if (C._h) return C._h; const px = 52, w = C.w || 700; _MC.font = `500 ${px}px "Inter"`;
  let h = 92 + 24 + 18 + (C.typing ? 96 : 0); for (const m of C.msgs || []) h += STORYE.wrap(_MC, m.text, w - 190).length * px * 1.18 + 40 + 18; return (C._h = h); };
STORYE.clear = (s, t, x, y, z) => {
  const lines = [];   // [line y, x0, x1]: a head inside x0-x1 must start below line y
  if (s.chat) { const w = s.chat.w || 700, x0 = 540 - w / 2 + (s.chat.dx || 0); lines.push([(s.chat.y || 548) + 6 + STORYE.slabH(s.chat) + 30, x0 - 20, x0 + w + 20]); }
  if (!lines.length || !s.cast.length) return [x, y, z];
  const feet = H / 2 + (0 - y) * z; let f = 1;
  for (const ch of s.cast) { const h = STORYE.headTop(ch, t), top = H / 2 + (h.top - y) * z, hx = W / 2 + (h.x - x) * z, hr = h.r * z;
    for (const [line, x0, x1] of lines) if (top < line && hx + hr > x0 && hx - hr < x1 && feet - top > 1) f = Math.min(f, (feet - line) / (feet - top)); }
  if (f >= 1) return [x, y, z]; f = Math.max(0.55, f);
  const fy = y + (feet - H / 2) / z, z2 = z * f; return [x, fy - (feet - H / 2) / z2, z2]; };   // zoom out about the feet line, x centre kept

// ---- floating chat bubble (the kit's column look) next to the hero: { text, from: 'me'|'them', at, name }
STORYE.bubble = (c, s, t, b, g) => {
  const k = t - (s.t0 + (b.at || 0)); if (k < 0) return; const sp = clamp(spring(k, 8, 0.5), 0, 1.08), px = 60;
  c.setTransform(1, 0, 0, 1, 0, 0); c.font = `500 ${px}px "Inter"`; const lines = STORYE.wrap(c, b.text, 640), tw = Math.max(...lines.map((l) => c.measureText(l).width));
  const bw = tw + 72, bh = lines.length * px * 1.22 + 54, me = b.from === 'me', cx = clamp(b.x || (me ? 640 : 440), 108 + bw / 2 + 4, 918 - bw / 2 - 4), cy = b.y || 640;
  c.save(); c.translate(cx, cy + bh / 2); c.scale(0.9 + 0.1 * sp, 0.9 + 0.1 * sp); c.translate(0, -bh / 2); c.globalAlpha = clamp(k / 0.12);
  c.shadowColor = 'rgba(0,0,0,0.45)'; c.shadowBlur = 30; c.shadowOffsetY = 10; c.fillStyle = me ? '#FF7A59' : '#323C66'; c.beginPath(); c.roundRect(-bw / 2, 0, bw, bh, 40); c.fill(); c.shadowColor = 'transparent';
  c.beginPath(); c.moveTo(me ? bw / 2 - 70 : -bw / 2 + 40, bh - 2); c.lineTo(me ? bw / 2 - 20 : -bw / 2 + 90, bh - 2); c.lineTo(me ? bw / 2 - 10 : -bw / 2 + 20, bh + 34); c.fill();
  c.fillStyle = me ? '#160F14' : '#EEF2FF'; c.textAlign = 'left'; c.textBaseline = 'top'; lines.forEach((l, i) => c.fillText(l, -bw / 2 + 36, 27 + i * px * 1.22));
  if (b.read) { c.fillStyle = '#FFC857'; c.font = '800 40px "Inter"'; c.textAlign = 'right'; c.fillText('✓✓ read', bw / 2 - 10, bh + 14); }
  c.restore(); c.globalAlpha = 1;
  LAYOUT.push({ kind: 'prop', name: 'bubble', x0: cx - bw / 2, y0: cy, x1: cx + bw / 2, y1: cy + bh });
};
STORYE.wrap = (c, text, mx) => { const out = []; let cur = ''; for (const w of text.split(' ')) { const n = cur ? cur + ' ' + w : w; if (c.measureText(n).width > mx && cur) { out.push(cur); cur = w; } else cur = n; } out.push(cur); return out; };

// ---- the phone insert (ecu on the kit's lit phone held in a hand): { insert: { msgs: [{ from, text, at }], typing: [a, b] } }
STORYE.insert = (c, s, t, g) => {
  const I = s.insert, k = t - s.t0, z = 1 + 0.06 * ss((t - s.t0) / (s.t1 - s.t0)), cx = 540 + _OFF.ox, cy = 1060 + _OFF.oy, w = 600, h = 1060;
  c.setTransform(1, 0, 0, 1, 0, 0); c.translate(cx, cy); c.scale(z, z); c.rotate(-0.03 + 0.01 * Math.sin(t * 1.3));
  const d = CAST.DESIGNS[(s.heroCh || {}).who || 'ana'];                                                           // the hand that holds it
  c.fillStyle = CAST.INK; c.beginPath(); c.ellipse(w * 0.42, h * 0.32, 92, 150, -0.3, 0, TAU); c.fill(); c.fillStyle = rgb(LOOK.tone(d.skin, g, 0.2)); c.beginPath(); c.ellipse(w * 0.42, h * 0.32, 84, 142, -0.3, 0, TAU); c.fill();
  c.fillStyle = CAST.INK; c.beginPath(); c.roundRect(-w / 2 - 14, -h / 2 - 14, w + 28, h + 28, 70); c.fill();
  const sg = c.createLinearGradient(0, -h / 2, 0, h / 2); sg.addColorStop(0, '#171c36'); sg.addColorStop(1, '#0e1124'); c.fillStyle = sg; c.beginPath(); c.roundRect(-w / 2, -h / 2, w, h, 56); c.fill();
  c.fillStyle = '#FFC857'; c.beginPath(); c.arc(-w / 2 + 80, -h / 2 + 90, 40, 0, TAU); c.fill(); c.fillStyle = '#160F14'; c.font = '900 44px "Inter"'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(I.initial || 'B', -w / 2 + 80, -h / 2 + 92);
  c.fillStyle = '#EEF2FF'; c.font = '800 46px "Inter"'; c.textAlign = 'left'; c.fillText(I.name || 'Ben', -w / 2 + 140, -h / 2 + 80); c.fillStyle = '#7BE0C3'; c.font = '500 32px "Inter"'; c.fillText(I.status || 'online', -w / 2 + 140, -h / 2 + 122);
  c.fillStyle = 'rgba(255,255,255,0.12)'; c.fillRect(-w / 2, -h / 2 + 160, w, 3);
  let y = -h / 2 + 200; c.font = '500 54px "Inter"';
  const all = [...(I.history || []).map((m) => ({ ...m, at: -9 })), ...I.msgs];
  for (const m of all) { const a = k - (m.at || 0); if (a < 0) continue; const sp = clamp(spring(a, 9, 0.5), 0, 1.06), L = STORYE.wrap(c, m.text, w - 170), tw = Math.max(...L.map((l) => c.measureText(l).width)), bw = tw + 56, bh = L.length * 62 + 40, me = m.from === 'me';
    const x = me ? w / 2 - 30 - bw : -w / 2 + 30; c.save(); c.translate(x + bw / 2, y + bh / 2); c.scale(sp, sp); c.translate(-(x + bw / 2), -(y + bh / 2));
    c.fillStyle = me ? '#FF7A59' : '#323C66'; c.beginPath(); c.roundRect(x, y, bw, bh, 30); c.fill(); c.fillStyle = me ? '#160F14' : '#EEF2FF'; c.textBaseline = 'top'; L.forEach((l, i) => c.fillText(l, x + 28, y + 22 + i * 64)); c.restore(); y += bh + 30; }
  if (I.typing && k >= I.typing[0] && k < I.typing[1]) { c.fillStyle = '#323C66'; c.beginPath(); c.roundRect(-w / 2 + 30, y, 190, 90, 30); c.fill(); for (let i = 0; i < 3; i++) { c.fillStyle = `rgba(238,242,255,${0.4 + 0.6 * Math.max(0, Math.sin(t * 8 - i))})`; c.beginPath(); c.arc(-w / 2 + 80 + i * 45, y + 45, 13, 0, TAU); c.fill(); } }
  c.fillStyle = CAST.INK; c.beginPath(); c.ellipse(-w * 0.44, h * 0.18, 70, 46, 0.4, 0, TAU); c.fill(); c.fillStyle = rgb(LOOK.tone(d.skin, g, 0.15)); c.beginPath(); c.ellipse(-w * 0.44, h * 0.18, 62, 38, 0.4, 0, TAU); c.fill();   // the thumb
  c.setTransform(1, 0, 0, 1, 0, 0);
  track('key', cx - (w / 2 + 14) * z, cy - (h / 2 + 14) * z, cx + (w / 2 + 14) * z, cy + (h / 2 + 14) * z, 'phone');
};

// ---- the time-jump card (kit card look: hard cut, lines slam in 0.15 s apart, the last on a coral bar, sliding stripes, slow zoom)
STORYE.card = (c, s, t) => {
  const C = s.card, k = t - s.t0, bg = C.bg || '#FFC857', hi = C.hi || '#FF7A59';
  c.setTransform(1, 0, 0, 1, 0, 0); c.fillStyle = bg; c.fillRect(0, 0, W, H);
  c.save(); c.globalAlpha = 0.14; c.fillStyle = '#160F14'; c.translate(((k * 120) % 160) - 160, 0); c.rotate(-0.35); for (let x = -1600; x < 2600; x += 160) c.fillRect(x, -800, 60, 3800); c.restore();
  const z = 1 + 0.05 * k; c.translate(W / 2, H * 0.48); c.scale(z, z); c.textAlign = 'center'; c.textBaseline = 'middle';
  const L = C.lines, px = 150, y0 = -((L.length - 1) * px * 1.08) / 2;
  L.forEach((l, i) => { const a = k - i * 0.15; if (a < 0 && i > 0) return; const sl = i === 0 ? 1 : 1 + 0.35 * (1 - EZ.o3(a / 0.18)); c.save(); c.translate(0, y0 + i * px * 1.08); c.scale(sl, sl);
    c.font = `900 ${px}px "Inter"`; const w = Math.min(c.measureText(l).width, 820), f = w / c.measureText(l).width; c.scale(f, f);
    if (i === L.length - 1) { c.fillStyle = hi; c.fillRect(-c.measureText(l).width / 2 - 30, -px * 0.6, c.measureText(l).width + 60, px * 1.2); }
    c.lineWidth = 14; c.strokeStyle = '#160F14'; c.strokeText(l, 0, 4); c.fillStyle = '#FFFFFF'; c.fillText(l, 0, 4); c.restore(); });
  if (C.sub) { c.font = '800 64px "Inter"'; c.fillStyle = '#160F14'; c.fillText(C.sub, 0, y0 + L.length * px * 1.08 + 30); }
  c.setTransform(1, 0, 0, 1, 0, 0); const top = H * 0.48 + y0 * z - px * 0.7, bot = H * 0.48 + (y0 + L.length * px * 1.08 + 60) * z;
  track('key', 120, top, 960, bot, 'card');
};

// ---- word-level subtitles in the label band (y 270-500): the active word in saffron, a pop when it lands, hard cuts
STORYE.subs = (c, S, t) => {
  const ch = S.chunks.find((x) => t >= x.t0 && t < x.t1); if (!ch) return;
  c.setTransform(1, 0, 0, 1, 0, 0); let px = 76; c.font = `900 ${px}px "Inter"`; c.textBaseline = 'middle'; c.textAlign = 'left';
  const sp = c.measureText(' ').width, txt = ch.map((w) => w.word.toUpperCase()); let tw = txt.reduce((a, w) => a + c.measureText(w).width, 0) + sp * (txt.length - 1);
  while (tw > 760 && px > 64) { px -= 2; c.font = `900 ${px}px "Inter"`; tw = txt.reduce((a, w) => a + c.measureText(w).width, 0) + c.measureText(' ').width * (txt.length - 1); }
  const bw = tw + 64, bh = px * 1.5, x0 = 513 - bw / 2, y = 385 - bh / 2;
  c.fillStyle = 'rgba(14,12,26,0.82)'; c.beginPath(); c.roundRect(x0, y, bw, bh, 18); c.fill(); c.fillStyle = '#FFC857'; c.fillRect(x0, y + bh - 7, bw, 7);
  let x = x0 + 32; ch.forEach((w, i) => { const on = t >= w.start && (i === ch.length - 1 ? t < ch.t1 : t < ch[i + 1].start), ww = c.measureText(txt[i]).width, pop = on ? 1 + 0.12 * Math.exp(-(t - w.start) * 14) : 1;
    c.save(); c.translate(x + ww / 2, y + bh / 2 + 2); c.scale(pop, pop); c.lineWidth = 10; c.strokeStyle = '#160F14'; c.strokeText(txt[i], -ww / 2, 0);
    c.fillStyle = on ? '#FFC857' : t >= w.start ? '#FFFFFF' : 'rgba(255,255,255,0.55)'; c.fillText(txt[i], -ww / 2, 0); c.restore(); x += ww + sp; });
  LAYOUT.push({ kind: 'label', name: txt.join(' '), x0, y0: y, x1: x0 + bw, y1: y + bh });
};

// ---- cheap soft focus: draw into a canvas k times smaller, scale it back up (a blur of about k px for the cost of a copy).
// ctx.filter blur on full layers made a 35 s film render 30x slower (12-11); use soft() for every always-on blur.
const _BC = document.createElement('canvas');
STORYE.soft = (c, k, draw) => { const w = Math.ceil(W / k), h = Math.ceil(H / k); if (_BC.width !== w || _BC.height !== h) { _BC.width = w; _BC.height = h; }
  const b = _BC.getContext('2d'); b.setTransform(1, 0, 0, 1, 0, 0); b.clearRect(0, 0, w, h); const m = c.getTransform(); b.setTransform(m.a / k, m.b / k, m.c / k, m.d / k, m.e / k, m.f / k);
  draw(b); c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.imageSmoothingEnabled = true; c.imageSmoothingQuality = 'high'; c.drawImage(_BC, 0, 0, w, h, 0, 0, W, H); c.restore(); };

// soften what is already on the canvas (far + back for a focus pull, the whole frame during a whip): a k-times smaller copy scaled back up
STORYE.blurNow = (c, k, a = 1) => { const w = Math.ceil(W / k), h = Math.ceil(H / k); if (_BC.width !== w || _BC.height !== h) { _BC.width = w; _BC.height = h; }
  const b = _BC.getContext('2d'); b.setTransform(1, 0, 0, 1, 0, 0); b.imageSmoothingQuality = 'high'; b.drawImage(c.canvas, 0, 0, W, H, 0, 0, w, h);
  c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = a; c.imageSmoothingEnabled = true; c.imageSmoothingQuality = 'high'; c.drawImage(_BC, 0, 0, w, h, 0, 0, W, H); c.restore(); };

// ---- the kit's chat look inside the story: a FROSTED GLASS SLAB (the set blurred + darkened through it, bokeh, a thin
// glass edge) with the contact header and the bubbles; it sits in the band under the subtitles and above the heads (y 540+).
// shot field: chat: { name, initial, color, typing: [a, b], msgs: [{ text, from: 'me'|'them', at, read }] , y, w }
STORYE.slab = (c, s, t, g) => {
  const C = s.chat, k = t - s.t0; if (!C) return; c.setTransform(1, 0, 0, 1, 0, 0);
  const px = 52, w = C.w || 700, x0 = 540 - w / 2 + (C.dx || 0), y0 = (C.y || 548) + 6 * Math.sin(t * 1.4), hh = 92;
  c.font = `500 ${px}px "Inter"`;
  const items = (C.msgs || []).filter((m) => k >= (m.at || 0)).map((m) => { const L = STORYE.wrap(c, m.text, w - 190), tw = Math.max(...L.map((l) => c.measureText(l).width)); return { m, L, bw: tw + 60, bh: L.length * px * 1.18 + 40 }; });
  const typ = C.typing && k >= C.typing[0] && k < C.typing[1];
  const h = hh + 24 + items.reduce((a, it) => a + it.bh + 18, 0) + (typ ? 96 : 0) + 18, R = 40;
  c.save(); c.beginPath(); c.roundRect(x0, y0, w, h, R); c.clip(); STORYE.blurNow(c, 16, 1); STORYE.blurNow(c, 12, 1);
  c.fillStyle = 'rgba(14,16,38,0.64)'; c.fillRect(x0, y0, w, h);
  for (let i = 0; i < 9; i++) { const bx = x0 + hash(i, 1, 7) * w + 30 * Math.sin(t * 0.7 + i), by = y0 + h - ((hash(i, 2, 7) * h + t * 30) % (h + 80)), br = 24 + 40 * hash(i, 3, 7);
    c.fillStyle = i % 2 ? 'rgba(255,200,87,0.09)' : 'rgba(160,175,255,0.1)'; c.beginPath(); c.arc(bx, by, br, 0, TAU); c.fill(); }
  const sh = c.createLinearGradient(x0, y0, x0 + w, y0 + h); sh.addColorStop(0, 'rgba(255,255,255,0.12)'); sh.addColorStop(0.4, 'rgba(255,255,255,0)'); c.fillStyle = sh; c.fillRect(x0, y0, w, h);
  c.restore();
  c.strokeStyle = 'rgba(255,255,255,0.32)'; c.lineWidth = 3; c.beginPath(); c.roundRect(x0, y0, w, h, R); c.stroke();
  const ax = x0 + 62, ay = y0 + hh / 2 + 6; c.fillStyle = C.color || '#FFC857'; c.beginPath(); c.arc(ax, ay, 34, 0, TAU); c.fill();
  c.fillStyle = '#160F14'; c.font = '900 36px "Inter"'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(C.initial || (C.name || 'L')[0], ax, ay + 2);
  c.textAlign = 'left'; c.fillStyle = '#EEF2FF'; c.font = '800 44px "Inter"'; c.fillText(C.name || 'Lia', ax + 52, ay - 14);
  c.font = '500 30px "Inter"'; c.fillStyle = typ ? '#FFC857' : '#7BE0C3'; c.fillText(typ ? 'typing…' : 'online', ax + 52, ay + 24);
  c.fillStyle = 'rgba(255,255,255,0.14)'; c.fillRect(x0 + 24, y0 + hh + 8, w - 48, 3);
  let y = y0 + hh + 28; c.font = `500 ${px}px "Inter"`; c.textBaseline = 'top';
  for (const it of items) { const me = it.m.from === 'me', a = k - (it.m.at || 0), sp = it.m.at > 0 ? clamp(spring(a, 9, 0.5), 0, 1.06) : 1, bx = me ? x0 + w - 28 - it.bw : x0 + 28;
    c.save(); c.translate(bx + it.bw / 2, y + it.bh / 2); c.scale(sp, sp); c.translate(-(bx + it.bw / 2), -(y + it.bh / 2));
    c.fillStyle = me ? '#FF7A59' : '#323C66'; c.beginPath(); c.roundRect(bx, y, it.bw, it.bh, 28); c.fill();
    c.fillStyle = me ? '#160F14' : '#EEF2FF'; it.L.forEach((l, i) => c.fillText(l, bx + 30, y + 20 + i * px * 1.18));
    if (it.m.read && a > 0.4) { c.fillStyle = '#FFC857'; c.font = '800 30px "Inter"'; c.textAlign = 'right'; c.fillText('✓✓ read', bx - 12, y + it.bh - 38); c.textAlign = 'left'; c.font = `500 ${px}px "Inter"`; }
    c.restore(); y += it.bh + 18; }
  if (typ) { c.fillStyle = '#323C66'; c.beginPath(); c.roundRect(x0 + 28, y, 170, 80, 28); c.fill(); for (let i = 0; i < 3; i++) { c.fillStyle = `rgba(238,242,255,${0.4 + 0.6 * Math.max(0, Math.sin(t * 8 - i))})`; c.beginPath(); c.arc(x0 + 72 + i * 42, y + 40, 12, 0, TAU); c.fill(); } }
  LAYOUT.push({ kind: 'prop', name: 'chat glass', x0, y0, x1: x0 + w, y1: y0 + h });
};

// ---- the lit phone in the FOREGROUND: a blurred ledge (table, sill, wall top) across a bottom corner with the phone lying
// on it, its screen lighting the surface; it slides with the camera (near parallax). Every scene shot has it unless fg: false.
STORYE.fg = (c, s, t, g, cam) => {
  if (s.fg === false) return; const side = s.fgSide || (s.frame === 'l' ? 1 : s.frame === 'r' ? -1 : (s.i % 2 ? 1 : -1)), b0 = STORYE.base(s, s.t0);
  const par = clamp(-(cam[0] - b0[0]) * cam[2] * 0.8 + _OFF.ox * 1.4, -160, 160), cx = (side > 0 ? 860 : 220) + par, top = 1762;
  const outdoor = s.P && s.P.outdoor, wood = outdoor ? '#5a5a66' : '#6a4632', lit = s.fgLit !== false;
  c.setTransform(1, 0, 0, 1, 0, 0);
  STORYE.soft(c, 7, (b) => { b.save(); b.translate(cx, top); b.rotate(-side * 0.05);
    b.fillStyle = rgb(LOOK.tone(wood, g, 0.35)); b.beginPath(); b.roundRect(-520, 0, 1040, 260, 18); b.fill();
    b.fillStyle = rgb(LOOK.tone(wood, g, 0.1)); b.fillRect(-520, 0, 1040, 16);
    b.fillStyle = '#0c0d18'; b.beginPath(); b.moveTo(-130, 40); b.lineTo(150, 40); b.lineTo(190, 128); b.lineTo(-170, 128); b.closePath(); b.fill();   // the phone, lying flat
    if (lit) { b.fillStyle = rgb(g.screen, 0.95); b.beginPath(); b.moveTo(-118, 48); b.lineTo(138, 48); b.lineTo(174, 120); b.lineTo(-156, 120); b.closePath(); b.fill();
      b.fillStyle = '#FF7A59'; b.beginPath(); b.roundRect(-40, 62, 140, 22, 10); b.fill(); b.fillStyle = '#323C66'; b.beginPath(); b.roundRect(-110, 92, 150, 22, 10); b.fill(); }
    b.restore(); });
  if (lit) { c.save(); c.globalCompositeOperation = 'screen'; const pulse = 0.85 + 0.15 * Math.sin(t * 3), gx = cx, gy = top + 80, rg = c.createRadialGradient(gx, gy, 0, gx, gy, 420);
    rg.addColorStop(0, rgb(g.screen, 0.5 * pulse)); rg.addColorStop(1, rgb(g.screen, 0)); c.fillStyle = rg; c.fillRect(gx - 420, gy - 420, 840, 840); c.restore(); }
};

// ---- the time-jump card as a phone LOCK SCREEN: the next place blurred behind, a big clock, the words, one notification
// card: { lines: ['THAT', 'NIGHT'], time: '21:47', note: 'Lia: are you there?' }
STORYE.lock = (c, s, t) => {
  const C = s.card, k = t - s.t0, n = s.next && !s.next.card ? s.next : null;
  c.setTransform(1, 0, 0, 1, 0, 0);
  if (n) { const g = LOOK.grade(n, n.t0), cam = STORYE.base(n, n.t0); cam[2] *= 1.08 + 0.04 * k; PLACES._cam = cam; c.fillStyle = rgb(g.shade); c.fillRect(0, 0, W, H);
    for (const [name, pr] of [['far', 0.3], ['back', 0.65], ['mid', 1]]) { LOOK.view(c, cam, pr); n.P[name](c, g, t, cam); } c.setTransform(1, 0, 0, 1, 0, 0); STORYE.blurNow(c, 14, 1); STORYE.blurNow(c, 10, 1); }
  else { c.fillStyle = C.bg || '#323C66'; c.fillRect(0, 0, W, H); }
  c.fillStyle = 'rgba(10,12,30,0.38)'; c.fillRect(0, 0, W, H);
  c.textAlign = 'center'; c.textBaseline = 'middle'; const z = 1 + 0.03 * k;
  c.save(); c.translate(540, 700); c.scale(z, z); c.font = '800 210px "Inter"'; c.lineWidth = 12; c.strokeStyle = 'rgba(10,8,20,0.55)'; c.strokeText(C.time || '21:47', 0, 0); c.fillStyle = '#FFFFFF'; c.fillText(C.time || '21:47', 0, 0); c.restore();
  const L = (C.lines || []).join(' '); c.font = '900 96px "Inter"'; const lw = Math.min(820, c.measureText(L).width + 70), sl = 1 + 0.3 * (1 - EZ.o3(clamp(k / 0.18)));
  c.save(); c.translate(540, 900); c.scale(sl, sl); c.fillStyle = C.hi || '#FF7A59'; c.beginPath(); c.roundRect(-lw / 2, -66, lw, 132, 30); c.fill();
  c.lineWidth = 10; c.strokeStyle = '#160F14'; c.strokeText(L, 0, 4); c.fillStyle = '#FFFFFF'; c.fillText(L, 0, 4); c.restore();
  if (C.note) { const a = clamp(spring(k - 0.25, 9, 0.55), 0, 1.05), y = 1130 + (1 - a) * 60; c.save(); c.beginPath(); c.roundRect(130, y, 820, 170, 40); c.clip(); STORYE.blurNow(c, 10, 1); c.fillStyle = 'rgba(255,255,255,0.22)'; c.fillRect(130, y, 820, 170); c.restore();
    c.strokeStyle = 'rgba(255,255,255,0.45)'; c.lineWidth = 3; c.beginPath(); c.roundRect(130, y, 820, 170, 40); c.stroke();
    c.fillStyle = '#7BE0C3'; c.beginPath(); c.arc(215, y + 85, 46, 0, TAU); c.fill(); c.fillStyle = '#160F14'; c.font = '900 48px "Inter"'; c.fillText((C.note[0] || 'L'), 215, y + 88);
    c.textAlign = 'left'; c.fillStyle = '#FFFFFF'; c.font = '800 40px "Inter"'; c.fillText('Messages · now', 290, y + 52); c.font = '500 52px "Inter"'; c.fillText(C.note.slice(0, 22), 290, y + 112); }
  c.setTransform(1, 0, 0, 1, 0, 0); LOOK.post(c, LOOK.GRADES.night, t, null, null, 0);
  track('key', 120, 580, 960, 980, 'lock screen');
};

// ---- one frame
STORYE.render = (S) => (c, t) => {
  const s = (() => { for (let i = S.shots.length - 1; i >= 0; i--) if (t >= S.shots[i].t0) return S.shots[i]; return S.shots[0]; })();
  c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.filter = 'none';
  if (s.card) { _OFF.ox = _OFF.oy = _OFF.rot = 0; (s.card.style === 'stripes' ? STORYE.card : STORYE.lock)(c, s, t); STORYE.subs(c, S, t); return; }
  const g = LOOK.grade(s, t), cam = STORYE.cam(s, t), P = s.P, Ls = STORYE.LAYERS, focus = /focus/.test(s.move || '') ? 7 * ss((t - s.t0) / 0.8) : 0;
  PLACES._cam = cam;
  c.fillStyle = rgb(g.shade); c.fillRect(0, 0, W, H);
  const sway = P.sway ? 0.004 * Math.sin(t * 2.3) : 0; if (sway) _OFF.rot += sway;
  const wk = t - s.t0, whip = (s.cut === 'whip' && wk < 0.2) || (s.next && s.next.cut === 'whip' && s.t1 - t < 0.15);
  const layer = (name) => { LOOK.view(c, cam, Ls[name]); P[name](c, g, t, cam); };
  layer('far'); layer('back'); if (focus > 0.5) STORYE.blurNow(c, 1 + focus, 1);
  const L = P.light; LOOK.view(c, cam, 1); P.mid(c, g, t, cam);
  LOOK.view(c, cam, 1); LOOK.pool(c, L[0], 40, 900, 160, g.light, 0.5 * g.glow); LOOK.pool(c, L[0], L[1] + 200, 800, 700, g.light, 0.32 * g.glow);
  const ls = LOOK.toScreen(cam, L[0], L[1], 1); LOOK.glow(c, ls[0], ls[1], 420 * cam[2], g.light, g.glow);
  if (s.insert) { c.setTransform(1, 0, 0, 1, 0, 0); c.fillStyle = rgb(g.shade, 0.55); c.fillRect(0, 0, W, H); STORYE.insert(c, s, t, g); }   // the room falls back behind the phone
  else {
    for (const ch of s.cast) { LOOK.view(c, cam, 1); const b = CAST.draw(c, ch, t, g, L); LOOK.view(c, cam, 1);
      const hero = ch === s.heroCh;
      if (hero && s.size === 'ecu') track('hero', b.head[0] - b.R * 1.3, b.head[1] - b.R * 1.1, b.head[0] + b.R * 1.3, b.head[1] + b.R * 2.6, CAST.DESIGNS[ch.who].name);   // an ecu frames the face: the face and shoulders are the subject
      else track(hero ? 'hero' : 'extra', b.x0, b.y0, b.x1, b.y1, CAST.DESIGNS[ch.who].name);
      if (hero) track('face', b.head[0] - b.R, b.head[1] - b.R, b.head[0] + b.R, b.head[1] + b.R);
    }
    LOOK.view(c, cam, 1); P.front(c, g, t, cam); LOOK.dust(c, { light: L, dustR: 700 }, g, t, 60);
  }
  if (P.near && !s.insert) { LOOK.view(c, cam, Ls.near); STORYE.soft(c, 8, (b) => P.near(b, g, t, cam)); }
  if (s.size === 'ots' && s.ots) { const d = CAST.DESIGNS[s.ots]; c.setTransform(1, 0, 0, 1, 0, 0); c.translate(s.frame === 'l' ? 860 : 220, 1905); const k = 1.25; c.scale(k, k);
    STORYE.soft(c, 4, (b) => CAST.draw(b, { who: s.ots, x: 0, dir: s.frame === 'l' ? -1 : 1, acts: [[0, 'idle']], faces: [[0, 'neutral']] }, t, g, L)); }
  if (!s.insert) STORYE.fg(c, s, t, g, cam);
  if (whip) STORYE.blurNow(c, 6, 0.75);
  STORYE.slab(c, s, t, g);   // a whip is 0.2 s of motion smear, the picture stays full contrast
  for (const b of s.bubbles || []) STORYE.bubble(c, s, t, b, g);
  LOOK.post(c, g, t, ls[0], ls[1], 0.8);
  const k = t - s.t0;
  if (s.cut === 'flash' && k < 0.15) { c.setTransform(1, 0, 0, 1, 0, 0); c.fillStyle = `rgba(255,250,235,${0.85 * (1 - k / 0.15)})`; c.fillRect(0, 0, W, H); }
  if (s.cut === 'dip' && k < 0.25) { c.setTransform(1, 0, 0, 1, 0, 0); c.fillStyle = LOOK.rgb(hex(s.dip || '#FF7A59'), 0.75 * (1 - k / 0.25)); c.fillRect(0, 0, W, H); }
  if (s.next && s.next.cut === 'dip' && s.t1 - t < 0.2) { c.setTransform(1, 0, 0, 1, 0, 0); c.fillStyle = LOOK.rgb(hex(s.next.dip || '#FF7A59'), 0.6 * (1 - (s.t1 - t) / 0.2)); c.fillRect(0, 0, W, H); }
  STORYE.subs(c, S, t);
};
STORYE.mount = (S) => { STORYE.prepare(S); window.__story = S; mountFilm(S.dur, STORYE.render(S)); };
