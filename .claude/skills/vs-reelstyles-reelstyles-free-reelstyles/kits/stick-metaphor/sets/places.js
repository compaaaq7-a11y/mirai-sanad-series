// =====================================================================
//  sets/places.js: the story places of the stick-metaphor look. Load after sets/scenes.js (it reuses its set props).
//  Each place is a whole lit set in 3-4 depth layers for parallax: sky/back wall (0.08-0.3), mid (0.55-0.7), the subject plane
//  (1, floor + furniture + your cast) and a dark foreground piece (1.35), plus moving air. Built for the story camera
//  (engine/story.js: the cast at sc 1, an adult is ~255 logical px, a child ~175), floor gy = 800.
//
//    PLACE.home(L, o, subject)     living room: wall with window, shelf, family picture, clock, doorway, pendant lamp, armchair, rug
//    PLACE.street(L, o, subject)   town street: skyline, row houses with windows, pavement, lamps, bench, bus stop, railing in front
//    PLACE.park(L, o, subject)     park / nature: hills and peaks, big tree, bench, path, pond, a lamp at night, grass in front
//    PLACE.school(L, o, subject)   classroom or office: chalkboard with drawings, clock, tall windows, desks + chairs
//    PLACE.yard(L, o, subject)     night exterior: big moon and stars, the house with its porch light, steps, fence, fireflies
//    PLACE.bus(L, o, subject)      inside a moving bus: windows with the town sliding past, seats, poles, hanging straps
//    PLACE.shop(L, o, subject)     corner shop: shelves of jars, counter with a till, hanging lamps, shop window
//    subject(gy) draws the cast on the subject plane. Common o: { gy, lamp 0..1 (or a function of L), air, seed, front: false }
//  Time of day = the beat's grade (engine/look.js GRADES): day, dawn, dusk, ember (warm inside), night, cold (sad), gold (payoff).
//  PLACES lists the names; armchair(), busStop(), chalkboard(), shopShelf() are new set props you can use anywhere.
// =====================================================================
const PLACE = {};
// the dark foreground piece at depth 1.35, kept to a fixed share of the frame at any story zoom (it frames, never covers the cast)
function frontLayer(fn, k0 = 1.2) {
  layer(1.35, () => { const v = viewBox(1.35), zf = CAMR.pop * (1 + (CAMR.z - 1) * 1.35), k = Math.min(1, k0 / zf), mx = (v.x0 + v.x1) / 2;
    ctx.translate(mx, v.y1); ctx.scale(k, k); ctx.translate(-mx, -v.y1);
    fn({ x0: mx + (v.x0 - mx) / k, x1: mx + (v.x1 - mx) / k, y0: v.y1 + (v.y0 - v.y1) / k, y1: v.y1 }); });
}
// fix round 12-11 (art director: the clock and the moon crossed the captions on 6+ stills): decor that sits high in a set (clock, moon,
// sun) is drawn only clear of the caption band (VSAFE y ly0-ly1 on screen, + 40 px). bandY(x, y, r, minY, maxY) = the world y nearest
// to y that keeps the object (radius r) out of the band at the current camera and inside [minY, maxY], or null (then skip it).
function bandY(x, y, r, minY = -1e9, maxY = 1e9) {
  const m = ctx.getTransform(), k = m.d || 1, sy = (wy) => m.b * x + k * wy + m.f, lo = VSAFE.ly0 - 40, hi = VSAFE.ly1 + 40;
  if (sy(y + r) < lo || sy(y - r) > hi) return y;
  const up = y - (sy(y + r) - lo) / k, dn = y + (hi - sy(y - r)) / k;
  const ok = [up, dn].filter((v) => v >= minY && v <= maxY).sort((a, b) => Math.abs(a - y) - Math.abs(b - y));
  return ok.length ? ok[0] : null;
}
const orbSafe = (x, y, r, o, minY, maxY) => { const yy = bandY(x, y, r * (o && o.crescent ? 1 : 1.6), minY, maxY); if (yy != null) orb(x, yy, r, o); };
const pendantSafe = (x, y, on) => { const yy = bandY(x, y - 11, 34, y - 11 - 600, y - 11 + 320); return pendant(x, yy == null ? y : yy + 11, on); };   // the shade slides up or down its cord out of the caption band
const clockSafe = (x, y, r = 34, minY, maxY) => { const yy = bandY(x, y, r + 6, minY, maxY); if (yy != null) wallClock(x, yy, r); };
const isNight = () => LOOK.name === 'night' || LOOK.name === 'cold';
const valAt = (v, L, d) => (typeof v === 'function' ? v(L) : v ?? d);

