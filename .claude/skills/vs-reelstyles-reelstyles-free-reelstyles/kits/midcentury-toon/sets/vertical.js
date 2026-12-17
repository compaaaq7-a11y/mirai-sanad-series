// =====================================================================
//  sets/vertical.js: the 9:16 scene recipes (world = the 1080 x 1920 frame, camera default [540, 960, 1]).
//  Owner 11-02 + 12-11: wide, never a crop. The hero stands WHOLE at ~38% of the frame height (VF.s 1.3, feet on VF.fy),
//  the place shows around her (wall art, window, shelves, hills), every layer over-draws so a push never shows an edge.
//  Every recipe = 3 depth planes (far wall/sky paler, mid props, near corner silhouettes), one key light with a rim edge,
//  a contact shadow under every standing thing, one air layer. Load after sets/recipes.js and characters/poses.js.
//    vRoom(g, o)    indoors: o { mood, wall, paper 'dots'|'stripes'|'atoms'|'burst', window {x,y,w,h} | null, wallProps [[name,x,y,s]],
//                   props [[name,x,s]], rug colour | false, counter {x,w,col} , light, near 'plant'|'curtain'|false, air }
//    vLand(g, o)    outdoors: o { mood, far 'hills'|'peaks'|'city', sun [x,y], props, light, near 'grass'|false, air }
//    vHero(g, L, pose)       the hero lit by L (rim + shade + cast shadow), tracked for engine/safe.js (hero + face boxes)
//    vCard(g, x, y, w, h, draw, o)   a key prop: a light sign board standing on legs on the floor (or a counter), one big symbol
//    vSteam(g, x, y, h, t, a)   rising steam (thick strokes, reads on a phone)
//  Medium beat: pose.s = VF.sMed (~52%), at most 3 two-second beats per film. Never above VF.sMed (layout-check: > 60% = close).
// =====================================================================
const VF = { fy: 1580, s: 1.3, sMed: 1.72, cx: 540, cy: 960 };
const VNEAR = { plant: PAL.avocadoD, curtain: PAL.coralD, grass: PAL.olive };

function vHero(g, L, pose) {
  const p = Object.assign({ s: VF.s, dir: 1, view: 'q', outfit: OUTFITS.june, y: VF.fy }, pose);
  p.y = (pose.y ?? VF.fy) + (pose.bob || 0);
  const draw = (c) => drawPresenter(c, Object.assign({}, p, { extra: true }));
  if (L) lit(g, L, [p.x, p.y, 570 * p.s], draw); else draw(g);
  g.save(); g.translate(p.x, p.y); g.scale(p.s * p.dir, p.s);              // safe.js track() reads the main canvas transform
  track('hero', -95, -570, 95, p.kneel ? -150 : 0);
  if (p.view !== 'back') { const front = p.view === 'front'; track('face', front ? -72 : -64, -570, front ? 72 : 96, -405); }
  g.restore();
}
// a pose for vHero: the POSE fields, with the pose's y bob kept apart from the floor line
const act = (name, u, extra = {}) => { const a = POSE[name](u); const bob = a.y || 0; delete a.y; return Object.assign(a, { bob }, extra); };

