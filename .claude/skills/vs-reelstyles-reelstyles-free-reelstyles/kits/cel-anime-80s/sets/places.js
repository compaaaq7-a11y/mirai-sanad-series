// =====================================================================
//  sets/places.js: the STORY PLACES of the cel-anime-80s look. Six painted sets, each with 3-5 depth layers that slide at their
//  own speed when the camera moves (parallax), in four times of day. Load after sets/city.js (uses neonSign, rain, ripples).
//
//    PLACE.street   neon shopping street: airbrushed towers (far) · shopfront row with awnings + neon (mid) · WET road with the row
//                   mirrored in it, sign streaks and ripples (ground) · lamp posts (near)
//    PLACE.home     apartment at night: city through the big window (far, its own parallax) · wall, shelves of tapes, clock, CRT TV,
//                   lamp (mid) · sofa + low table (subject plane) · waxed floor with the window's reflection · curtain (near)
//    PLACE.park     riverside park: skyline across the river (far) · river with the skyline's reflection (mid) · trees + railing ·
//                   path, bench, lamp · grass tufts (near)
//    PLACE.school   school at morning: hills + town (far) · school building with clock (mid) · fence + gate · yard · tree (near)
//    PLACE.shop     noodle stall inside: back shelves + menu boards (far wall) · red paper lanterns (mid) · counter, stools, steaming
//                   pot (subject plane) · noren curtain (near)
//    PLACE.bridge   footbridge over the expressway at night: towers + searchlights (far) · rivers of car lights below (mid) ·
//                   rail + lamps · wet deck (ground)
//    TOD          time-of-day light: night · dusk · day · dawn (sky, haze, window lights, rim, wash). shot.time picks one.
//    paintBuilding(g, x, base, w, h, T, rnd, o)   one airbrushed building plate: gradient body + side face + sky rim + haze,
//                   irregular lit windows (runs, strips, dark gaps) with a glow, roof tanks + antennas. Use it for any new city.
//  Plates are painted ONCE per place + time (seeded) and cached; live things (neon, rain, ripples, cars, steam) move every frame.
//  World units: the ground line is y 1500; a wide camera shows about x 0-1080, y -140-1780. Keep the cast between x 150 and 930.
// =====================================================================
const GY = 1500;
const TOD = {
  night: { sky: [[0, '#06051a'], [0.45, '#1a0f4a'], [0.78, '#3d1a74'], [1, '#8a2a8e']], fog: '#4a2280', body: ['#2a1c66', '#140c38'], lit: 0.42, rim: PAL.cyan, win: [PAL.gold, PAL.gold, '#9fe9ff', PAL.pink], stars: 1, wash: 'rgba(16,8,60,0.16)', ground: ['#1c1244', '#0a0620'], wet: 1 },
  dusk: { sky: [[0, '#1a1450'], [0.35, '#5b2bb8'], [0.65, '#d1488f'], [0.86, '#ff9a6a'], [1, '#ffd08a']], fog: '#e07898', body: ['#4a2a7e', '#22104a'], lit: 0.3, rim: PAL.coral, win: [PAL.gold, '#ffe2a0', PAL.pink], sun: '#ffcf7a', wash: 'rgba(120,40,90,0.08)', ground: ['#3a1e5a', '#140a2a'], wet: 0.8 },
  day: { sky: [[0, '#2e6ad0'], [0.5, '#6aa8f0'], [0.85, '#bfe4ff'], [1, '#fff0dc']], fog: '#cfe4ff', body: ['#9a9ad8', '#5a5aa0'], lit: 0.04, rim: '#fff1d6', win: ['#cfeaff', '#ffffff'], clouds: 1, wash: null, ground: ['#b89a8a', '#7a5a6a'], wet: 0 },
  dawn: { sky: [[0, '#2a2a78'], [0.4, '#7a5ac8'], [0.75, '#ff9ab0'], [1, '#ffe0b0']], fog: '#f0a8c0', body: ['#6a4a9a', '#34205e'], lit: 0.14, rim: PAL.gold, win: [PAL.gold, '#ffe2a0'], sun: '#fff0c0', clouds: 1, wash: 'rgba(255,140,160,0.06)', ground: ['#6a4a7a', '#2a1a40'], wet: 0.5 },
};
const PLATES = {};
const mkPlate = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
function hexA(hex, a) { const n = parseInt(hex.slice(1), 16); return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`; }

// ---- one airbrushed building (the 80s background painter's plate): never a flat block with a square window grid
function paintBuilding(g, x, base, w, h, T, r, o = {}) {
  const top = base - h, side = Math.max(8, w * 0.14);
  const bg = g.createLinearGradient(0, top, 0, base); bg.addColorStop(0, o.light || T.body[0]); bg.addColorStop(1, o.dark || T.body[1]);
  g.fillStyle = bg; g.fillRect(x, top, w, h + 400);
  g.fillStyle = 'rgba(6,2,20,0.35)'; g.beginPath(); g.moveTo(x, top); g.lineTo(x - side, top + side * 0.7); g.lineTo(x - side, base + 400); g.lineTo(x, base + 400); g.fill();   // side face
  // airbrushed sky rim on the lit edge + roof line
  g.save(); g.filter = 'blur(3px)'; g.fillStyle = hexA(T.rim, 0.55); g.fillRect(x + w - 6, top, 6, h * 0.8); g.fillRect(x, top - 2, w, 5); g.restore();
  // irregular windows: per floor, runs of lit windows with gaps; some buildings have ribbon strips instead
  const fh = 18 + Math.floor(r() * 14), ww = 8 + Math.floor(r() * 10), gap = ww + 5 + Math.floor(r() * 8), strips = r() < 0.3;
  for (let y = top + 18; y < base - 24; y += fh + 6) {
    let xx = x + 8 + r() * 6;
    while (xx < x + w - ww - 6) {
      const run = 1 + Math.floor(r() * 5), on = r() < T.lit * (o.litK || 1) * 1.6, col = T.win[Math.floor(r() * T.win.length)];
      for (let k = 0; k < run && xx < x + w - ww - 6; k++, xx += gap) {
        if (strips) continue;
        if (on) { g.save(); g.shadowColor = col; g.shadowBlur = 10; g.fillStyle = col; g.globalAlpha = 0.65 + r() * 0.35; g.fillRect(xx, y, ww, fh); g.restore(); if (r() < 0.3) { g.fillStyle = 'rgba(40,10,60,0.5)'; g.fillRect(xx, y + fh * 0.45, ww, fh * 0.55); } }
        else { g.fillStyle = 'rgba(10,6,34,0.55)'; g.fillRect(xx, y, ww, fh); g.fillStyle = hexA(T.rim, 0.12); g.fillRect(xx, y, ww * 0.4, fh); }
      }
      if (strips) { const sw = Math.min(x + w - 6 - xx, gap * run); if (r() < T.lit * 1.7) { g.save(); g.shadowColor = T.win[0]; g.shadowBlur = 12; g.fillStyle = T.win[0]; g.globalAlpha = 0.7; g.fillRect(xx, y + fh * 0.3, sw, fh * 0.45); g.restore(); } xx += sw; }
      xx += gap * (1 + Math.floor(r() * 2));
    }
  }
  // roof furniture
  if (r() < 0.5) { const tx = x + w * (0.2 + r() * 0.5), tw = 18 + r() * 16; g.fillStyle = o.dark || T.body[1]; g.fillRect(tx, top - 30, tw, 30); g.fillRect(tx + 2, top - 6, 3, 8); g.fillRect(tx + tw - 5, top - 6, 3, 8); g.beginPath(); g.ellipse(tx + tw / 2, top - 30, tw / 2, 5, 0, 0, TAU); g.fill(); }
  if (r() < 0.6) { const ax = x + w * (0.3 + r() * 0.5), ah = 40 + r() * 90; g.fillStyle = o.dark || T.body[1]; g.fillRect(ax, top - ah, 3, ah); g.save(); g.shadowColor = '#ff3050'; g.shadowBlur = 14; g.fillStyle = '#ff5070'; g.beginPath(); g.arc(ax + 1.5, top - ah, 4, 0, TAU); g.fill(); g.restore(); }
}
function paintSky(g, w, h, T, r, horizon) {
  const sg = g.createLinearGradient(0, 0, 0, horizon); T.sky.forEach(([o, c]) => sg.addColorStop(o, c)); g.fillStyle = sg; g.fillRect(0, 0, w, h);
  if (T.stars) for (let i = 0; i < 140; i++) { g.fillStyle = `rgba(255,240,255,${0.3 + r() * 0.6})`; const s = r() < 0.1 ? 3 : 1.6; g.fillRect(r() * w, r() * horizon * 0.6, s, s); }
  if (T.sun) { const sx = w * 0.62, sy = horizon * 0.86; const gg = g.createRadialGradient(sx, sy, 0, sx, sy, 320); gg.addColorStop(0, hexA(T.sun, 0.9)); gg.addColorStop(0.25, hexA(T.sun, 0.5)); gg.addColorStop(1, hexA(T.sun, 0)); g.fillStyle = gg; g.fillRect(0, 0, w, h);
    g.fillStyle = T.sun; g.beginPath(); g.arc(sx, sy, 70, 0, TAU); g.fill(); g.fillStyle = hexA(T.sky[1][1], 0.35); for (let i = 0; i < 4; i++) g.fillRect(sx - 80, sy + 10 + i * 16, 160, 5 + i); }
  for (let i = 0; i < (T.clouds ? 10 : 6); i++) {   // airbrushed cloud banks with lit undersides
    const cx = r() * w, cy = horizon * (0.15 + r() * 0.55), rw = 200 + r() * 300;
    g.save(); g.translate(cx, cy); g.scale(1, 0.26); const cg = g.createRadialGradient(0, 0, 0, 0, 0, rw);
    cg.addColorStop(0, T.clouds ? 'rgba(255,250,255,0.75)' : 'rgba(255,120,190,0.32)'); cg.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = cg; g.fillRect(-rw, -rw, rw * 2, rw * 2); g.restore();
  }
}
function haze(g, w, y0, y1, T, a = 0.75) { const hg = g.createLinearGradient(0, y0, 0, y1); hg.addColorStop(0, hexA(T.fog, 0)); hg.addColorStop(1, hexA(T.fog, a)); g.fillStyle = hg; g.fillRect(0, y0, w, y1 - y0); }

// far skyline plate (world x -700..1780, y -500..1500), painted at half resolution: airbrushed towers in two hazy rows
const FARW = 2480, FARH = 2000, FX0 = -700, FY0 = -500;
function skylinePlate(T, seed, horizon = 1250) {
  const key = 'sky' + seed + T.sky[0][1]; if (PLATES[key]) return PLATES[key];
  const k = 0.5, cv = mkPlate(FARW * k, FARH * k), g = cv.getContext('2d'), r = RNG(seed); g.scale(k, k);
  const hz = horizon - FY0; paintSky(g, FARW, FARH, T, r, hz);
  for (let row = 0; row < 2; row++) {
    let x = -40; const base = hz + 40 + row * 60;
    while (x < FARW) { const w = 70 + r() * 150, h = (row ? 220 : 380) + r() * (row ? 320 : 520); paintBuilding(g, x, base, w, h, T, r, row ? {} : { light: hexA(T.fog, 0.9), dark: T.body[0], litK: 0.6 }); x += w + 4 + r() * 30; }
    haze(g, FARW, base - (row ? 360 : 600), base + 20, T, row ? 0.55 : 0.8);
  }
  g.fillStyle = T.body[1]; g.fillRect(0, hz + 150, FARW, FARH);
  return (PLATES[key] = cv);
}
function drawFar(T, seed, horizon) { ctx.drawImage(skylinePlate(T, seed, horizon), FX0, FY0, FARW, FARH); }

// ---- the camera layers (engine/story.js sets CAMV = { x, y, z, sx, sy, blur }): p = depth (0 sky .. 1 subject plane .. 1.4 near)
let CAMV = { x: 540, y: 820, z: 1, sx: 0, sy: 0, blur: 0 };
function layer(p, fn) {
  const c = ctx, zl = 1 + (CAMV.z - 1) * p, cx = 540 + (CAMV.x - 540) * p, cy = 820 + (CAMV.y - 820) * p;
  c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.translate(W / 2 + CAMV.sx * p, H / 2 + CAMV.sy * p); c.scale(zl, zl); c.translate(-cx, -cy);
  const b = CAMV.blur ? CAMV.blur * Math.abs(1 - p) : 0; if (b > 0.5) c.filter = `blur(${b.toFixed(1)}px)`;
  try { fn(c); } finally { c.restore(); }
}
function skyFill(T) { const c = ctx; c.save(); c.setTransform(1, 0, 0, 1, 0, 0); const sg = c.createLinearGradient(0, 0, 0, H * 0.7); T.sky.forEach(([o, col]) => sg.addColorStop(o, col)); c.fillStyle = sg; c.fillRect(0, 0, W, H); c.restore(); }
// a wet floor: the given plate drawn mirrored under the line, blurred, plus live light streaks + ripples
function wetMirror(drawRow, y, T, k = 1) {
  const c = ctx; c.save(); c.globalAlpha = 0.62 * (T.wet || 0.3) * k + 0.12; c.translate(0, 2 * y); c.scale(1, -1); c.filter = 'blur(4px)'; drawRow(); c.restore();
}
function streak(x, y, len, col, a, L, w = 26) {   // a sign or lamp's long wobbling reflection on wet ground
  const c = ctx; c.save(); c.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 9; i++) { const yy = y + i * len / 9, wob = Math.sin(L * 5 + i * 1.7 + x) * 6; const gr = c.createLinearGradient(0, yy, 0, yy + len / 9); c.globalAlpha = a * (1 - i / 10);
    c.fillStyle = col; c.fillRect(x - w / 2 + wob, yy, w * (1 - i * 0.05), len / 9 - 4); }
  c.restore();
}
function lampPost(x, y, h, T, L, on = 1) {   // a street lamp on the ground: pole, head, glow cone, pool of light
  const c = ctx;
  cel(limb([[x, y], [x, y - h], [x + 34, y - h - 18]], 14, 10), { fill: '#3a2a6e', sh: '#1a1040', hi: '#7a6ad0', line: '#0b0826', lw: 3, d: 4 });
  cel(ell(x + 44, y - h - 16, 30, 12), { fill: '#4a3a8e', sh: '#1a1040', line: '#0b0826', lw: 3, d: 4 });
  if (!on) return;
  const f = 0.9 + 0.1 * Math.sin(L * 37);
  c.save(); c.globalCompositeOperation = 'lighter'; const cone = c.createLinearGradient(0, y - h, 0, y); cone.addColorStop(0, 'rgba(255,214,140,0.35)'); cone.addColorStop(1, 'rgba(255,214,140,0.03)');
  c.fillStyle = cone; c.beginPath(); c.moveTo(x + 24, y - h - 8); c.lineTo(x + 64, y - h - 8); c.lineTo(x + 210, y); c.lineTo(x - 120, y); c.fill(); c.restore();
  glow(x + 44, y - h - 6, 90, 'rgba(255,220,150,1)', 0.8 * f); glow(x + 44, y + 4, 260, 'rgba(255,190,120,1)', 0.25 * f);
}
function grassTufts(y, x0, x1, col, sh, L, seed = 3) { const r = RNG(seed); for (let x = x0; x < x1; x += 60 + r() * 90) { const h = 40 + r() * 60, sw = Math.sin(L * 2 + x) * 6;
  cel(poly([[x - 26, y + 10], [x - 10 + sw, y - h], [x, y - h * 0.4], [x + 14 + sw, y - h * 1.15], [x + 18, y - h * 0.3], [x + 34 + sw, y - h * 0.7], [x + 30, y + 10]]), { fill: col, sh, hi: '#b8ff9a', line: '#0a2a1a', lw: 2.5, d: 6 }); } }
function tree(x, y, s, T, L, seed = 1) {   // a cel tree: trunk + three leaf masses with hard shadow crescents, swaying on twos
  const r = RNG(seed), sw = Math.sin(q12(L) * 1.4 + seed) * 6;
  cel(limb([[x, y], [x + 6, y - 180 * s], [x - 10, y - 300 * s]], 44 * s, 20 * s), { fill: '#4a2a4e', sh: '#24122a', hi: '#8a5a7e', line: '#140816', lw: 3, d: 6 });
  const leaf = T === TOD.day ? ['#3aa86a', '#1e6a4a', '#9ae8a0'] : T === TOD.night ? ['#1e3a6a', '#0e1a3a', '#4a7ad0'] : ['#5a3a8a', '#2a1a4a', '#d08ac0'];
  for (const [dx, dy, rr] of [[-90, -330, 120], [80, -350, 130], [-5, -450, 140]]) cel(smooth([...Array(9)].map((_, i) => { const a = i / 9 * TAU; return [x + dx * s + sw + Math.cos(a) * rr * s * (0.8 + r() * 0.3), y + dy * s + Math.sin(a) * rr * s * 0.8 * (0.8 + r() * 0.3)]; })), { fill: leaf[0], sh: leaf[1], hi: leaf[2], line: '#0a1a2a', lw: 3, d: 18 * s });
}
function bench(x, y) { const wood = { fill: '#a8642a', sh: '#6a3612', hi: '#e0a060', line: '#3a1a06', lw: 3, d: 4 };
  for (const lx of [x - 120, x + 110]) cel(poly([[lx, y], [lx + 10, y], [lx + 10, y - 62], [lx, y - 62]]), { fill: '#3a2a6e', sh: '#1a1040', line: '#0b0826', lw: 3, d: 3 });
  cel(poly([[x - 150, y - 70], [x + 150, y - 70], [x + 150, y - 56], [x - 150, y - 56]]), wood); for (let i = 0; i < 2; i++) cel(poly([[x - 150, y - 120 - i * 34], [x + 150, y - 120 - i * 34], [x + 150, y - 104 - i * 34], [x - 150, y - 104 - i * 34]]), wood); }

// ======================= the six places =======================
// each: PLACE[name](L, o, subject, T) draws back to front and calls subject(groundY) on the subject plane
const STREET_SIGNS = [{ t: 'NOODLE', x: 170, y: 760, c: PAL.gold }, { t: 'VIDEO', x: 760, y: 720, c: PAL.cyan }, { t: 'RADIO', x: 1380, y: 760, c: '#b58cff' }, { t: 'ARCADE', x: -420, y: 730, c: PAL.magenta }];
function streetRow(T) {   // the shopfront row (mid plane): building fronts with lit shop windows and striped awnings, painted once
  const key = 'row' + T.sky[0][1]; if (PLATES[key]) return PLATES[key];
  const cv = mkPlate(2600, 1200), g = cv.getContext('2d'), r = RNG(41); let x = 0;
  while (x < 2600) { const w = 230 + r() * 180; paintBuilding(g, x, 1060, w, 760 + r() * 260, T, r, { litK: 1.2 });
    const sg = g.createLinearGradient(0, 880, 0, 1060); sg.addColorStop(0, r() < 0.5 ? '#ffb85a' : '#7fd4ff'); sg.addColorStop(1, r() < 0.5 ? '#d84a88' : '#5a6ae8');
    g.save(); g.shadowColor = '#ffb85a'; g.shadowBlur = 30; g.fillStyle = sg; g.fillRect(x + 22, 890, w - 44, 170); g.restore();
    g.fillStyle = 'rgba(40,10,70,0.5)'; for (let i = 0; i < 2; i++) { const px = x + 50 + r() * (w - 110); g.beginPath(); g.ellipse(px, 980, 14, 17, 0, 0, TAU); g.fill(); g.fillRect(px - 18, 995, 36, 65); }
    for (let sx = x + 12; sx < x + w - 12; sx += 30) { g.fillStyle = ((sx - x) / 30 | 0) % 2 ? PAL.cream : r() < 0.5 ? PAL.coral : PAL.teal; g.beginPath(); g.moveTo(sx, 840); g.lineTo(sx + 30, 840); g.lineTo(sx + 36, 885); g.lineTo(sx - 6, 885); g.fill(); }
    g.fillStyle = 'rgba(0,0,0,0.35)'; g.fillRect(x + 8, 885, w - 16, 6); x += w + 6; }
  haze(g, 2600, 600, 1060, T, 0.25);
  return (PLATES[key] = cv);
}
function rowMirror(T) {
  const key = 'rowm' + T.sky[0][1]; if (PLATES[key]) return PLATES[key];
  const cv = mkPlate(1300, 600), g = cv.getContext('2d'); g.filter = 'blur(6px) saturate(1.3)'; g.globalAlpha = 0.4 + 0.25 * T.wet;
  g.translate(0, 530); g.scale(0.5, -0.5); g.drawImage(streetRow(T), 0, 0); g.filter = 'none'; g.globalAlpha = 1; g.setTransform(1, 0, 0, 1, 0, 0);
  const dk = g.createLinearGradient(0, 0, 0, 280); dk.addColorStop(0, 'rgba(10,6,32,0.1)'); dk.addColorStop(1, 'rgba(10,6,32,0.6)'); g.fillStyle = dk; g.fillRect(0, 0, 1300, 600);
  return (PLATES[key] = cv);
}
const PLACE = {
  street(L, o, subject, T) {
    skyFill(T);
    layer(0.12, () => drawFar(T, 7, 1150));
    const row = streetRow(T), rowDraw = () => { ctx.drawImage(row, -900, 300, 2600, 1200); };
    layer(0.5, (c) => { rowDraw(); for (const s of STREET_SIGNS) neonSign(s, s.x, L); });
    layer(0.75, (c) => {   // wet road: the row mirrored, sign streaks, lane dashes, ripples
      const gg = c.createLinearGradient(0, 1360, 0, 2300); gg.addColorStop(0, T.ground[0]); gg.addColorStop(1, T.ground[1]); c.fillStyle = gg; c.fillRect(-1400, 1360, 4000, 1100);
      c.drawImage(rowMirror(T), -900, 1360, 2600, 1200);   // the row mirrored in the wet road: baked once per time of day (a live 12 px blur cost seconds a frame)
      const dk = c.createLinearGradient(0, 1360, 0, 1900); dk.addColorStop(0, 'rgba(10,6,32,0.1)'); dk.addColorStop(1, 'rgba(10,6,32,0.55)'); c.fillStyle = dk; c.fillRect(-1400, 1360, 4000, 1100);
      for (const s of STREET_SIGNS) streak(s.x, 1380, 560, s.c, 0.5 * (T.wet + 0.3), L, 120);
      c.fillStyle = 'rgba(255,220,240,0.35)'; c.fillRect(-1400, 1356, 4000, 5);
      for (let i = -6; i < 12; i++) { c.fillStyle = 'rgba(255,240,200,0.35)'; c.fillRect(i * 260 + 40, 1720, 130, 10); }
    });
    layer(1, () => { if (o.lamps !== false) for (const lx of o.lamps || [-60, 1060]) lampPost(lx, GY, 640, T, L); subject(GY); });
    layer(1, () => { if (T.wet) { ripples(L, GY + 40, GY + 400, 18, 300); } });
    if (o.rain !== false && T.wet) rain(L, 260, 0.32);
  },
  home(L, o, subject, T) {
    const lamp = o.lamp ?? 1;
    skyFill(T);
    layer(0.15, () => drawFar(T, 13, 1080));
    layer(0.7, (c) => {   // wall with a big window (cut out), shelves of tapes, a clock, a poster
      const wall = new Path2D(); wall.rect(-1200, -600, 3600, 2400); wall.rect(150, 420, 700, 640);
      const wg = c.createLinearGradient(0, -200, 0, 1500); wg.addColorStop(0, '#2a1a5a'); wg.addColorStop(0.6, '#4a2a6e'); wg.addColorStop(1, '#22123e'); c.fillStyle = wg; c.fill(wall, 'evenodd');
      c.save(); c.globalCompositeOperation = 'lighter'; c.globalAlpha = 0.5 * lamp; const lg = c.createRadialGradient(1080, 900, 0, 1080, 900, 900); lg.addColorStop(0, 'rgba(255,170,90,0.8)'); lg.addColorStop(1, 'rgba(255,170,90,0)'); c.fillStyle = lg; c.fillRect(-400, -200, 2600, 1800); c.restore();
      cel(poly([[140, 410], [860, 410], [860, 1070], [140, 1070], [140, 410], [150, 420], [150, 1060], [850, 1060], [850, 420], [150, 420]]), { fill: '#e8d8c0', sh: '#9a7aa0', line: '#3a2050', lw: 3, d: 6 });
      cel(poly([[140, 730], [860, 730], [860, 744], [140, 744]]), { fill: '#e8d8c0', sh: '#9a7aa0', line: '#3a2050', lw: 2, d: 3 });
      for (const [sx, sy] of [[-520, 620], [-520, 860], [1000, 560]]) { cel(poly([[sx, sy], [sx + 380, sy], [sx + 380, sy + 18], [sx, sy + 18]]), { fill: '#a8642a', sh: '#6a3612', hi: '#e0a060', line: '#3a1a06', lw: 3, d: 4 });
        const r = RNG(sx + sy); let bx = sx + 14; while (bx < sx + 350) { const bw = 18 + r() * 22, bh = 70 + r() * 70, col = [PAL.coral, PAL.teal, PAL.gold, '#b58cff', PAL.pink][Math.floor(r() * 5)];
          cel(poly([[bx, sy], [bx + bw, sy], [bx + bw, sy - bh], [bx, sy - bh]]), { fill: col, sh: '#2a1a4a', line: '#1a0a2a', lw: 2, d: 5 }); bx += bw + 3; } }
      const clk = [1180, 300]; cel(circ(clk[0], clk[1], 70), { fill: PAL.cream, sh: '#c0a0c8', line: '#3a2050', lw: 4, d: 8 }); c.strokeStyle = '#2a1040'; c.lineWidth = 6; c.lineCap = 'round';
      const a1 = L * 0.4, a2 = L * 4; c.beginPath(); c.moveTo(clk[0], clk[1]); c.lineTo(clk[0] + Math.sin(a1) * 36, clk[1] - Math.cos(a1) * 36); c.moveTo(clk[0], clk[1]); c.lineTo(clk[0] + Math.sin(a2) * 54, clk[1] - Math.cos(a2) * 54); c.stroke();
      cel(poly([[-430, 160], [-130, 160], [-130, 500], [-430, 500]]), { fill: '#ff8fc0', sh: '#c4508f', hi: '#ffe0ee', line: '#5a1a3a', lw: 3, d: 8, paint: (k) => { const g2 = k.createLinearGradient(0, 200, 0, 460); g2.addColorStop(0, '#5b2bb8'); g2.addColorStop(1, '#ff5a4e'); k.fillStyle = g2; k.fillRect(-400, 190, 240, 280); k.fillStyle = '#ffc65a'; k.beginPath(); k.arc(-280, 380, 60, Math.PI, 0); k.fill(); } });
    });
    layer(0.85, (c) => {   // the CRT on its stand and the floor lamp (light sources)
      cel(poly([[960, 1480], [1260, 1480], [1260, 1280], [960, 1280]]), { fill: '#5a3a2a', sh: '#2a160e', hi: '#9a6a4a', line: '#1a0a06', lw: 3, d: 6 });
      cel(smooth([[970, 1280], [1250, 1280], [1260, 1060], [960, 1060]]), { fill: '#3a3a5a', sh: '#1a1a30', hi: '#8a8ac0', line: '#0a0a1a', lw: 3, d: 8 });
      const tvc = ['#3ae6ff', '#ff4ea0', '#ffd27a'][Math.floor(L * 1.5) % 3]; c.fillStyle = tvc; c.globalAlpha = 0.8; c.beginPath(); c.roundRect(995, 1085, 230, 170, 22); c.fill(); c.globalAlpha = 1;
      glow(1110, 1170, 320, tvc, 0.45);
      cel(limb([[-180, 1480], [-180, 1000]], 12, 10), { fill: '#d8c070', sh: '#8a7030', line: '#3a2a06', lw: 3, d: 3 });
      cel(poly([[-260, 1000], [-100, 1000], [-140, 880], [-220, 880]]), { fill: '#ffe8b0', sh: '#d8a060', line: '#6a4010', lw: 3, d: 6 });
      if (lamp > 0.05) glow(-180, 960, 360, 'rgba(255,200,120,1)', 0.75 * lamp);
    });
    layer(1, (c) => {   // waxed floor with the window's reflection, the sofa and low table on the subject plane
      const fg = c.createLinearGradient(0, GY - 120, 0, 2400); fg.addColorStop(0, '#8a4a3a'); fg.addColorStop(1, '#3a1a20'); c.fillStyle = fg; c.fillRect(-1600, GY - 120, 4400, 1500);
      for (let i = -10; i < 20; i++) { c.fillStyle = 'rgba(30,10,20,0.35)'; c.beginPath(); c.moveTo(540 + i * 60, GY - 120); c.lineTo(540 + i * 160, 2400); c.lineTo(546 + i * 160, 2400); c.lineTo(543 + i * 60, GY - 120); c.fill(); }
      c.save(); c.globalCompositeOperation = 'lighter'; c.globalAlpha = 0.28; c.filter = 'blur(6px)'; c.fillStyle = '#9fd8ff'; c.fillRect(170, GY - 100, 660, 260); c.restore();
      cel(smooth([[-160, GY - 40], [-160, GY - 300], [-120, GY - 330], [180, GY - 330], [210, GY - 300], [210, GY - 40]]), { fill: '#3a8a9a', sh: '#1a4a5a', hi: '#8ae0e8', rim: PAL.gold, line: '#0a2a34', lw: 3, d: 14 });
      cel(poly([[-190, GY - 180], [240, GY - 180], [240, GY - 20], [-190, GY - 20]]), { fill: '#46a0b0', sh: '#1a4a5a', hi: '#9ae8f0', line: '#0a2a34', lw: 3, d: 10 });
      if (o.table !== false) { const tx = o.tableX ?? 780; cel(poly([[tx - 120, GY - 120], [tx + 120, GY - 120], [tx + 120, GY - 104], [tx - 120, GY - 104]]), { fill: '#c08050', sh: '#7a4420', hi: '#ffc080', line: '#3a1a06', lw: 3, d: 4 });
        for (const lx of [tx - 100, tx + 92]) cel(poly([[lx, GY - 104], [lx + 10, GY - 104], [lx + 10, GY - 30], [lx, GY - 30]]), { fill: '#7a4420', line: '#3a1a06', lw: 2, d: 2 });
        cel(ell(tx + 30, GY - 132, 34, 12), { fill: PAL.cream, sh: '#b0a0c8', line: '#3a2050', lw: 2, d: 3 }); }
      subject(GY - 30);
    });
    layer(1.35, (c) => { cel(smooth([[-260, -400], [40, -400], [-10, 600], [60, 1400], [-20, 2200], [-260, 2200]]), { fill: '#b84a7a', sh: '#6a1a4a', hi: '#ff9ac0', line: '#3a0a22', lw: 4, d: 18 }); });   // curtain at the left edge
  },
  park(L, o, subject, T) {
    skyFill(T);
    layer(0.1, () => drawFar(T, 21, 1000));
    layer(0.3, (c) => {   // the river: the skyline mirrored, cut into ripple bands
      const rg = c.createLinearGradient(0, 1040, 0, 1500); rg.addColorStop(0, T.body[0]); rg.addColorStop(1, T.ground[1]); c.fillStyle = rg; c.fillRect(-1400, 1040, 4000, 700);
      const pl = skylinePlate(T, 21, 1000); for (let i = 0; i < 16; i++) { const y = 1040 + i * 26, off = Math.sin(L * 1.6 + i) * 10;
        c.save(); c.beginPath(); c.rect(-1400, y, 4000, 22); c.clip(); c.globalAlpha = 0.6 - i * 0.025; c.translate(off, 2040); c.scale(1, -1); c.drawImage(pl, FX0, FY0, FARW, FARH); c.restore(); }
      c.save(); c.globalCompositeOperation = 'lighter'; c.fillStyle = 'rgba(255,230,200,0.5)'; for (let i = 0; i < 30; i++) { const r = RNG(i + 3); const x = mod(r() * 2400 - L * 30 * (1 + r()), 2400) - 700; c.fillRect(x, 1050 + r() * 380, 30 + r() * 60, 3); } c.restore();
    });
    layer(0.65, (c) => { for (const [x, s, sd] of [[-120, 1.2, 2], [330, 0.9, 5], [1220, 1.25, 9]]) tree(x, GY - 140, s, T, L, sd);
      c.strokeStyle = '#2a1a50'; c.lineWidth = 8; c.beginPath(); c.moveTo(-1400, GY - 200); c.lineTo(2600, GY - 200); c.moveTo(-1400, GY - 160); c.lineTo(2600, GY - 160); c.stroke(); for (let x = -1400; x < 2600; x += 90) { c.fillStyle = '#2a1a50'; c.fillRect(x, GY - 210, 9, 70); } });
    layer(1, (c) => { const gg = c.createLinearGradient(0, GY - 120, 0, 2300); gg.addColorStop(0, T === TOD.day ? '#7ac08a' : '#2a4a5a'); gg.addColorStop(1, '#0e1a2a'); c.fillStyle = gg; c.fillRect(-1600, GY - 140, 4400, 1500);
      c.fillStyle = T === TOD.day ? '#e8c8a0' : '#6a5a8a'; c.beginPath(); c.moveTo(-1600, GY - 60); c.lineTo(2800, GY - 60); c.lineTo(2800, GY + 140); c.lineTo(-1600, GY + 140); c.fill();
      if (o.bench !== false) bench(o.benchX ?? 300, GY - 10); if (o.lamp !== false) lampPost(o.lampX ?? 860, GY - 10, 620, T, L, T !== TOD.day); subject(GY - 10); });
    layer(1.3, () => grassTufts(GY + 160, -600, 1800, '#2a7a4a', '#14402a', L));
    if (T.stars) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; for (let i = 0; i < 14; i++) { const r = RNG(i + 50), x = 100 + r() * 880 + Math.sin(L * 1.3 + i) * 30, y = 900 + r() * 700 + Math.cos(L * 1.1 + i) * 20; glow(x, y, 16, 'rgba(220,255,140,1)', 0.6 + 0.4 * Math.sin(L * 5 + i)); } ctx.restore(); }   // fireflies
  },
  school(L, o, subject, T) {
    skyFill(T);
    layer(0.1, (c) => { c.save(); const r = RNG(61); paintSkyOnce(T); c.restore(); c.fillStyle = '#5a7ac8'; for (let i = 0; i < 6; i++) { c.beginPath(); c.ellipse(-600 + i * 520, 1180, 420, 200, 0, Math.PI, 0); c.fill(); } haze(c, 4000, 900, 1200, T, 0.6); });
    layer(0.45, (c) => {   // the school building (painted plate) with its clock
      const key = 'school' + T.sky[0][1]; if (!PLATES[key]) { const cv = mkPlate(1800, 900), g = cv.getContext('2d'), r = RNG(71); paintBuilding(g, 100, 880, 1600, 620, Object.assign({}, T, { body: ['#f4e6d6', '#c8a8b8'], lit: 0.25 }), r, { litK: 1 }); PLATES[key] = cv; }
      c.drawImage(PLATES[key], -380, 520); cel(circ(540, 690, 70), { fill: PAL.cream, sh: '#c0a0c8', line: '#3a2050', lw: 4, d: 8 }); c.strokeStyle = '#2a1040'; c.lineWidth = 6; c.beginPath(); c.moveTo(540, 690); c.lineTo(540, 640); c.moveTo(540, 690); c.lineTo(575 + Math.sin(L) * 3, 700); c.stroke();
      haze(c, 4000, 1100, 1420, T, 0.3);
    });
    layer(0.75, (c) => { for (let x = -1400; x < 2600; x += 46) { c.fillStyle = '#3a4a8a'; c.fillRect(x, GY - 330, 8, 250); } c.fillStyle = '#3a4a8a'; c.fillRect(-1400, GY - 330, 4000, 10); c.fillRect(-1400, GY - 160, 4000, 8);
      for (const gx of [-60, 1120]) cel(poly([[gx, GY - 60], [gx + 70, GY - 60], [gx + 70, GY - 520], [gx, GY - 520]]), { fill: '#d8c8b8', sh: '#8a7a9a', hi: '#ffffff', line: '#3a2a4a', lw: 3, d: 10 }); });
    layer(1, (c) => { const gg = c.createLinearGradient(0, GY - 120, 0, 2300); gg.addColorStop(0, '#e0b898'); gg.addColorStop(1, '#8a5a6a'); c.fillStyle = gg; c.fillRect(-1600, GY - 140, 4400, 1500);
      c.fillStyle = 'rgba(255,255,255,0.35)'; c.fillRect(-1600, GY + 120, 4400, 8); subject(GY - 10); });
    layer(1.3, () => { tree(1250, GY + 300, 1.5, T, L, 77); });
    for (let i = 0; i < 10; i++) { const r = RNG(i + 90), x = mod(r() * 1200 + L * 60 * (1 + r()), 1300) - 100, y = mod(r() * 1900 + L * 90, 1900); cel(ell(x, y, 9, 5, L + i), { fill: '#ffc0d8', sh: '#e07aa0', line: '#8a2a56', lw: 1.5, d: 2 }); }   // petals drifting
  },
  shop(L, o, subject, T) {
    skyFill(TOD.night);
    layer(0.6, (c) => {   // back wall: wooden shelves of bowls, menu plates, the NOODLE neon
      const wg = c.createLinearGradient(0, -200, 0, 1500); wg.addColorStop(0, '#3a1420'); wg.addColorStop(1, '#6a2a2a'); c.fillStyle = wg; c.fillRect(-1400, -600, 4000, 2400);
      for (let x = -1400; x < 2600; x += 120) { c.fillStyle = 'rgba(20,4,10,0.4)'; c.fillRect(x, -600, 6, 2400); }
      for (const sy of [700, 930]) { cel(poly([[-500, sy], [1580, sy], [1580, sy + 20], [-500, sy + 20]]), { fill: '#a8642a', sh: '#6a3612', hi: '#e0a060', line: '#3a1a06', lw: 3, d: 4 });
        for (let x = -460; x < 1560; x += 90) cel(smooth([[x - 30, sy - 50], [x + 30, sy - 50], [x + 22, sy - 6], [x - 22, sy - 6]]), { fill: x % 180 ? PAL.cream : '#5aa0d8', sh: '#9a80a8', hi: '#fff', line: '#3a2050', lw: 2.5, d: 6 }); }
      for (const [mx, col] of [[-280, PAL.cream], [180, '#ffe0a0'], [860, PAL.cream], [1300, '#ffe0a0']]) cel(poly([[mx, 1050], [mx + 170, 1050], [mx + 170, 1250], [mx, 1250]]), { fill: col, sh: '#c0a080', line: '#3a1a06', lw: 3, d: 5, paint: (k) => { k.fillStyle = '#3a1020'; for (let i = 0; i < 4; i++) k.fillRect(mx + 30, 1080 + i * 42, 110 - (i % 2) * 30, 14); } });
      neonSign({ t: 'NOODLE', x: 0, y: 460, c: PAL.gold }, 540, L);
    });
    layer(0.8, () => { for (const [lx, ly] of [[40, 380], [1040, 380], [-420, 400], [1500, 400]]) { const sw = Math.sin(q12(L) * 2 + lx) * 0.05;
      ctx.save(); ctx.translate(lx, ly); ctx.rotate(sw); cel(smooth([[-50, 0], [50, 0], [64, 90], [50, 180], [-50, 180], [-64, 90]]), { fill: '#ff3a3a', sh: '#a8141e', hi: '#ffb0a0', line: '#4a0606', lw: 3, d: 12 }); ctx.fillStyle = '#1a0606'; ctx.fillRect(-40, -12, 80, 14); ctx.fillRect(-40, 178, 80, 14); ctx.restore(); glow(lx, ly + 90, 260, 'rgba(255,90,60,1)', 0.55); } });
    layer(1, (c) => {   // floor tiles, counter with the steaming pot, stools
      const fg = c.createLinearGradient(0, GY - 160, 0, 2300); fg.addColorStop(0, '#5a2a2a'); fg.addColorStop(1, '#1a0a10'); c.fillStyle = fg; c.fillRect(-1600, GY - 160, 4400, 1500);
      for (let i = -12; i < 22; i++) { c.fillStyle = 'rgba(255,200,160,0.08)'; c.fillRect(i * 120, GY - 160, 4, 1500); }
      c.save(); c.globalAlpha = 0.25; c.globalCompositeOperation = 'lighter'; c.filter = 'blur(8px)'; c.fillStyle = '#ff6040'; c.fillRect(-100, GY - 150, 1300, 300); c.restore();
      const cx0 = o.counterX ?? 820; cel(poly([[cx0 - 260, GY - 330], [cx0 + 400, GY - 330], [cx0 + 400, GY - 150], [cx0 - 260, GY - 150]]), { fill: '#c08050', sh: '#7a4420', hi: '#ffc080', rim: PAL.gold, line: '#3a1a06', lw: 4, d: 10 });
      cel(poly([[cx0 - 280, GY - 350], [cx0 + 420, GY - 350], [cx0 + 420, GY - 326], [cx0 - 280, GY - 326]]), { fill: '#e0a060', sh: '#a06030', hi: '#fff0c0', line: '#3a1a06', lw: 3, d: 4 });
      cel(smooth([[cx0 + 40, GY - 350], [cx0 + 220, GY - 350], [cx0 + 210, GY - 470], [cx0 + 50, GY - 470]]), { fill: '#8a8aa8', sh: '#4a4a6a', hi: '#e0e0ff', line: '#1a1a30', lw: 3, d: 10 });
      for (let i = 0; i < 5; i++) { const u = mod(L * 0.6 + i * 0.2, 1), sx = cx0 + 130 + Math.sin(L * 2 + i * 2) * 30 * u; c.save(); c.globalAlpha = 0.5 * (1 - u); c.fillStyle = '#fff0f8'; c.filter = 'blur(6px)'; c.beginPath(); c.ellipse(sx, GY - 480 - u * 360, 40 + u * 50, 30 + u * 30, 0, 0, TAU); c.fill(); c.restore(); }
      for (const sx of o.stools || []) { cel(limb([[sx, GY - 10], [sx, GY - 150]], 14, 12), { fill: '#3a2a6e', sh: '#1a1040', line: '#0b0826', lw: 3, d: 3 }); cel(ell(sx, GY - 156, 60, 16), { fill: PAL.coral, sh: PAL.coralSh, hi: PAL.coralHi, line: PAL.coralLn, lw: 3, d: 5 }); }
      subject(GY - 10);
    });
    layer(1.3, (c) => { for (let i = 0; i < 5; i++) cel(poly([[-300 + i * 340, -400], [-300 + i * 340 + 320, -400], [-300 + i * 340 + 320, 120 + (i % 2) * 20], [-300 + i * 340, 120 + (i % 2) * 20]]), { fill: '#2a2a6e', sh: '#14143e', hi: '#6a6ad0', line: '#0a0a2a', lw: 3, d: 10, paint: (k) => { k.fillStyle = PAL.cream; k.beginPath(); k.arc(-140 + i * 340, 10, 50, 0, TAU); k.fill(); } }); });   // noren curtain in the top band
  },
  bridge(L, o, subject, T) {
    skyFill(T);
    layer(0.08, () => drawFar(T, 33, 1100));
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; for (let i = 0; i < 2; i++) { const a = -0.5 + Math.sin(L * 0.7 + i * 2) * 0.35, bx = 300 + i * 500; ctx.globalAlpha = 0.16; ctx.fillStyle = '#c9f6ff'; ctx.beginPath(); ctx.moveTo(bx, 1300); ctx.lineTo(bx + Math.sin(a) * 1600 - 60, 1300 - Math.cos(a) * 1600); ctx.lineTo(bx + Math.sin(a) * 1600 + 60, 1300 - Math.cos(a) * 1600); ctx.fill(); } ctx.restore();
    layer(0.4, (c) => {   // the expressway below: rivers of head- and tail-lights
      const rg = c.createLinearGradient(0, 1150, 0, 1600); rg.addColorStop(0, '#1a1040'); rg.addColorStop(1, '#0a0620'); c.fillStyle = rg; c.fillRect(-1600, 1150, 4400, 700);
      c.save(); c.globalCompositeOperation = 'lighter';
      for (let lane = 0; lane < 6; lane++) { const y = 1190 + lane * 48, red = lane < 3, sp = (red ? 1 : -1) * (500 + lane * 70); for (let i = 0; i < 9; i++) { const x = mod(i * 330 + L * sp + lane * 90, 3000) - 900;
        const gr = c.createLinearGradient(x, 0, x + 200, 0); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, red ? 'rgba(255,60,90,0.9)' : 'rgba(255,240,200,0.9)'); c.fillStyle = gr; c.fillRect(x, y, 200, 8); } }
      c.restore();
    });
    layer(0.85, (c) => { for (let x = -1400; x < 2600; x += 70) { c.fillStyle = '#4a3a8a'; c.fillRect(x, GY - 300, 10, 200); } c.fillStyle = '#6a5ab8'; c.fillRect(-1400, GY - 310, 4000, 16); c.fillStyle = '#2a1a5a'; c.fillRect(-1400, GY - 110, 4000, 30);
      c.fillStyle = hexA(T.rim, 0.6); c.fillRect(-1400, GY - 312, 4000, 4); });
    layer(1, (c) => { const gg = c.createLinearGradient(0, GY - 90, 0, 2300); gg.addColorStop(0, T.ground[0]); gg.addColorStop(1, T.ground[1]); c.fillStyle = gg; c.fillRect(-1600, GY - 90, 4400, 1500);
      for (const lx of o.lamps || [40, 1020]) streak(lx + 44, GY - 60, 420, 'rgba(255,214,140,1)', 0.35 * (T.wet + 0.2), L, 60);
      for (const lx of o.lamps || [40, 1020]) lampPost(lx, GY - 40, 620, T, L);
      subject(GY - 40); });
    layer(1, () => { if (T.wet) ripples(L, GY, GY + 360, 14, 200); });
    if (o.rain !== false && T.wet) rain(L, 220, 0.3);
  },
};
function paintSkyOnce(T) { /* sky for layer 0.1 is skyFill(); hook kept for custom plates */ }