// ---- new set props (bottom-centre anchors)
function armchair(x, gy, dir = 1, seat = 58) {   // seat top at gy - seat (a sitting adult: seat = leg2)
  ctx.save(); pstyle(7);
  rrect(x - 70, gy - seat - 12, 140, 26, 8); ctx.fill(); ctx.stroke();                        // cushion
  rrect(x - dir * 70 - (dir > 0 ? 26 : 0), gy - seat - 150, 26, 160, 10); ctx.fill(); ctx.stroke();   // back
  rrect(x - 82, gy - seat - 50, 24, 52, 8); ctx.fill(); ctx.stroke(); rrect(x + 58, gy - seat - 50, 24, 52, 8); ctx.fill(); ctx.stroke();   // arms
  for (const sx of [-60, 60]) { ctx.beginPath(); ctx.moveTo(x + sx, gy - seat + 14); ctx.lineTo(x + sx, gy); ctx.stroke(); }
  ctx.restore();
}
function busStop(x, gy) { ctx.save(); pstyle(7); ctx.beginPath(); ctx.moveTo(x, gy); ctx.lineTo(x, gy - 330); ctx.stroke(); ctx.fillStyle = mixHex(propFill(), PAL.g2, 0.5); ctx.beginPath(); ctx.arc(x, gy - 360, 40, 0, TAU); ctx.fill(); ctx.stroke();
  ctx.restore(); text('BUS', x, gy - 358, { size: 34, weight: 800, clampX: false, track: 0 }); }
function chalkboard(x, y, w, h, L) {   // x, y = top-left; chalk drawings in light grey (a sun, a house, ABC, a sum)
  ctx.save(); ctx.fillStyle = mixHex(LOOK.g.back, '#0f2a1c', 0.6); ctx.strokeStyle = PAL.g1; ctx.lineWidth = 10; rrect(x, y, w, h, 6); ctx.fill(); ctx.stroke();
  ctx.strokeStyle = 'rgba(235,235,225,0.75)'; ctx.lineWidth = 5; const cx = x + w * 0.22, cy = y + h * 0.35;
  ctx.beginPath(); ctx.arc(cx, cy, 30, 0, TAU); ctx.stroke(); for (let i = 0; i < 8; i++) { const a = i / 8 * TAU + L * 0.3; ctx.beginPath(); ctx.moveTo(cx + Math.cos(a) * 40, cy + Math.sin(a) * 40); ctx.lineTo(cx + Math.cos(a) * 56, cy + Math.sin(a) * 56); ctx.stroke(); }
  const hx = x + w * 0.55, hy = y + h * 0.72; ctx.beginPath(); ctx.rect(hx - 50, hy - 60, 100, 60); ctx.moveTo(hx - 62, hy - 58); ctx.lineTo(hx, hy - 110); ctx.lineTo(hx + 62, hy - 58); ctx.stroke();
  text('A B C', x + w * 0.8, y + h * 0.3, { size: 54, weight: 800, clampX: false, color: 'rgba(235,235,225,0.8)' }); text('2+2', x + w * 0.82, y + h * 0.72, { size: 54, weight: 800, clampX: false, color: 'rgba(235,235,225,0.8)' });
  ctx.strokeStyle = PAL.g2; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(x - 10, y + h + 10); ctx.lineTo(x + w + 10, y + h + 10); ctx.stroke(); ctx.restore();
}
function wallClock(x, y, r = 34) { ctx.save(); pstyle(6); ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill(); ctx.stroke(); const t = TT * 0.4; ctx.lineWidth = 5; ctx.strokeStyle = PAL.white;
  ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + Math.sin(t) * r * 0.75, y - Math.cos(t) * r * 0.75); ctx.moveTo(x, y); ctx.lineTo(x + Math.sin(t / 12) * r * 0.5, y - Math.cos(t / 12) * r * 0.5); ctx.stroke(); ctx.restore(); }
function familyPicture(x, y) {   // a framed picture of two stick figures holding hands (the cast's past, a story prop)
  ctx.save(); pstyle(6); rrect(x - 70, y - 85, 140, 170, 6); ctx.fill(); ctx.stroke(); ctx.strokeStyle = 'rgba(235,235,225,0.7)'; ctx.lineWidth = 4; ctx.fillStyle = 'rgba(235,235,225,0.7)';
  for (const [fx, h] of [[-25, 80], [25, 52]]) { ctx.beginPath(); ctx.arc(x + fx, y + 55 - h, h * 0.13, 0, TAU); ctx.fill(); ctx.beginPath(); ctx.moveTo(x + fx, y + 55 - h * 0.85); ctx.lineTo(x + fx, y + 55 - h * 0.4); ctx.lineTo(x + fx - 9, y + 58); ctx.moveTo(x + fx, y + 55 - h * 0.4); ctx.lineTo(x + fx + 9, y + 58); ctx.stroke(); }
  ctx.beginPath(); ctx.moveTo(x - 25, y + 55 - 56); ctx.lineTo(x + 25, y + 55 - 34); ctx.stroke(); ctx.restore(); }
