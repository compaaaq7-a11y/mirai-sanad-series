// =====================================================================
//  engine/story.js: the STORY ENGINE for 9:16 story films. Load after characters/cast.js and sets/places.js.
//  A film is one SHOT LIST (templates/story-v.js); this file turns every shot into camera, cast, set, cut and subtitles.
//    mountStory(SHOTS, { dur, title })          mounts the film (DUR = sum of the shot lengths; endCard over the last 2 s)
//  One SHOT = { d, place, tod, cast: [ACTOR...], size, move, cut, sub, lead, fx(t, lt, A), card, dip, blur, pan, tilt }
//    place   'home' | 'street' | 'park' | 'school' | 'night' | 'bus'   (sets/places.js; opts in shot.set: { table, bench, lampX, ... })
//    tod     'day' | 'dusk' | 'night'   (sky, wall colour, lamps on; actors get a warm halftone rim at night)
//    size    SHOT SIZE = height of the tallest tracked actor as a share of the frame (owner 12-11: wides carry the film):
//            'wide' 0.34 · 'mws' 0.42 (medium-wide) · 'ots' 0.42 (over-shoulder: an actor with near: true is drawn big, from
//            behind, in front of the camera) · 'medium' 0.5 · 'close' 0.57 (still head to feet) · 'ecu' extreme close-up of the
//            lead's face (> 60%: max 1 s, max 2 per film).  layout-check: <= 45% on >= 70% of the film, > 60% on <= 20%.
//    move    CAMERA MOVES, joined with '+': 'push' (push-in) · 'pull' (pull-out) · 'pan' (left to right, shot.pan px) · 'panl'
//            · 'tilt' (tilts down from the sky onto the cast, shot.tilt px) · 'tiltup' · 'truck' (follows the lead sideways:
//            the layers slide at their own depth = parallax) · 'hand' (handheld drift + roll) · 'shake' (impact shake, decays)
//            · 'focus' (background blurred, cast sharp; shot.blur px) · 'still' (a slow 2% drift, never a dead hold)
//    cut     CUT INTO this shot: 'hard' · 'match' (the lead lands where the last shot's lead was) · 'whip' (whip-pan: fast pan
//            with speed lines across the cut) · 'smash' (hard cut + slam + shake) · 'flash' (2 ink-yellow frames) · 'dip'
//            (dips through a colour, shot.dip: 'm' | 'c' | 'y') · 'card' (a TIME-JUMP card: shot.card = 'THAT NIGHT...', a clock spins)
//    sub     the words said in this shot (subtitles; replaced by TIMINGS when audio/timings.js gives word times)
//    fx      (t, lt, A) => draw props, bursts, speed lines in world units; A[i] = { x, y, s, h } of each actor right now
//  ACTOR = { who: 'kid' | 'woman' | 'man' | 'elder', x: n | [x0, x1], ease: 'io' | 'lin' | 'o3', span: [t0, t1] (move window,
//            shot time), act | acts: [[shotT, act]...], emo | emos, face: 1 | -1, s (2.3), track ('hero' | 'extra' | false),
//            hold: i (holds actor i's hand, arm: 'front' | 'back'), near: true (over-shoulder foreground, from behind), prop: () => draw in hand }
//  Subtitles: word by word in the label band (y 380, x 108-918), 82 px Bangers: narration in a yellow caption box, dialogue
//            (shot.say = speaker index, shot.shout) in a speech balloon with a tail to the speaker; the spoken word in red.
//  hit     impact frames: seconds into the shot (or a list): 2 frames of a red ray panel, radial speed lines, a shake
//  beat    every shot >= 1.5 s reframes at its middle (other size, side, height, dutch roll); false = off, or { size, dx, feet, roll }
// =====================================================================
const SIZES = { wide: 0.33, mws: 0.39, ots: 0.39, medium: 0.42, close: 0.43, ecu: 0.8 };
// the BEAT: every shot of 1.5 s or more reframes at its middle (a second comic panel of the same moment: other size, side, height
// and a dutch roll), so no two 1-s stills look alike. shot.beat = false turns it off, { size, dx, feet, roll } sets it by hand.
const BEAT_SIZE = { wide: 'mws', mws: 'wide', ots: 'mws', medium: 'wide', close: 'mws' };
const FEET = { wide: 1640, mws: 1660, ots: 1660, medium: 1690, close: 1720 };
let STORY = null;
const beatOn = (sh, lt) => sh.beat !== false && sh.cut !== 'card' && sh.d >= 1.5 && (sh.size || 'wide') !== 'ecu' && lt >= sh.d / 2;
const shotAt = (t) => { const S = STORY.shots; let i = 0; while (i < S.length - 1 && t >= S[i].t0 + S[i].d) i++; return i; };
const EZN = { io: EZ.io, lin: (u) => clamp(u), o3: EZ.o3, i2: EZ.i2 };
// actors of shot i at film time t: world position, scale, height
function actorsAt(i, t) {
  const sh = STORY.shots[i], pl = PLACES[sh.place] || PLACES.street, lt = t - sh.t0;
  return (sh.cast || []).map((a, k) => {
    const s = a.s || sh.s || 2.3, sp = a.span || [0, sh.d], u = (EZN[a.ease || 'io'] || EZ.io)((lt - sp[0]) / (sp[1] - sp[0]));
    const x0 = Array.isArray(a.x) ? a.x[0] : a.x ?? 540, x1 = Array.isArray(a.x) ? a.x[1] : x0, x = lerp(x0, x1, u);
    return { k, a, x, y: a.y ?? pl.g, s, h: castH(a.who) * s, dist: Math.abs(x - x0) };
  });
}
// the camera of shot i at shot time lt: { cx, cy, z, rot, blur }
function camOf(i, lt) {
  if (STORY.shots[i].cut === 'card') return { cx: 540, cy: 960, z: 1, rot: 0, blur: 0 };
  const sh = STORY.shots[i], A = actorsAt(i, sh.t0 + lt), pl = PLACES[sh.place] || PLACES.street, g = pl.g, size = sh.size || 'wide';
  const tracked = A.filter((p) => !p.a.near && p.a.track !== false && (p.a.track || 'hero') === 'hero');
  const lead = A[sh.lead ?? 0] || A[0], hW = tracked.length ? Math.max(...tracked.map((p) => p.h)) : 600;
  const mv = (sh.move || 'still').split('+'), u = EZ.io(clamp(lt / sh.d)), has = (m) => mv.includes(m);
  let z, cx, cy, rot = 0;
  if (size === 'ecu' && lead) { z = (SIZES.ecu * 1920) / (lead.h * 0.36); cx = lead.x + (lead.a.face || 1) * 10; cy = lead.y - lead.h * 0.84 + 40 / z; }
  else {
    z = (SIZES[size] || SIZES.wide) * 1920 / hW;
    const mean = tracked.length ? tracked.reduce((a, p) => a + p.x, 0) / tracked.length : 540;
    cx = sh.cx ?? (has('truck') && lead ? lead.x : mean); cy = g - ((sh.feet || FEET[size] || 1650) - 960) / z;
    if (beatOn(sh, lt)) {
      const b = sh.beat || {}, s2 = b.size || BEAT_SIZE[size] || 'mws', odd = i % 2 ? 1 : -1;
      z *= (SIZES[s2] || SIZES.wide) / (SIZES[size] || SIZES.wide);
      cx += (b.dx ?? odd * 80) / z;
      cy = g - ((b.feet ?? (FEET[s2] || 1650) + (odd > 0 ? 70 : -110)) - 960) / z;
      rot = b.roll ?? odd * -2.5;
    }
  }
  if (has('push')) z *= lerp(1, 1.08, u);
  if (has('pull')) z *= lerp(1.1, 1, u);
  if (has('still')) z *= lerp(1, 1.02, u);
  if (has('pan')) cx += lerp(-1, 1, u) * (sh.pan ?? 110);
  if (has('panl')) cx -= lerp(-1, 1, u) * (sh.pan ?? 110);
  if (has('tilt')) cy -= (1 - u) * (sh.tilt ?? 300);
  if (has('tiltup')) cy -= u * (sh.tilt ?? 300);
  if (has('truck')) cx += lerp(-40, 40, u);
  if (has('hand')) { cx += (Math.sin(lt * 1.7) + 0.5 * Math.sin(lt * 4.3)) * 7; cy += (Math.sin(lt * 2.1 + 1) + 0.5 * Math.sin(lt * 3.7)) * 6; rot = Math.sin(lt * 1.3) * 0.5; }
  if (sh.cut === 'match' && i > 0 && lead) {   // match cut: put the lead where the last shot's lead stood on screen
    const pi = i - 1, pc = camOf(pi, STORY.shots[pi].d - 0.01), pa = actorsAt(pi, STORY.shots[pi].t0 + STORY.shots[pi].d - 0.01)[STORY.shots[pi].lead ?? 0];
    if (pa) cx = lead.x - ((pa.x - pc.cx) * pc.z) / z;
  }
  const mg = 30 + (rot ? 80 / z : 0), half = 540 / z, room = SB + 540 - half - mg; cx = clamp(cx, 540 - room, 540 + room);   // never show the set edge
  const vh = 960 / z, vroom = SB + 960 - vh - mg; cy = clamp(cy, 960 - vroom, 960 + vroom);
  // whip-pan across the cut (out of this shot when the next one whips in, into this one when it whips in)
  const nx = STORY.shots[i + 1], WH = 0.2;
  if (nx && nx.cut === 'whip' && lt > sh.d - WH) cx += EZ.i2((lt - (sh.d - WH)) / WH) * 110;
  if (sh.cut === 'whip' && lt < WH) cx -= (1 - EZ.o3(lt / WH)) * 110;
  return { cx, cy, z, rot: rot + (has('hand') ? 0 : 0), blur: has('focus') ? sh.blur ?? 7 : 0 };
}
// IMPACT FRAMES: shot.hit = seconds (or a list) into the shot: 2 frames of a sunburst impact panel, then radial speed lines + shake
const hitsOf = (sh) => (sh.hit == null ? [] : Array.isArray(sh.hit) ? sh.hit : [sh.hit]);
function shakeOf(sh, lt) {
  const mv = (sh.move || '').split('+'), f = Math.floor((sh.t0 + lt) * 12 + 1e-6);
  let amp = 0;
  if (mv.includes('shake')) amp = 20 * Math.max(0, 1 - lt / 0.6) ** 2;
  if (sh.cut === 'smash') amp = Math.max(amp, 26 * Math.max(0, 1 - lt / 0.4) ** 2);
  for (const h of hitsOf(sh)) if (lt >= h) amp = Math.max(amp, 22 * Math.max(0, 1 - (lt - h) / 0.45) ** 2);
  return [(hash(f * 1.7) - 0.5) * 2 * amp, (hash(f * 2.9) - 0.5) * 2 * amp];
}
// ---------- subtitles: word list [{ word, start, end }] (Whisper / ElevenLabs alignment via tools/timings.mjs) or split from the shot subs
function subWords() {
  if (typeof TIMINGS !== 'undefined' && TIMINGS && TIMINGS.length) return TIMINGS;
  const out = [];
  for (const sh of STORY.shots) {
    if (!sh.sub) continue;
    const ws = sh.sub.split(/\s+/), a = sh.t0 + 0.1, b = sh.t0 + sh.d - 0.15, wt = ws.map((w) => w.length + 2), tot = wt.reduce((x, y) => x + y, 0);
    let c = a; ws.forEach((w, k) => { const dd = (b - a) * wt[k] / tot; out.push({ word: w, start: c, end: c + dd, shot: sh }); c += dd; });
  }
  return out;
}
// phrases of <= 3 words / 16 letters, broken at a pause > 0.35 s or a full stop
function phrases(words) {
  const P = []; let cur = [];
  for (const w of words) {
    const prev = cur[cur.length - 1], len = cur.reduce((a, x) => a + x.word.length + 1, 0) + w.word.length;
    if (cur.length && (cur.length >= 3 || len > 16 || w.start - prev.end > 0.35 || /[.!?]$/.test(prev.word) || prev.shot !== w.shot)) { P.push(cur); cur = []; }
    cur.push(w);
  }
  if (cur.length) P.push(cur);
  return P.map((ws, k) => ({ ws, t0: ws[0].start, t1: Math.min(ws[ws.length - 1].end + 0.4, P[k + 1] ? P[k + 1][0].start : 1e9) }));
}
function drawSubs(t) {
  // NARRATION = a yellow Bangers caption box with a thick ink border; DIALOGUE (shot.say = the speaker's actor index) = a white
  // speech balloon with its tail to the speaker's head; shot.shout = true makes it a jagged shout balloon. 80 px lettering
  // (never under 64), the word being spoken in red, black ink for the rest. Band y 300-500, x 108-918, above every head.
  const ph = STORY.phr.find((p) => t >= p.t0 && t < p.t1); if (!ph) return;
  const sh = ph.ws[0].shot || STORY.shots[shotAt(t)], i = STORY.shots.indexOf(sh), say = sh && sh.say != null && i === shotAt(t) ? sh.say : null;
  let size = 82; G.save(); G.letterSpacing = '2px'; G.font = fontOf(size);
  const ws = ph.ws.map((w) => ({ ...w, s: w.word.toUpperCase(), w: G.measureText(w.word.toUpperCase()).width })); G.restore();
  const gap = 24; let tw = ws.reduce((a, w) => a + w.w, 0) + gap * (ws.length - 1);
  const maxW = say == null ? 730 : 600, sc = Math.max(64 / size, Math.min(1, maxW / tw));
  const cx = 513, y = say == null ? 380 : 400, lt = t - ph.t0;
  const bw = say == null ? tw * sc + 64 : Math.max(tw * sc * 1.2 + 90, 360), bh = say == null ? size * sc * 1.15 + 40 : size * sc * 1.3 + 78;
  LAYOUT.push({ kind: 'label', name: ph.ws.map((w) => w.word).join(' '), x0: cx - bw / 2, y0: y - bh / 2, x1: cx + bw / 2, y1: y + bh / 2 });
  const pop = say == null ? 1 + 0.05 * Math.max(0, 1 - lt / 0.15) : 0.9 + 0.1 * spring(clamp(lt / 0.3), 8, 0.4);
  kPush(); kTr(cx, y, say == null ? -1.2 : 0, pop); grp(970);
  if (say == null) { shape(rect(-bw / 2 + 10, -bh / 2 + 12, bw, bh), L.black, 0); shape(rect(-bw / 2, -bh / 2, bw, bh), L.yellow, 9); }
  else {
    const rx = bw / 2, ry = bh / 2, A = actorsAt(i, t)[say], cam = { cx: CAM.cx, cy: CAM.cy, z: CAM.z };
    if (sh.shout) { const n = 18, pts = []; for (let k = 0; k < n * 2; k++) { const a = k * Math.PI / n, r = k % 2 ? 0.86 : 1.05; pts.push([Math.cos(a) * rx * r, Math.sin(a) * ry * r]); } shape(poly(pts), L.white, 9); }
    else {
      if (A) {   // tail: a wedge toward the speaker's head, stopping short of it
        const hx = 540 + (A.x - cam.cx) * cam.z - cx, hy = 960 + (A.y - A.h * 1.02 - cam.cy) * cam.z - y, a = Math.atan2(hy / ry, hx / rx), da = 0.18;
        const b1 = [Math.cos(a - da) * rx * 0.9, Math.sin(a - da) * ry * 0.9], b2 = [Math.cos(a + da) * rx * 0.9, Math.sin(a + da) * ry * 0.9];
        const d = Math.hypot(hx, hy), tip = [hx * Math.min(0.8, (d - 60) / d), hy * Math.min(0.8, (d - 60) / d)];
        shape(poly([b1, tip, b2]), L.white, 9);
      }
      shape(ell(0, 0, rx, ry), L.white, 9);
      if (A) { const hx = 540 + (A.x - cam.cx) * cam.z - cx, hy = 960 + (A.y - A.h * 1.02 - cam.cy) * cam.z - y, a = Math.atan2(hy / ry, hx / rx); shape(ell(Math.cos(a) * rx * 0.84, Math.sin(a) * ry * 0.84, 36, 26), L.white, 0); }
    }
  }
  kTr(0, 0, 0, sc); let x = -tw / 2;
  for (const w of ws) {
    const on = t >= w.start && t < (w.end + 0.05);
    txt({ lines: [w.s], size, w: w.w, h: size, lh: size }, x + w.w / 2, 5, { fill: on ? RED : INK.k, ls: 2, stroke: on ? INK.k : null, sw: on ? 7 : 0, ext: on ? [3, 4] : null });
    x += w.w + gap;
  }
  kPop();
}
// ---------- the time-jump card: a comic caption on a sunburst with a clock that spins (the clock is the shot's key object)
function timeCard(sh, t, lt) {
  grp(990); shape(rect(-SB, -SB, W + 2 * SB, H + 2 * SB), sh.cardInk || L.purple);
  sunburst(540, 1060, 2400, 36, [['y', 0.5]], K.t * 0.2, false);
  const cy = 1150, r = 230 * (0.7 + 0.3 * spring(lt / 0.4, 8, 0.45));
  kPush(); kTr(540, cy, Math.sin(K.t * 4) * 3); shape(ell(0, 0, r), L.white, 12); shape(ell(0, 0, r * 0.12), L.black, 0);
  for (let k = 0; k < 12; k++) { const a = k * TAU / 12; shape(limb(Math.cos(a) * r * 0.8, Math.sin(a) * r * 0.8, Math.cos(a) * r * 0.92, Math.sin(a) * r * 0.92, 5), L.black, 0); }
  const a1 = lt * 9, a2 = lt * 0.9; shape(limb(0, 0, Math.sin(a1) * r * 0.78, -Math.cos(a1) * r * 0.78, 7), L.red, 4); shape(limb(0, 0, Math.sin(a2) * r * 0.52, -Math.cos(a2) * r * 0.52, 10), L.black, 0);
  kTrack('key', -r - 10, -r - 10, r + 10, r + 10, 'clock'); kPop();
  const f = fitText(sh.card || 'LATER...', 760, 110, 2, 4);
  kPush(); kTr(540, 700, -3); grp(991); shape(rect(-f.w / 2 - 40, -f.h / 2 - 26, f.w + 80, f.h + 52), L.yellow, 10); txt(f, 0, 4, { ls: 4 }); kPop();
}
// ---------- one frame
function storyFrame(t) {
  const c = G, i = shotAt(t), sh = STORY.shots[i], lt = t - sh.t0, pl = PLACES[sh.place] || PLACES.street;
  c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'source-over'; c.filter = 'none'; c.fillStyle = PAPER; c.fillRect(0, 0, W, H);
  const cam = camOf(i, lt), [sx, sy] = shakeOf(sh, lt), blt = beatOn(sh, lt) ? lt - sh.d / 2 : lt, slam = 1 + (sh.cut === 'smash' && blt === lt ? 0.07 : 0.03) * Math.max(0, 1 - blt / 0.14);
  CAM.cx = cam.cx; CAM.cy = cam.cy; CAM.z = cam.z;
  c.save(); c.translate(W / 2 + sx, H / 2 + sy); c.rotate(cam.rot * Math.PI / 180); c.scale(cam.z * slam, cam.z * slam); c.translate(-cam.cx, -cam.cy);
  const opts = { ...(sh.set || {}), tod: sh.tod || 'day', t };
  if (sh.cut === 'card') { kBegin(0, 0, t); timeCard(sh, t, lt); flush(c, t); }
  else {
    kBegin(0, 0, t); pl.back(opts);
    if (cam.blur) { c.filter = `blur(${cam.blur}px)`; } flush(c, t); c.filter = 'none';
    for (const h of hitsOf(sh)) if (lt >= h && lt - h < 0.1) {   // the IMPACT FRAME: 3 frames of a red ray panel behind the cast
      const L0 = actorsAt(i, t)[sh.lead ?? 0]; kBegin(0, 0, t); grp(996);
      sunburst(L0 ? L0.x : cam.cx, L0 ? L0.y - L0.h * 0.6 : cam.cy, 2600 / cam.z, 28, [['m', 1], ['y', 1]], 0.3, true); flush(c, t);
    }
    // cast (near = over-shoulder foreground, drawn after the front layer)
    const A = actorsAt(i, t);
    for (const p of A) if (p.a.near) {   // over-shoulder foreground: anchored on SCREEN (whole, 10% inside the side edge, feet below the frame)
      const hh = (p.a.nearH || 0.5) * 1920 / cam.z; p.s = hh / castH(p.a.who); p.h = hh;
      p.x = cam.cx + ((p.a.nearX ?? 0.27) * 1080 - 540) / cam.z; p.y = cam.cy + (1920 + 90 - 960) / cam.z;
    }
    const draw = (p, near) => {
      const a = p.a, sk = p.s * DESIGNS[a.who].k, f = a.face || 1, o = { ...a, x: p.x, y: p.y, s: p.s, t, face: f, dist: p.dist, rim: (sh.tod === 'night') || a.rim,
        acts: a.acts ? a.acts.map(([s0, n]) => [sh.t0 + s0, n]) : null, emos: a.emos ? a.emos.map(([s0, n]) => [sh.t0 + s0, n]) : null, track: near ? false : a.track, back: near || a.back, id: 200 + p.k };
      if (a.hold != null && A[a.hold]) {   // hold hands: aim the hand at the point between the two actors at the smaller one's hip height
        const b = A[a.hold], tx = (p.x + b.x) / 2, ty = p.y - Math.min(p.h, b.h) * 0.4;
        o.reachL = [((tx - p.x) / sk) * f, (ty - p.y) / sk]; o.reachArm = a.arm === 'back' ? 0 : 1;
      }
      person(o);
    };
    kBegin(0, 0, t);
    for (const p of A.filter((p) => !p.a.near).sort((a, b) => (a.a.z || 0) - (b.a.z || 0))) draw(p, false);
    if (sh.fx) sh.fx(t, lt, A);
    flush(c, t);
    kBegin(0, 0, t); pl.front(opts);
    for (const p of A.filter((p) => p.a.near)) draw(p, true);
    flush(c, t);
  }
  c.restore(); c.setTransform(1, 0, 0, 1, 0, 0);
  // cut overlays in screen space
  kBegin(0, 0, t);
  const nx = STORY.shots[i + 1], WH = 0.2;
  if ((nx && nx.cut === 'whip' && lt > sh.d - WH) || (sh.cut === 'whip' && lt < WH)) streaks({ x: -100, y: 200, w: W + 200, h: H - 400, dir: 1, n: 26, seed: i });
  if (sh.cut === 'flash' && lt < 0.07) { grp(995); shape(rect(0, 0, W, H), L.yellow, 0); }
  const dipIn = sh.cut === 'dip' ? Math.max(0, 1 - lt / 0.12) : 0, dipOut = nx && nx.cut === 'dip' ? Math.max(0, 1 - (sh.d - lt) / 0.12) : 0, dp = Math.max(dipIn, dipOut);
  if (dp > 0.02) shape(rect(0, 0, W, H), [[(dipIn ? sh.dip : nx.dip) || 'm', clamp(dp * 1.1, 0.1, 1)]], 0, { fill: false });
  flush(c, t);
  for (const h of hitsOf(sh)) {
    const u = lt - h; if (u < 0 || u > 0.5) continue;
    const L0 = actorsAt(i, t)[sh.lead ?? 0], fx = L0 ? 540 + (L0.x - cam.cx) * cam.z : 540, fy = L0 ? 960 + (L0.y - L0.h * 0.6 - cam.cy) * cam.z : 1000;
    kBegin(0, 0, t);
    speedLines({ x: fx, y: fy, r0: 430 + u * 300, r1: 1300, n: 44, seed: i * 7, w: 22 });             // then radial speed lines
    flush(c, t);
  }
  kBegin(0, 0, t); drawSubs(t); flush(c, t);
  c.lineWidth = 26; c.strokeStyle = INK.k; c.strokeRect(13, 13, W - 26, H - 26);   // the panel border
  paperPost(c, t);
}
function mountStory(shots, o = {}) {
  let t0 = 0; for (const s of shots) { s.t0 = t0; t0 += s.d; }
  STORY = { shots, dur: o.dur || t0 }; STORY.phr = phrases(subWords());
  if (o.end !== false) endCard(STORY.dur - 2, STORY.dur, o.end || ['The End']);
  mountFilm(STORY.dur, storyFrame);
}