function vCard(g, x, y, w, h, draw, o = {}) {      // (x, y) = bottom centre on the floor / counter; o.legs (px), o.fill, o.name
  const legs = o.legs ?? 0, top = y - legs - h;
  g.save(); g.globalAlpha = 0.22; g.fillStyle = PAL.ink; g.beginPath(); g.ellipse(x + 10, y + 3, w * 0.42, 12, 0, 0, TAU); g.fill(); g.restore();
  if (legs) [-0.3, 0.3].forEach((d, i) => ink(g, [[x + d * w, top + h - 10], [x + d * w * 1.15, y]], 9, { seed: 960 + i, taper: false }));
  shape(g, rrect(x - w / 2, top, w, h, 18), { fill: o.fill || PAL.white, line: 6, seed: 965, grain: 0.15, breaks: 0.05, off: [10, 10] });
  draw(x, top + h / 2, Math.min(w, h));
  track('key', x - w / 2, top, x + w / 2, y, o.name || 'card');
}
function vSteam(g, x, y, h, t, a = 1, n = 4) {
  for (let i = 0; i < n; i++) {
    const u = (twos(t * 0.7) + i / n) % 1, yy = y - u * h, dx = (i - (n - 1) / 2) * 26;
    ink(g, spline([[x + dx, yy], [x + dx - 32, yy - 70], [x + dx + 8, yy - 140], [x + dx - 24, yy - 210]], false, 6), 11, { seed: 960 + i, color: PAL.white, alpha: a * Math.sin(Math.PI * u) });
  }
}
function vNear(g, kind, t) {                       // dark silhouettes in the two bottom corners only (the hero stays clear)
  if (!kind) return;
  depth(g, 1.35, (c) => {
    const col = VNEAR[kind] || PAL.avocadoD, S = (pts, k) => shape(c, pts, { fill: col, line: 4, seed: 990 + k, grain: 0.3, breaks: 0.2 });
    if (kind === 'curtain') { S(spline([[-300, -200], [40, -200], [10, 700], [70, 2200], [-300, 2200]], true, 6), 1); return; }
    for (let i = -2; i <= 2; i++) S(xform(spline([[0, 0], [-34, -120], [0, -330], [34, -120]], true, 6), -30, 2010, 0.55 + i * 0.28 + Math.sin(twos(t) * 1.5) * 0.04, 1.3), 2 + i);
    for (let i = -2; i <= 2; i++) S(xform(spline([[0, 0], [-30, -110], [0, -280], [30, -110]], true, 6), 1110, 2010, -0.55 + i * 0.28 - Math.sin(twos(t) * 1.3) * 0.04, 1.2), 8 + i);
  });
}
function vRoom(g, o = {}) {
  const t = TT, mood = o.mood || 'day', Gd = grade(mood), fy = o.fy ?? VF.fy, L = o.light || null, wall = o.wall || Gd.wall; LK_MOOD = mood;
  depth(g, 0.6, (c) => {                           // far: the wall (paler), paper, wainscot, window, wall art
    plane(c, rect(-1400, -1400, 3900, 1400 + fy), wall, { grain: 0.28 });
    const pp = o.paper || 'dots';
    if (pp === 'dots') polka(c, rect(-1400, -400, 3900, fy + 400), PAL.white, { step: 90, r: 9, alpha: 0.3 });
    else if (pp === 'stripes') for (let x = -1400; x < 2500; x += 120) plane(c, rect(x, -1400, 40, 1400 + fy), PAL.white, { alpha: 0.18 });
    else if (pp === 'burst') rays(c, o.burst?.[0] ?? 540, o.burst?.[1] ?? 820, 28, 1500, PAL.mustard, { rot: t * 0.12, k: 0.55, alpha: 0.9, r0: 300 });
    else for (let i = 0; i < 24; i++) sparkle(c, -300 + (i % 6) * 300 + (i / 6 | 0) * 120, 200 + (i / 6 | 0) * 330, 16, { fill: PAL.white, alpha: 0.45 });
    plane(c, rect(-1400, fy - 300, 3900, 300), lkRgb(lkMix(hex2(wall), [40, 30, 30], 0.2)), { grain: 0.3 });
    for (let x = -1400; x < 2500; x += 180) ink(c, [[x, fy - 290], [x, fy - 10]], 3, { seed: 970 + x, color: lkRgb(lkMix(hex2(wall), [40, 30, 30], 0.4)), taper: false });
    ink(c, [[-1400, fy - 300], [2500, fy - 300]], 5, { seed: 971, taper: false });
    if (o.window !== null) { const w = o.window || { x: 600, y: 560, w: 340, h: 380 };
      shape(c, rect(w.x - 20, w.y - 20, w.w + 40, w.h + 40), { fill: PAL.white, line: 4.6, seed: 972, grain: 0.25, off: [6, 6] });
      c.save(); path(c, rect(w.x, w.y, w.w, w.h)); c.clip(); c.translate(w.x - 300, w.y - 200); c.scale(0.55, 0.55); lkSky(c, Gd, mood, t);
      shape(c, spline([[0, 900], [300, 700], [700, 800], [1100, 650], [1500, 900]], false, 6).concat([[1500, 1600], [0, 1600]]), { fill: Gd.far, line: 3, seed: 973, grain: 0.2 }); c.restore();
      ink(c, [[w.x + w.w / 2, w.y], [w.x + w.w / 2, w.y + w.h]], 6, { seed: 974, taper: false }); ink(c, [[w.x, w.y + w.h / 2], [w.x + w.w, w.y + w.h / 2]], 6, { seed: 975, taper: false });
      shape(c, rect(w.x - 40, w.y + w.h + 18, w.w + 80, 26), { fill: PAL.white, line: 4, seed: 976, grain: 0.2 }); }
    (o.wallProps || []).forEach(([n, x, y, s]) => n === 'clock' ? wallClock(c, t, x, y, 70 * (s || 1)) : n === 'atom' ? atomicArt(c, x, y, s || 1, t)
      : n === 'frame' ? (shape(c, rect(x - 90 * (s || 1), y - 70 * (s || 1), 180 * (s || 1), 140 * (s || 1)), { fill: PAL.mustard, line: 4, seed: 977, off: [6, 6] }), shape(c, [[x - 60 * (s || 1), y + 50 * (s || 1)], [x, y - 40 * (s || 1)], [x + 60 * (s || 1), y + 50 * (s || 1)]], { fill: PAL.teal, line: 3, seed: 978 }))
      : n === 'shelfW' ? (shape(c, rect(x - 170 * (s || 1), y, 340 * (s || 1), 20), { fill: PAL.kraftD, line: 4, seed: 979 }), [PAL.coral, PAL.teal, PAL.mustard, PAL.denim, PAL.olive].forEach((cl, i) => shape(c, rect(x - 150 * (s || 1) + i * 58 * (s || 1), y - 80 * (s || 1) + (i % 2) * 14, 44 * (s || 1), 80 * (s || 1) - (i % 2) * 14), { fill: cl, line: 3, seed: 980 + i })))
      : prop(c, n, x, y, s || 1));
    if (o.high !== false) vHigh(c, o.high ?? 400);
  });
  plane(g, rect(-1400, fy, 3900, 2000), o.floor || Gd.floor, { grain: 0.32 });   // mid: floor, baseboard, rug, furniture
  shape(g, rect(-1400, fy - 24, 3900, 24), { fill: PAL.paperDD, line: 0, off: [0, 0], grain: 0.2 });
  for (let x = -1400; x < 2500; x += 260) ink(g, [[x, fy], [x + 150 + 70 * hash(x, 3), fy + 0.6]], 4.2, { seed: 800 + x, taper: false, wob: 0.3 });
  if (o.rug !== false) rugBand(g, -400, 1500, fy + 140, 110, o.rug || PAL.rose, t);
  (o.props || []).forEach(([n, x, s, y]) => { g.save(); g.globalAlpha = 0.2; g.fillStyle = PAL.ink; g.beginPath(); g.ellipse(x + 8, (y ?? fy) + 3, 90 * (s || 1), 11, 0, 0, TAU); g.fill(); g.restore(); prop(g, n, x, y ?? fy, s || 1); });
  if (o.counter) { const k = o.counter; counterTop(g, k.x, fy - (k.h ?? 330), k.w, { col: k.col || PAL.kraft, colD: k.colD || PAL.kraftD, depth: (k.h ?? 330) - 34, top: k.top }); }
  if (L && L.kind === 'lamp' && L.hang !== false) vPendant(g, L.x, L.y, L.s ?? 1);
  if (L) lightSrc(g, L, t);
  return { L, fy, top: o.counter ? fy - (o.counter.h ?? 330) : fy };
}
function vLand(g, o = {}) {
  const t = TT, mood = o.mood || 'day', Gd = grade(mood), fy = o.fy ?? VF.fy, L = o.light || null; LK_MOOD = mood;
  depth(g, 0.3, (c) => {                           // far: sky in printed steps toward the horizon, big clouds, the sun
    plane(c, rect(-1400, -1400, 3900, 4400), Gd.sky, { grain: 0.2 });
    for (let i = 0; i < 5; i++) plane(c, rect(-1400, fy - 760 + i * 110, 3900, 1400), lkRgb(lkMix(hex2(Gd.sky), hex2(Gd.band), (i + 1) / 5)), { grain: 0.15 });
    if (o.sun) { rays(c, o.sun[0], o.sun[1], 18, 520, lkRgb(lkMix(hex2(Gd.band), [255, 255, 255], 0.3), 0.6), { rot: t * 0.08, k: 0.5, r0: 130 });
      shape(c, ellipse(o.sun[0], o.sun[1], 110, 110, 40), { fill: PAL.mustardL, line: 4, seed: 981, grain: 0.1 }); }
    for (let i = 0; i < 4; i++) shape(c, kidney(-100 + i * 380 + (t * 12) % 380, 330 + hash(i, 7) * 360, 130 + hash(i, 8) * 50), { fill: lkRgb(lkMix(hex2(Gd.band), [255, 255, 255], 0.5)), line: 3.4, seed: 982 + i, grain: 0.1, breaks: 0.3 });
  });
  depth(g, 0.5, (c) => {                           // far-mid: hills / peaks / city, paler than the middle plane
    const far = o.far || 'hills', y0 = fy - 10;
    if (far === 'city') for (let i = 0; i < 12; i++) { const x = -500 + i * 190, h = 260 + hash(i, 2) * 380; shape(c, rect(x, y0 - h, 150, h + 20), { fill: Gd.far, line: 3, seed: 983 + i, grain: 0.25, breaks: 0.3 });
      for (let k = 0; k < 3; k++) shape(c, rect(x + 30 + (k % 2) * 56, y0 - h + 40 + k * 80, 34, 40), { fill: lkRgb(lkMix(hex2(Gd.band), [255, 255, 255], 0.4)), line: 0, seed: 984, grain: 0 }); }
    else if (far === 'peaks') for (let i = 0; i < 6; i++) { const x = -300 + i * 340, h = 480 + hash(i, 1) * 220; shape(c, [[x - 300, y0], [x, y0 - h], [x + 300, y0]], { fill: Gd.far, line: 3.4, seed: 985 + i, grain: 0.25, breaks: 0.3 });
      shape(c, [[x - 70, y0 - h + 80], [x, y0 - h], [x + 70, y0 - h + 80]], { fill: '#F6EFD8', line: 0, off: [0, 0], grain: 0.1, alpha: 0.9 }); }
    else shape(c, spline([[-1400, y0 + 40], [-300, y0 - 420], [300, y0 - 260], [800, y0 - 480], [1400, y0 - 280], [2500, y0 + 40]], false, 8).concat([[2500, y0 + 400], [-1400, y0 + 400]]), { fill: Gd.far, line: 3.4, seed: 986, grain: 0.25, breaks: 0.3 });
  });
  depth(g, 0.75, (c) => { for (let i = 0; i < 12; i++) { const x = -500 + i * 190 + hash(i, 3) * 60, h = 200 + hash(i, 4) * 160; shape(c, [[x - h * 0.32, fy + 4], [x, fy - h], [x + h * 0.32, fy + 4]], { fill: Gd.mid, line: 3, seed: 987 + i, grain: 0.2, breaks: 0.25 }); } });
  plane(g, rect(-1400, fy, 3900, 2000), Gd.ground, { grain: 0.35 });
  for (let i = 0; i < 7; i++) shape(g, kidney(-200 + i * 260 + hash(i, 2) * 80, fy + 120 + hash(i, 3) * 160, 60 + hash(i, 4) * 40), { fill: Gd.groundD, line: 0, off: [0, 0], grain: 0.3, alpha: 0.7 });
  for (let x = -1400; x < 2500; x += 260) ink(g, [[x, fy], [x + 150 + 70 * hash(x, 3), fy + 0.6]], 4.2, { seed: 800 + x, taper: false, wob: 0.3 });
  if (o.path) shape(g, [[o.path - 60, fy], [o.path + 60, fy], [o.path + 260, 2000], [o.path - 260, 2000]], { fill: PAL.paperDD, line: 3.4, seed: 988, grain: 0.3 });
  (o.props || []).forEach(([n, x, s, y]) => { g.save(); g.globalAlpha = 0.2; g.fillStyle = PAL.ink; g.beginPath(); g.ellipse(x + 8, (y ?? fy) + 3, 100 * (s || 1), 12, 0, 0, TAU); g.fill(); g.restore(); prop(g, n, x, y ?? fy, s || 1); });
  if (L && L.kind !== 'sun') lightSrc(g, L, t);
  return { L, fy, top: fy };
}
// the high shelf: fills the wall band above the head (no empty flat wall on a phone): vases, plates, books, a ball lamp
function vHigh(c, y) {
  shape(c, rect(-1400, y, 3900, 22), { fill: PAL.kraftD, line: 4, seed: 940, grain: 0.3 });
  const cols = [PAL.coral, PAL.teal, PAL.mustard, PAL.denim, PAL.olive, PAL.rose];
  for (let i = 0; i < 9; i++) { const x = -60 + i * 150 + hash(i, 4) * 30, k = i % 3, col = cols[i % 6];
    if (k === 0) shape(c, spline([[x - 26, y], [x - 40, y - 60], [x - 14, y - 110], [x + 14, y - 110], [x + 40, y - 60], [x + 26, y]], true, 6), { fill: col, line: 4, seed: 941 + i, grain: 0.3 });
    else if (k === 1) { shape(c, ellipse(x, y - 56, 54, 54, 28), { fill: PAL.white, line: 4, seed: 951 + i, grain: 0.2 }); shape(c, ellipse(x, y - 56, 26, 26, 20), { fill: col, line: 3, seed: 961 + i, grain: 0.2 }); }
    else for (let j = 0; j < 4; j++) shape(c, rect(x - 50 + j * 26, y - 90 + (j % 2) * 14, 22, 90 - (j % 2) * 14), { fill: cols[(i + j) % 6], line: 3, seed: 971 + i * 4 + j, grain: 0.2 }); }
}
// a pendant over a lamp light: cord from the top edge, a mid-century cone shade around the bulb (never a floating disc)
function vPendant(g, x, y, s = 1) {
  ink(g, [[x, -40], [x, y - 40 * s]], 5, { seed: 935, taper: false });
  shape(g, [[x - 30 * s, y - 44 * s], [x + 30 * s, y - 44 * s], [x + 70 * s, y + 6 * s], [x - 70 * s, y + 6 * s]], { fill: PAL.coral, line: 4, seed: 936, grain: 0.3, shade: [{ pts: [[x + 10 * s, y - 50 * s], [x + 80 * s, y - 50 * s], [x + 80 * s, y + 10 * s], [x + 10 * s, y + 10 * s]], color: PAL.coralD, alpha: 0.6 }] });
}
// finish a set after the hero: near corners + one air layer
function vFinish(g, o = {}) { vNear(g, o.near === undefined ? 'plant' : o.near, TT); if (o.air !== false) air(g, o.air || 'dust', TT, o.airAt || {}); }