function doorway(x, gy, open = 0, light = 0) {   // an interior door (x = centre); open 0..1, light spills when open
  ctx.save(); pstyle(8); const w = 150, h = 330;
  ctx.fillStyle = mixHex(propFill(), '#000000', 0.5); ctx.fillRect(x - w / 2, gy - h, w, h);
  if (light > 0.02) { ctx.fillStyle = rgba(LOOK.g.light, 0.5 * light); ctx.fillRect(x - w / 2, gy - h, w, h); }
  ctx.strokeRect(x - w / 2, gy - h, w, h);
  ctx.fillStyle = propFill(); const lw = w * (1 - 0.82 * open); rrect(x - w / 2 + 4, gy - h + 4, lw, h - 4, 4); ctx.fill(); ctx.stroke();
  ctx.fillStyle = PAL.g1; ctx.beginPath(); ctx.arc(x - w / 2 + lw - 16, gy - h * 0.48, 7, 0, TAU); ctx.fill(); ctx.restore();
}
function shopShelf(x, y, w, seed = 1) {   // wall shelf with jars and boxes
  ctx.save(); pstyle(6); const r = rng(seed); let bx = x - w / 2 + 10;
  while (bx < x + w / 2 - 40) { const bw = 30 + r() * 26, bh = 40 + r() * 44, jar = r() < 0.5; ctx.fillStyle = mixHex(propFill(), PAL.g2, 0.2 + r() * 0.5);
    if (jar) { rrect(bx, y - bh, bw, bh, 10); ctx.fill(); ctx.stroke(); ctx.fillStyle = PAL.g2; ctx.fillRect(bx + 3, y - bh - 8, bw - 6, 10); } else { ctx.fillRect(bx, y - bh, bw, bh); ctx.strokeRect(bx, y - bh, bw, bh); }
    bx += bw + 8; }
  ctx.beginPath(); ctx.moveTo(x - w / 2, y); ctx.lineTo(x + w / 2, y); ctx.stroke(); ctx.restore();
}
function seat(x, gy, dir = 1, h = 58) {   // a bus seat seen from the side (seat top at gy - h)
  ctx.save(); pstyle(7); rrect(x - 60, gy - h - 16, 120, 22, 8); ctx.fill(); ctx.stroke(); rrect(x - dir * 60 - (dir > 0 ? 20 : 0), gy - h - 150, 20, 150, 8); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(x, gy - h + 6); ctx.lineTo(x, gy); ctx.moveTo(x - 40, gy); ctx.lineTo(x + 40, gy); ctx.stroke(); ctx.restore();
}
function frontGrass(v) { ctx.save(); ctx.lineWidth = 9; ctx.strokeStyle = mixHex(LOOK.g.back, '#000000', 0.3); for (const [x0, dirn] of [[v.x0 + 40, 1], [v.x1 - 40, -1]]) for (let i = 0; i < 8; i++) { const x = x0 + dirn * i * 24; ctx.beginPath(); ctx.moveTo(x, v.y1 + 10); ctx.quadraticCurveTo(x - 8 * dirn, v.y1 - 70, x + dirn * (14 + 8 * Math.sin(TT * 1.5 + i)), v.y1 - 120 - (i % 3) * 34); ctx.stroke(); } ctx.restore(); }

// ---- places
PLACE.home = (L, o = {}, subject) => {
  const gy = o.gy ?? 800, g = LOOK.g, on = valAt(o.lamp, L, 1), wx = o.windowX ?? 560;
  layer(0.6, () => {
    const v = viewBox(0.6), gr = ctx.createLinearGradient(0, v.y0, 0, gy); gr.addColorStop(0, mixHex(g.back, '#000000', 0.3)); gr.addColorStop(1, g.back);
    ctx.fillStyle = gr; ctx.fillRect(v.x0 - 300, v.y0 - 300, v.x1 - v.x0 + 600, gy + 300 - v.y0);
    ctx.strokeStyle = rgba(g.light, 0.05); ctx.lineWidth = 4; for (let x = -800; x < 1900; x += 110) { ctx.beginPath(); ctx.moveTo(x, v.y0 - 300); ctx.lineTo(x, gy); ctx.stroke(); }   // wallpaper stripes
    windowFrame(wx, gy - 590, 250, 300, { outside: o.outside || (() => { if (isNight()) orbSafe(wx + 180, gy - 520, 22, { crescent: true, light: false }, gy - 565, gy - 400); else orbSafe(wx + 170, gy - 500, 26, { light: false }, gy - 560, gy - 400); for (let i = 0; i < 4; i++) building(wx + 30 + i * 64, gy - 290, 56, 90 + (i % 2) * 60, { sil: g.far, lit: isNight() ? 0.5 : 0, win: 10 }); }) });
    shelf(o.shelfX ?? 170, gy - 420, 230); familyPicture((o.shelfX ?? 170) + 10, gy - 560); clockSafe(wx - 90, gy - 520, 34, gy - 640, gy - 330);
    ctx.save(); ctx.strokeStyle = PAL.g2; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(v.x0 - 300, gy - 30); ctx.lineTo(v.x1 + 300, gy - 30); ctx.stroke(); ctx.restore();   // skirting
  });
  layer(0.8, () => plant(o.plantX ?? -60, gy - 4, 170));
  layer(1, () => {
    floorPlane(gy, { horizon: gy - 240, gap: 90, seams: 0.09 });
    doorway(o.doorX ?? 880, gy, valAt(o.door, L, 0), valAt(o.doorLight, L, 0));   // on the subject plane: the cast walks in through it
    const lx = o.lampX ?? 400, b = pendantSafe(lx, o.lampY ?? 240, on);
    if (on > 0.05) { beam(b.x, b.y, gy, 600, on); pool(b.x, gy, 460, on); lightAt(b.x, b.y, { r: 520, a: on }); }
    else lightAt(wx + 125, gy - 440, { r: 380, a: 0.5 });   // lamp off: the window is the light
    { ctx.save(); ctx.globalCompositeOperation = 'lighter'; const gr = ctx.createLinearGradient(0, gy - 290, 0, gy + 160); gr.addColorStop(0, rgba(g.glow, 0.14)); gr.addColorStop(1, rgba(g.glow, 0.02));
      ctx.fillStyle = gr; ctx.beginPath(); ctx.moveTo(wx, gy - 290); ctx.lineTo(wx + 250, gy - 290); ctx.lineTo(wx - 10, gy + 160); ctx.lineTo(wx - 380, gy + 160); ctx.closePath(); ctx.fill(); ctx.restore(); }   // window light shaft
    ctx.save(); ctx.fillStyle = mixHex(propFill(), g.glow, 0.14); ctx.strokeStyle = PAL.g2; ctx.lineWidth = 5; ctx.beginPath(); ctx.ellipse(o.rugX ?? 430, gy + 60, 300, 40, 0, 0, TAU); ctx.fill(); ctx.stroke(); ctx.restore();   // rug
    if (o.props !== false) { armchair(o.chairX ?? 760, gy, o.chairDir ?? -1, o.seat ?? 58); table(o.tableX ?? 220, gy, 150, 100); }
    if (subject) subject(gy);
  });
  if (o.front !== false) frontLayer((v) => { ctx.save(); pstyle(9); ctx.fillStyle = mixHex(propFill(), '#000000', 0.4); rrect(v.x1 - 300, v.y1 - 100, 420, 200, 36); ctx.fill(); ctx.stroke(); rrect(v.x1 - 350, v.y1 - 160, 100, 260, 44); ctx.fill(); ctx.stroke(); ctx.restore(); });
  if (o.air !== false) layer(1, () => air(o.air || 'dust', L, { y: gy }));
};

PLACE.street = (L, o = {}, subject) => {
  const gy = o.gy ?? 800, g = LOOK.g, night = isNight() || LOOK.name === 'dusk', lamps = o.lamps || [{ x: 720, on: night ? 1 : 0 }], lit = o.lit ?? (night ? 0.45 : 0.05);
  layer(0.08, () => { sky({ horizon: gy - 80, stars: night, seed: o.seed }); if (night) orbSafe(o.moonX ?? 260, o.moonY ?? 140, 30, { crescent: true, light: false }, -600, gy - 260); else orbSafe(o.sunX ?? 760, 160, 40, { light: false, a: 0.5 }, -600, gy - 260); });
  layer(0.3, () => { const r = rng(5 + (o.seed || 0)); for (let x = -600; x < 1700; x += 90 + r() * 60) building(x, gy - 40, 80 + r() * 60, 260 + r() * 300, { sil: g.far, lit: lit * 0.8, win: 14, seed: Math.round(x) }); });
  layer(0.6, () => { const r = rng(8 + (o.seed || 0)); for (let x = -500; x < 1600; x += 250 + r() * 40) building(x, gy - 10, 220 + r() * 30, 300 + r() * 160, { sil: g.back, lit, win: 30, roof: r() < 0.6 ? 70 : 0, seed: Math.round(x) + 7 }); });
  layer(1, () => {
    floorPlane(gy, { horizon: gy - 170, rows: true, gap: 120 });
    ctx.save(); ctx.strokeStyle = PAL.g2; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(-900, gy + 90); ctx.lineTo(2000, gy + 90); ctx.stroke(); ctx.restore();   // kerb
    let first = true;
    for (const lp of lamps) { const on = valAt(lp.on, L, 1), b = lampPost(lp.x, gy, lp.h ?? 470, on, { color: g.light });
      if (on > 0.05) { beam(b.x, b.y, gy, 380, on); pool(b.x, gy, 360, on); lightAt(b.x, b.y, { r: first ? 420 : 300, a: on * (first ? 1 : 0.8) }); first = false; } }
    if (first) lightAt(o.sunX ?? 760, -200, { r: 700, a: night ? 0.3 : 0.6 });   // no lamp on: the sky is the light
    if (o.props !== false) { bench(o.benchX ?? 260, gy); busStop(o.stopX ?? 560, gy); bin(o.binX ?? 900, gy); }
    if (subject) subject(gy);
  });
  if (o.front !== false) frontLayer((v) => { const y = v.y1 - 40; ctx.save(); ctx.strokeStyle = mixHex(LOOK.g.back, '#000000', 0.2); ctx.lineWidth = 12; ctx.beginPath(); ctx.moveTo(v.x1 - 420, y - 90); ctx.lineTo(v.x1 + 40, y - 90); for (let x = v.x1 - 400; x < v.x1 + 40; x += 64) { ctx.moveTo(x, y - 90); ctx.lineTo(x, y + 60); } ctx.stroke(); ctx.restore(); });
  if (o.air !== false) layer(1, () => air(o.air || (night ? 'fog' : 'dust'), L, { y: gy }));
};

PLACE.park = (L, o = {}, subject) => {
  const gy = o.gy ?? 800, g = LOOK.g, night = isNight(), sun = o.sun || { x: 700, y: 260, r: night ? 30 : 44 };
  layer(0.08, () => { sky({ horizon: gy - 60, stars: night, seed: o.seed }); orbSafe(sun.x, sun.y, sun.r, { crescent: night, a: 0.8 }, -600, gy - 240); });
  layer(0.3, () => ridge(gy - 170, 170, mixHex(g.far, g.sky[2], 0.25), { f: 0.3, seed: 11 + (o.seed || 0), peaks: true, step: 120, y1: gy + 300 }));
  layer(0.55, () => { ridge(gy - 70, 60, g.back, { f: 0.55, seed: 21 + (o.seed || 0), y1: gy + 300 }); for (const [tx, th] of [[-80, 150], [120, 120], [860, 140], [1080, 120]]) tree(tx, gy - 50, th, { sil: g.back }); });
  layer(1, () => {
    floorPlane(gy, { horizon: gy - 140, seams: 0 });
    ctx.save(); ctx.fillStyle = rgba(g.light, 0.07); ctx.beginPath(); ctx.moveTo(470, gy); ctx.lineTo(540, gy); ctx.lineTo(820, gy + 400); ctx.lineTo(160, gy + 400); ctx.closePath(); ctx.fill(); ctx.restore();   // a path
    ctx.save(); ctx.fillStyle = mixHex(g.sky[1], '#000000', 0.3); ctx.strokeStyle = rgba(g.light, 0.35); ctx.lineWidth = 4; ctx.beginPath(); ctx.ellipse(o.pondX ?? 860, gy + 60, 170, 30, 0, 0, TAU); ctx.fill(); ctx.stroke();
      for (let i = 0; i < 3; i++) { const u = (L * 0.5 + i / 3) % 1; ctx.globalAlpha = GA * (1 - u) * 0.6; ctx.beginPath(); ctx.ellipse(o.pondX ?? 860, gy + 60, 30 + 120 * u, 6 + 20 * u, 0, 0, TAU); ctx.stroke(); } ctx.restore();   // pond ripples
    if (night) { const b = lampPost(o.lampX ?? 640, gy, 470, 1, { color: g.light }); beam(b.x, b.y, gy, 380, 1); pool(b.x, gy, 360, 1); lightAt(b.x, b.y, { r: 420, a: 0.9 }); }
    pool(sun.x, gy, 600, 0.4);
    if (o.props !== false) { tree(o.treeX ?? 130, gy, 420); bench(o.benchX ?? 420, gy); rock(o.rockX ?? 990, gy, 110); fence(-330, -40, gy, 80); }
    if (subject) subject(gy);
  });
  if (o.front !== false) frontLayer((v) => frontGrass(v));
  if (o.air !== false) layer(1, () => air(o.air || (night ? 'embers' : 'dust'), L, { y: gy }));
};

PLACE.school = (L, o = {}, subject) => {
  const gy = o.gy ?? 800, g = LOOK.g;
  layer(0.6, () => {
    const v = viewBox(0.6), gr = ctx.createLinearGradient(0, v.y0, 0, gy); gr.addColorStop(0, mixHex(g.back, '#000000', 0.25)); gr.addColorStop(1, g.back);
    ctx.fillStyle = gr; ctx.fillRect(v.x0 - 300, v.y0 - 300, v.x1 - v.x0 + 600, gy + 300 - v.y0);
    ctx.save(); ctx.fillStyle = mixHex(g.back, '#000000', 0.35); ctx.fillRect(v.x0 - 300, gy - 190, v.x1 - v.x0 + 600, 190); ctx.strokeStyle = PAL.g2; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(v.x0 - 300, gy - 190); ctx.lineTo(v.x1 + 300, gy - 190); ctx.stroke(); ctx.restore();   // dado panel
    chalkboard(o.boardX ?? 180, gy - 600, 460, 290, L); clockSafe(o.boardX != null ? o.boardX + 520 : 700, gy - 560, 34, gy - 680, gy - 330);
    for (const wx of [800, 1020]) windowFrame(wx, gy - 620, 170, 330, { outside: () => { orbSafe(wx + 120, gy - 560, 22, { light: false, crescent: isNight() }, gy - 595, gy - 420); tree(wx + 60, gy - 290, 160, { sil: g.far }); } });
    for (let i = 0; i < 4; i++) { const hx = -200 + i * 70; ctx.save(); pstyle(5); ctx.beginPath(); ctx.moveTo(hx, gy - 420); ctx.lineTo(hx, gy - 400); ctx.quadraticCurveTo(hx, gy - 385, hx + 14, gy - 390); ctx.stroke(); ctx.restore(); }   // coat hooks
  });
  layer(1, () => {
    floorPlane(gy, { horizon: gy - 220, gap: 100, seams: 0.08, rows: true });
    { ctx.save(); ctx.globalCompositeOperation = 'lighter'; const gr = ctx.createLinearGradient(0, gy - 300, 0, gy + 160); gr.addColorStop(0, rgba(g.glow, 0.16)); gr.addColorStop(1, rgba(g.glow, 0.02));
      ctx.fillStyle = gr; ctx.beginPath(); ctx.moveTo(800, gy - 300); ctx.lineTo(1000, gy - 300); ctx.lineTo(700, gy + 160); ctx.lineTo(380, gy + 160); ctx.closePath(); ctx.fill(); ctx.restore(); }
    lightAt(900, gy - 470, { r: 520, a: 0.75 });   // the windows are the light
    if (o.props !== false) { for (const dx of o.desks || [120, 560]) { table(dx, gy, 160, 100); chair(dx - 110, gy, 1); } }
    if (subject) subject(gy);
  });
  if (o.front !== false) frontLayer((v) => { ctx.save(); pstyle(9); ctx.fillStyle = mixHex(propFill(), '#000000', 0.4); rrect(v.x0 - 60, v.y1 - 150, 360, 40, 10); ctx.fill(); ctx.stroke(); ctx.beginPath(); ctx.moveTo(v.x0 + 40, v.y1 - 110); ctx.lineTo(v.x0 + 40, v.y1 + 40); ctx.moveTo(v.x0 + 260, v.y1 - 110); ctx.lineTo(v.x0 + 260, v.y1 + 40); ctx.stroke(); ctx.restore(); });   // a desk corner in front
  if (o.air !== false) layer(1, () => air(o.air || 'dust', L, { y: gy }));
};

PLACE.yard = (L, o = {}, subject) => {
  const gy = o.gy ?? 800, g = LOOK.g, on = valAt(o.lamp, L, 1);
  layer(0.08, () => { sky({ horizon: gy - 60, stars: true, seed: (o.seed || 0) + 3 }); orbSafe(o.moonX ?? 760, o.moonY ?? 200, 56, { light: false }, -600, gy - 320); });
  layer(0.3, () => { ridge(gy - 110, 90, g.far, { f: 0.3, seed: 31, y1: gy + 300 }); for (const [tx, th] of [[60, 200], [980, 230]]) tree(tx, gy - 90, th, { sil: g.far }); });
  layer(0.7, () => {   // the house side: wall, lit window, roof edge, the door with a porch lamp, steps
    ctx.save(); const hx = o.houseX ?? -120, hw = 560; ctx.fillStyle = mixHex(g.back, '#000000', 0.2); ctx.strokeStyle = PAL.g2; ctx.lineWidth = 7;
    ctx.beginPath(); ctx.rect(hx, gy - 520, hw, 520); ctx.fill(); ctx.stroke(); ctx.beginPath(); ctx.moveTo(hx - 40, gy - 520); ctx.lineTo(hx + hw / 2, gy - 720); ctx.lineTo(hx + hw + 40, gy - 520); ctx.closePath(); ctx.fill(); ctx.stroke();
    for (let j = 0; j < 6; j++) { ctx.strokeStyle = rgba(g.light, 0.05); ctx.beginPath(); ctx.moveTo(hx, gy - 80 * j); ctx.lineTo(hx + hw, gy - 80 * j); ctx.stroke(); }   // boards
    const lw = valAt(o.windowLit, L, 1); ctx.fillStyle = lw > 0.05 ? mixHex('#3a2a10', '#ffcf6a', 0.75 * lw) : mixHex(g.back, '#000000', 0.5); ctx.fillRect(hx + 70, gy - 420, 150, 170); ctx.strokeStyle = PAL.g1; ctx.lineWidth = 7; ctx.strokeRect(hx + 70, gy - 420, 150, 170);
    ctx.beginPath(); ctx.moveTo(hx + 145, gy - 420); ctx.lineTo(hx + 145, gy - 250); ctx.moveTo(hx + 70, gy - 335); ctx.lineTo(hx + 220, gy - 335); ctx.stroke();
    ctx.restore(); doorway(hx + 400, gy - 40, valAt(o.door, L, 0), valAt(o.doorLight, L, 0));
    ctx.save(); pstyle(7); rrect(hx + 300, gy - 44, 200, 22, 4); ctx.fill(); ctx.stroke(); rrect(hx + 280, gy - 22, 240, 22, 4); ctx.fill(); ctx.stroke(); ctx.restore();   // steps
    const lx = hx + 510, ly = gy - 330; ctx.save(); pstyle(5); ctx.fillStyle = mixHex(propFill(), g.light, on); rrect(lx - 14, ly - 20, 28, 40, 6); ctx.fill(); ctx.stroke(); ctx.restore();
    if (on > 0.05) { pool(lx, gy, 300, on * 0.8); lightAt(lx, ly, { r: 360, a: on * 0.9 }); } else lightAt(o.moonX ?? 760, o.moonY ?? 200, { r: 600, a: 0.4 });
    if (lw > 0.05) lightAt(hx + 145, gy - 335, { r: 220, a: lw * 0.5, color: '#ffb04a' });
  });
  layer(1, () => { floorPlane(gy, { horizon: gy - 150, seams: 0 }); fence(o.fenceX0 ?? 560, o.fenceX1 ?? 1250, gy, 110); if (o.props !== false) rock(o.rockX ?? 840, gy, 90); if (subject) subject(gy); });
  if (o.front !== false) frontLayer((v) => frontGrass(v));
  if (o.air !== false) layer(1, () => air(o.air || 'embers', L, { y: gy, n: 26 }));   // fireflies
};

PLACE.bus = (L, o = {}, subject) => {
  const gy = o.gy ?? 800, g = LOOK.g, sp = o.speed ?? 420, bob = 2.5 * Math.sin(L * 17) * (o.still ? 0 : 1);
  layer(0.6, () => {   // the bus side wall with a row of windows; the town slides past outside (its own parallax inside the glass)
    const v = viewBox(0.6); ctx.fillStyle = mixHex(g.back, '#000000', 0.15); ctx.fillRect(v.x0 - 300, v.y0 - 300, v.x1 - v.x0 + 600, gy + 300 - v.y0);
    for (let i = -3; i < 7; i++) { const wx = i * 260, wy = gy - 560, ww = 220, wh = 260;
      ctx.save(); ctx.beginPath(); ctx.rect(wx, wy, ww, wh); ctx.clip(); const gr = ctx.createLinearGradient(0, wy, 0, wy + wh); gr.addColorStop(0, g.sky[1]); gr.addColorStop(1, g.sky[2]); ctx.fillStyle = gr; ctx.fillRect(wx, wy, ww, wh);
      const off = (L * sp) % 2000; for (let k = -2; k < 14; k++) { const bx = k * 150 - off * 0.35; const r = rng(k * 7 + 3); building(((bx % 2100) + 2100) % 2100 - 600, wy + wh, 110 + r() * 40, 120 + r() * 130, { sil: g.far, lit: isNight() ? 0.5 : 0.05, win: 12, seed: k }); }
      for (let k = -2; k < 8; k++) { const px = ((k * 330 - off) % 2310 + 2310) % 2310 - 600; ctx.strokeStyle = mixHex(g.back, '#000000', 0.4); ctx.lineWidth = 12; ctx.beginPath(); ctx.moveTo(px, wy + wh); ctx.lineTo(px, wy + 40); ctx.stroke();
        if (isNight()) { ctx.fillStyle = rgba(g.light, 0.8); ctx.beginPath(); ctx.arc(px + 20, wy + 46, 9, 0, TAU); ctx.fill(); } }   // lamp posts whip past
      ctx.restore(); ctx.save(); pstyle(9); ctx.fillStyle = 'transparent'; rrect(wx, wy, ww, wh, 18); ctx.stroke(); ctx.restore(); }
    ctx.save(); ctx.strokeStyle = PAL.g2; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(v.x0 - 300, gy - 250); ctx.lineTo(v.x1 + 300, gy - 250); ctx.stroke(); ctx.restore();
  });
  layer(1, () => {
    ctx.save(); ctx.translate(0, bob);
    floorPlane(gy, { horizon: gy - 200, rows: true, gap: 110, seams: 0.06 });
    ctx.save(); ctx.strokeStyle = PAL.g1; ctx.lineWidth = 9; ctx.beginPath(); ctx.moveTo(-800, gy - 640); ctx.lineTo(1900, gy - 640); ctx.stroke();   // handrail
    for (let i = -3; i < 9; i++) { const sx = i * 140 + 40, sw = 6 * Math.sin(L * 2.2 + i) + (o.brake ? 14 * Math.sin(seg(L, o.brake, o.brake + 0.6) * Math.PI) : 0); ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(sx, gy - 640); ctx.lineTo(sx + sw, gy - 560); ctx.stroke(); ctx.beginPath(); ctx.ellipse(sx + sw, gy - 545, 12, 16, 0, 0, TAU); ctx.stroke(); }   // hanging straps sway
    ctx.lineWidth = 10; for (const px of o.poles || [80, 940]) { ctx.beginPath(); ctx.moveTo(px, gy - 700); ctx.lineTo(px, gy); ctx.stroke(); } ctx.restore();
    lightAt(500, gy - 720, { r: 620, a: 0.75 }); beam(500, gy - 720, gy, 800, 0.5);
    if (o.props !== false) for (const sx of o.seats || [240, 520, 800]) seat(sx, gy, -1, o.seat ?? 58);
    if (subject) subject(gy);
    ctx.restore();
  });
  if (o.front !== false) frontLayer((v) => { ctx.save(); pstyle(12); ctx.beginPath(); ctx.moveTo(v.x0 + 70, v.y0 - 50); ctx.lineTo(v.x0 + 70, v.y1 + 50); ctx.stroke(); ctx.restore(); });   // a pole right in front of the lens
  if (o.air !== false) layer(1, () => air(o.air || 'dust', L, { y: gy }));
};

PLACE.shop = (L, o = {}, subject) => {
  const gy = o.gy ?? 800, g = LOOK.g;
  layer(0.6, () => {
    const v = viewBox(0.6); ctx.fillStyle = mixHex(g.back, '#000000', 0.1); ctx.fillRect(v.x0 - 300, v.y0 - 300, v.x1 - v.x0 + 600, gy + 300 - v.y0);
    for (const [y, s] of [[gy - 440, 1], [gy - 300, 2], [gy - 580, 3]]) shopShelf(260, y, 420, s);
    windowFrame(640, gy - 600, 330, 340, { outside: () => { for (let i = 0; i < 4; i++) building(660 + i * 80, gy - 260, 70, 140 + (i % 2) * 70, { sil: g.far, lit: isNight() ? 0.5 : 0.05, win: 12 }); } });
    text('OPEN', 805, gy - 540, { size: 52, weight: 800, clampX: false });
  });
  layer(1, () => {
    floorPlane(gy, { horizon: gy - 220, gap: 90, seams: 0.07, rows: true });
    for (const [lx, a] of [[260, 1], [640, 0.7]]) { const b = pendantSafe(lx, 260, 1); beam(b.x, b.y, gy, 420, 0.8 * a); lightAt(b.x, b.y, { r: 420, a }); }
    ctx.save(); pstyle(8); rrect(o.counterX ?? 700, gy - 170, 360, 170, 8); ctx.fill(); ctx.stroke(); rrect((o.counterX ?? 700) + 220, gy - 250, 100, 80, 8); ctx.fill(); ctx.stroke(); ctx.restore();   // counter + till
    if (subject) subject(gy);
  });
  if (o.front !== false) frontLayer((v) => { ctx.save(); pstyle(9); ctx.fillStyle = mixHex(propFill(), '#000000', 0.4); rrect(v.x0 - 80, v.y1 - 210, 230, 300, 20); ctx.fill(); ctx.stroke(); ctx.restore(); });   // a crate in front
  if (o.air !== false) layer(1, () => air(o.air || 'dust', L, { y: gy }));
};
const PLACES = Object.keys(PLACE);
